# Worktree & Git Improvement -- Implementation Plan


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Source Control and worktree handshake


### Lane vs worktree lifecycle split


### Historical semantic consistency


### Coverage blocker provider/model precedence owner section
### Coverage blocker worktree allocation strategy
### Projection fields for startup rehydration
### Lane cleanup lineage fields
> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


## Plan Document Status

**This is a PLAN DOCUMENT ONLY** -- No code changes have been made. The document is **implementation-ready**: gaps closed (Section 7.14), dependency order and acceptance criteria in Section 6, GUI aligned with FinalGUISpec and MiscPlan. This document consolidates:

- Worktree implementation gaps and fixes
- Git integration gaps and fixes
- GUI wiring and UX for Git/worktrees
- Dependencies on config wiring (enable_parallel, etc.)

The plan is **implementation-ready**: gaps closed (Section 7.14), dependency order and acceptance criteria in Section 6, GUI aligned with FinalGUISpec and MiscPlan. Resolve each section during implementation so worktrees and Git work correctly end-to-end.

## Rewrite alignment (2026-02-21)

This plan's correctness requirements remain authoritative. As the rewrite lands (see `Plans/rewrite-tie-in-memo.md`):

- Worktrees/branches/sandboxes are part of the **patch/apply/verify/rollback pipeline** (core reliability), not just a Git feature
- Provider working directories (and MCP injection) must respect worktree execution contexts deterministically
- Config references to YAML files should be treated as *current representations*; the rewrite may project settings via redb while retaining import/export

## SSOT references (DRY)

- Locked decisions: `Plans/Spec_Lock.json`
- DRY + ContractRef rule: `Plans/DRY_Rules.md`
- Canonical terms: `Plans/Glossary.md`
- Deterministic defaults and tie-breaks: `Plans/Decision_Policy.md`
- Verifier gates and progression policy: `Plans/Progression_Gates.md`

ContractRef: SchemaID:Spec_Lock.json, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Glossary.md, PolicyRule:Decision_Policy.md, Gate:GATE-002

**ELI5/Expert copy alignment:** Authored Git/worktree tooltip/help copy in this plan must provide both Expert and ELI5 variants and follow `Plans/FinalGUISpec.md` §7.4.0. Use app-level **Interaction Mode (Expert/ELI5)** for variant selection; do not couple this to chat-level **Chat ELI5**.

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Worktree Improvements](#2-worktree-improvements)
3. [Git Improvements](#3-git-improvements)
4. [GUI for Git & Worktrees](#4-gui-for-git--worktrees)
5. [Config Wiring (Prerequisite)](#5-config-wiring-prerequisite)
6. [Implementation Checklist](#6-implementation-checklist)
7. [Gaps, Risks, and Implementation Notes](#7-gaps-risks-and-implementation-notes) (includes [7.11 DRY and AGENTS.md](#711-dry-and-agentsmd-conventions), [7.14 Resolved decisions](#714-resolved-decisions-implementation-ready))
8. [References](#8-references)

---

## 1. Executive Summary

### Goals

- **Worktrees:** Reliable creation/merge/cleanup; correct base branch; recovery and visibility; no unwired or duplicate logic.
- **Git:** Single source of truth for branch naming; config-driven strategy; consistent binary resolution; commit format and logging aligned with docs.
- **GUI:** All Git/worktree-relevant settings visible, wired to the config the orchestrator uses, and consistent with tooltips and docs.

### Critical Blocker

The orchestrator reads **PuppetMasterConfig** from `ConfigManager::discover()` (YAML). The Config page edits **GuiConfig** and saves it to the same path (e.g. `puppet-master.yaml`). The two shapes differ; **enable_parallel** and other advanced/orchestrator fields in the GUI are never seen by the run. **Until config wiring is fixed**, worktrees and Git behavior cannot be fully controlled from the UI. For a consolidated list of unwired features and GUI gaps across plans, see **MiscPlan §9.1.18**.

### GUI updates needed


**Yes.** All Git/worktree-relevant settings must be visible and wired. Required: Branching tab (Enable Git, Auto PR, Branch strategy, optional Use worktrees/Parallel note); optional worktree list and "Recover orphaned worktrees" (placement: **Health** tab per FinalGUISpec); Git info for **active project**; tooltip cleanup. See [Section 4](#4-gui-for-git--worktrees) and Phase 4 checklist. Align with FinalGUISpec §7.4 (Branching and Health) and MiscPlan §7.5 (project path, Option B, cleanup ownership).

### Readiness for implementation

The plan is **ready to implement** with the following in mind:

- **Section 7** (Gaps, Risks, and Implementation Notes) adds the missing detail: config schema mismatch (including granularity enum vs string), how Doctor gets project path, backend run not using current project, conflict-worktree persistence, exact binary-resolution functions, repopulation behavior, granularity vs BranchStrategy, integration test setup, worktree Doctor check scope, and risks (config migration, save timing).
- **Phase 1 (config wiring)** must be implemented first (Option B: build run config from GUI at run start); the rest of the checklist can proceed in order. Section 7.1 and 7.10 describe mapping and save timing for Option B.
- **Optional items** (e.g. worktree list/recover UI, "nothing to commit" handling, re-validate worktree path) can be skipped for an initial release and done later.

---

## 2. Worktree Improvements

Ordinary app chat, Goal, Crew, Assistant Plan and scheduled work may use explicit Computer/chat/granted roots without a PM worktree. Project worktree commands and typed leases in this section still require their real Project/repository/backend target. No-project cwd is never an implicit main Project; conversion admits a new destination route through the selected Git/JJ owner.

### 2.0 Symlink resolution in worktree paths


### 2.0.1 Worktree path guard rules

Worktree path resolution MUST apply the fail-closed symlink policy from `Plans/Permissions_System.md` §1.1 and `Plans/Architecture_Invariants.md` INV-017.

Search/index paths that interact with worktrees or remote caches are canonicalized before use and validated with `starts_with(project_root)` or `starts_with(cache_root)`. This includes paths derived from `.gitmodules`/gitmodules, dirty staging notifications, remote file-change notifications, and file watcher events; submodule paths containing `..` are rejected with a logged warning before affecting a project tree or remote `cache_root`. Index-build walks and ripgrep verification default to `--no-follow` / `no-follow`; a "Follow symlinks" indexing setting is OFF by default, and when enabled PM still canonicalizes the resolved target and reapplies `starts_with(project_root)` before indexing or verifying it.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md

Required:
- All file paths computed relative to a worktree root MUST be normalized via `realpath()` before any scope check or file guard comparison.
- If `realpath()` fails on a worktree-relative path, the operation MUST be denied.
- The `working_directory` passed to FileSafe `check_file_write` MUST be the real path of the worktree root, not a symlinked alias.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md

### 2.0A Assistant worktree command and ownership rules

- Compare buttons for assistant/worktree rows open committed branch-to-branch review only: worktree branch HEAD against base branch HEAD through `cmd.git.open_diff`, with `compare_origin` set to the base branch ref (e.g. `main`).
- Thread-scoped `cmd.chat.worktree.create` and `cmd.chat.worktree.remove` delegate to `WorktreeManager`, which normalizes the underlying project operation to the registered `cmd.git.worktree.create` or applicable release/remove flow. Project-, run-, lane-, package-, node-, attempt-, and child-scoped callers use the project-scope Source Control commands directly; they MUST NOT counterfeit a thread binding merely to use a chat wrapper. All mutating entrypoints remain permission-admitted infrastructure operations, and agents do not run raw `bash` `git worktree add` or removal commands.
- Git-aware tools such as `git status` auto-scope to the worktree through process `cwd`.
- Branch rename follows `chat.thread_title_generated`; merge and PR command when-clause checks require the worktree not be on detached HEAD.
- Branch existence checks use `git rev-parse --verify refs/heads/{branch}` before create; existing branch reuse uses `git worktree add <path> <branch>`.
- Detached transitions refresh `worktree_projection.v1`; Source Control rows for orch-owned worktrees show `Open Lane` instead of `Open Thread`.
- Routing through Source Control and `WorktreeManager` does not bypass `Permissions_System.md`: creation, integration, release, removal, reuse, and recovery are admitted against the exact repository, worktree, owner, action class, and current permission snapshot before mutation. FileSafe separately owns canonical path/scope checks, filesystem write approval, mutation fencing, safe points, rollback, and restart-safe recovery; Source Control owns Git/worktree identity, Git administrative effects, and verified Git postconditions.


### 2.1 Base branch for worktree creation

- **Gap:** Worktrees are created with `git worktree add -b <branch> <path>` from **current HEAD** of the main repo. There is no checkout of `config.branching.base_branch` first.
- **Impact:** If the main repo is on a feature branch, new worktrees are created from that branch instead of `main` (or configured base).
- **Fix:**
  - Before creating worktrees for a parallel group, ensure the main repo is on `config.branching.base_branch` (e.g. `git checkout base_branch` or at least validate and warn).
  - Optionally: create worktrees from a specific ref, e.g. `git worktree add -b <branch> <path> <base_branch>` (supported in recent Git).

### 2.2 active_worktrees lost on restart

- **Gap:** `active_worktrees` is in-memory only. After restart it is empty; real worktrees may still exist under `.puppet-master/worktrees/`, but `get_node_worktree(node_id)` returns `None`, so iterations use the main repo path.
- **Fix (choose one or combine):**
  - **Option A:** On orchestrator init (or when loading a run), repopulate `active_worktrees` from `worktree_manager.list_worktrees()` for paths under `worktree_base`, inserting only entries that `worktree_exists` returns `exists_valid` for (section 7.6).
  - **Option B:** When resolving working directory for a node, if `active_worktrees` has no entry, fall back to `worktree_manager.get_worktree_path(node_id)` and call `worktree_exists(node_id, expected_branch)` (section 2.7) with the node's recorded branch when one is known; only `exists_valid` lets it use the path and re-register it; every other state is not re-registered and is handled as section 2.7 "Callers" says.

### 2.3 Merge conflicts: worktree kept but re-run can destroy it


- **Gap:** On merge conflict, `cleanup_subtask_worktree` returns without removing the worktree but removes the node from `active_worktrees`. Re-running the same subtask calls `create_subtask_worktree` → `create_worktree` → "if path exists remove_worktree", so the conflicting worktree is removed and the conflict state is lost.
- **Fix:**
  - On conflict, surface the worktree path to the user (e.g. toast or status) and do not reuse that node_id for a new worktree until the user resolves or discards. The conflict is recorded durably as `worktree_conflict_state.v1:{project_id}:{worktree_id}` (section 7.4, resolved in section 7.14 Worktree item 3), so the block survives restart. The earlier alternative of documenting that a re-run replaces the worktree and loses unmerged state is retired.
  - Optionally: add a "Resolve worktree conflicts" action that lists worktrees with merge conflicts and offers to open in editor or remove after confirmation.

### 2.4 Node ID and branch name sanitization

- **Gap:** Worktree path is `worktree_base.join(node_id)` with no sanitization; branch name is `format!("subtask/{}", subtask_id.replace('.', "-"))` with no other sanitization. Risky for path traversal or invalid refs.
- **Fix:**
  - Sanitize `node_id` for use as a single path component (strip or replace `..`, path separators, and other unsafe characters) before `join`.
  - Sanitize branch name for git refs (e.g. reuse or mirror `BranchStrategyManager::sanitize_id` or a shared helper; disallow spaces and other invalid ref characters).

### 2.5 Branch already exists when recreating worktree


- **Gap:** If the branch (e.g. `subtask/ST-001-001-001`) already exists (e.g. after incomplete cleanup), `git worktree add -b <branch> <path>` fails with "fatal: A branch named '...' already exists."
- **Fix:**
  - Before `worktree add -b`, check if the branch exists (e.g. `git rev-parse --verify refs/heads/<branch>`). If it exists, use `git worktree add <path> <branch>` (no `-b`) to create the worktree from the existing branch, or explicitly delete the branch if it is safe (e.g. no other worktree uses it).

### 2.6 Detached HEAD worktrees

- **Gap:** `list_worktrees` only sets `branch` when it sees a `branch refs/heads/...` line. Detached HEAD worktrees yield empty `branch`; `merge_worktree` would then call `git merge ""`.
- **Fix:** When parsing porcelain output, treat missing branch as "detached". In `merge_worktree`, if source_branch is empty, skip merge or merge by commit hash and document behavior.

### 2.7 worktree_exists validity

- **Gap:** `worktree_exists(node_id)` returns true when the directory `worktree_base.join(node_id)` exists, so an empty folder, a folder whose `.git` link points at a pruned gitdir, or a worktree of another repo or branch counts as a usable worktree; create, cleanup, re-registration (section 2.2, 7.14 Worktree item 2) and conflict preservation (section 2.3) all rely on it.
- **Fix:** `worktree_exists(node_id, expected_branch: Option<&str>) -> WorktreeValidity` runs these checks in order from the project repo root and returns the first state that fails; it never mutates the path, the gitdir or any ref.
  1. Resolve the sanitized path (section 2.4) under `worktree_base`; the path must pass the path guard rules (section 2.0.1). Path absent → `missing`. A path guard refusal or permission denial at any step → `permission_denied`.
  2. Resolve the `.git` file's `gitdir:` target relative to that file's directory. Absent `.git` file or a missing target of a well-formed link → `gitdir_missing`. An existing gitdir outside the project common dir's `worktrees/`, or a standalone `.git` directory at the candidate path → `wrong_repo`. A malformed link → `unknown_error`.
  3. `git rev-parse --is-inside-work-tree` in the path must print `true`, and `git rev-parse --git-common-dir` must resolve to the project repo's common dir, which carries the current `repo_id` (section 2.8, "Worktree identity, active context, and copy contracts"). A different common dir → `wrong_repo`; a probe that successfully reports `false` → `unknown_error`.
  4. The path must appear in `list_worktrees()`. An unregistered path with an existing gitdir → `unknown_error`. When `expected_branch` is supplied, the porcelain `branch refs/heads/<expected_branch>` line must match; a detached entry (section 2.6) matches only when no branch was expected. Branch mismatch → `wrong_branch`.
  5. Any Git exit or I/O error not classified above → `unknown_error`; carry the Git exit class from section 3.0.1 when a Git command failed.
  6. All checks pass → `exists_valid`.
- **`WorktreeValidity` is a closed enum:** `exists_valid`, `missing`, `gitdir_missing`, `wrong_repo`, `wrong_branch`, `permission_denied`, `unknown_error` (the same seven states as the 2026-07-08 repair addendum at the end of this document).
- **Callers:** only `exists_valid` counts as an existing worktree; every other state counts as not usable. Before create or recreate on either `missing` or `gitdir_missing`, check the durable unresolved-conflict authority (section 7.4 and W-050) for the node and worktree. A conflict row, or inability to verify its absence, blocks any prune, removal or create. When the check clears, `missing` permits normal creation and `gitdir_missing` permits prune and recreation under the existing cleanup guards. `wrong_repo`, `wrong_branch` or `permission_denied` fails with that state and deletes nothing. Ordinary cleanup removes only an `exists_valid` worktree cleared by the same conflict guard. Re-registration into `active_worktrees` requires `exists_valid` and retains any unresolved-conflict fence. Every recovery caller (sections 2.2, 2.9, 2.12, 7.6 and 7.14 Worktree item 2) passes the node's recorded branch as `expected_branch`: the branch the worktree was created on for that node (`branch_name` in the create result, named by the single branch-naming function of section 3.6). It passes `None` only when no branch was recorded for the node, so presence in `list_worktrees()` never substitutes for the branch check. `unknown_error` follows the section 3.0.1 table when it carries an exit class. With no retryable class or after that retry budget is exhausted, it fails as `unknown_error` without changing disk or refs.
- **Exact binding:** for a node with a planned worktree, any final result other than `exists_valid` blocks iteration and PR head resolution with the specific validity state. Keep the durable binding and conflict fence. For `missing` or `gitdir_missing`, resume only after guarded recovery of that binding and a fresh `exists_valid` probe. A node explicitly bound to the main checkout still uses its own binding.
- **Acceptance:** a temp repo test covers all seven states: valid linked worktree (`exists_valid`); absent path (`missing`); folder without `.git` and link pointing to a pruned gitdir (both `gitdir_missing`); linked worktree of a second repo at the candidate path (`wrong_repo`, assigned at step 2); worktree on another branch with `expected_branch` set (`wrong_branch`); denied metadata read (`permission_denied`; inject the refusal where the platform cannot deny reads); and a malformed `.git` link, plus separately an injected fatal probe failure (`unknown_error` each). Create succeeds on cleared `missing`, and prune and recreation are allowed only on cleared `gitdir_missing`. On either of those states, a durable conflict row still blocks create after restart even with an empty in-memory set. Failed create and cleanup leave path and refs unchanged; cleanup leaves every non-valid or unresolved-conflict worktree untouched.

### 2.8 Lane/worktree lifecycle, storage families, and historical vocabulary


#### Lane and worktree lifecycle
- Lanes own worktrees through explicit allocation and handshake.
- Worktrees are allocated at lane start and reclaimed at lane end (implicit or explicit).
- Reclamation is not record expiry: a run-linked worktree record expires only after both the original release plus its TTL and run completion plus its TTL have passed, the `later_of` of `RP-WORKTREE-TOMBSTONE-365D`, while a runless record keeps its single release anchor.
- Storage families define data layout and cleanup rules; worktrees may span multiple storage families.

#### Source Control to Orchestrator handshake
- When a lane requests a worktree, Source Control MUST confirm allocation, provide the worktree path, and publish any applicable storage metadata.
- Orchestrator records the handshake in the ledger so restart and recovery can reuse the same worktree.
- Stale worktrees (allocated but not reclaimed) are eligible for cleanup via storage housekeeping.

#### Provider/model precedence and worktree allocation strategy
- Worktree allocation strategy is determined by lane policy, not by individual nodes.
- Multiple providers may offer worktree allocation; the lane selects a primary provider and routes all allocations through that provider.
- Fallback providers are secondary; they are used only if the primary provider is unavailable.
### Source Control to Orchestrator handshake
Source Control is the concrete repo/worktree operator, while Orchestrator remains the lane-pool operational truth.

Required row fields:
- owning package reference
- `lane_id`
- `run_id`
- `worktree_id`
- lifecycle state
- blocked/recovery state

Rules:
- worktree rows MUST show owning package, lane, and run references together with lifecycle and blocked/recovery state
- Source Control actions operate on concrete repositories and worktrees but MUST report results back through canonical lane/worktree records
- Orchestrator decisions about reuse, cleanup, retry, and recovery consume the same lane/worktree records rather than side files

### Provider/model precedence and worktree allocation strategy
Provider/model selection and worktree allocation are one ownership surface because allocation follows the effective execution scope.

Precedence order:
- delegated subagent
- overseer
- node
- work package
- seam
- run

Allocation rules:
- parallel nodes receive distinct worktree allocations unless they explicitly reuse an existing clean allocation owned by the same effective scope
- contamination, dirty-state, conflict-state, blocked recovery, or lineage mismatch disqualify reuse and force a new allocation or explicit repair
- cleanup only occurs after lineage-safe completion or archival and MUST preserve the historical record of the lane/worktree pair
- run-completion cleanup waits for the owning cleanup grace period before deletion; the cleanup worker records `grace_period_ms`, performs a file-lock check, and refuses deletion while active locks, safe-point refs, terminal/editor sessions, or blocked recovery lineage still reference the worktree
- `worktree.deleted` may be emitted only after the grace-period and file-lock checks pass; `worktree.created` records the allocation path, branch, lane/run/package lineage, and source-control owner before a node begins work in that tree
- record retention follows the later-of rule: `worktree.created` and `worktree.deleted` history under `RP-WORKTREE-TOMBSTONE-365D` becomes expiry-eligible only once the original release plus `ttl_seconds` and run completion plus `ttl_seconds` have both passed for a run-linked record, and a runless record keeps the single release anchor; neither lane-end reclamation nor run completion shortens or lengthens that
- ownership transitions between scopes MUST update the effective provider/model choice together with the lane/worktree assignment record

#### Runtime lineage transfer and restore targeting
- Worktree ownership transfer requires an explicit runtime lineage event; replan must either rebind explicitly to new attempt lineage or allocate new worktree lineage, never silently inherit prior ownership.
- Manual prune/remove stays forbidden while the worktree is `active` or `blocked_preserved` unless the explicit override policy permits it and records the override.
- Restore and retry payloads, including `cmd.runtime.restore_safe_point_then_retry`, carry exact SCM targeting: `repo_id`, `worktree_id`, and `baseline_target`.
- Orchestrator wrapper and compatibility-alias admission must strip wrapper-only permission evidence before Source Control sees the request. Worktree receives only the exact canonical `cmd.runtime.restore_safe_point_then_retry` payload; it has no wrapper-specific field, handler, result, effect, admission rule, or idempotency domain.
- `baseline_target` is closed to `safe_point`, `historical_commit`, and `worktree_head`. The exact mutation and postcondition contract is defined below; this is no longer a candidate enum.
- Retry and `/fresh-attempt` commands consume the same exact SCM targeting and reuse policy. Source Control rejects restore/retry when the named repository, worktree, immutable OID, safe point, or state digest cannot be validated and never substitutes another worktree, branch, moving ref, safe point, or baseline.
- Legacy `git_panel/*` and `git_panel` state is one-time migration input into `source_control.project_state.{project_id}` only. Settings-owned policy such as `branching.base_branch` remains canonical settings policy, followed by canonical Source Control project state, with legacy `git_panel/*` consulted only when the canonical key is absent; no new build writes both legacy and canonical keys.

#### Approved exact baseline-target SCM contract

This section owns the filesystem/Git effect and verified postcondition of approved `PD-RSP-07`. Executor owns command admission, attempt identity, blocked-episode transitions, and dispatch sequencing. FileSafe owns the canonical manifest, exact-replace restore, rollback snapshot, journal, equality, and restart reconciliation. Contracts owns closed restore outcomes/reason codes; storage owns safe-point/transaction records, snapshot refs, custody, and retention. Source Control MUST call those owners rather than recreate their schemas or use `git status` as a substitute for FileSafe equality.

Shared admission rules:

- The sole admitted safe-point restore domain/handler pair is `cmd.runtime.restore_safe_point_then_retry` / `handlers::runtime::restore_safe_point_then_retry`. Both Orchestrator spellings deterministically normalize to its exact payload before this owner is called; Source Control never branches on the visible spelling.
- Resolve `repo_id` and `worktree_id` to one current durable Source Control identity before any mutation. Display path, selected row, branch name, current directory, or UI focus is never identity authority.
- Canonicalize and scope-check the resolved worktree through FileSafe. Acquire the FileSafe mutation fence before a `safe_point` restore; historical worktree allocation uses the Source Control allocation/lease protocol without mutating the source worktree.
- Git commit inputs use the repository's full immutable object ID in its configured object format. An abbreviated hash, tag, branch, remote-tracking ref, symbolic ref, reflog expression, or other moving revision is invalid. Resolve the supplied object, require commit type, and compare the full resolved OID to the supplied value before use.
- A baseline preparation has no success state until its target-specific postcondition is recomputed and a durable baseline receipt links the exact inputs and outputs. Executor may then mint a successor attempt; Source Control never dispatches it directly.
- No path uses `git reset --hard`, implicit stash, implicit commit, `git clean`, source-branch checkout, or destructive conflict cleanup as a baseline shortcut.

| `baseline_target` | Required SCM inputs | Required operation | Verified success postcondition |
| --- | --- | --- | --- |
| `safe_point` | exact `safe_point_id`, `repo_id`, `worktree_id` | In the exact named worktree, validate repo/worktree/branch identity and invoke the FileSafe exact-replace restore transaction. | FileSafe reports `restored_clean` or `restore_skipped` with target-manifest equality; repo/worktree/branch identity still matches the safe-point record. |
| `historical_commit` | exact `historical_commit_oid`, `repo_id`, source `worktree_id` for lineage | Leave the source untouched. Allocate a new isolated Puppet Master attempt worktree and branch at the exact commit OID, with a new durable `worktree_id`. | New worktree `HEAD` equals the full OID; index and tracked tree equal that commit; no untracked files or active Git operation exist; source manifest/OID/branch/index remain equal to their admission observation. |
| `worktree_head` | `repo_id`, `worktree_id`, `expected_head_oid`, `expected_state_sha256` | Perform no restore, checkout, reset, stash, clean, branch move, index rewrite, or file mutation. Recompute the exact full `HEAD` OID and FileSafe state digest and bind only if both match. | The same worktree remains byte-for-byte equal to the admission digest and at the expected OID; the receipt records dirty/conflict/Git-operation observations and explicit dirty confirmation when required. |

`safe_point` replaces the manifest-owned state, including tracked, index, supported untracked, and explicit mutation-scope ignored state defined by FileSafe. This deliberately restores any pre-attempt dirty state captured in the safe point; it neither forces a clean tree nor merges later edits. A branch/repo/worktree mismatch refuses before path mutation. Once FileSafe begins, its journal and restart reconciliation—not ad hoc Git recovery—determine whether the tree reaches the target, verified rollback, or recovery-required posture.

`historical_commit` preserves the source worktree even when it is dirty: source changes remain untouched and the source stays `blocked_preserved` while referenced. The new worktree starts clean at the exact OID. A missing object, non-commit object, full-OID mismatch, allocation collision, or post-create dirty state refuses the baseline. If a failed partial allocation cannot be proven empty and PM-owned, it becomes blocked recovery with receipts; it is not recursively removed. No network fetch is implied. An unavailable OID may be fetched only by a separately authorized Source Control action and must then be resubmitted as the exact local OID.

`worktree_head` is an explicit bind to live state, not a cleanup action. A dirty tree requires confirmation that names the dirty file count and digest; accepted dirt remains attributed to the successor attempt. Confirmation does not waive unresolved conflicts, an active merge/rebase/cherry-pick, scope violations, FileSafe denial, or missing write authority. Any OID/digest change between confirmation and durable bind is `baseline_stale` and refuses without mutation.

#### SCM sequencing and failure aftermath

1. Persist command/baseline intent and exact input identity through the runtime command owner; resolve the target against durable Source Control state.
2. Capture the source admission observation: full OID, branch/detached state, FileSafe digest, index/dirty/conflict summary, active Git operation, lease/ownership, and worktree instance identity.
3. Apply only the selected row's operation. Replayed command identity resumes/reconciles a nonterminal FileSafe restore or Source Control allocation; it never starts a concurrent duplicate.
4. Recompute the row's full postcondition. Persist the baseline receipt before exposing the worktree as runnable.
5. On refusal before mutation, leave all observed source state unchanged. On safe-point apply failure, consume FileSafe's exact outcome. On historical partial-provision failure, preserve uncertain material and block cleanup. On worktree-head mismatch, make no mutation.
6. Keep active-attempt, blocked-episode, restore-transaction, preserved-run, and legal-hold refs under the storage/FileSafe owner rules. Worktree release/prune cannot race those refs. A missing/corrupt required snapshot leaves the source worktree preserved and the episode `recovery_unavailable`; it does not authorize a fresh cleanup or alternate baseline.

Safe-point outcome consumption is exact: `restored_clean`/`restore_skipped` satisfy the SCM baseline only with the owner equality proof; `restore_refused` leaves the source unchanged and blocked; `restore_failed` means verified rollback equality and does not satisfy the target; `restore_recovery_required` retains the fence and `blocked_preserved`; `restored_with_conflicts` is invalid for exact safe-point restore and must not be converted into a runnable worktree.

Storage/root recovery is a prerequisite, not an SCM fallback. If durable baseline intent or receipt persistence encounters an exhausted/non-retryable storage error, Source Control stops before further mutation where possible, preserves any in-flight owner transaction, and reports the storage-owned posture. It does not redirect snapshot custody, switch storage roots, retry against a backup, or continue with an in-memory receipt. Storage restore/migration and unsafe-root reconciliation remain owned by `Plans/storage-plan.md`.

#### Baseline acceptance oracles

| Fixture | SCM oracle |
| --- | --- |
| `RSP-BASELINE-001` | Start from tracked/staged/unstaged/untracked captured dirt, mutate it, then select the named safe point. The exact target worktree equals the FileSafe manifest and captured pre-attempt dirty state; no other worktree changes. |
| `RSP-BASELINE-002` | Start with a dirty source and exact commit OID. The source admission manifest, branch, index, and bytes remain unchanged; a distinct clean worktree is created with full `HEAD` equal to the OID. |
| `RSP-BASELINE-003` | Bind a dirty live worktree with matching OID/digest and explicit confirmation. Zero SCM/file mutations occur and a second digest is identical. |
| `RSP-BASELINE-004` | Unknown enum, missing field, abbreviated/moving ref, missing/non-commit OID, repo/worktree mismatch, or digest drift refuses with no baseline substitution. |
| `RSP-ATOMIC-001` | Kill at each safe-point restore operation boundary. Restart exposes the worktree only after exact target or verified rollback; an intermediate tree stays fenced. |
| `RSP-ATOMIC-003` | Inject a third-party edit during restore. The edit is not overwritten; the worktree remains `blocked_preserved` in recovery-required posture. |
| `RSP-RETENTION-001` / `RSP-RETENTION-003` | A restore-required blocked worktree cannot be pruned after the ordinary 90-day/64-per-run/2,048-per-project released-safe-point policy; missing/corrupt recovery material disables restore without releasing ownership. |

Negative oracles: no source mutation for `historical_commit`; no mutation at all for `worktree_head`; no branch/ref-to-OID substitution; no silent dirty-state discard; no new attempt worktree reported clean without an empty index/untracked set and exact OID; no `restored_with_conflicts` baseline; no cleanup while a recovery ref remains; and no runnable exposure before the baseline receipt is durable.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, DecisionID:PD-RSP-07, DecisionID:PD-RSP-04, DecisionID:PD-RSP-06

#### Worktree identity, active context, and copy contracts

Source Control owns the live SCM truth for current repo/worktree state, while Health is a read-only diagnostic and `/validation` mirror unless a repair utility deep-links back into Source Control. Worktree projection keys use `project_id/repo_id/worktree_id`; the compact `/repo_id/worktree_id` display is allowed only as a label over canonical IDs. `repo_id` is stable per project repo root, `worktree_id` is stable per concrete worktree instance, `worktree_path` is display/navigation state, and a `/recovered` or recreated path gets a new durable instance marker rather than inheriting stale identity. Every `multi-worktree` and multi-active-worktree view reads these IDs from durable-storage state before rendering live SCM affordances.

Remote-mode and `/SSH` projects still use the same canonical IDs. Remote `worktree_path` is a remote path string, not a local-path-oriented mirror path. `Open in Source Control` opens a remote-aware Source Control context; if connectivity is lost, Source Control stays visible in degraded read-only mode with exact disabled reason. Historical remote worktrees that no longer exist open a synthetic `/lineage` review context from receipts and commit range instead of pretending current live state is historical.

Historical and active links must declare state scope: `historical_snapshot`, `live_state`, or `compare_historical_to_live`. Active attempts default to live state; completed-run review defaults to compare_historical_to_live; `worktree-to-worktree` review has no implicit second target and the user must choose one. Compare target defaults are deterministic: active attempt uses attempt baseline commit; blocked `dirty_worktree` uses the last safe reusable baseline; blocked `worktree_conflict` uses merge target branch tip plus conflict file set; retry from safe point uses `safe_point_id`; fresh attempt uses `Base branch`; historical run review compares run commit range against recorded base commit. The `compare_target` source must always be labeled.

Orchestrator multi-active-worktree presentation uses `primary_active_context` and `additional_active_context_count`. The primary context is selected by explicit user-selected run/node/attempt, then most recently state-changed running attempt, then stable fallback. `Current Task` shows the primary context plus `+N parallel contexts`; the drilldown lists every active-worktree with `run_id + node_id + attempt_id`, `/tier`, worktree, branch, status, and blocked or `/conflict` indicator. Blocked CTA cards are episode-specific and remain tied to the blocked episode; `blocked_preserved` and safe-point-preserved worktrees stay reserved until explicit `/release`.

`Progress > Current Task` and `Progress > Orchestrator Status` consume the same first-class SCM status strip instead of assistant-chat-local worktree summaries. The status payload includes `repo_id`, `repo_root`, `worktree_id`, `worktree_path`, compatibility `worktree_id/path`, `worktree_status`, `branch_name`, `base_branch`, `upstream_remote`, `upstream_branch`, `head_commit_oid`, `baseline_commit_oid`, optional `compare_target`, `ahead_count`, `behind_count`, `dirty_file_count`, `conflict_file_count`, `owner_run_id`, `owner_node_id`, compatibility `owner_tier_id`, `owner_attempt_id`, optional `safe_point_id`, `requires_safe_point_restore`, and optional `active_git_operation`; `dirty_worktree`, `/worktree`, and `/conflict` deep-link end-to-end through Source Control and Orchestrator owner routes.

Lifecycle state names are reserved: `reserved`, `active`, `blocked_preserved`, `released`, and `Orphaned` or `orphaned`. Attachment and `/detachment` happen at run start, attempt start/end, blocked episode start/end, safe-point restore, replan, abort, restart recovery, and manual recover/prune/reuse (`/prune/reuse`). Manual `/prune/reuse` remains blocked while ownership is active or blocked_preserved unless override policy records the ownership change.

User-facing copy distinguishes action nouns across Source Control, GitHub Actions, Docker publish, Kubernetes, and Orchestrator: `Rebind`, `Start fresh`, retry, resume, recover, and restore are not interchangeable. Receipt nouns are also reserved: `Receipt`, `History`, `Evidence`, `Log`, and `Ledger` are different surfaces or artifacts, and a receipt row must not become generic History or Evidence by loose copy drift. Worktree glossary terms `Repo`, `Worktree`, `Branch`, `Base branch`, `Compare target`, `Owner`, `Lineage`, `Safe point`, `Restore point`, and `Orphaned` are reserved because each can have both Git-native and Puppet-Master-specific meaning.

Blocked-state copy has a `reason-family` translation layer with structured-copy templates and typed placeholders for target identity, missing capability, blocked step, recovery action, and timestamp. Canonical families include approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, and stale-data-blocked. Docker and `/Kubernetes` availability copy distinguishes Unsupported, Unavailable, Not configured, Unauthorized, Unreachable, Degraded, and Partial capability, and every `/explainer` derives from canonical reason/state keys instead of ad hoc English.

SCM `/receipt` lineage records include worktree path/worktree id, branch, commit range, base branch, PR number and URL when applicable, GitHub Actions run/job/step refs, preview/container/compose runtime refs, image tag/digest/registry host, template repo/push status, and Kubernetes context/namespace/workload/rollout identity. This receipt data supports historical review, `Current Branch`, `/branches/background`, and owner-surface CTAs without turning the Worktree doc into the owner for GitHub Actions, Docker Manager, or Kubernetes behavior.
### 2.9 PR creation after restart uses main repo branch

- **Gap:** After restart, `get_node_worktree(node_id)` is `None`. `create_node_pr` then uses `git_manager.current_branch()` for head_branch, so the PR is created from the main repo branch, not the worktree branch.
- **Fix:** When resolving head branch for PR, also consider `worktree_manager`: if `worktree_exists(node_id, expected_branch)` (section 2.7) returns `exists_valid` for this node, use that worktree's branch even when `active_worktrees` has no entry. A non-valid result follows section 2.7 and blocks PR creation for the planned worktree binding.

### 2.10 merge_worktree assumes target_branch exists

- **Gap:** `merge_worktree` does `git checkout target_branch`. If the branch doesn't exist, checkout fails.
- **Fix:** Check for existence of `target_branch` (e.g. `git rev-parse --verify refs/heads/<branch>`). If missing, create it from current HEAD or a configured default, or return a clear error that base branch is missing.

### 2.11 Documentation and Doctor

- **STATE_FILES.md:** Add a subsection under `.puppet-master/` describing worktrees (purpose, lifecycle, that progress/PRD/AGENTS remain in main workspace, recovery).
- **Doctor:** Add a "worktrees" check: run `git worktree list`, verify `.puppet-master/worktrees` state, optionally run `detect_orphaned_worktrees()` and report or suggest recovery.

### 2.12 Optional: re-validate worktree path before use

- Before building `IterationContext`, optionally repeat the section 2.7 probe on a cached worktree entry. On any final result other than `exists_valid`, log the state and evict only the stale `active_worktrees` projection entry. Apply section 2.7 to keep the planned binding blocked with that state, preserve any unresolved-conflict fence, and leave disk and refs untouched. The optional repeat probe on a cached entry does not replace the validity check required when recovering the binding.

---

## 3. Git Improvements

### 3.0 Git subprocess integrity invariant

#### 3.0.1 Exit-code classification and recovery

Git subprocess exit codes are classified into three recovery categories:

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileSafe.md

| Exit Scenario | Classification | Recovery Action |
|---|---|---|
| Exit 0 | success | proceed normally |
| Exit 1 with `nothing to commit` on stdout | informational | proceed (not an error for commit operations) |
| Exit 1 (generic failure) | fatal | fail the operation with structured error; do not retry |
| Exit 128 + signal (e.g., SIGKILL, SIGTERM) | fatal | fail immediately (`/fail-immediately`); report the signal in the error |
| Exit 128 (ambiguous) | fatal | fail the operation; log full stderr for diagnosis |
| Lock contention (`index.lock` exists) | retryable | retry once after 500ms backoff; fail on second attempt |
| Network timeout (fetch/push/clone) | retryable | retry with exponential backoff (max 3 attempts, base 1s) |
| Authentication failure (exit 128 with auth error on stderr) | fatal | fail immediately; surface credential refresh guidance |
| Disk full / permission denied | fatal | fail immediately; surface the OS-level error |

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Run_Modes.md

Rules:
- Retryable scenarios MUST use bounded retry with backoff. Maximum 3 retry attempts for network operations; maximum 1 retry for lock contention.
- Fatal scenarios MUST NOT be retried or skipped (`skip-silently-never`). The operation fails with a structured error that includes the git command, exit code, and stderr content.
- The `nothing to commit` case is the only exit-1 scenario that is not treated as a hard error. All other non-zero exits follow the hard-error rule from §3.0.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md

Every git subprocess that mutates or validates PM-managed state MUST treat a non-zero exit status as a hard error.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md

The pre-write and post-stage git checks are session-scoped to the active PM-managed worktree. FileSafe snapshots and recoverable backups must align with `FileSafe.md#11.1.2a` and this hard-error rule rather than masking a failed `git status --porcelain` or git mutation subprocess.

Required behavior:
- after `git add`, run a post-add `git status --porcelain` verification before accepting any `/commit-sensitive` staged-state transition
- do not silently swallow non-zero exits from `git add`, `git commit`, `git stash`, `git checkout`, or equivalent `/commit/stash/checkout` mutation-sensitive commands
- distinguish `nothing to commit` from generic failure, but do not treat genuine git command failure as informational noise

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

### 3.1 Git binary resolution

- **Gap:** `GitManager::run_git_cmd` uses `Command::new("git")` (PATH only). Doctor's `GitInstalledCheck` uses `find_tool_executable("git")` (PATH + fallback dirs). If git is in a custom/app-local path, Doctor can pass but runtime git operations can fail.
- **Fix:** Use a shared helper (e.g. from `path_utils` or a small `git_resolver` module) to resolve the `git` executable. Have both `GitManager` and the Doctor check use it (e.g. `GitManager::new(repo_path, git_binary: Option<PathBuf>)` or resolve at call site).

### 3.2 GitHub PR creation (API-only; no GitHub CLI)

- **Gap:** PR creation currently relies on a GitHub CLI subprocess in some legacy integration paths. This violates the locked decision: GitHub operations are **API-only**.
- **Fix:** Implement PR creation via GitHub HTTPS API per `Plans/GitHub_API_Auth_and_Flows.md` (OAuth device-code token in OS credential store). Doctor must validate GitHub API auth state and required scopes; runtime PR creation must not shell out to a GitHub CLI.

### 3.3 Git configured check: global vs local

- **Gap:** `GitConfiguredCheck` only checks `git config --global user.name` and `user.email`. Repos using only local config will fail the check even though commits would succeed.
- **Fix:** Consider "configured" if either global or local is set. Run `git config user.name` and `git config user.email` without `--global` in the project directory (when available) and pass if either global or local has both name and email.

### 3.4 Git repo check: use project path

- **Gap:** `GitRepoCheck` uses `resolve_git_init_dir()` (CWD if writable, else HOME). The "current directory" may not be the active project; fix runs `git init` in the wrong place.
- **Fix:** Run checks only in the explicit frozen work directory: a real Project/worktree when bound, otherwise the admitted app chat/granted root on the named Computer. If absent, show a target-required reason or picker; never fall back to process CWD or HOME, and never run init without the Project/SCM owner's actual target authority.

### 3.5 Branch strategy from config

- **Gap:** Orchestrator hardcodes `BranchStrategy::Feature`. `GitConfig` in types has `branch_strategy`, but the orchestrator never reads it.
- **Fix:** Add branch strategy to the config the orchestrator loads (e.g. under `branching` or a dedicated `git` section). Map config value to `BranchStrategy` and use it in `create_node_branch` instead of hardcoding.

### 3.6 Single source of truth for branch naming

- **Gap:** Orchestrator inlines branch name generation in `create_node_branch`; `BranchStrategyManager::generate_branch_name` implements similar but not identical logic (e.g. iteration: "it-" vs "tk-").
- **Fix:** Use one implementation for all branch naming (e.g. `BranchStrategyManager` or a shared function used by both orchestrator and any other callers). Remove duplicate logic from the orchestrator.

### 3.7 naming_pattern usage

- **Gap:** `BranchingConfig` has `naming_pattern` (and it's in the GUI); orchestrator and branch logic never use it.
- **Fix:** Either: (1) Wire `naming_pattern` into branch name generation (document format and placeholders, e.g. `{node}`, `{id}`), or (2) keep the field hidden/inert until branch-generation support lands and document that branch names follow the strategy (ph-/tk-/st-/release/...) only.

### 3.8 Commit message format

- **Gap:** `commit_node_progress` uses `format!("node: {} iteration {} complete", node_id, iteration)`. AGENTS.md and `CommitFormatter` use the `pm: [ITERATION] ...` convention.
- **Fix:** Use `CommitFormatter::format_iteration_commit(subtask_id, iteration, success)` (or equivalent) for iteration commits so they match the documented "pm:" convention.

### 3.9 git-actions.log path and .gitignore

- **Gap:** `GitManager` writes to `repo_path.join(".puppet-master").join("git-actions.log")`. REQUIREMENTS.md says "All git operations recorded in: `.puppet-master/logs/git-actions.log`". Paths differ; .gitignore does not mention this log.
- **Fix:** Either move the log to `.puppet-master/logs/git-actions.log` to match REQUIREMENTS, or update REQUIREMENTS to the current path. Then decide whether to add this log (or `.puppet-master/logs/`) to .gitignore if it is runtime-only.

### 3.10 Doctor: git usable in project

- **Gap:** Doctor checks git installed, configured (global), and "in a repo" (CWD/home). It doesn't check that the **project** directory is a repo or that basic git commands work there.
- **Fix:** Optional: add a check that, when the configured project path is known, runs `git rev-parse --git-dir` (and optionally `git status`) in that directory and reports success/failure.

### 3.11 Empty commit handling

- **Gap:** When there are no changes, `git commit` fails with "nothing to commit". The code logs a warning; no distinction from real errors.
- **Fix:** Optional: detect "nothing to commit" (e.g. from stderr or exit code) and log at debug/info to reduce noise.

---

## 4. GUI for Git & Worktrees
`Source Control` remains the Git/worktree owner surface.

### 4.2 GUI improvements

Rules:
- The GUI model stays `worktree-first` when it hands off to Source Control.
- Cross-references now point at `Plans/Orchestrator_Page.md#Source Control boundary` rather than the stale numbered anchor.

### 4.0 Worktree topology and safe actions

This feature-by-feature wiring contract for `Worktree topology view` makes worktrees first-class instead of hidden plumbing. Its primary placement is `Source Control > Worktrees`; it may also expose an optional graph overlay badge in `Source Control > Graph`. The panel state includes selected worktree, sort mode, `hide-stale` toggle, ownership display mode, and persisted worktree panel filters. Topology `/events/storage` behavior is backed by the worktree ownership projection and by `cmd.git.worktree.list/select/open/compare/prune/recover`; every active run, lane, or package with a worktree binding must resolve to a worktree row and deep link. If the repo is not git or worktrees are unsupported, the panel still shows repo state with an explicit disabled reason. To avoid noise on projects with many short-lived worktrees, defaults collapse stale groups and apply ownership filters.

`Safe worktree actions` and `Worktree safety / ownership` prevent prune/remove/reuse mistakes when runs or safe points still depend on a worktree. The entrypoints live in the worktree row action menu and Orchestrator blocked cards. State includes optional confirmation strictness, `locked`, `prunable`, `dirty`, and `repairable` flags, plus `show-unsafe-actions` expert mode, but unsafe actions remain disabled with explanation rather than hidden when lineage says they are not allowed. Safe-action `/events/storage` uses `cmd.git.worktree.recover/prune/remove/reuse`, carries blocked reason payloads using `dirty_worktree` and `worktree_conflict`, and makes blocked rows/recovery cards target the exact worktree/safe-point lineage. Worktree `/remove/repair`, `/move/delete`, and git worktree repair flows must preserve per-worktree `HEAD` and `index` context; the UI must distinguish `blocked by policy` from `blocked by unresolved lineage`; over-aggressive safety and over-automation are UX risks, but run/safe point dependencies take precedence.

Source Control mirrors Orchestrator's SCM lineage acceptance details for worktree recovery. A blocked worktree row must show the exact worktree, affected files summary, safe-point relation, and recovery target from the canonical blocked payload, and any partial lineage badge must mean the repo/worktree/branch/head or receipt chain is incomplete rather than hidden or synthesized.

### 4.1 Review mode and Conflict assistant

Source Control owns two GUI task modes above the ordinary staged/unstaged diff list.

- `History / graph / worktree parity` and `Branch/worktree lineage graph` go beyond a plain commit graph by showing which worktree, run, or branch owns each branch tip in `Source Control > Graph`. Required GUI state includes branch filter, worktree overlay toggle, ahead`/behind/diverged` badges, compact vs expanded graph density, and persisted graph viewport/filter state. Required `/events/storage` behavior: `cmd.source_control.graph.focus/filter/layout` denotes the three canonical graph commands. The registered `cmd.source_control.graph_focus` and `cmd.source_control.graph_filter` aliases normalize to `cmd.source_control.graph.focus` and `cmd.source_control.graph.filter` respectively. Actual graph viewport/selection/targets remain Project runtime/view state. Ordinary filter/layout presentation defaults consume the Settings ladder without copying graph identity. Orchestrator linkage lets graph nodes deep-link to run history and lets run history focus a graph node when a `/commit` belongs to a known run. `/disabled` fallback degrades to branch list/history when repo graph parsing fails. `/tradeoffs`: dense graphs must balance rendering density and performance on large repos.
- `AI commit batching` suggests logical commit groupings and draft messages from diff clusters in `Source Control > Changes` near staged and `/unstaged` groups. Required `/settings` include auto-suggest on/off, batching aggressiveness, message tone/style, and cross-directory grouping. `cmd.source_control.suggest_commit_batches` produces advisory candidate batches only. Accept verifies the reviewed index selection or stages the reviewed changes under the batch contract below. Commit remains a separate user action. Accepted batches preserve run/tier attribution in receipts where available, while manual staging/commit remains the canonical fallback. `/tradeoffs`: incorrect grouping can damage history, so batching is advisory, reviewable, and never automatic.
- External Source Control UX baselines reinforce dense owner-surface behavior without making the panel side-panel-only. JetBrains Git log and conflict-resolution references validate roomy history/log tabs, strong filtering, and a dedicated conflict-resolution surface; GitLens and `/GitKraken` validate commit-graph-centric workflows, `/compare` discovery, and worktree compare affordances. These references justify letting dense Source Control `/resources` expand beyond a cramped side panel when needed.
- `Review mode` compares a worktree against a base branch, another worktree, a PR target, or a selected commit range in a roomy diff-centric Source Control GUI lens. `Source Control > History` and `Worktrees` both expose `Open Review Mode`; dense compares may take over the editor-area while staying a Source Control task mode rather than ordinary file editing. Required `/settings` include left/right compare targets, preferred diff mode, ignore-whitespace, file filter, collapse-unchanged, generated-file visibility, and review-comments/notes local state. Required `/events/storage` behavior: `cmd.source_control.review.open/swap/filter` compatibility aliases resolve to `cmd.source_control.open_review`, `cmd.source_control.set_compare_target`, and `cmd.source_control.toggle_generated_filter`; these commands persist the last compare target and filter choices per-project without turning review notes into canonical history before user acceptance. Run receipts and blocked cards open directly into a compare target when review is the remediation step. `/disabled` fallback: when the compare target is gone, pruned, or otherwise a `stale-target`, open the nearest valid baseline when one exists, explain the stale-target downgrade, and offer alternate pivots. `/tradeoffs`: direct comparison between worktrees requires robust baseline selection so the GUI does not present confusing or misleading diffs.
- `Conflict assistant` turns merge, `/rebase/worktree`, and worktree conflict-caused blocked episodes into a guided repair flow instead of leaving users only with raw file markers. The primary placement is the `Source Control > Changes` conflict group plus a dedicated conflict flyout; blocked worktree cards should include affected file list, safe-point context, and an `Open Conflict Assistant` action into the same surface. Required `/settings` include conflict presentation mode, show base/origin annotations, open external merge tool preference, AI assist enabled/disabled, and an `auto-open` first conflicted file toggle. Required `/event/storage` behavior: `cmd.source_control.open_conflict`, `cmd.source_control.open_merge_editor`, `cmd.source_control.resolve_conflict_side`, and `cmd.source_control.mark_conflict_resolved` use the Conflict Assistant payloads and results below. Per-project presentation preferences belong to Settings. Resolution effects and blocked-state handoff outcomes stay in their owner records. `/disabled` fallback: if the structured merge view cannot load, show the file list, textual diff/conflict markers, and an explicit warning rather than hiding the conflict. `/tradeoffs`: assistant guidance must explain choices and propose repairs, but it must not silently resolve semantic conflicts or auto-write a side selection without explicit approval.
- Source Control owns the canonical compare/diff identity contract for reuse across chat, file surfaces, and Source Control. Hunk-level actions are explicit review commands: `stage`, `unstage`, `discard`, `apply`, `expand/collapse`, and conflict-resolution actions. Grouped undo/redo for diff-driven mutations must explain whether a change is buffer-local, restore-history, or git/source-control history. Search-within-diff is scoped to the active compare identity, and diff heat-map/change-marker behavior is a review projection over that same identity. Starter file sets are Project-owned (PJCT-011), distinct from Saved setups. FGI-024 contribution sync consumes exact original/fork, head/base and fetched-revision/native-workspace/reconciliation-strategy identity through the existing remote.sync owner; W-073 consumes the selected `source_control_command_request_v2`/`remote_operation_target_v2`/`remote_sync_local_reconcile_target_v2`; dispatch still requires its actual native/source/currentness evidence.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Orchestrator_Page.md#Source Control boundary, ContractName:Plans/storage-plan.md

## 5. Config Wiring (Prerequisite)

### 5.1 Problem

- **Config page** loads/saves **GuiConfig** (YAML with `project`, `nodes`, `branching`, `advanced`, ...) to `active_config_path()` (e.g. `puppet-master.yaml`).
- **Orchestrator run** uses **PuppetMasterConfig** from `ConfigManager::discover()` (same path). The two YAML shapes differ; many GUI fields (e.g. `advanced.execution.enable_parallel`, `branching.auto_pr`) are not present in the shape the orchestrator expects, so they default.
- **Result:** "Enable parallel execution" and other such settings have no effect on the run.

### 5.2 Chosen approach: Option B -- Build run config from GUI

- **Option B (selected):** When starting a run, build `PuppetMasterConfig` (or the part the orchestrator needs) from the current **in-memory** `gui_config`. **Option B v1:** Run config is built from `gui_config` only for the fields in 5.3; no file merge in initial release. The run sees the latest GUI values without requiring "Save" first (e.g. `enable_parallel_execution` from `gui_config.advanced.execution.enable_parallel`). If building run config from `gui_config` fails (e.g. missing required field), fall back to `ConfigManager::discover_with_hint(hint)`; if that also fails, fail the run with a clear error (do not start with default-only config silently).
- **Implications:** Save on the Config page continues to persist GuiConfig to disk for next app launch. The orchestrator backend receives a config derived from `gui_config` at run start, so "Run" always uses the current UI state. Document this behavior in the UI (e.g. tooltip: "Run uses current settings; Save stores them for next time.").
- **Settings projection (rewrite):** Option B and Phase 1 are required for initial release and must work with **YAML-only** config. Redb/seglog is out of scope for this plan; when storage-plan lands, run config can be read from redb instead of gui_config. In the seglog/redb architecture (storage-plan.md), config/settings may be **projected in redb**; branching/worktree/Git settings would then live in the same redb projection.

*(Other options for reference: Option A = single canonical YAML schema; Option C = two files. Not chosen.)*

### 5.3 Fields to wire (minimum)
### 5.4 Execution-affecting projection completeness

Option B remains the canonical run-start config projection path.

Completeness rule:
- any GUI setting that changes runtime behavior belongs in the run config snapshot built at start
- interview execution-affecting settings and HITL node toggles are part of this rule even when their owning feature plans define the detailed semantics
- summaries in this document must reference the owning SSOTs rather than implying that GUI-only execution settings are acceptable

This section extends the minimum-field list with the policy that execution-affecting settings are projected by class, not by ad hoc exception.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/human-in-the-loop.md

- `enable_parallel_execution` ← `gui_config.advanced.execution.enable_parallel`
- `enable_git` (if exposed in GUI) ← corresponding GUI field
- `branching.base_branch`, `branching.auto_pr` (and optionally strategy, granularity, naming_pattern) from GUI branching tab into the config the orchestrator uses.
- `concurrency.global.per_provider` from GUI settings (global per-provider caps).
- `concurrency.overrides.orchestrator.per_provider` from GUI settings (Orchestrator-context per-provider overrides).
- Resolve effective Orchestrator per-provider caps at run start (`override` if set, else `global`) and pass those effective caps into the orchestrator scheduler/run config.

---

## 6. Implementation Checklist

### Dependency order (implement in this order within phases)

- **Phase 1** must complete before Phase 2 and Phase 3 (config and project path are prerequisites).
- **Phase 2:** 2.4 (sanitize) → 2.1, 2.5, 2.9; 2.7 (worktree_exists validity) before create/cleanup that rely on it; recovery uses project path (section 7.3 and section 7.14, Worktree item 5) → 2.2, 2.11; 2.6 (detached HEAD) → 2.10. (Section 2.8 is now lane/worktree lifecycle; the recovery item formerly numbered 2.8 lives in section 7.3.)
- **Phase 3:** 3.1 (git binary) → 3.3, 3.4, 3.10; 3.2 (GitHub API PR integration) independent; 3.5 → 3.6 → 3.7.
- **Cross-phase:** Phase 3.1 before Phase 2.11 (Doctor worktrees check uses shared git resolution).
- **Phase 2 and Phase 3** can proceed in parallel after Phase 1; **Phase 5** integration tests assume both Phase 2 and Phase 3 are done.

### Phase 1: Config wiring (blocker)

- [ ] Implement Option B config wiring (Section 5): when starting a run, build orchestrator config from current `gui_config` (and optional file merge). Ensure "Enable parallel execution", branching/base_branch/auto_pr, and concurrency caps (`concurrency.global.per_provider` + `concurrency.overrides.orchestrator.per_provider` with effective cap resolution at run start) are taken from `gui_config` so the run sees latest UI state without requiring Save first.
- [ ] When starting a run from the Dashboard, pass `current_project.path` as config hint so the backend uses `ConfigManager::discover_with_hint(hint)` and worktree recovery uses the selected project (Section 7.3).
- [ ] Verify with a run: toggle "Enable parallel execution", save, start run → worktrees are created when applicable.

### Phase 2: Worktrees

- [ ] Base branch: ensure worktrees are created from `config.branching.base_branch` (checkout or use as ref).
- [ ] active_worktrees: repopulate on init from `list_worktrees()` and/or fallback to worktree path when resolving working directory, re-registering only paths that `worktree_exists` (section 2.7) returns `exists_valid` for, with the recorded expected branch.
- [ ] Merge conflict: surface conflict worktrees and record each one durably as a `worktree_conflict_state.v1:{project_id}:{worktree_id}` row (section 2.3, section 7.14 Worktree item 3); block reuse of that node_id until the user resolves or discards, so a re-run never silently overwrites it. Documenting the overwrite instead is retired.
- [ ] Sanitize node_id (path) and branch name (ref).
- [ ] Branch already exists: handle existing branch when creating worktree (use existing branch or safe delete).
- [ ] Detached HEAD: handle empty branch in list_worktrees and merge_worktree.
- [ ] worktree_exists: return `WorktreeValidity` from the ordered checks in section 2.7; only `exists_valid` counts as existing.
- [ ] Recovery: use project path when known; run when project is selected if not at startup.
- [ ] PR head branch: recover the recorded worktree branch through section 2.7 when `active_worktrees` has no entry. Block the PR if the bound worktree cannot be validated.
- [ ] merge_worktree: ensure target_branch exists or create/error clearly.
- [ ] STATE_FILES.md: document worktrees.
- [ ] Doctor: add worktrees check.

### Phase 3: Git

- [ ] Resolve `git` binary the same way in GitManager and Doctor (shared helper; e.g. `path_utils::resolve_git_executable()`; tag with DRY:FN -- Section 7.11).
- [ ] Ensure PR creation uses GitHub HTTPS API per `Plans/GitHub_API_Auth_and_Flows.md` (no GitHub CLI); Doctor verifies GitHub API auth state and required scopes.
- [ ] Git configured check: consider global or local config; use project dir when available.
- [ ] Git repo check (and fix): use project directory when available.
- [ ] Branch strategy: load from config; use in create_node_branch.
- [ ] Single branch naming implementation (remove duplicate logic).
- [ ] naming_pattern: wire to branch names or hide and document.
- [ ] Iteration commits: use CommitFormatter (pm: format).
- [ ] git-actions.log path and REQUIREMENTS/.gitignore alignment.
- [ ] Optional: Doctor check for git in project dir; optional "nothing to commit" handling.

### Phase 4: GUI

- [ ] Branching tab: add Enable Git, Auto PR, Branch strategy (add `strategy` / `branch_strategy` to config schema and map GUI to `BranchStrategy` enum; see Section 7.1). Use existing widgets from `docs/gui-widget-catalog.md`; tag any new reusable UI with DRY:WIDGET (Section 7.11). Optionally add auto merge / delete on merge.
- [ ] Branching tab: fix or hide naming_pattern; clarify granularity vs behavior (Section 7.7: decide granularity-driven branch creation vs only exposing BranchStrategy).
- [ ] Worktree: optional list/recover UI and Git info for active project (reuse widgets per 7.11).
- [ ] Tooltip cleanup for orphan tooltips.
- [ ] **GUI coordination with MiscPlan:** `Plans/MiscPlan.md` M-084 is the sole cleanup manager and owns the "Workspace / Cleanup" subsection plus "Clean workspace now" action; Worktree supplies typed lifecycle/ownership/patch-survival facts and never becomes a peer cleanup manager. Both plans use the same Option B run config. Doctor receives exact Project/Host/Environment context and routes cleanup through M-084.
- [ ] After GUI changes: run `scripts/generate-widget-catalog.sh` and `scripts/check-widget-reuse.sh` (Section 7.11).

### Phase 5: Testing and docs

- [ ] Integration test: run with parallel execution on, verify worktrees created and used (Section 7.8: use temp dir with `git init` and one commit; minimal PRD with two parallel subtasks; assert worktree dirs exist and are cwd).
- [ ] Integration test: run with Git disabled, verify no branch/commit/PR.
- [ ] Update AGENTS.md / STATE_FILES.md / REQUIREMENTS.md as needed.
- [ ] Run widget catalog and check-widget-reuse scripts if new UI was added (Section 7.11); complete AGENTS.md Pre-Completion Verification Checklist before closing out tasks.

### Acceptance criteria (per phase)

| Phase | Acceptance criteria |
|-------|----------------------|
| **Phase 1** | (1) With "Enable parallel execution" on and no Save, start run → worktrees are created when applicable. (2) Run started from Dashboard uses `current_project.path` as config hint (e.g. `discover_with_hint` called with it). (3) Branching/base_branch and auto_pr from GUI are present in the config passed to the orchestrator at run start. |
| **Phase 2** | (1) After restart, `get_node_worktree(node_id)` returns the path for nodes that still have `exists_valid` worktrees under worktree_base (repopulation or fallback, section 2.7); a listed worktree on another branch is not returned. (2) New worktrees are created from `config.branching.base_branch` (checkout or ref). (3) Doctor "worktrees" check runs when project is a git repo and reports worktree count and/or orphaned suggestion. |
| **Phase 3** | (1) GitManager and Doctor git checks use the same resolved `git` binary (e.g. shared `path_utils::resolve_git_executable()`). (2) Iteration commits use CommitFormatter and produce "pm:"-style messages. (3) git-actions.log path matches REQUIREMENTS (`.puppet-master/logs/git-actions.log`) and is documented in .gitignore if runtime-only. |
| **Phase 4** | (1) Branching tab has Enable Git, Auto PR, Branch strategy wired to run config (run uses current GUI values). (2) Naming pattern is either wired to branch names or hidden and documented. (3) After GUI changes, `scripts/generate-widget-catalog.sh` and `scripts/check-widget-reuse.sh` run and pass. |
| **Phase 5** | (1) Integration test: parallel run in temp git repo creates worktree dirs and uses them as cwd for subtasks. (2) Integration test: run with Git disabled does not create branches/commits/PRs. (3) AGENTS.md Pre-Completion Verification Checklist completed and Task Status Log updated for any closed tasks. |

### File/source hints (Phase 2 and Phase 3)

**Phase 2 (Worktrees):** `puppet-master-rs/src/git/worktree_manager.rs` (base branch, repopulation, conflict handling, sanitization, branch exists, detached HEAD, worktree_exists validity, recovery, merge_worktree target_branch); `puppet-master-rs/src/core/orchestrator.rs` (create/cleanup worktree calls, PR head branch resolution, project path for recovery); `puppet-master-rs/src/doctor/checks/git_checks.rs` (new worktrees check); `puppet-master-rs/src/config/config_discovery.rs` (project path discovery); `STATE_FILES.md` (worktrees subsection).

**Phase 3 (Git):** `puppet-master-rs/src/platforms/path_utils.rs` (shared `resolve_git_executable()`; tag DRY:FN); `puppet-master-rs/src/git/git_manager.rs` (use resolved git binary, git-actions.log path); `puppet-master-rs/src/git/pr_manager.rs` (GitHub HTTPS API PR creation; see `Plans/GitHub_API_Auth_and_Flows.md`); `puppet-master-rs/src/git/branch_strategy.rs` (single branch naming); `puppet-master-rs/src/git/commit_formatter.rs` (iteration commits); `puppet-master-rs/src/core/orchestrator.rs` (branch strategy from config, create_node_branch, commit_node_progress); `puppet-master-rs/src/doctor/checks/git_checks.rs` (shared git binary, configured/repo checks + GitHub API auth check); `REQUIREMENTS.md` / `.gitignore` (git-actions.log path and ignore rule).

### Required vs optional (checklist items)

| Phase | Item | Required / Optional |
|-------|------|---------------------|
| Phase 1 | Option B config wiring, pass config hint on run start, verify parallel → worktrees | Required |
| Phase 2 | All items in checklist except re-validate worktree path (Section 2.12) | Required |
| Phase 2 | Re-validate worktree path before use (Section 2.12) | Optional (Phase 6) |
| Phase 3 | All items except Doctor "git usable in project" and "nothing to commit" | Required |
| Phase 3 | Doctor "git usable in project" check; "nothing to commit" handling | Optional |
| Phase 4 | Branching tab controls, naming/granularity, tooltip cleanup, MiscPlan coordination, widget scripts | Required |
| Phase 4 | Worktree list/recover UI and Git info for active project | Optional |
| Phase 5 | All items | Required |

---

## 7. Gaps, Risks, and Implementation Notes

This section captures underspecified items, risks, and concrete details so the plan is implementation-ready.

### 7.1 Config format and schema mismatch

**Config Format Mismatch Resolution (Resolved — Migrate to Single Canonical Format):**

GuiConfig and PuppetMasterConfig MUST use the same enum for `branching.granularity`:

```rust
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub enum BranchGranularity {
    None,      // Single branch (GUI label: "Single branch")
    Phase,     // Per-phase branches (GUI label: "Per phase")
    Task,      // Per-task branches (GUI label: "Per task")
    Subtask,   // Per-subtask branches (GUI label: "Per subtask")
    Iteration, // Per-iteration branches (GUI label: "Per iteration")
}
```

- GUI displays human-readable labels; stores the enum variant in redb.
- No string-based `branching.granularity` in GuiConfig. Eliminate the string type.
- Migration: on first load, map legacy strings to enum variants ("single" → None, "per_phase" → Phase, "per_task" → Task). Log `config.migrated` seglog event.
- Unmapped fields (`push_policy`, `merge_policy`): expose in GUI Settings → Git section. Default: `push_policy: "after_phase"`, `merge_policy: "squash"`.

### 7.2 Doctor: project path context

- Doctor checks implement `async fn run(&self) -> CheckResult` with **no parameters**. They have no built-in "project path" or "working directory."
- Doctor receives an exact owner context rather than deriving a target from focus, `discover_config_path(None)`, process CWD or HOME. A Project check binds its real Project/root; an app file/command check binds its actual Computer and admitted root. Missing directory or a Project-native operation with no actual Project returns the precise target-required reason.
- General tools/defaults come from the same Settings resolver with Project omitted when absent. Conversion performs fresh destination inspection; it neither auto-creates a main Project nor transfers source worktree/lease authority.

### 7.3 Backend run does not use current project

- **Current behavior:** `spawn_orchestrator_backend` calls `ConfigManager::discover()` with **no hint**. The wizard and start-chain use `ConfigManager::discover_with_hint(config_hint)` with `current_project.path`. So the **orchestrator run** (Dashboard "Run") never receives the current project path; it uses whatever `discover_config_path(None)` finds.
- **Implication:** For "recovery when project is known" and "Doctor use project path," if the user selects a project in the UI but the run is started from the same app, the run still uses discover-with-no-hint. To make "current project" meaningful for the run, the run command must pass a hint (e.g. extend start message with `config_hint: Option<PathBuf>`). **Call site to change:** In `app.rs::spawn_orchestrator_backend`, replace `ConfigManager::discover()` with `ConfigManager::discover_with_hint(config_hint)`; pass `current_project.path` from Dashboard when starting a run. The plan should explicitly call out: "When starting a run from the Dashboard, pass `current_project.path` as config hint so the run and recovery use the selected project."

### 7.4 Merge conflicts: persisting "conflict worktrees"

- To "avoid reusing that node_id for a new worktree until the user resolves," the app must remember which node_ids have unresolved merge conflicts. **Resolved (no longer an option list):** typed conflict rows keyed `worktree_conflict_state.v1:{project_id}:{worktree_id}` carry `node_id`, `branch`, `worktree_path` (display only), and `recorded_at`. A merge that leaves an unresolved conflict writes the row, and only verified resolution or explicit discard (including through "Recover worktrees") clears it. The in-memory `HashSet<node_id>` is a per-session projection loaded from those rows at startup or project open and never the authority. The former choice "(2) in-memory only (lost on restart, so re-run would still overwrite after restart)" and the fallback "optional: in-memory set for the session only" are retired, because a child worktree in conflict must stay `blocked_preserved` across restart (section "Child Worktree Runtime Lifecycle and Typed Lease Protocol", "Integration failure and result survival" and "Restart reconciliation and safe cold revival").
- **Storage admission before implementation:** the conflict key and value shape require registration in the canonical redb family under SP-340 and storage-plan §2.3.1. `Plans/storage_value_registry.json` does not yet register this key, and the deferred `worktree_lane_thread_families` entry does not admit it. The storage owner must register the key, schema and conflict-preserving write, clear and recovery behavior before the initial release can enable this path. Fail closed on reuse or ordinary cleanup if conflict authority cannot be verified. No JSON state file is written (SP-339).

### 7.5 Binary resolution: exact functions

- **Git:** Doctor uses `find_tool_executable("git")` in `git_checks.rs` (PATH + fallback dirs from `path_utils::get_fallback_directories()` and `path_utils::find_in_shell_path`). GitManager uses `Command::new("git")`. **Implementation:** Create a small helper (e.g. `path_utils::resolve_git_executable() -> Option<PathBuf>`) that uses the same logic as `find_tool_executable("git")`, and have both GitManager and GitInstalledCheck use it. GitManager can take `Option<PathBuf>` and use it in `run_git_cmd` when set.
- **GitHub PR creation:** Doctor must validate GitHub API auth (device-code token present + scopes) and PR creation must use GitHub HTTPS API (no GitHub CLI). See `Plans/GitHub_API_Auth_and_Flows.md`.

### 7.6 active_worktrees repopulation

- `list_worktrees()` already returns only worktrees under `worktree_base` and only includes entries for which `extract_node_id(&path)` is `Some` (i.e. path under our base). So repopulating `active_worktrees` from `list_worktrees()` is a matter of iterating the result, calling `worktree_exists(worktree.node_id, expected_branch)` (section 2.7) with the node's recorded branch when one is known, and doing `active_worktrees.insert(worktree.node_id, worktree.path)` only for `exists_valid`. Membership in `list_worktrees()` alone is not enough: a listed worktree on a different expected branch is `wrong_branch` and is not inserted.

### 7.7 Granularity vs BranchStrategy

- **Orchestrator today:** Creates a branch in `create_node_branch` per node (phase/task/subtask/iteration) based only on **BranchStrategy** (MainOnly / Feature / Release). It does **not** read `config.branching.granularity`.
- **Granularity** in config (Phase / Task / Subtask / Iteration / None) is a reserved design for "at which node level do we create a new branch" (e.g. None = one branch for all; Phase = one branch per phase; Task = one per task). It is not an active runtime contract until the plan chooses one of two dispositions: (1) implement granularity so that branch creation is gated by node level (e.g. only create branch when node_type matches granularity), or (2) leave granularity as future-facing and only wire BranchStrategy in the GUI (Main only / Feature / Release). The plan should state: "For Phase 4 GUI, decide whether to implement granularity-driven branch creation or only expose BranchStrategy; if only strategy, align granularity UI label with 'informational' or keep it hidden until the contract is active."

### 7.8 Integration test setup

- Integration tests that "run with parallel execution on" and "verify worktrees created" require a real git repo (e.g. temp dir with `git init`, initial commit). The plan should add: "Use a temporary directory with `git init` and at least one commit; set `enable_parallel_execution: true` and run a minimal PRD with two parallel subtasks; assert worktree dirs exist and are used as cwd." Optionally guard with `#[cfg(feature = "integration-git")]` or skip if `git` is not in PATH.

### 7.9 Worktree Doctor check: scope

- The "worktrees" Doctor check should run only when the project path is a git repo. Steps: (1) Resolve project root (e.g. via config discovery or hint). (2) Run `git worktree list --porcelain` from that root. (3) If that fails, report "not a git repo" or "git worktree not supported." (4) Otherwise, optionally call `detect_orphaned_worktrees()` (requires a `WorktreeManager` instance) and report count of orphaned dirs and suggest "Recover orphaned worktrees" if non-zero. Creating `WorktreeManager` in a Doctor check requires a repo path; use the same project root.

### 7.10 Risks

- **Config migration:** If we move to a single canonical format (Option A), existing users may have only GuiConfig-shaped YAML. Loading it as PuppetMasterConfig can fail (missing `paths`, etc.). Plan: on load, try PuppetMasterConfig first; if it fails, try GuiConfig and convert to PuppetMasterConfig (with defaults for missing fields), then save in canonical format on next save.
- **Save timing:** Option B is chosen: on Run, build the config used for the run from in-memory `gui_config`, so Save is not required for the next run. Document this in the UI (e.g. tooltip or short note: "Run uses current settings; Save stores them for next time.").

### 7.14 Resolved decisions (implementation-ready)

All gaps from audit are closed with the following decisions. Implementers should follow these so the plan has no ambiguity.

**Worktree (Section 2):** (1) **Base branch:** Use checkout base_branch then add for initial release; create from ref (e.g. `git worktree add -b <branch> <path> <base_branch>`) is optional later. (2) **active_worktrees repopulation:** On first resolve with no entry, call `worktree_exists(node_id, expected_branch)` (section 2.7), passing the node's recorded branch when one is known; only `exists_valid` lets the path be used and re-registered in `active_worktrees` for that session, with any unresolved-conflict fence kept. Every other state is handled as section 2.7 "Callers" says and is not re-registered. (3) **Conflict persistence:** Durable from the initial release: typed `worktree_conflict_state.v1:{project_id}:{worktree_id}` rows require registration in the canonical redb family (SP-340) before the initial release can use them, as section 7.4 specifies; the `HashSet<node_id>` of conflict worktrees is a per-session projection rebuilt from those rows and never the authority. The earlier "in-memory only for initial release, typed rows optional in Phase 6" decision is retired. No JSON file is written (SP-339). (4) **Detached HEAD merge:** In `merge_worktree`, if source_branch is empty: read HEAD commit from that worktree (`git rev-parse HEAD` in worktree path), then in main repo `git merge --no-ff <commit>`; document in STATE_FILES.md. (5) **Recovery:** If no project path at startup, skip worktree recovery; run recovery when user first selects/opens a project or when a run starts with config hint. (6) **Repopulation failure:** If `list_worktrees()` fails during repopulation, log error and start with empty `active_worktrees`. (7) **Doctor worktrees:** Must run `list_worktrees` and report state; optionally call `detect_orphaned_worktrees()` and include count; Recover remains a separate UI action. (8) **Platform:** Sanitization and path handling must be safe on Windows (use `PathBuf`/`join`; no assumption that `/` is the only separator). (9) **Section 2.12:** Re-validate worktree path before use is Phase 6 / optional.

**Git (Section 3):** (1) **Git binary:** Add `path_utils::resolve_git_executable() -> Option<PathBuf>` (same logic as `find_tool_executable("git")`); GitManager and GitInstalledCheck both use it; tag `// DRY:FN:resolve_git_executable`. If resolver returns None, GitManager fails the operation; Doctor fails the check. (2) **GitHub PRs:** PR creation uses GitHub HTTPS API only (no GitHub CLI) per `Plans/GitHub_API_Auth_and_Flows.md`. (3) **naming_pattern:** Hide in GUI and document Reserved for future use in initial release; do not wire to branch naming. (4) **git-actions.log:** Move to `.puppet-master/logs/git-actions.log`; add to .gitignore as runtime-only per STATE_FILES.

**Config (Section 5):** (1) **Backend call site:** In `app.rs::spawn_orchestrator_backend`, replace `ConfigManager::discover()` with `ConfigManager::discover_with_hint(config_hint)`; pass `current_project.path` from Dashboard/start-run flow (e.g. extend start message with optional hint). (2) **Minimum wired fields:** enable_parallel_execution, enable_git, base_branch, auto_pr; strategy required for Phase 4 GUI; granularity/naming_pattern optional/hidden per 7.7 and 3.7.

**Doctor API:** Extend Doctor so the app can pass an optional project hint (e.g. `run_all(hint: Option<&Path>)`); GitRepoCheck, GitConfiguredCheck, and worktrees check use hint when present.

## DRY Method Compliance

**CRITICAL:** All code in this plan MUST follow DRY principles.

### DRY Requirements

1. **Platform Data -- ALWAYS use platform_specs:**
   - ❌ **NEVER** hardcode platform CLI commands, binary names, models, auth, or capabilities
   - ✅ **ALWAYS** use `platform_specs::` functions

2. **Subagent Names -- ALWAYS use subagent_registry:**
   - ❌ **NEVER** hardcode subagent names
   - ✅ **ALWAYS** use `subagent_registry::` functions
   - ✅ **ALWAYS** reference `DRY:DATA:subagent_registry` from orchestrator plan as the single source of truth

3. **Git Binary Resolution -- Single Source of Truth:**
   - ✅ **ALWAYS** use shared git binary resolution functions (DRY:FN:resolve_git_binary)
   - ❌ **NEVER** duplicate git binary detection logic

4. **Tag All Reusable Items:**
   - ✅ Tag reusable functions: `// DRY:FN:<name> -- Description`
   - ✅ Tag reusable data structures: `// DRY:DATA:<name> -- Description`
   - ✅ Tag reusable widgets: `// DRY:WIDGET:<name> -- Description`
   - ✅ Tag reusable helpers: `// DRY:HELPER:<name> -- Description`

5. **Widget Reuse:**
   - ✅ **ALWAYS** check `docs/gui-widget-catalog.md` before creating new UI
   - ✅ **ALWAYS** use existing widgets from `src/widgets/`
   - ✅ If bespoke UI is required, add `// UI-DRY-EXCEPTION: <reason>`

### 7.11 DRY and AGENTS.md conventions

This plan must be implemented in line with **AGENTS.md** (reuse-first DRY method):

- **Widgets and UI:** Before adding any new Git/worktree UI (Branching tab controls, worktree list/recover, toggles), check `docs/gui-widget-catalog.md` and `src/widgets/`. Use existing widgets (e.g. `styled_button`, `page_header`, `selectable_label`, toggles, dropdowns) and tag any new reusable widget with `// DRY:WIDGET:<name>`. After GUI changes, run `scripts/generate-widget-catalog.sh` and `scripts/check-widget-reuse.sh`.
- **Platform/tool resolution:** Do not hardcode paths. Use shared helpers: `path_utils::find_tool_executable`, `path_utils::resolve_app_local_executable` (or a new `resolve_git_executable()` that both GitManager and Doctor use). Tag new shared helpers with `// DRY:FN:<name>`.
- **Single source of truth:** Git/branch behavior should use existing modules: `platform_specs` only for platform-related data (this plan is mostly git/worktree); branch naming from one place (e.g. `BranchStrategyManager` or shared function); config shape from the chosen Option B build-from-GUI flow.
- **Pre-completion:** Before marking any task done, run the AGENTS.md "Pre-Completion Verification Checklist" (cargo check/test, DRY checks, no hardcoded platform data, scope, gitignore rules).

---

## 7.12 Crews and Subagent Communication Enhancements for Git/Worktree Operations

Git and worktree coordination must use the reconciled PM crew model rather than ad hoc crew-memory or side-file canon.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-memory-subsystem.md

Required rules:
- git/worktree coordination crews are optional overlays, not separate persistent actor systems.
- crew members remain child runs.
- crew coordination uses explicit shared crew state and crew-board messages when enabled.
- `.puppet-master/memory/*` is not canonical crew coordination state.
- `active-agents.json` is not canonical git/worktree coordination state.

If git/worktree coordination is needed:
- store canonical lineage, ownership, and conflict state in seglog/redb projections.
- treat longer-lived crew identity as explicit shared state, not hidden child memory.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FileSafe.md
## 7.13 Lifecycle and Quality Enhancements for Git/Worktree Operations

Git/worktree lifecycle and quality features must align with the current child-run, crew, and blocked-state canon.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md

Required rules:
- reuse canonical child-run and crew events rather than inventing separate active-agent lifecycle files.
- blocked payloads use canonical `blocked_reason_code` plus ordered `allowed_action_ids[]`.
- cleanup, reroute, and retry behavior must preserve child lineage and worktree ownership fields.
- quality and handoff metadata belong in canonical event/storage structures rather than memory-manager files.

Cross-session continuity for git/worktree behavior comes from canonical state and handoff reconstruction, not from child-memory files.

ContractRef: ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Prompt_Pipeline.md
## 8. References

- **AGENTS.md:** Git commit format ("pm:"), gitignore rules, DRY, platform_specs, pre-completion checklist.
- **STATE_FILES.md:** State file hierarchy; add worktrees subsection.
- **REQUIREMENTS.md:** git-actions.log path, Git operations.
- **Plans/orchestrator-subagent-integration.md:** Worktree isolation for parallel subagents; ensure worktrees and config wiring are in place before or with subagent work.
- **Code:** `puppet-master-rs/src/git/` (worktree_manager, git_manager, pr_manager, branch_strategy, commit_formatter); `core/orchestrator.rs` (create_node_branch, commit_node_progress, create_node_pr, worktree create/cleanup); `views/config.rs` (tab_branching); `doctor/checks/git_checks.rs`; `config/config_discovery.rs` (discover_config_path); `platforms/path_utils.rs` (resolve_app_local_executable, get_fallback_directories).

## Safe-Point and Retry Integration Addendum (2026-03-08)

### 1. Worktree-native safe points

Runtime safe points for mutation-capable attempts should be implemented on top of the existing worktree / isolated execution model.

Required properties:
- no `git reset --hard` style shared-workspace rollback contract
- preserve isolation within the active worktree/runtime root
- support restoring a failed attempt to its pre-attempt baseline for retry-from-safe-point behavior

### 2. Retry posture visibility

Worktree/branch status surfaces should be able to explain whether a pending retry is:
- waiting on backoff
- waiting on remediation
- ready for retry from safe point
- requiring a fresh attempt

### 3. Acceptance criteria

- Safe-point recovery reuses the worktree-native isolation model.
- Retry-from-safe-point does not rely on destructive shared-workspace reset semantics.
- Worktree-oriented status surfaces can explain retry posture.
## Safe Point / Worktree Recovery Alignment Addendum (2026-03-09)


Worktree-native isolation remains canonical, but runtime recovery must integrate with it.

### Required rules
- a safe point may reference worktree-specific baseline state
- restore-before-rerun operations must specify which worktree/baseline they target
- merge/conflict or dirty-state detection may block resume and must surface an explicit reason rather than silently reusing a changed worktree
- worktree isolation does not replace runtime blocked classification; it complements it
## Runtime Worktree Conflict Canonical Alignment (2026-03-09)


This addendum is retained as historical context only.

Canonical worktree-conflict and dirty-worktree runtime rules now live in `## Worktree Conflict and Dirty-Worktree Runtime Alignment`.

Canonical blocked reasons for this domain are `worktree_conflict` and `dirty_worktree`.

Required rules:
- blocked payloads use canonical blocked fields and ordered `allowed_action_ids[]`
- recovery may require safe-point restore when the runtime marks `requires_safe_point_restore = true`
- clearing the underlying worktree issue resolves the blocked prerequisite; it does not fabricate a new failure class
- worktree conflict resolution must preserve lineage to the blocked episode and any affected safe point

ContractRef: Plans/Orchestrator_Page.md#Source Control boundary

Required fields:
- blocked_reason_code
- blocked_reason_detail
- remediation_actions_allowed
- dirty_state
- conflict_state

Canonical terms and values:
- blocked_reason_code
- remediation_actions_allowed

Labels:
- dirty worktree

Behavioral rules:
- `dirty_worktree` and `worktree_conflict` stay canonical blocked reasons instead of generic SCM failures.
- Conflict and cleanup semantics must remain distinct.

Permission carry-through:
- remediation actions must surface only through the allowed-action set

## Worktree Lane Allocation and Source Control Reconciliation

`Plans/WorktreeGitImprovement.md`, `Plans/orchestrator-subagent-integration.md`, and `Plans/Crosswalk.md` converge on `/worktree` and `/worktrees` ownership, but the worktree owner must make the allocation strategy concrete. Worktree allocation is package/lane based: Orchestrator owns the active run's lane-pool truth, while Source Control owns repo/worktree execution and inspection operations. The old run/tier/subtask, branch-per-run, subtask-per-worktree, wizard-centric, /iteration-scoped, and /seam-aware SCM assumptions are compatibility context only until they map to package-based lane pools, shared Source Control visibility, and per hosted side-effect effective-account recording.

Source Control is the primary operational surface for worktree inventory and actions, and Orchestrator consumes worktree identity, blocked state, and lineage. `dirty_worktree` and `worktree_conflict` route back to Source Control with the correct worktree in scope; historical runs preserve historical worktree references after prune `/remove`. Orchestrator records which package owns which lane pool, which lane is baseline, active, suspect `/restoring`, historical, or `/retired`, why a lane is blocked, weakly integrated, or cleanup-eligible, and which action is allowed from runtime `/governance` state. Source Control owns open, compare, diff `/history/graph`, recover, archive, prune, and remove when policy permits.

`Lane` is the primary operational object in Orchestrator, and `Worktree` remains the concrete filesystem `/Git` backing for a lane instance. A lane may preserve historical identity after the live worktree has been cleaned up, archived, or removed. Source Control can list worktrees directly, but it must also expose `/package` lane ownership and lifecycle state when known. Worktree rows therefore show owning package, owning lane, run reference when relevant, lane lifecycle state, worktree lifecycle state, and blocked `/recovery` state, treating `lane lifecycle` and `worktree lifecycle` as related but non-identical.

The tier-era low-level ownership model is no longer canonical. Examples such as `get_tier_worktree(tier_id)`, worktree paths and branches keyed by `tier_id`, recovery or `/conflict` persistence phrased in `tier_id`, future crew `/message` examples, and `tier_type` / `worker_provider` / `worker_model` / `verifier_provider` / `verifier_model` / `hitl_request_id` in base `GraphNode` and `GraphNodeUI` contracts must reconcile to lane, node, attempt, runtime-lineage, and worktree identity. Worktree coordination examples must stop carrying `tier_id` as the operational identity anchor.

Parallel execution must not confuse snapshot-based single-context concurrency with multi-lane worktree isolation. `newfeatures.md` background agent queues and snapshot-based recovery are single-context mechanisms unless they allocate isolated lanes with dedicated worktrees. The Source Control view treats `Lane` as ownership `/context` metadata for a worktree, not a replacement for worktree as the primary Source Control object.

Terms that drift together must remain separately defined: `lane` vs `worktree`, safe point vs restore point, `historical` vs `superseded`, `acknowledged` vs `dismissed` vs `resolved`, and `history` vs `ledger`. These pairs are drift-prone unless package-level worktree state is visible and navigable. Orchestrator continues to present lane state and shows worktree status in context, while Source Control remains the concrete filesystem/Git owner.

Cross-surface openings must not pollute base route identity. `Orchestrator_Page.md` / `Orchestrator_Page.md` Evidence pivots into workflow `/Docker/Kubernetes` detail through an explicit receipt `/attempt` join path. `line` / `range` belong to path `/document-open` specialization rather than the canonical base route object, and `wizard_step` is sub-selection in serialized `deep-link` detail or a narrower subtarget contract.

Historical audit anchors stay visible only as owner references for the worktree allocation defect: `cov-526`, `obl-222`, `Plans/Crosswalk.md:88-94`, `Plans/WorktreeGitImprovement.md:62-66`, `Plans/WorktreeGitImprovement.md:78-80`, `Plans/orchestrator-subagent-integration.md:28-41`, `/Crosswalk.md:88-94`, `/WorktreeGitImprovement.md:62-66`, `/WorktreeGitImprovement.md:78-80`, and `/orchestrator-subagent-integration.md:28-41`. The rewrite-aligned fix replaces tier-based branch naming with package/lane allocation, contamination, /reuse/cleanup, and /subtask-native compatibility handled as explicit lifecycle policy. Formal state vocabulary distinguishes `lane lifecycle`, `worktree lifecycle`, `worktree filesystem state`, and `runtime blocked/recovery state`.

Cross-lane reuse is not a best-effort cleanup path. A `safe-point` restore may make a suspect worktree eligible for `cross-lane` reuse only after contamination checks pass; `contamination-triggered` shrink can reduce a package's lane-pool, and flat `provider-only` limits never replace `per-package` lane ceilings. `package-based` pools are the SCM-facing source of truth, so `tier-keyed` path or registry assumptions are compatibility inputs until migrated to `lane-named` worktrees.

Source Control row ownership is explicit even when the UI stays worktree-first. Legacy `owner run/tier` or `/tier` labels are compatibility, while current rows expose owner run, `/package/lane`, `/lane`, and `/package/node-first` execution-context metadata beside `worktree` identity. `Feature Seam`, `Work Package`, `Lane`, and `Worktree` stay user-visible as an object stack, but `tier_id` must not propagate through future crew `/message` examples or `/worktree` coordination as the canonical ownership key.

Historical retry lineage can preserve exact audit labels without turning them into ownership. `Decision_Log` records may keep `agent-314` as the failed attempt and `agent-331` as the canonical successful run, while worktree state still keys recovery by lane, node, attempt, safe point, and runtime lineage.

The lane-pool model is end-to-end across Orchestrator, Source Control, recovery policy, and SCM. `package-based` lane-pool allocation unifies former per-run branches, per-subtask worktrees, branch-per-run flows, `/tier`, and `/PR` assumptions without treating those compatibility patterns as current ownership.

Action ownership remains split: Orchestrator may inspect lane state, request restore, request graph patch, request reopen `/revocation`, and open a lane in Source Control; Source Control owns open worktree, compare against baseline `/target`, inspect changed files and `/history/graph`, recover orphaned worktree, archive, prune `/remove`, and cleanup current `/all` eligible worktrees.

Cleanup and route identity stay explicit. Bulk `/archive/remove` operations are preview-heavy, not one-button destructive `/worktree` actions; `Orchestrator_Page.md` / `Orchestrator_Page` retry posture remains richer than a fake `one-button` retry. `shell-tab` and `panel-subview` identities stay outside the base route contract.

Allocation strategy is `/owned` by package/lane policy for scale `/manageability`: it may allocate per-node only when the effective scope requires it, while `package-based` worktrees remain the default scale posture.

## Child Worktree Runtime Lifecycle and Typed Lease Protocol

This section is the canonical Source Control owner contract for child worktree custody. `Plans/Shared_Integration_Runtime.md` owns the shared runtime resource/owner/lease/reconciliation primitives consumed here; Orchestrator and child-runtime owners decide whether a child is eligible to run, while this document owns repository baseline capture, worktree materialization, Git isolation, result preservation, approved integration, and worktree release. A child worktree is an isolated execution workspace, not an informal directory and not a file-lease substitute.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/UI_Command_Catalog.md

### Ordered ownership-before-materialization lifecycle

The required lifecycle is ordered and fail-closed:

1. **Capture baseline:** resolve `project_id` and `repo_id`, observe the source worktree without mutation, and durably record its full immutable `HEAD` OID, branch/detached state, index/dirty/conflict state, active Git operation, FileSafe state digest, and intended base/compare target. A moving ref, abbreviated OID, UI-selected path, or current process directory is not a baseline.
2. **Record ownership:** before creating a directory, branch, worktree, or Git administrative entry, durably issue the typed lease and bind the intended `worktree_id`, child/run/node/attempt/runtime identity, repository, branch identity, baseline receipt, mutation scope, and cleanup authority. Failure to persist this reservation leaves no materialized child workspace.
3. **Create isolated workspace:** only the current reservation generation may invoke `cmd.git.worktree.create`. Source Control creates a PM-managed branch/worktree from the exact baseline OID, validates canonical path containment and repository identity, and verifies that the new `HEAD`, index, and tracked tree match the requested baseline before handing the path to the child. Partial or ambiguous creation becomes reconciliation-required custody and is never recursively deleted as if creation had not happened.
4. **Run child:** dispatch starts only after the lease is active and the materialized identity has been attached to the child execution context. The child receives the isolated worktree path and its own branch/index scope; it receives no authority over the source worktree, a sibling worktree, or another child lease.
5. **Capture result:** on child completion, failure, cancellation, timeout, or interruption, capture the resulting full `HEAD` OID, branch, changed-file summary, FileSafe digest, commit/result refs, and a content-addressed patch or explicit verified-empty result. Result custody must be durable outside the disposable worktree before integration or cleanup eligibility is evaluated.
6. **Integrate only if approved:** the registered project-scope `cmd.git.worktree.merge` is the integration mutation for non-thread children. It requires the exact result and baseline identities, fresh target observation, applicable permission/approval evidence, and FileSafe pre-mutation protection. The `cmd.chat.worktree.merge` wrapper is used only when a real Assistant thread binding exists; no child/runtime flow sets `thread_id=null` or fabricates a thread to obtain project-scope behavior.
7. **Release and reconcile:** `cmd.git.worktree.release` records ownership release only after result custody and integration disposition are durable and no safe point, blocked episode, legal hold, editor/terminal session, or recovery lineage still requires the worktree. Physical cleanup is a later policy-controlled action. Restart reconciliation resumes from durable records rather than inferring success from path absence or process exit.

No step may be reordered so materialization precedes ownership, cleanup precedes result custody, or integration precedes approval. A denied or failed step preserves all earlier durable evidence and returns a typed blocked/reconciliation posture; it does not silently substitute the main worktree or another child's allocation.

### Sibling metadata isolation and Git administrative boundary

- A child may modify files, index state, `HEAD`, and the dedicated branch of its own verified worktree only within its granted write mode. It MUST NOT update a sibling branch, sibling index, sibling worktree administrative entry, ownership record, lease, result record, safe point, or PM runtime metadata.
- Shared Git common-dir administration, including worktree add/remove/repair/prune, branch allocation or deletion, and integration into another branch, is performed only by the serialized Source Control owner. Child tools and provider shells do not receive a general capability to edit `.git`, linked-worktree gitdirs, shared refs, or `.puppet-master` ownership/lease storage directly.
- Branch names and filesystem paths are allocated collision-free from durable identities. A name/path collision is a reconciliation blocker, never evidence that the existing materialization belongs to the requesting child.
- File watchers, diagnostics, terminals, editors, providers, and MCP processes are rooted in the child's canonical worktree path. Events are tagged with `repo_id`, `worktree_id`, and lease generation; events from a different generation or sibling identity are stale and cannot mutate projections or trigger cleanup.
- Patch capture reads only the child's allowed worktree scope. It cannot sweep parent or sibling metadata into the patch, and secret/redaction and unsupported-path rules remain owned by FileSafe and Permissions.

### Typed lease generation, renewal, expiry, release, and reconciliation

The child-worktree lease is a typed durable Source Control resource coordinated by the shared `LeaseCoordinator`, not an in-memory lock or a second lease implementation. The shared lease record carries its canonical scope, resource identity, holder identity, mode, generation, epoch, `acquired_at`, `renewed_at`, `expires_at`, policy ref, cleanup strategy, reconciliation state, and terminal disposition. It binds the exact `ProjectHomeServerId`, `ExecutionHostId`, `ExecutionEnvironmentId`, `SourceLocationId`, `TopologyGeneration`, and capability snapshot required by the shared runtime. The Worktree-owned extension carries at minimum:

`lease_id`, `project_id`, `repo_id`, `worktree_id`, `branch_ref`, `baseline_receipt_id`, `owner_run_id`, `owner_node_id`, `owner_attempt_id`, `child_run_id`, `runtime_identity`, `write_mode`, `renew_by`, last reconciliation receipt, and release/result/integration refs when present. Worktree lifecycle remains `reserved | active | blocked_preserved | released | orphaned`; shared lease reconciliation state and terminal disposition remain separate and are not redefined by this owner.

- **Generation and epoch:** the shared lease generation is monotonic for the exact worktree resource identity and remains fenced by holder, epoch, topology generation, and Source Location. Create, attach, renew, result capture, integrate, release, and cleanup compare all applicable fences. A stale holder, generation, epoch, topology, or source identity is rejected without mutation and cannot renew, release, overwrite result custody, or reconcile a replacement lease.
- **Activation and renewal:** activation requires verified materialization identity plus current shared-runtime topology/resource admission. Renewal is a durable compare-and-swap by the same live holder/runtime identity before `renew_by`; it advances the shared generation and expiry atomically, records the prior generation/epoch, and cannot widen repository, worktree, branch, owner, mode, topology, resource policy, or permission scope. Scope change requires an explicit ownership transfer or new lease.
- **Expiry:** wall-clock expiry stops new child dispatch and mutations but does not prove owner death, release the branch, delete the worktree, or discard a patch. The worktree remains preserved while the owner record enters reconciliation. Expiry during an in-flight Source Control/FileSafe transaction defers to that owner's journal and fence.
- **Release:** release is idempotent and generation-checked. It requires a terminal child disposition, durable result/verified-empty custody, explicit integration disposition (`approved_integrated | approved_not_integrated | integration_failed_preserved | rejected_preserved`), and all required holds/refs. Release changes ownership eligibility; it is not physical remove/prune and cannot erase the branch or result artifact. It is also not record expiry: a run-linked worktree record remains until both the release plus its TTL and run completion plus its TTL have passed, and a runless record keeps the release anchor alone.
- **Reconciliation:** startup and periodic reconciliation compare the lease, exact topology/source identities, repository common-dir inventory, worktree path/gitdir, branch/OIDs, baseline/result hashes, active Git operation, FileSafe transaction/holds, runtime owner liveness, resource admission, and permission visibility. Worktree-domain findings may include `verified_active`, `renewal_required`, `expired_preserved`, `materialization_missing`, `identity_mismatch`, `partial_creation_preserved`, `result_capture_required`, and `release_ready`; they are inputs to, not replacements for, the shared startup recovery outcomes `resumed | replayed | rolled_back | cleaned | quarantined | manual_recovery_required | terminal_unknown_with_disclosure`. Reconciliation never guesses ownership from directory or branch names and never adopts an unowned worktree without explicit recovery authority. Absence of evidence never becomes success.

### Integration failure and result survival

Approval authorizes one exact integration attempt; it does not guarantee success and does not authorize destructive conflict cleanup. Before integration, Source Control ensures the child patch/result is content-addressed and durable outside the child worktree, records the source and target full OIDs plus target FileSafe digest, and acquires applicable mutation fencing. On conflict, stale target, permission drift, FileSafe denial, hook/check failure, process interruption, or unverifiable postcondition:

- the integration result is `integration_failed_preserved` with reason/evidence and the exact attempted source/target identities;
- the independently stored patch/result remains available even if the worktree later becomes unavailable;
- the child branch and worktree remain `blocked_preserved` while referenced, unless a separately approved recovery creates a verified successor preserving equivalent custody;
- no automatic reset, stash, clean, branch deletion, forced merge, source-worktree mutation, or patch overwrite is allowed; and
- retry requires a fresh target observation, current approval/permission posture, exact preserved result identity, and a new idempotent integration attempt identity.

Successful integration requires verified target postconditions and a durable integration receipt before release eligibility. A successful process exit alone is insufficient; a failed integration remains a failure even when the patch survived.

### Restart reconciliation and safe cold revival

On process restart, reconciliation runs before child dispatch, lease renewal, integration, or cleanup and remains bounded and independently observable through shared `ObservableWork`. Nonterminal creation, FileSafe, result-capture, and integration transactions are resumed or classified from their owner journals against receipts, underlying resource/process truth, lease generation/epoch, topology generation, and owner truth; path existence, PID absence, an expired timestamp, or a branch name never settles them. Missing or mismatched worktrees remain preserved records with explicit recovery posture, and cleanup cannot race reconciliation.

A persisted child may be cold-revived only when policy permits the child type and all of the following are freshly verified: durable child input/context identity, baseline and result hashes, exact repository/worktree/branch identity, no conflicting live owner, recoverable worktree state or a newly allocated isolated successor, current permissions/write mode, current provider/tool capability, and remaining budget/deadline. Revival issues a new lease generation and a new runtime/process/session identity. It does not revive expired credentials, PIDs, terminals, language servers, MCP sessions, model streams, in-memory locks, or hidden provider state. If exact continuation cannot be proven safe, PM preserves the patch/branch/result and starts a fresh child attempt or requests recovery; it never silently resumes in the main worktree.

### FileSafe and Permissions boundary

`Permissions_System.md` decides whether the actor/runtime may perform the exact action class against the exact project/repository/worktree/branch and whether its `read_only | proposal_only | patch_only | isolated_worktree | leased_writer | parent_writer` mode permits the requested mutation. Approval and permission evidence is generation- and target-bound, rechecked on renewal/integration/recovery, and cannot be copied from a parent, sibling, prior generation, or chat wrapper merely because the repository matches.

`FileSafe.md` owns canonical path resolution and containment, mutation-scope checks, filesystem write admission, safe-point/rollback protection, transaction fencing/journaling, exact restore/equality, and restart reconciliation for filesystem effects. Source Control owns Git repository/worktree/branch identity, lease-to-materialization binding, Git administrative serialization, patch/branch/result capture, merge execution, and Git postcondition verification. Neither owner treats the other's successful check as a substitute. `cmd.git.worktree.create`, `cmd.git.worktree.merge`, and `cmd.git.worktree.release` orchestrate those owner calls without minting a peer `cmd.worktree.*` namespace.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/WorktreeGitImprovement.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### W-002 - Worktree Git Plan Authority

```yaml
plan_unit_id: W-002
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Plans/WorktreeGitImprovement.md owns worktree and Git owner-section requirements, plan-only implementation status, rewrite alignment, SSOT compliance, and the source-control/worktree/lane coverage blocker headings for this plan.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
unblocks: []
acceptance_criteria:
- W-002 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: owner_doc_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0003
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0004
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0005
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0006
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0007
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0008
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0009
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0011
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0012
preserved_exact_tokens:
- Worktree & Git Improvement -- Implementation Plan
- Canonical owner-section requirements
- PLAN DOCUMENT ONLY
- implementation-ready
- patch/apply/verify/rollback pipeline
- SSOT references (DRY)
- Spec_Lock.json
- DRY_Rules.md
- Glossary.md
- Decision_Policy.md
- Progression_Gates.md
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: SchemaID:Spec_Lock.json, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Glossary.md, PolicyRule:Decision_Policy.md, Gate:GATE-002'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/DRY_Rules.md
- Plans/Glossary.md
- Plans/Decision_Policy.md
- Plans/Progression_Gates.md
```

### W-003 - Summary Goals Config Blocker And GUI Copy

```yaml
plan_unit_id: W-003
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree/Git goals require reliable worktrees, branch naming SSOT, wired GUI settings, Phase 1 Option B config wiring first, and Expert/ELI5 copy selected through app-level Interaction Mode rather than chat-level Chat ELI5.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
unblocks: []
acceptance_criteria:
- W-003 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: implementation_summary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0015
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0016
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0017
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0018
preserved_exact_tokens:
- Worktrees
- Git
- GUI
- enable_parallel
- GuiConfig
- PuppetMasterConfig
- Option B
- Interaction Mode (Expert/ELI5)
- Chat ELI5
- FinalGUISpec §7.4.0
- MiscPlan §9.1.18
negative_constraints:
- Do not couple app-level Interaction Mode Expert/ELI5 copy to chat-level Chat ELI5.
preserved_contractrefs:
- 'ContractRef: SchemaID:Spec_Lock.json, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Glossary.md, PolicyRule:Decision_Policy.md, Gate:GATE-002'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
- Plans/MiscPlan.md
```

### W-004 - Worktree Path Guard Rules

```yaml
plan_unit_id: W-004
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree-relative paths must be realpath-normalized, fail closed on resolution failure, validated against canonical roots, and use no-follow traversal by default unless an explicit Follow symlinks setting revalidates the resolved target.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
unblocks: []
acceptance_criteria:
- W-004 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A worktree-relative path is realpath-normalized and validated against the canonical roots before the operation uses it."
- "If realpath() fails on a worktree-relative path, the operation is denied."
- "Traversal uses no-follow by default, and an explicit Follow symlinks setting revalidates the resolved target before it is followed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: path_safety_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0021
preserved_exact_tokens:
- realpath()
- starts_with(project_root)
- starts_with(cache_root)
- --no-follow
- no-follow
- Follow symlinks
- working_directory
- FileSafe `check_file_write`
negative_constraints:
- If realpath() fails on a worktree-relative path, the operation MUST be denied.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md'
- 'ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Architecture_Invariants.md
```

### W-005 - Assistant Worktree Command Ownership

```yaml
plan_unit_id: W-005
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Chat worktree create/remove delegates to WorktreeManager; worktree creation/removal is user or system infrastructure rather than agent-tool-gated raw bash, and git-aware tools auto-scope to the worktree through process cwd.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-004
unblocks: []
acceptance_criteria:
- W-005 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Chat worktree create and remove delegate to WorktreeManager rather than to a raw bash git worktree command."
- "An agent does not run a raw bash git worktree add or removal command for this contract."
- "A git-aware tool auto-scopes to the worktree through process cwd, so it operates on the worktree rather than the parent checkout."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: command_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0022
preserved_exact_tokens:
- cmd.chat.worktree.create
- cmd.chat.worktree.remove
- WorktreeManager
- raw `bash`
- git worktree add
- git status
- cwd
negative_constraints:
- Agents do not run raw bash git worktree add or removal commands for this contract.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/assistant-chat-design.md
```

### W-006 - Source Control Compare And Row UX

```yaml
plan_unit_id: W-006
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Assistant/worktree row compare actions open committed branch-to-branch review through cmd.git.open_diff with compare_origin set to the base branch ref, and orch-owned worktree rows show Open Lane rather than Open Thread.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-005
unblocks: []
acceptance_criteria:
- W-006 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_control_ui_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0022
preserved_exact_tokens:
- Compare buttons
- cmd.git.open_diff
- compare_origin
- Open Lane
- Open Thread
- Source Control rows
- orch-owned worktrees
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
```

### W-007 - Worktree Branch Creation Policy

```yaml
plan_unit_id: W-007
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree creation uses the configured base branch or explicit ref and handles existing branches by verifying refs and reusing safe existing branches without unsafe deletion.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-011
unblocks: []
acceptance_criteria:
- W-007 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Worktree creation uses the configured base branch or the explicit ref the creation names."
- "An existing branch is handled by verifying its ref, so a safe existing branch is reused instead of recreated."
- "Reuse of an existing branch happens without unsafe deletion, so the branch's commits survive the worktree creation."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: worktree_creation_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0023
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0027
preserved_exact_tokens:
- config.branching.base_branch
- git worktree add -b
- git worktree add <path> <branch>
- git rev-parse --verify refs/heads/{branch}
- 'fatal: A branch named'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-008 - Restart Rehydration And PR Head Recovery

```yaml
plan_unit_id: W-008
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: After restart, worktree resolution and PR head branch resolution recover from durable or listed worktrees that the section 2.7 worktree_exists check returns exists_valid for, with the node's recorded branch as expected_branch, instead of falling back to the main repo path or main repo branch.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
unblocks: []
acceptance_criteria:
- W-008 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- A non-valid exact binding blocks both iteration and PR creation with the section 2.7 state, including when a cache entry is evicted by section 2.12. The durable binding, unresolved-conflict fence, path and refs remain intact.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: restart_rehydration
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0024
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0037
preserved_exact_tokens:
- active_worktrees
- get_node_worktree(node_id)
- worktree_manager.list_worktrees()
- worktree_manager.get_worktree_path(node_id)
- create_node_pr
- head_branch
- main repo branch
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-009 - Conflict Worktree Preservation

```yaml
plan_unit_id: W-009
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Merge-conflict worktrees must not be silently removed or overwritten on rerun; reuse remains blocked until resolution or explicit discard preserves user-visible conflict state.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-008
unblocks: []
acceptance_criteria:
- W-009 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A merge-conflict worktree is not removed or overwritten when the run is rerun."
- "Reuse of that worktree stays blocked until the conflict is resolved or explicitly discarded."
- "An ordinary rerun leaves the unresolved conflict row in place, while explicit discard clears it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: conflict_preservation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0025
preserved_exact_tokens:
- cleanup_subtask_worktree
- active_worktrees
- create_subtask_worktree
- create_worktree
- merge conflict
- conflicting worktree
negative_constraints:
- Do not destroy conflict state on rerun by silently removing an existing conflicting worktree.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-010 - Conflict Worktree User Affordance

```yaml
plan_unit_id: W-010
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Conflict state may surface the worktree path or status and a Resolve worktree conflicts action for user repair or confirmed removal.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-009
unblocks: []
acceptance_criteria:
- W-010 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Conflict state may surface the worktree path or its status together with a Resolve worktree conflicts action for user repair."
- "Removal of the conflicting worktree happens only after the user confirms it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: conflict_ui_affordance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0025
preserved_exact_tokens:
- toast
- status
- Resolve worktree conflicts
- open in editor
- remove after confirmation
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
```

### W-011 - Node And Branch Sanitization

```yaml
plan_unit_id: W-011
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Node IDs used as path components and branch IDs used as Git refs must be sanitized with shared/ref-safe helpers before join or branch creation.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-004
unblocks: []
acceptance_criteria:
- W-011 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: identity_sanitization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0026
preserved_exact_tokens:
- node_id
- worktree_base.join(node_id)
- subtask_id.replace
- ..
- path separators
- BranchStrategyManager::sanitize_id
- invalid ref characters
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-012 - Detached Head And Merge Target Validation

```yaml
plan_unit_id: W-012
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Detached worktrees and missing merge target branches must be detected and handled with clear skip, create, or error behavior rather than empty-branch merges or blind checkout failure.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-007
unblocks: []
acceptance_criteria:
- W-012 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Worktree porcelain without a branch identifies a detached source. When merge_worktree carries out an admitted merge of that source, it reads HEAD from the source worktree and merges that commit into the main repository without passing an empty branch name."
- "If the merge target branch is absent, merge_worktree checks its existence before checkout and either creates it from the current HEAD or configured default, or reports that the base branch is missing."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: merge_validation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0028
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0038
preserved_exact_tokens:
- Detached HEAD
- branch refs/heads
- git merge ""
- source_branch is empty
- target_branch
- git checkout target_branch
- base branch is missing
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-013 - Lane Worktree Lifecycle Handshake

```yaml
plan_unit_id: W-013
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Lanes own worktrees through explicit Source Control allocation, Orchestrator records the handshake, and canonical lane/worktree records drive reuse, cleanup, retry, and recovery.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
unblocks: []
acceptance_criteria:
- W-013 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A lane owns its worktree through explicit Source Control allocation, and the Orchestrator records the handshake for that allocation."
- "Source Control must confirm the allocation, so a lane record never claims a worktree that was not allocated."
- "Reuse, cleanup, retry and recovery read the canonical lane/worktree records, so none of them runs from a copy."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: lane_worktree_handshake
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0030
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0031
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0033
preserved_exact_tokens:
- lane_id
- run_id
- worktree_id
- lifecycle state
- blocked/recovery state
- Source Control MUST confirm allocation
- Orchestrator records the handshake
- canonical lane/worktree records
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Stale worktrees allocated but not reclaimed are eligible for cleanup via storage housekeeping.
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Orchestrator_Page.md
```

### W-014 - Worktree Row Ownership Presentation

```yaml
plan_unit_id: W-014
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree rows show owning package, lane, run, lifecycle, and blocked/recovery state while Source Control actions report results back through canonical lane/worktree records.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
unblocks: []
acceptance_criteria:
- W-014 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "For a worktree allocated to a package lane in a run, the row shows the owning package, lane and run together with lifecycle and blocked/recovery state."
- "After a Source Control action operates on a lane-owned worktree, its result is reported through the canonical lane and worktree records consumed by Orchestrator recovery."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: row_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0033
preserved_exact_tokens:
- owning package reference
- lane
- run
- lifecycle state
- blocked/recovery state
- worktree rows
- Source Control actions
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
- Plans/Orchestrator_Page.md
```

### W-015 - Allocation Strategy And Cleanup Lineage

```yaml
plan_unit_id: W-015
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree allocation follows lane/effective-scope provider policy; contamination, dirty state, conflict state, blocked recovery, or lineage mismatch disqualifies reuse, and cleanup waits for grace-period and file-lock checks.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
unblocks: []
acceptance_criteria:
- W-015 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "Worktree allocation follows the lane and effective-scope provider policy."
- "Contamination, dirty state, conflict state, blocked recovery or a lineage mismatch disqualifies reuse of that worktree."
- "worktree.deleted is emitted only after the grace-period and file-lock checks pass, so cleanup waits for both."
- "worktree.created is recorded only after the allocation owns its branch and its folder exists, and before a node starts work there (CV-615). Repeating the same request returns the original allocation and makes no second worktree. A failed allocation records no worktree.created."
- "When a folder that this allocation does not own already stands at the planned path, that folder stays unchanged and no worktree.created names it."
- "Try to delete a worktree while each of these holds, one at a time: its grace period still runs, it has uncommitted edits (W-078), a program holds a file in it, a lock or a safe point refers to it, a terminal is open in it, an editor is open in it, and blocked recovery still needs it. Each attempt is refused with its own reason, the folder stays and no worktree.deleted exists. With none left it is deleted once and one worktree.deleted exists. The same request again returns that record and removes nothing."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: allocation_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0032
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0034
preserved_exact_tokens:
- delegated subagent
- overseer
- node
- work package
- seam
- run
- contamination
- dirty-state
- conflict-state
- grace_period_ms
- worktree.deleted
- worktree.created
negative_constraints:
- worktree.deleted may be emitted only after the grace-period and file-lock checks pass.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-615, ContractName:Plans/Contracts_V0.md#CV-616

### W-016 - Runtime Lineage And Legacy State Migration

```yaml
plan_unit_id: W-016
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree transfer, restore, retry, and fresh-attempt payloads carry explicit SCM targeting and never silently inherit prior ownership; legacy git_panel/* state is one-time migration input only.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
- W-015
unblocks: []
acceptance_criteria:
- W-016 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A worktree transfer, restore, retry or fresh-attempt payload carries explicit SCM targeting and does not inherit prior ownership silently."
- "Manual prune or remove is refused while the worktree is active or blocked_preserved, unless the explicit override policy permits it and records the override."
- "Legacy git_panel/* state is one-time migration input only, and no new build writes both legacy and canonical keys."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: runtime_lineage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0035
preserved_exact_tokens:
- runtime lineage event
- cmd.runtime.restore_safe_point_then_retry
- repo_id
- worktree_id
- baseline_target
- safe_point
- historical_commit
- worktree_head
- /fresh-attempt
- git_panel/*
- source_control.project_state.{project_id}
negative_constraints:
- Manual prune/remove stays forbidden while the worktree is active or blocked_preserved unless the explicit override policy permits it and records the override.
- No new build writes both legacy and canonical keys.
preserved_contractrefs: []
compatibility_only_notes:
- Legacy git_panel/* and git_panel state is one-time migration input into source_control.project_state.{project_id} only.
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/storage-plan.md
- Plans/Run_Modes.md
```

### W-017 - Worktree Identity And Remote Context

```yaml
plan_unit_id: W-017
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Source Control owns live SCM truth with stable project_id/repo_id/worktree_id; remote or SSH and historical worktrees keep correct live, historical, or compare contexts with deterministic labels.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
unblocks: []
acceptance_criteria:
- W-017 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: identity_context
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0036
preserved_exact_tokens:
- project_id/repo_id/worktree_id
- repo_id
- worktree_id
- worktree_path
- /recovered
- /SSH
- historical_snapshot
- live_state
- compare_historical_to_live
- compare_target
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Health is a read-only diagnostic and validation mirror unless a repair utility deep-links back into Source Control.
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
```

### W-018 - Multi Active SCM Status Strip

```yaml
plan_unit_id: W-018
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Orchestrator and Progress surfaces consume a first-class SCM status strip with primary and additional active contexts, lifecycle states, blocked episode CTAs, and exact deep-link payload fields.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-017
unblocks: []
acceptance_criteria:
- W-018 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "With several active worktrees and an explicitly selected active run, node and attempt, Current Task shows that context as primary and counts the others in +N parallel contexts."
- "For a worktree bound to an existing attempt, the active-worktree drilldown reports its run, node, attempt and worktree status. A blocked action card stays tied to the episode that produced it."
- "For the same active worktree, Current Task and Orchestrator Status consume the same SCM strip with repo_id and worktree_id identifying the concrete repository and worktree."
- "While an episode holds a worktree in blocked_preserved state, the worktree stays reserved until explicit release."
- "With two active attempts in different worktrees, opening Source Control from one attempt’s strip passes its repo_id and worktree_id with live_state as the default scope."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: scm_status_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0036
preserved_exact_tokens:
- primary_active_context
- additional_active_context_count
- +N parallel contexts
- Progress > Current Task
- Progress > Orchestrator Status
- worktree_id/path
- owner_tier_id
- blocked_preserved
- safe-point-preserved
- requires_safe_point_restore
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- Compatibility worktree_id/path and owner_tier_id may appear only as compatibility fields over canonical IDs.
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- Plans/storage-plan.md
```

### W-019 - Copy Reason Families And Receipt Lineage

```yaml
plan_unit_id: W-019
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: User-facing action nouns, receipt nouns, worktree glossary terms, blocked reason-family templates, and SCM receipt lineage remain distinct and typed across Source Control, Orchestrator, GitHub Actions, Docker, Kubernetes, and history views.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-017
- W-018
unblocks: []
acceptance_criteria:
- W-019 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: copy_and_receipt_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0036
preserved_exact_tokens:
- Rebind
- Start fresh
- retry
- resume
- recover
- restore
- Receipt
- History
- Evidence
- Log
- Ledger
- reason-family
- dirty_worktree
- worktree_conflict
- SCM `/receipt` lineage
negative_constraints:
- Rebind, Start fresh, retry, resume, recover, and restore are not interchangeable.
- A receipt row must not become generic History or Evidence by loose copy drift.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Glossary.md
- Plans/Runtime_Artifacts_Panel.md
```

### W-020 - Worktree Docs Doctor And Optional Path Revalidation

```yaml
plan_unit_id: W-020
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree state files are documented, Doctor adds worktree checks and orphan detection, and optional path/list revalidation can evict a stale active_worktrees projection entry before use. Section 2.7 governs the resulting block on the exact durable binding.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-023
unblocks: []
acceptance_criteria:
- W-020 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "For a git-repo project the Doctor check reports worktree state, and orphan detection when it runs is scoped to the selected repository's worktrees."
- "A probe result other than exists_valid evicts only the cached active_worktrees entry, while the exact durable binding stays blocked with its state, the unresolved-conflict fence and the path and refs intact."
- "The worktree state files are documented, so a reader finds them in the state-file documentation."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: diagnostic_docs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0039
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0040
preserved_exact_tokens:
- STATE_FILES.md
- .puppet-master/worktrees
- Doctor
- git worktree list
- detect_orphaned_worktrees()
- active_worktrees
- IterationContext
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-021 - Git Exit Classification And Retry Policy

```yaml
plan_unit_id: W-021
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Git exit scenarios map to success, informational, retryable, or fatal outcomes, with bounded retry only for network timeout and lock contention cases allowed by the table.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
unblocks: []
acceptance_criteria:
- W-021 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A git exit scenario maps to success, informational, retryable or fatal, and a fatal one is never retried or skipped."
- "Retry is bounded and applies only to the network timeout and lock contention cases the table allows."
- "An index.lock contention is retried once after a 500ms backoff."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: git_exit_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0043
preserved_exact_tokens:
- Exit 0
- Exit 1 with `nothing to commit`
- Exit 128
- index.lock
- retry once after 500ms backoff
- exponential backoff
- skip-silently-never
negative_constraints:
- Fatal scenarios MUST NOT be retried or skipped (skip-silently-never).
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileSafe.md'
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Run_Modes.md'
- 'ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Executor_Protocol.md
- Plans/FileSafe.md
- Plans/storage-plan.md
- Plans/Run_Modes.md
- Plans/Architecture_Invariants.md
```

### W-022 - Git Mutation Hard Error Verification

```yaml
plan_unit_id: W-022
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Mutating or validation-sensitive git commands treat non-zero as hard error except nothing to commit, and verify staged state after git add before accepting commit-sensitive transitions.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-021
unblocks: []
acceptance_criteria:
- W-022 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A mutating or validation-sensitive git command treats a non-zero exit as a hard error, except for the nothing to commit case."
- "After git add, the staged state is verified before a commit-sensitive transition is accepted."
- "A non-zero exit from git add, git commit, git stash or git checkout is not silently swallowed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: commit_sensitive_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0043
preserved_exact_tokens:
- /commit-sensitive
- git status --porcelain
- git add
- git commit
- git stash
- git checkout
- FileSafe.md#11.1.2a
- nothing to commit
negative_constraints:
- Do not silently swallow non-zero exits from git add, git commit, git stash, git checkout, or equivalent mutation-sensitive commands.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md'
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md'
compatibility_only_notes:
- After git add, run a post-add git status --porcelain verification before accepting any commit-sensitive staged-state transition.
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FileSafe.md
- Plans/Executor_Protocol.md
- Plans/storage-plan.md
```

### W-023 - Shared Git Binary Resolution

```yaml
plan_unit_id: W-023
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: GitManager and Doctor resolve git through the same helper instead of allowing PATH-only runtime behavior to diverge from Doctor fallback resolution.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-021
unblocks: []
acceptance_criteria:
- W-023 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: binary_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0044
preserved_exact_tokens:
- GitManager::run_git_cmd
- Command::new("git")
- GitInstalledCheck
- find_tool_executable("git")
- path_utils
- git_resolver
- 'GitManager::new(repo_path, git_binary: Option<PathBuf>)'
- resolve_git_executable()
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-024 - GitHub PR API Only

```yaml
plan_unit_id: W-024
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: PR creation uses the GitHub HTTPS API and Doctor validates API auth state and required scopes; runtime PR creation must not shell out to a GitHub CLI.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-023
unblocks: []
acceptance_criteria:
- W-024 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: github_api_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0045
preserved_exact_tokens:
- GitHub PR creation (API-only; no GitHub CLI)
- GitHub CLI subprocess
- GitHub HTTPS API
- GitHub_API_Auth_and_Flows.md
- OAuth device-code token
- OS credential store
negative_constraints:
- Runtime PR creation must not shell out to a GitHub CLI.
preserved_contractrefs: []
compatibility_only_notes:
- Legacy GitHub CLI subprocess paths are compatibility-only and not canonical.
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/GitHub_API_Auth_and_Flows.md
```

### W-025 - Git Config And Repo Project Context

```yaml
plan_unit_id: W-025
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Git configured and repo checks consider project-local context, passing when usable global or local identity exists and running repo checks in the active project path when known.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-023
unblocks: []
acceptance_criteria:
- W-025 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: doctor_project_context
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0046
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0047
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0053
preserved_exact_tokens:
- GitConfiguredCheck
- git config --global user.name
- git config user.name
- git config user.email
- GitRepoCheck
- resolve_git_init_dir()
- git rev-parse --git-dir
- project directory
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-026 - Branch Strategy And Naming SSOT

```yaml
plan_unit_id: W-026
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Orchestrator reads branch strategy from config and uses one branch naming implementation rather than duplicating BranchStrategyManager logic.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-007
unblocks: []
acceptance_criteria:
- W-026 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: branch_naming_ssot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0048
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0049
preserved_exact_tokens:
- BranchStrategy::Feature
- GitConfig
- branch_strategy
- BranchingConfig
- create_node_branch
- BranchStrategyManager::generate_branch_name
- it-
- tk-
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-027 - Naming Pattern GUI Policy

```yaml
plan_unit_id: W-027
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: The GUI-exposed naming_pattern must either be wired into branch generation with documented placeholders or kept hidden/inert until branch-generation support lands.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-026
unblocks: []
acceptance_criteria:
- W-027 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: config_ui_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0050
preserved_exact_tokens:
- naming_pattern
- GUI
- '{node}'
- '{id}'
- ph-
- tk-
- st-
- release
negative_constraints:
- Do not keep an exposed GUI naming_pattern field that runtime branch logic ignores without documented behavior.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
```

### W-028 - Commit Message Formatting

```yaml
plan_unit_id: W-028
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: 'Iteration commits use CommitFormatter or equivalent formatting so they match the documented pm: convention.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-026
unblocks: []
acceptance_criteria:
- W-028 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: commit_format
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0051
preserved_exact_tokens:
- commit_node_progress
- 'format!("node: {} iteration {} complete"'
- AGENTS.md
- CommitFormatter
- CommitFormatter::format_iteration_commit
- 'pm: [ITERATION]'
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- AGENTS.md
```

### W-029 - Git Actions Log Path

```yaml
plan_unit_id: W-029
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Git action logging path and ignore/documentation policy must be made consistent between runtime behavior and REQUIREMENTS.md.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-023
unblocks: []
acceptance_criteria:
- W-029 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: runtime_log_path
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0052
preserved_exact_tokens:
- .puppet-master
- git-actions.log
- .puppet-master/logs/git-actions.log
- REQUIREMENTS.md
- .gitignore
- runtime-only
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-030 - Empty Commit Handling

```yaml
plan_unit_id: W-030
unit_type: optional_requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: The nothing to commit case may be detected and logged as informational without masking real git command failures.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, storage, governance, or command policy rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-021
unblocks: []
acceptance_criteria:
- W-030 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: optional_git_noise_reduction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0054
preserved_exact_tokens:
- Empty commit handling
- nothing to commit
- debug/info
- real errors
negative_constraints:
- Do not reduce noise by treating genuine git command failure as informational.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
```

### W-031 - Source Control GUI Owner Surface

```yaml
plan_unit_id: W-031
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Source Control remains the Git/worktree owner surface, GUI handoff stays worktree-first, and cross-references use Plans/Orchestrator_Page.md#Source Control boundary rather than stale numbered anchors.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-013
- W-014
unblocks: []
acceptance_criteria:
- W-031 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_control_owner_surface
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0055
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0056
preserved_exact_tokens:
- Source Control
- Git/worktree owner surface
- worktree-first
- Plans/Orchestrator_Page.md#Source Control boundary
- stale numbered anchor
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Cross-references now point at Plans/Orchestrator_Page.md#Source Control boundary rather than the stale numbered anchor.
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
```

### W-032 - Worktree Topology View

```yaml
plan_unit_id: W-032
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Source Control > Worktrees presents first-class worktree topology, filters, graph badge, command-backed events, disabled reasons, and stale-group defaults.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-017
- W-031
unblocks: []
acceptance_criteria:
- W-032 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: worktree_topology_gui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0057
preserved_exact_tokens:
- Worktree topology view
- Source Control > Worktrees
- Source Control > Graph
- hide-stale
- ownership display mode
- cmd.git.worktree.list/select/open/compare/prune/recover
- disabled reason
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Worktree topology view replaces hidden plumbing with first-class Source Control topology.
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
```

### W-033 - Safe Worktree Actions And Recovery Rows

```yaml
plan_unit_id: W-033
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Worktree action menus and blocked cards enforce lineage-safe prune/remove/reuse/recover with disabled explanations and exact recovery targeting.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-016
- W-032
unblocks: []
acceptance_criteria:
- W-033 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "A worktree action menu enforces lineage-safe prune, remove, reuse and recover against the worktree record it shows."
- "An action that lineage does not allow stays disabled with its explanation rather than being hidden."
- "A blocked card targets its recovery at the exact worktree, so the recovery action names the worktree it repairs."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: safe_action_gui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0057
preserved_exact_tokens:
- Safe worktree actions
- Worktree safety / ownership
- locked
- prunable
- dirty
- repairable
- show-unsafe-actions
- dirty_worktree
- worktree_conflict
- blocked by policy
- blocked by unresolved lineage
negative_constraints:
- Unsafe actions remain disabled with explanation rather than hidden when lineage says they are not allowed.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/FinalGUISpec.md
- Plans/Orchestrator_Page.md
```

### W-034 - Source Control Graph And AI Commit Batching

```yaml
plan_unit_id: W-034
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Source Control graph parity and AI commit batching are GUI task modes with advisory-only batching, project-scoped aliases/state, and dense owner-surface baselines.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-031
unblocks: []
acceptance_criteria:
- W-034 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "AI commit batching is advisory and reviewable, so no commit is made automatically from a suggested batch."
- "The Source Control graph and the AI commit batching task mode keep project-scoped aliases and state, so their state stays with the project."
- "An underscore compatibility alias such as cmd.source_control.graph_focus resolves to the corresponding catalog-owned canonical graph command."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_control_graph_batching
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0058
preserved_exact_tokens:
- History / graph / worktree parity
- Branch/worktree lineage graph
- Source Control > Graph
- cmd.source_control.graph.focus/filter/layout
- cmd.source_control.graph_focus
- cmd.source_control.graph_filter
- AI commit batching
- cmd.source_control.suggest_commit_batches
- JetBrains Git log
- GitLens
- /GitKraken
negative_constraints:
- AI commit batching is advisory, reviewable, and never automatic.
preserved_contractrefs: []
compatibility_only_notes:
- cmd.source_control.graph_focus and cmd.source_control.graph_filter compatibility aliases resolve to catalog-owned graph focus/filter/layout commands.
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
```

### W-035 - Review Mode And Compare Diff Identity

```yaml
plan_unit_id: W-035
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Review mode owns worktree/base/PR/range comparisons, compare settings, stale-target fallback, and reusable hunk-level diff identity across chat, file surfaces, and Source Control.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-017
- W-031
unblocks: []
acceptance_criteria:
- W-035 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: review_compare_identity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0058
preserved_exact_tokens:
- Review mode
- Open Review Mode
- Source Control > History
- Worktrees
- cmd.source_control.review.open/swap/filter
- cmd.source_control.open_review
- cmd.source_control.set_compare_target
- cmd.source_control.toggle_generated_filter
- stale-target
- stage
- unstage
- discard
- apply
- Search-within-diff
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Orchestrator_Page.md#Source Control boundary, ContractName:Plans/storage-plan.md'
compatibility_only_notes:
- cmd.source_control.review.open/swap/filter compatibility aliases resolve to catalog-owned review commands.
stale_retired_dispositions:
- When compare target is gone, pruned, or stale-target, open nearest valid baseline when one exists and explain the downgrade.
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/UI_Command_Catalog.md
- Plans/assistant-chat-design.md
- Plans/Orchestrator_Page.md
- Plans/storage-plan.md
```

### W-036 - Conflict Assistant

```yaml
plan_unit_id: W-036
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: Conflict assistant provides guided merge, rebase/worktree, and worktree-conflict repair through Source Control while preserving explicit approval and separate resolution records.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, Git/worktree GUI, copy, or configuration presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-009
- W-010
- W-033
unblocks: []
acceptance_criteria:
- W-036 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
- "The conflict assistant guides merge, rebase and worktree-conflict repair through Source Control while keeping explicit approval for each resolution."
- "It does not silently resolve a semantic conflict or write a side selection without explicit approval."
- "Each resolution keeps its own resolution record rather than overwriting the previous one."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_202
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: conflict_assistant_gui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0058
preserved_exact_tokens:
- Conflict assistant
- Source Control > Changes
- Open Conflict Assistant
- cmd.source_control.open_conflict
- cmd.source_control.open_merge_editor
- cmd.source_control.resolve_conflict_side
- cmd.source_control.mark_conflict_resolved
- auto-open
- structured merge view
negative_constraints:
- Conflict assistant must not silently resolve semantic conflicts or auto-write a side selection without explicit approval.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/WorktreeGitImprovement.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
```

### W-037 - Config Wiring Option B

```yaml
plan_unit_id: W-037
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Run start builds PuppetMasterConfig from the current in-memory gui_config through Option B, Save only persists next-launch YAML, fallback must not silently start default-only, and redb projection remains later storage-plan scope."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-003
unblocks: []
acceptance_criteria:
- "W-037 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: config_gui_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0059
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0060
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0061
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0062
preserved_exact_tokens:
- "Config Wiring (Prerequisite)"
- "GuiConfig"
- "PuppetMasterConfig"
- "active_config_path()"
- "ConfigManager::discover_with_hint(hint)"
- "YAML-only"
- "projected in redb"
- "Option B"
- "Option A"
- "Option C"
negative_constraints:
- "Option B and Phase 1 config wiring are required for the initial release."
- "Do not require Save before Run for execution-affecting GUI settings."
- "Do not silently fall back to default config if config build/discovery fails."
preserved_contractrefs: []
compatibility_only_notes:
- "redb projection is later storage-plan scope, not initial config-wiring scope."
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/storage-plan.md"
```

### W-038 - Execution-Affecting Projection Completeness

```yaml
plan_unit_id: W-038
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Every GUI setting that changes runtime behavior, including interview execution-affecting settings, HITL node toggles, Git enablement, branching fields, and per-provider concurrency caps, belongs in the run-start config snapshot rather than GUI-only state."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
unblocks: []
acceptance_criteria:
- "W-038 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: run_config_snapshot_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0063
preserved_exact_tokens:
- "Execution-affecting projection completeness"
- "enable_parallel_execution"
- "enable_git"
- "branching.base_branch"
- "branching.auto_pr"
- "strategy"
- "granularity"
- "naming_pattern"
- "concurrency.global.per_provider"
- "concurrency.overrides.orchestrator.per_provider"
negative_constraints:
- "Execution-affecting GUI settings must not remain GUI-only."
- "Projection completeness is by behavior class, not ad hoc exception."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/human-in-the-loop.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/orchestrator-subagent-integration.md"
- "Plans/interview-subagent-integration.md"
- "Plans/human-in-the-loop.md"
```

### W-039 - Phase Dependency Order

```yaml
plan_unit_id: W-039
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Implementation sequencing keeps Phase 1 config wiring before worktree/Git phases, Phase 3.1 git binary resolution before worktree merge checks, and Phase 5 tests after Phase 2 and Phase 3 implementation behavior exists."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
- W-038
unblocks: []
acceptance_criteria:
- "W-039 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: phase_ordering
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0064
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0065
preserved_exact_tokens:
- "Implementation Checklist"
- "Dependency order"
- "Phase 1 before Phase 2/3"
- "Phase 3.1 before Phase 2.11"
- "Phase 5 after Phase 2/3"
negative_constraints:
- "Do not implement worktree or Git behavior before the run-start config blocker is wired."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-040 - Phase 1 Config Wiring Checklist

```yaml
plan_unit_id: W-040
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Phase 1 wires GUI runtime settings into Dashboard run start without requiring Save, including current_project.path, Enable parallel execution, Git enablement if exposed, branch fields, and failure messaging for config build/discovery."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
- W-038
- W-049
unblocks: []
acceptance_criteria:
- "W-040 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: config_wiring_checklist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0066
preserved_exact_tokens:
- "Phase 1: Config wiring (blocker)"
- "current_project.path"
- "Dashboard Run/Start"
- "Enable parallel execution"
- "Enable Git"
- "Auto PR"
- "Save not required"
- "PuppetMasterConfig"
negative_constraints:
- "Run/Start must use the in-memory GUI config even if the user has not clicked Save."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/FinalGUISpec.md"
```

### W-041 - Phase 2 Worktree Checklist

```yaml
plan_unit_id: W-041
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Phase 2 worktree implementation covers active_worktrees state, create/list/existence/merge behavior, conflict recording, state-file persistence, gitignore coverage, Doctor checks, and path-safety enforcement."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-004
- W-007
- W-008
- W-009
- W-011
- W-012
- W-020
- W-023
unblocks: []
acceptance_criteria:
- "W-041 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "If a reopened Project has a child worktree with an unresolved merge conflict, the worktree remains blocked_preserved and cannot be reused. Clearing its admitted conflict row requires verified resolution or explicit discard."
- "A worktree operation whose worktree-relative path cannot be realpath-normalized is denied."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: worktree_checklist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0067
preserved_exact_tokens:
- "Phase 2: Worktrees"
- "active_worktrees"
- "list_worktrees()"
- "worktree_exists"
- "merge_worktree"
- "worktree-conflicts.json"
- "STATE_FILES.md"
- "Doctor"
- "realpath"
negative_constraints:
- "Worktree operations must not bypass path-safety and existence checks."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-042 - Phase 3 Git Checklist

```yaml
plan_unit_id: W-042
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Phase 3 git implementation resolves the git binary once, performs status/commit/push/PR behavior through canonical helpers and GitHub HTTPS API, formats PM commits, and records git-actions.log entries."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-023
- W-024
- W-025
- W-026
- W-028
- W-029
- W-030
unblocks: []
acceptance_criteria:
- "W-042 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The git binary is resolved once and reused, and status, commit, push and PR behavior run through the canonical helpers."
- "PR creation goes through the GitHub HTTPS API rather than the GitHub CLI."
- "Each git action records a git-actions.log entry, so the run's git actions can be read back from that log."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: git_checklist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0068
preserved_exact_tokens:
- "Phase 3: Git"
- "resolve_git_executable()"
- "GitHub HTTPS API"
- "No GitHub CLI"
- "CommitFormatter"
- "pm:"
- "git-actions.log"
- "cmd.git.status"
negative_constraints:
- "Do not shell out to GitHub CLI for PR creation in this scope."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-043 - Phase 4 GUI Checklist

```yaml
plan_unit_id: W-043
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Phase 4 GUI work exposes Settings branch controls, Source Control panels, clean-workspace affordances, PR status/action display, conflict UI, and DRY widget reuse without creating duplicate widget implementations."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-027
- W-031
- W-032
- W-033
- W-034
- W-035
- W-036
unblocks: []
acceptance_criteria:
- "W-043 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_control_gui_checklist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0069
preserved_exact_tokens:
- "Phase 4: GUI"
- "Branching tab"
- "Enable Git"
- "Auto PR"
- "Source Control page"
- "Clean workspace now"
- "DRY:WIDGET"
- "conflict UI"
negative_constraints:
- "Do not duplicate reusable Source Control widgets."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/FinalGUISpec.md"
- "Plans/Widget_System.md"
```

### W-044 - Phase 5 Testing And Acceptance

```yaml
plan_unit_id: W-044
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Phase 5 testing and acceptance require config wiring tests, worktree lifecycle tests, Git integration tests, GUI handler tests, and acceptance criteria proving GUI settings affect runtime, worktrees are tracked, and Git/PR operations use configured policy."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-040
- W-041
- W-042
- W-043
unblocks: []
acceptance_criteria:
- "W-044 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: phase_acceptance_validation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0070
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0071
preserved_exact_tokens:
- "Phase 5: Testing and docs"
- "Acceptance criteria (per phase)"
- "Unit/integration tests"
- "GUI smoke tests"
- "Settings branch fields"
- "PR URL/status"
negative_constraints:
- "Phase 5 validation must not run before Phase 2 and Phase 3 behavior exists."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-045 - Phase Source Hints

```yaml
plan_unit_id: W-045
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Implementation source hints route Phase 2 and Phase 3 work to the listed Rust modules, state files, requirement docs, and gitignore updates without making these hints executable build tasks."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-041
- W-042
unblocks: []
acceptance_criteria:
- "W-045 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: implementation_surface_hints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0072
preserved_exact_tokens:
- "File/source hints"
- "src/core/worktree_manager.rs"
- "src/core/git.rs"
- "src/core/github.rs"
- "src/core/config.rs"
- "src-tauri/src/main.rs"
- "STATE_FILES.md"
- "REQUIREMENTS.md"
- ".gitignore"
negative_constraints:
- "File/source hints are plan lineage, not executable build tasks."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-046 - Required Optional Scope Matrix

```yaml
plan_unit_id: W-046
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "The required/optional checklist matrix keeps Phase 1 config wiring, Phase 2 worktrees, Phase 3 local git basics, and Phase 4 essential Source Control GUI mandatory while keeping PR automation, custom merge tools, and advanced GitHub polling optional."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-040
- W-041
- W-042
- W-043
- W-044
unblocks: []
acceptance_criteria:
- "W-046 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: required_optional_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0073
preserved_exact_tokens:
- "Required vs optional"
- "Phase 1"
- "Phase 2"
- "Phase 3"
- "Phase 4"
- "Required"
- "Optional"
- "PR creation via API"
negative_constraints:
- "Optional PR/GitHub enhancements must not block required local worktree and Git behavior."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-047 - Config Schema Migration And Save Timing

```yaml
plan_unit_id: W-047
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Config schema migration introduces a single canonical BranchGranularity enum, migrates legacy strings, exposes push_policy and merge_policy, and discloses Save timing so GUI edits apply to current run start while persistence applies to next launch."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
- W-053
unblocks: []
acceptance_criteria:
- "W-047 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: config_schema_migration
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0074
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0075
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0084
preserved_exact_tokens:
- "Config format and schema mismatch"
- "BranchGranularity"
- "Subtask"
- "Iteration"
- "No string-based branching.granularity"
- "config.migrated"
- "push_policy"
- "merge_policy"
- "Save timing tooltip"
negative_constraints:
- "Do not keep string-based branching.granularity as canonical."
- "Do not make Save timing ambiguous for execution-affecting settings."
preserved_contractrefs: []
compatibility_only_notes:
- "Legacy strings such as per_task and per_agent map into canonical BranchGranularity values during migration."
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-048 - Doctor Project Path Context

```yaml
plan_unit_id: W-048
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Doctor config checks accept an optional project path hint so the Doctor view can inspect the selected project rather than only the current process working directory."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-020
- W-025
unblocks: []
acceptance_criteria:
- "W-048 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: doctor_project_hint
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0076
preserved_exact_tokens:
- "Doctor"
- "project path context"
- "run_all(hint: Option<&Path>)"
- "discover_config_path"
- "config check"
- "current_project.path"
negative_constraints:
- "Doctor must not be limited to the process cwd when the GUI has a selected project."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-049 - Dashboard Current Project Config Hint

```yaml
plan_unit_id: W-049
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Dashboard run start passes current_project.path into backend config discovery so spawn_orchestrator_backend builds run config from the selected project rather than defaulting to cwd-only discovery."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
- W-048
- W-025
unblocks: []
acceptance_criteria:
- "W-049 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: dashboard_run_config_hint
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0077
preserved_exact_tokens:
- "Backend run does not use current project"
- "Dashboard"
- "spawn_orchestrator_backend"
- "ConfigManager::discover_with_hint(config_hint)"
- "current_project.path"
negative_constraints:
- "Backend run must not ignore current_project.path when a project is selected."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-050 - Conflict Worktree Persistence

```yaml
plan_unit_id: W-050
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Conflict worktree persistence is durable from the initial release: each unresolved merge conflict requires a typed worktree_conflict_state.v1:{project_id}:{worktree_id} row. Registration in the canonical redb family (SP-340 and storage-plan section 2.3.1) is an outstanding release prerequisite specified in section 7.4. There is no JSON state file (SP-339). Clear the row only on verified resolution or explicit discard. An in-memory HashSet<node_id> is a per-session projection of those rows and never the authority. The former in-memory-only initial release option is retired, and conflict cleanup is never conflated with normal worktree cleanup."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-009
- W-010
- W-033
unblocks: []
acceptance_criteria:
- "After a merge conflict on node N, restarting the app and re-running N does not remove or recreate N's worktree: the worktree_conflict_state.v1 row is read at startup or project open and reuse stays blocked until resolve or explicit discard deletes the row."
- "Clearing the in-memory projection (new session) without deleting the worktree_conflict_state.v1 row leaves the conflict visible and reuse blocked; ordinary worktree cleanup never deletes a worktree whose row exists."
- "A missing path or gitdir and an unavailable durable conflict lookup each leave reuse blocked until the owner verifies that no unresolved conflict remains."
- "W-050 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: conflict_worktree_persistence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0078
preserved_exact_tokens:
- "Merge conflicts"
- "conflict worktrees"
- "canonical redb family"
- "in-memory-only initial release"
negative_constraints:
- "Conflict worktrees must not be cleaned up as ordinary successful worktrees."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-051 - Git Binary And GitHub API Details

```yaml
plan_unit_id: W-051
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Git binary resolution uses find_tool_executable(\"git\") through resolve_git_executable(), while GitHub PR creation uses HTTPS API rather than GitHub CLI."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-023
- W-024
unblocks: []
acceptance_criteria:
- "W-051 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: git_binary_api_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0079
preserved_exact_tokens:
- "Binary resolution"
- "find_tool_executable(\"git\")"
- "resolve_git_executable()"
- "GitHub HTTPS API"
- "No GitHub CLI"
negative_constraints:
- "Do not duplicate git binary detection."
- "Do not require GitHub CLI for GitHub PR behavior."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-052 - Active Worktree Repopulation

```yaml
plan_unit_id: W-052
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "active_worktrees is repopulated from listed worktree paths by extracting node identity and inserting canonical entries only for worktrees whose section 2.7 worktree_exists check, with the recorded expected branch when known, returns exists_valid, rather than relying on stale in-memory state."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-008
unblocks: []
acceptance_criteria:
- "W-052 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Only a worktree whose worktree_exists check, given the node's recorded expected branch when one is known, returns exists_valid is inserted as a canonical entry, so a listed directory that exists on disk but fails that check is left out."
- "The repopulation does not rely on stale in-memory active_worktrees, so a restart rebuilds the map from the listed paths."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: active_worktree_repopulation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0080
preserved_exact_tokens:
- "active_worktrees repopulation"
- "extract_node_id(&path)"
- "active_worktrees.insert"
- "list_worktrees"
negative_constraints:
- "Do not rely solely on stale in-memory active_worktrees after restart."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-053 - Granularity BranchStrategy Decision

```yaml
plan_unit_id: W-053
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Branch granularity and BranchStrategy stay distinct: config.branching.granularity owns worktree/branch unit size, while MainOnly, Feature, and Release strategy controls are hidden or marked future unless implemented."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-026
- W-027
unblocks: []
acceptance_criteria:
- "W-053 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: branch_strategy_gui_decision
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0081
preserved_exact_tokens:
- "Granularity vs BranchStrategy"
- "config.branching.granularity"
- "BranchStrategy"
- "MainOnly"
- "Feature"
- "Release"
- "hide or mark future"
negative_constraints:
- "Do not expose BranchStrategy controls as active if they are not implemented."
- "Do not conflate branch strategy with branch granularity."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-054 - Git Worktree Integration Test Setup

```yaml
plan_unit_id: W-054
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Git/worktree integration tests use a temporary repository with git init and one commit, and can be marked or gated as integration-git."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-041
- W-042
- W-044
unblocks: []
acceptance_criteria:
- "W-054 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: git_integration_validation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0082
preserved_exact_tokens:
- "Integration test setup"
- "temp dir"
- "git init"
- "one commit"
- "integration-git"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-055 - Worktree Doctor Scope

```yaml
plan_unit_id: W-055
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Worktree Doctor checks use git worktree list --porcelain and detect_orphaned_worktrees() to scope orphan detection to the selected repository/worktree context."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-020
- W-023
- W-025
- W-048
unblocks: []
acceptance_criteria:
- "W-055 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: doctor_worktree_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0083
preserved_exact_tokens:
- "Worktree Doctor check"
- "git worktree list --porcelain"
- "detect_orphaned_worktrees()"
- "Doctor"
negative_constraints:
- "Doctor worktree checks must not infer orphaned worktrees without repository context."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-056 - Resolved Worktree Decisions

```yaml
plan_unit_id: W-056
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Resolved worktree decisions require durable conflict persistence as typed worktree_conflict_state.v1:{project_id}:{worktree_id} rows in the canonical redb family (SP-340), with the HashSet<node_id> active tracking of conflict worktrees kept only as a per-session projection rebuilt from those rows and never the authority (section 7.14 Worktree item 3, section 7.4), plus detached HEAD merge handling, recovery timing, and Windows-safe path behavior for worktree lifecycle implementation. Registering that key and value shape in Plans/storage_value_registry.json is an outstanding prerequisite (section 7.4) before the initial release enables the path."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-041
- W-050
- W-052
unblocks: []
acceptance_criteria:
- "W-056 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Conflict state persists as worktree_conflict_state.v1:{project_id}:{worktree_id} rows in the canonical redb family, so a restart can rebuild the conflict set from those rows."
- "The HashSet<node_id> active tracking of conflict worktrees is only a per-session projection rebuilt from those rows and is never the authority."
- "The key and value shape must be registered in Plans/storage_value_registry.json before the initial release enables that path, so the registry entry is a prerequisite."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: resolved_worktree_decisions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0085
preserved_exact_tokens:
- "Resolved decisions (implementation-ready)"
- "WorktreeManager"
- "HashSet<node_id>"
- "detached HEAD"
- "Windows path safety"
- "recovery timing"
negative_constraints:
- "Do not treat resolved worktree decisions as open product questions."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-057 - Resolved Git Decisions

```yaml
plan_unit_id: W-057
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Resolved Git decisions require DRY:FN:resolve_git_executable, no GitHub CLI, canonical branch naming, local Git operation logging, and PM commit formatting."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-023
- W-024
- W-026
- W-027
- W-028
- W-029
unblocks: []
acceptance_criteria:
- "W-057 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: resolved_git_decisions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0085
preserved_exact_tokens:
- "DRY:FN:resolve_git_executable"
- "No GitHub CLI"
- ".puppet-master/logs/git-actions.log"
- "CommitFormatter"
- "pm:"
- "branch naming"
negative_constraints:
- "Do not duplicate resolve_git_executable behavior."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-058 - Resolved Config Doctor Decisions

```yaml
plan_unit_id: W-058
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Resolved config and Doctor decisions bind Dashboard run config to app.rs::spawn_orchestrator_backend, current_project.path, run_all(hint: Option<&Path>), and the canonical branch granularity/strategy distinction."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-037
- W-049
- W-053
- W-055
unblocks: []
acceptance_criteria:
- "W-058 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: resolved_config_doctor_decisions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0085
preserved_exact_tokens:
- "app.rs::spawn_orchestrator_backend"
- "current_project.path"
- "run_all(hint: Option<&Path>)"
- "config.branching.granularity"
- "BranchStrategy"
negative_constraints:
- "Do not treat Dashboard project hint or Doctor hint wiring as optional once config wiring is implemented."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-059 - DRY Platform Git Subagent SSOT

```yaml
plan_unit_id: W-059
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Backend DRY compliance keeps platform_specs, subagent_registry, and git binary resolution as single sources of truth, with DRY tags for functions and data rather than duplicated backend logic."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-023
- W-026
unblocks: []
acceptance_criteria:
- "W-059 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: dry_backend_ssot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0086
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0087
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0088
preserved_exact_tokens:
- "DRY Method Compliance"
- "platform_specs"
- "subagent_registry"
- "DRY:DATA:subagent_registry"
- "DRY:FN:resolve_git_binary"
- "DRY:FN"
- "DRY:DATA"
negative_constraints:
- "Never duplicate git binary detection."
- "Do not duplicate platform or subagent registry data."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/DRY_Rules.md"
```

### W-060 - Widget Reuse GUI DRY Compliance

```yaml
plan_unit_id: W-060
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "GUI DRY compliance reuses cataloged widgets, shared helpers, and documented exceptions for Source Control and worktree interfaces instead of creating duplicate visual components."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-027
- W-031
- W-032
- W-033
- W-034
- W-035
- W-036
unblocks: []
acceptance_criteria:
- "W-060 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: dry_widget_reuse
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0087
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0088
preserved_exact_tokens:
- "DRY Requirements"
- "DRY and AGENTS.md conventions"
- "docs/gui-widget-catalog.md"
- "src/widgets/"
- "styled_button"
- "page_header"
- "DRY:WIDGET"
- "UI-DRY-EXCEPTION"
negative_constraints:
- "Do not create duplicate GUI widgets when a cataloged widget or helper exists."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Widget_System.md"
- "Plans/DRY_Rules.md"
```

### W-061 - Crew Coordination State

```yaml
plan_unit_id: W-061
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Git/worktree coordination uses the reconciled PM crew model: optional overlays, child runs, explicit shared crew state, crew-board messages, and canonical seglog/redb lineage rather than ad hoc memory side files."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-013
- W-015
- W-016
- W-019
unblocks: []
acceptance_criteria:
- "W-061 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Git and worktree coordination reads shared crew state and crew-board messages rather than an ad hoc memory side file."
- "Crew coordination lineage is canonical seglog/redb, so .puppet-master/memory/* is not the canonical crew coordination state."
- "active-agents.json is not canonical git/worktree coordination state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: crew_coordination_state
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0089
preserved_exact_tokens:
- "Crews and Subagent Communication Enhancements"
- "optional overlays"
- "child runs"
- "shared crew state"
- "crew-board messages"
- ".puppet-master/memory/*"
- "active-agents.json"
- "seglog/redb projections"
negative_constraints:
- ".puppet-master/memory/* is not canonical crew coordination state."
- "active-agents.json is not canonical git/worktree coordination state."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-memory-subsystem.md"
- "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FileSafe.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/orchestrator-subagent-integration.md"
- "Plans/storage-plan.md"
- "Plans/assistant-memory-subsystem.md"
- "Plans/Contracts_V0.md"
- "Plans/Prompt_Pipeline.md"
- "Plans/FileSafe.md"
```

### W-062 - Lifecycle Quality Canon

```yaml
plan_unit_id: W-062
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Git/worktree lifecycle and quality features align to child-run, crew, and blocked-state canon, preserving blocked_reason_code, ordered allowed_action_ids[], child lineage, worktree ownership, canonical event/storage structures, state reconstruction, and handoff reconstruction."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-061
- W-019
- W-033
unblocks: []
acceptance_criteria:
- "W-062 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A blocked child run keeps its blocked_reason_code and its ordered allowed_action_ids[], so its blocked state reads as the canon defines it."
- "Child lineage and worktree ownership are preserved, so a child run's worktree stays attributed to that child."
- "Handoff and state reconstruction read the canonical event and storage structures, so no separate active-agent lifecycle file carries them."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: lifecycle_quality_canon
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0090
preserved_exact_tokens:
- "Lifecycle and Quality Enhancements"
- "child-run"
- "crew"
- "blocked-state canon"
- "blocked_reason_code"
- "allowed_action_ids[]"
- "cleanup"
- "reroute"
- "retry"
- "handoff reconstruction"
negative_constraints:
- "Do not invent separate active-agent lifecycle files."
- "Quality and handoff metadata do not belong in memory-manager files."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md"
- "ContractRef: ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Prompt_Pipeline.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Contracts_V0.md"
- "Plans/storage-plan.md"
- "Plans/Permissions_System.md"
- "Plans/assistant-memory-subsystem.md"
- "Plans/orchestrator-subagent-integration.md"
- "Plans/Prompt_Pipeline.md"
```

### W-063 - Worktree Safe Points And Retry Visibility

```yaml
plan_unit_id: W-063
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Worktree-native safe points and retry visibility record scoped filesystem/Git state, avoid destructive reset behavior, expose retry posture, and provide acceptance criteria for safe-point creation/restoration and conflict-aware retry disclosure."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-013
- W-033
- W-062
unblocks: []
acceptance_criteria:
- "W-063 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "safe_point exact-restores the named worktree through FileSafe equality and never merges or substitutes another target."
- "historical_commit creates a distinct clean worktree at the exact full commit OID while leaving the source dirty state unchanged."
- "worktree_head performs zero SCM mutation and binds only when exact HEAD and FileSafe state digest match, with explicit dirty confirmation where required."
- "Baseline fixtures prove exact postconditions, refusal without substitution, and fenced recovery after interruption or third-party edits."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: worktree_safe_point_retry
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0092
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0093
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0094
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0095
preserved_exact_tokens:
- "Safe-Point and Retry Integration Addendum (2026-03-08)"
- "Worktree-native safe points"
- "Retry posture visibility"
- "no git reset --hard"
- "safe-point recovery"
- "retry posture"
negative_constraints:
- "Do not use git reset --hard as the recovery primitive for worktree safe points."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-064 - Worktree Recovery Required Rules

```yaml
plan_unit_id: W-064
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Safe point and worktree recovery alignment requires worktree-specific baselines, explicit recovery targets, and dirty/conflict blocking before mutation or recovery action proceeds."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-063
- W-012
- W-021
unblocks: []
acceptance_criteria:
- "W-064 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "A restore-required blocked worktree remains blocked_preserved and anchored until the storage/FileSafe release rule is satisfied."
- "restore_refused, restore_failed after verified rollback, and restore_recovery_required never expose the target worktree as runnable."
- "Missing/corrupt required snapshot state becomes recovery_unavailable without prune, alternate-baseline substitution, or silent resolution."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: worktree_recovery_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0096
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0097
preserved_exact_tokens:
- "Safe Point / Worktree Recovery Alignment Addendum (2026-03-09)"
- "Required rules"
- "worktree-specific baseline"
- "explicit target"
- "dirty/conflict blocking"
negative_constraints:
- "Recovery actions must not run without an explicit target worktree or safe-point context."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
```

### W-065 - Dirty Conflict Runtime Alignment

```yaml
plan_unit_id: W-065
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Runtime worktree conflict alignment treats the addendum as historical context, preserves worktree_conflict and dirty_worktree as canonical blocked reasons, uses ordered allowed actions and dirty/conflict state fields, and keeps cleanup distinct from conflict resolution."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-019
- W-033
- W-064
unblocks: []
acceptance_criteria:
- "W-065 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "worktree_conflict and dirty_worktree stay canonical blocked reasons, so a run blocked over a dirty worktree reads one of those codes."
- "The blocked record carries dirty_state and conflict_state beside its ordered allowed actions."
- "Cleanup stays distinct from conflict resolution, so clearing the underlying worktree issue does not fabricate a new failure class."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: dirty_conflict_runtime_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0098
preserved_exact_tokens:
- "Runtime Worktree Conflict Canonical Alignment (2026-03-09)"
- "historical context only"
- "worktree_conflict"
- "dirty_worktree"
- "blocked_reason_code"
- "blocked_reason_detail"
- "remediation_actions_allowed"
- "dirty_state"
- "conflict_state"
negative_constraints:
- "Do not fabricate a new failure class when clearing the underlying worktree issue."
- "Conflict and cleanup semantics must remain distinct."
preserved_contractrefs:
- "ContractRef: Plans/Orchestrator_Page.md#Source Control boundary"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Orchestrator_Page.md"
```

### W-066 - Package Lane Worktree Allocation Policy

```yaml
plan_unit_id: W-066
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Worktree allocation is package/lane based: Orchestrator owns the active run lane-pool truth while Source Control owns repo/worktree execution and inspection, and old run/tier/subtask allocation patterns are compatibility context until mapped to package lane pools."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-013
- W-015
- W-016
unblocks: []
acceptance_criteria:
- "W-066 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: lane_pool_allocation_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0099
preserved_exact_tokens:
- "Worktree Lane Allocation and Source Control Reconciliation"
- "package/lane based"
- "lane-pool truth"
- "old run/tier/subtask"
- "branch-per-run"
- "subtask-per-worktree"
- "package-based lane pools"
negative_constraints:
- "Do not treat old run/tier/subtask allocation as canonical ownership."
- "Do not replace per-package lane ceilings with flat provider-only limits."
preserved_contractrefs: []
compatibility_only_notes:
- "Old run/tier/subtask, branch-per-run, subtask-per-worktree, wizard-centric, /iteration-scoped, and /seam-aware SCM assumptions are compatibility context only."
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/orchestrator-subagent-integration.md"
- "Plans/Crosswalk.md"
```

### W-067 - Source Control Lane Worktree Ownership UX

```yaml
plan_unit_id: W-067
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Source Control remains the primary operational surface for worktree inventory and actions while exposing package/lane ownership, lifecycle state, blocked/recovery state, and action ownership for open, compare, diff, history, recover, archive, prune, and remove."
gui_related: true
gui_classification_reason: "This unit defines user-visible Source Control, Git/worktree GUI, configuration, checklist, or runtime disclosure behavior."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-014
- W-031
- W-032
- W-033
- W-035
- W-036
- W-066
unblocks: []
acceptance_criteria:
- "W-067 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Source Control remains the primary surface where a worktree row shows the package and lane that own it."
- "Each worktree row exposes its lifecycle state and its blocked or recovery state."
- "The row names the owner of each action for open, compare, diff, history, recover, archive, prune and remove."
- "Source Control does not hide a known package or lane ownership on a worktree row."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_control_lane_worktree_owner_surface
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0099
preserved_exact_tokens:
- "Source Control"
- "Feature Seam"
- "Work Package"
- "Lane"
- "Worktree"
- "open"
- "compare"
- "diff"
- "history/graph"
- "recover"
- "archive"
- "prune"
- "remove"
negative_constraints:
- "Source Control must not hide known package/lane ownership for worktree rows."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Orchestrator_Page.md"
- "Plans/FinalGUISpec.md"
```

### W-068 - Compatibility And Route Identity Guardrails

```yaml
plan_unit_id: W-068
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Tier-era ownership keys and route-detail fields remain compatibility hazards: tier_id must not propagate as canonical worktree identity, and cross-surface openings must not pollute base route identity with line, range, wizard_step, shell-tab, or panel-subview detail."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-066
- W-067
unblocks: []
acceptance_criteria:
- "W-068 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: compat_route_identity_guardrails
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0099
preserved_exact_tokens:
- "tier_id"
- "tier_type"
- "worker_provider"
- "GraphNode"
- "GraphNodeUI"
- "base route identity"
- "line"
- "range"
- "wizard_step"
- "shell-tab"
- "panel-subview"
negative_constraints:
- "tier_id must not propagate as the canonical ownership key."
- "Cross-surface openings must not pollute base route identity."
preserved_contractrefs: []
compatibility_only_notes:
- "Tier-era low-level ownership examples are compatibility inputs until migrated to lane, node, attempt, runtime-lineage, and worktree identity."
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Orchestrator_Page.md"
- "Plans/Crosswalk.md"
```

### W-069 - Cross-Lane Reuse Cleanup Scale Policy

```yaml
plan_unit_id: W-069
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "Cross-lane reuse requires contamination checks, contamination-triggered shrink, per-package lane ceilings, lane-named worktrees, preview-heavy archive/remove operations, split Orchestrator versus Source Control action ownership, and package/lane policy as the scale owner."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, storage, governance, command, or implementation policy rather than visual presentation."
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- W-002
- W-015
- W-033
- W-063
- W-066
unblocks: []
acceptance_criteria:
- "W-069 remains addressable as a fine-grained Worktree/Git PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Cross-lane reuse requires contamination checks, so a worktree that fails one is not reused across lanes."
- "Contamination-triggered shrink can reduce a package's lane pool, and per-package lane ceilings rather than provider-only limits cap the lanes that package holds."
- "Bulk archive and remove stay preview-heavy with split Orchestrator and Source Control action ownership, so neither becomes a one-button destructive action."
- "Package and lane policy is the scale owner for lane-named worktrees and reuse."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_git_drift
reasoning_tier: standard
context_scope: worktree_git_batch_203
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: cross_lane_cleanup_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0099
preserved_exact_tokens:
- "cross-lane reuse"
- "safe-point restore"
- "contamination-triggered"
- "provider-only"
- "per-package"
- "lane-named"
- "Bulk /archive/remove"
- "preview-heavy"
- "package/lane policy"
negative_constraints:
- "Cross-lane reuse is not a best-effort cleanup path."
- "Bulk archive/remove operations must not become one-button destructive worktree actions."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/WorktreeGitImprovement.md"
- "Plans/Orchestrator_Page.md"
- "Plans/Crosswalk.md"
```

### W-001 - Worktree Git Source-Preserving Bridge Retired

```yaml
plan_unit_id: W-001
unit_type: generated_artifact_residual
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: "W-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 204 because WorktreeGitImprovement-S0100 through S0103 are generated standardization tail material: Owner / Consumer Map, PlanUnits heading, former generated W-001 bridge, and Migration Coverage. WorktreeGitImprovement-S0001 through S0099 are covered by W-002 through W-069 or explicit structural/reference dispositions. W-001 no longer carries source_preserving_planunit compile mode and must not own product coverage."
gui_related: false
gui_classification_reason: "The retired bridge is generated migration lineage rather than implementation-facing GUI behavior, even though its retired source lineage preserved earlier GUI-related Worktree/Git product tokens."
split_recommended: false
depends_on:
- W-002
- W-003
- W-004
- W-005
- W-006
- W-007
- W-008
- W-009
- W-010
- W-011
- W-012
- W-013
- W-014
- W-015
- W-016
- W-017
- W-018
- W-019
- W-020
- W-021
- W-022
- W-023
- W-024
- W-025
- W-026
- W-027
- W-028
- W-029
- W-030
- W-031
- W-032
- W-033
- W-034
- W-035
- W-036
- W-037
- W-038
- W-039
- W-040
- W-041
- W-042
- W-043
- W-044
- W-045
- W-046
- W-047
- W-048
- W-049
- W-050
- W-051
- W-052
- W-053
- W-054
- W-055
- W-056
- W-057
- W-058
- W-059
- W-060
- W-061
- W-062
- W-063
- W-064
- W-065
- W-066
- W-067
- W-068
- W-069
unblocks: []
acceptance_criteria:
- WorktreeGitImprovement-S0001 through S0099 remain mapped to fine-grained Worktree/Git PlanUnits or structural/reference dispositions rather than W-001.
- WorktreeGitImprovement-S0100 through S0103 are generated standardization tail material or retired bridge lineage, not product implementation coverage.
- W-001 no longer uses source_preserving_planunit mode and creates no WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: worktree_git_generated_tail_batch_204
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0100
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0101
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0102
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:WorktreeGitImprovement-S0103
preserved_exact_tokens:
- "source_preserving_planunit"
- "Worktree & Git Improvement -- Implementation Plan"
- "WorktreeGitImprovement-S0100"
- "WorktreeGitImprovement-S0103"
- "Migration Coverage"
- "PlanUnits"
- "Owner / Consumer Map"
negative_constraints:
- "W-001 must not provide product implementation coverage for WorktreeGitImprovement-S0001 through S0103 after Phase 2B batch 204."
- "W-001 must not override W-002 through W-069 or later fine-grained Worktree/Git PlanUnits."
- "W-001 must not use source_preserving_planunit mode after Phase 2B batch 204."
- "Do not rely on one coarse source_preserving_planunit as the final implementation standard for WorktreeGitImprovement.md."
preserved_contractrefs:
- "ContractRef lineage remains preserved in span_map and coverage_map; malformed trailing apostrophes from the generated W-001 bridge are lineage only and are not promoted as active ContractRefs."
compatibility_only_notes:
- The retired bridge is compatibility lineage for generated Owner / Consumer Map, generated PlanUnits, former W-001 bridge, and Migration Coverage tail spans only.
stale_retired_dispositions:
- Former generated source-preserving bridge material is retired as migration lineage only.
owner_hints:
- Plans/WorktreeGitImprovement.md
```
## Migration Coverage

Original hash: `331b85403ae824bae9bb418141c74b3c4859d018a7f2cb4a84415a5cd2077400`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

The initial source-preserving standardization preserved `WorktreeGitImprovement-S0001` through `WorktreeGitImprovement-S0099` in place under `W-001`. Phase 2B batch 202 superseded that coarse mapping for `WorktreeGitImprovement-S0001` through `WorktreeGitImprovement-S0058` with fine-grained PlanUnits `W-002` through `W-036`.

Phase 2B batch 203 atomized `WorktreeGitImprovement-S0059` through `WorktreeGitImprovement-S0099` into fine-grained PlanUnits `W-037` through `W-069`, structurally dispositioned the retained reference span `WorktreeGitImprovement-S0091`, and split mixed GUI/backend spans where safe. `W-001` is narrowed to residual generated-tail source-preserving coverage for `WorktreeGitImprovement-S0100` through `WorktreeGitImprovement-S0103` only and must not override the fine-grained units. Batch 203 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

Phase 2B batch 204 structurally dispositioned generated tail spans `WorktreeGitImprovement-S0100` through `WorktreeGitImprovement-S0103`: Owner / Consumer Map, PlanUnits heading, the former generated `W-001` bridge, and Migration Coverage. `W-001` is retired to migration-lineage-only compatibility disposition with `node_compile_hint.mode: source_preserving_bridge_retired`; `Plans/WorktreeGitImprovement.md` no longer has active `source_preserving_planunit` coverage. Batch 204 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

## Ledger Compile Addendum - pldg-20260614-001

### W-070 - Worktree Allocation And Lane Cleanup Header Recovery

```yaml
plan_unit_id: W-070
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  WorktreeGitImprovement owns worktree allocation, lane/worktree binding, contamination quarantine, safe-point recovery, restore-before-reuse,
  and lane cleanup semantics. Empty worktree allocation and lane-cleanup stubs hydrate from WorktreeGit, Executor, storage, Crosswalk, and
  orchestrator-subagent owner split; they do not revive branch-per-tier or tier-keyed worktree allocation as live canon.
gui_related: true
gui_classification_reason: Source Control and worktree state are user-visible surfaces, and this unit governs their visible allocation/recovery semantics.
depends_on: [W-001]
unblocks: []
acceptance_criteria:
  - Worktree allocation defaults to package/lane ownership with seam exceptions documented by policy.
  - Contaminated worktrees quarantine until recovery clears the blocker.
  - branch-per-tier wording remains compatibility-only.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual worktree owner-section review
risk_class: worktree_allocation_drift
reasoning_tier: standard
context_scope: worktree_allocation_cleanup
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/storage-plan.md, Plans/Executor_Protocol.md, Plans/orchestrator-subagent-integration.md]
node_compile_hint: {mode: worktree_owner_section_recovery, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0069
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0073
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0074
preserved_exact_tokens: ["worktree allocation strategy", "lane-cleanup lineage", "package-based lane pools", "branch-per-tier", "contamination quarantine", "restore-before-reuse"]
negative_constraints:
  - Do not revive branch-per-tier as live worktree allocation canon.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Executor_Protocol.md, Plans/orchestrator-subagent-integration.md, Plans/storage-plan.md]
```

## Ledger Compile Addendum - pldg-20260616-002

### W-071 - Worktree Lease And Write Surface UX

```yaml
plan_unit_id: W-071
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Source Control and Worktrees must surface WorkNode write-surface policy through worktree leases, isolated writes, parent merge, blocked write reasons, and write-mode labels. Supported labels include read_only, proposal_only, patch_only, isolated_worktree, leased_writer, and parent_writer. Subagents must not mutate overlapping live surfaces concurrently, and every write-capable action must preserve worktree_id, owner lane, and lease or blocker evidence.
gui_related: true
gui_classification_reason: Source Control, Worktrees, blocked write reasons, and lease labels are user-visible worktree/source-control UI.
depends_on:
  - W-070
  - PS-115
unblocks: []
acceptance_criteria:
  - Source Control displays WorkNode write-surface policy and lease state.
  - Worktree leases preserve worktree_id, owner lane, and blocker evidence.
  - read_only, proposal_only, patch_only, isolated_worktree, leased_writer, and parent_writer labels are available to visible source-control surfaces.
  - Overlapping live writes by subagents are blocked or serialized through explicit parent merge policy.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Source Control lease review
risk_class: overlapping_write_surface_drift
reasoning_tier: high
context_scope: goalrun_worktree_leases
implementation_surfaces:
  - Plans/WorktreeGitImprovement.md
  - Plans/Permissions_System.md
  - Plans/storage-plan.md
  - Plans/orchestrator-subagent-integration.md
node_compile_hint:
  mode: goalrun_worktree_lease_ui
  create_worknodes: false
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0025
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0036
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0037
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0066
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0072
preserved_exact_tokens:
  - "Source Control"
  - "Worktrees"
  - "worktree leases"
  - "isolated writes"
  - "parent merge"
  - "write-surface"
  - "blocked write reasons"
  - "read_only"
  - "proposal_only"
  - "patch_only"
  - "isolated_worktree"
  - "leased_writer"
  - "parent_writer"
negative_constraints:
  - Do not mutate repositories outside write-surface and worktree policy.
  - Do not allow overlapping live writes without explicit lease or parent merge authority.
owner_hints:
  - Plans/WorktreeGitImprovement.md
  - Plans/Permissions_System.md
  - Plans/storage-plan.md
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### W-072 - Plans-To-Code Worktree Allocation And Source-Control Truth

```yaml
plan_unit_id: W-072
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Mutation-capable WorkNode attempts must run in a known repo/worktree context. Parallel WorkNodes
  require isolated worktrees or explicit clean allocation, and dirty, conflicted, contaminated,
  blocked-preserved, or lineage-mismatched worktrees cannot be reused silently. Worktree allocation
  records preserve repo_id, worktree_id, worktree_path, baseline_commit_oid, branch/head state,
  head_commit_oid, changed_files, conflict_refs, owner lane, lease state, dirty_state_policy,
  conflict_policy, merge_policy, github_policy, rollback_available, rollback_ref, and
  restore_command_or_action. Local source-control/worktree state remains execution truth; GitHub is an
  optional promotion/output layer when configured. This is the source-control execution contract for
  worktree allocation; a dirty worktree or merge conflict blocks silent reuse, and GitHub optional
  promotion cannot replace local source-control truth. This WorkNode requirement remains
  Project-bound. Ordinary app chat/Goal/Crew/Assistant Plan/task attempts instead use T-187/SIR app
  execution identity and admitted directories; no Project or WorkNode is fabricated for their cwd.
gui_related: true
gui_classification_reason: Worktree allocation, Source Control status, lease state, conflicts, and blocked-preserved states are user-visible source-control UI surfaces.
depends_on: [W-071]
unblocks: [OP-024, EP-100, RAP-029]
acceptance_criteria:
  - Mutation-capable WorkNodes preserve repo and worktree identity before execution.
  - Parallel writes use isolated worktrees or explicit clean allocation.
  - Dirty, conflicted, contaminated, blocked-preserved, and lineage-mismatched worktrees block silent reuse.
  - Exact baseline targeting distinguishes safe-point restore, historical clean isolation at an immutable OID, and no-mutation binding to a verified live worktree digest.
  - Dirty source state is preserved unless the explicitly selected safe-point manifest owns its replacement; no command silently stashes, commits, resets, cleans, or discards it.
  - Local worktree state remains source-control truth even when GitHub promotion is configured.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future source-control preflight validation
risk_class: unsafe_worktree_reuse
reasoning_tier: high
context_scope: plans_to_code_worktrees
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/Executor_Protocol.md, Plans/FileSafe.md, Plans/GitHub_Integration.md]
node_compile_hint: {mode: worktree_allocation_source_control_truth, create_worknodes: false}
source_lineage:
- pldg-20260617-001-plans-to-code-handoff:atom-0035
- pldg-20260617-001-plans-to-code-handoff:atom-0036
- pldg-20260617-001-plans-to-code-handoff:atom-0038
- pldg-20260617-001-plans-to-code-handoff:dec-0015
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N6/N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
  - "worktree_id"
  - "isolated worktree"
  - "dirty worktree"
  - "merge conflict"
  - "changed_files"
  - "conflict_refs"
  - "rollback_ref"
  - "blocked-preserved"
  - "local source-control truth"
negative_constraints:
  - Do not reuse unsafe worktrees silently.
  - Do not require GitHub for local-only project completion.
owner_hints:
  - Plans/WorktreeGitImprovement.md
  - Plans/Executor_Protocol.md
  - Plans/FileSafe.md
```

ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/FileSafe.md, ContractName:Plans/GitHub_Integration.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### W-073 - Planning Greenfield, Worktree Boundary, And Source-Control Receipts

```yaml
plan_unit_id: W-073
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: After the user selects or provides a project, Planning Wizard may automatically inspect
  local or remote paths, repository presence, current branch, remotes, status, file tree, package managers,
  frameworks, configuration, architecture signals, and test commands without mutation. Clone, fork, repository
  creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR
  creation, stash, discard, reset, and protected-branch operations require the applicable permission policy
  and durable receipts. Planning Wizard records repository context and may perform explicitly authorized
  project setup, but implementation worktree allocation, mutation preparation, and execution safe points
  belong to Executor provisioning after Plan Compile. For greenfield work, Planning Wizard can create
  a directory, initialize Git, select an initial branch, create an empty or baseline initialization commit,
  and optionally connect or create a GitHub repository when explicitly authorized. Existing uncommitted
  user changes are preserved and inventoried; Puppet Master must not silently commit, stash, discard,
  reset, overwrite, or mingle with them and must create evidence-backed isolation or block unsafe mutation.
  Contribution PR mode records upstream and fork identities, base and head branches, contribution policy,
  compatibility expectations, required checks, commit policy, and optional PR delivery without conflating
  those with implementation truth. Testing-tool installation and configuration writes use FileSafe/source-control
  safe points, bounded write surfaces, receipts, revalidation, and rollback so discovery cannot damage
  the user's project or environment. Project-owned Starter file sets and Saved setups remain different
  sources; manager copying is only owner subtransactions. FGI-024 contribution uses exact original/fork
  and head/base bindings, the captured original fetched revision, chosen native fork workspace and explicit
  reconciliation strategy. Separate branch/change is the default; direct main is an explicit alternative
  under normal protection. The selected owner route remains cmd.source_control.remote.sync through handlers::source_control::remote_sync
  and catalog.source_control_remote_sync. Plans/source_control_contracts.schema.json selects source_control_command_request_v2/source_control_command_result_v2
  and the closed remote_operation_target_v2 union. kind=remote_effect retains its exact historical v1
  target; kind=local_reconcile_only uses remote_sync_local_reconcile_target_v2 with the captured original/fork/head/base
  repositories, fetched original revision and fetch receipt, exact native fork workspace/revision, resolved
  reconciliation_strategy policy/ref/hash, current preview, permission/FileSafe/Stop and writer generations.
  Require push_targets=[] and publish_performed=false; publication remains a separately admitted cmd.source_control.remote.publish
  action. Refuse stale identities, unsupported strategy/backend or absent source/native proof. No magic
  fork-sync command, path/focus/remote-name inference, synthetic app Project or Git fallback from unavailable
  JJ is admitted.
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual
  presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger
  as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future
  audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts,
  or production build tasks are created by this compile.
- "A Planning Wizard inspection of the selected repository's branch, remotes, status and test commands leaves it unchanged. If the user subsequently authorizes a setup that initializes Git, that mutation requires the applicable permission policy and a durable receipt."
- "Planning Wizard records existing uncommitted changes and preserves them through project setup without silently committing, stashing, discarding, resetting or overwriting them. When a proposed setup write would mingle with uncommitted user changes, Puppet Master routes it to evidence-backed isolation or blocks the unsafe mutation before writing."
- "For a testing-tool configuration write, the bounded write has a receipt and the written result is revalidated. In a separate run where that write fails after changing a file, its FileSafe/source-control safe point supports rolling back that change."
- "An admitted Git local_reconcile_only operation carries push_targets=[] and reports publish_performed=false, with fork publication requiring separate admission to cmd.source_control.remote.publish. If the writer lease changes after preview and before dispatch, the stale reconciliation is refused before the fork workspace changes."
- "Selecting a Project in the Planning Wizard does not implicitly allocate implementation worktrees or create execution safe points. Those operations belong to Executor provisioning after Plan Compile."
- "An authorized baseline commit in a new repository leaves managed plan files out under W-096, compared with the empty tree. The files stay on disk and the ordinary project files are committed."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/WorktreeGitImprovement.md
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/GitHub_Integration.md
- Plans/Executor_Protocol.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0067
- pldg-20260618-001-prd-planning-wizard:atom-0070
- pldg-20260618-001-prd-planning-wizard:atom-0071
- pldg-20260618-001-prd-planning-wizard:atom-0072
- pldg-20260618-001-prd-planning-wizard:atom-0074
- pldg-20260618-001-prd-planning-wizard:atom-0076
- pldg-20260618-001-prd-planning-wizard:atom-0088
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; E-B01; P2/P3/P6; S8–S11; N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
- projects-refresh-20261030/pass2/plans-edit-requests/Fb-requests.md#Fb-E01
source_atom_ids:
- atom-0067
- atom-0070
- atom-0071
- atom-0072
- atom-0074
- atom-0076
- atom-0088
decision_refs:
- dec-0014
- dec-0015
- dec-0017
correction_refs: []
preserved_exact_tokens:
- read-only project discovery
- git status
- current branch
- authority
- receipt
- git init
- push
- PR creation
- Executor provisioning
- implementation worktree
- greenfield
- baseline initialization commit
- dirty repository
- uncommitted user changes
- upstream
- fork
- base branch
- head branch
- PR
- safe point
- rollback
negative_constraints:
- Do not create implementation worktrees or execution safe points as an implicit Planning Wizard side
  effect.
- Never silently commit, stash, discard, reset, or overwrite user changes.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/WorktreeGitImprovement.md
- Plans/Permissions_System.md
- Plans/GitHub_Integration.md
- Plans/Executor_Protocol.md
- Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096

## Ledger Compile Addendum - pldg-20260622-001-fff

### W-074 - Discovery Remote Worktree Authority And No Local Substitution

```yaml
plan_unit_id: W-074
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  WorktreeGitImprovement owns the repo, branch, worktree, SSH root, and remote project authority boundary consumed by DiscoveryService. Discovery keeps local worktrees, branches, SSH roots, requested_remote_identity, effective_remote_identity, host/root/repo/branch/worktree refs, and cache provenance separate. SSH discovery must pass for a project with no local checkout and must never substitute download-edit-upload authority or an unrelated local path for authorized remote identity/path verification.
  Storage, FileSafe, and permission consumers use this authority boundary; cache, policy, and redaction references here are cross-owner interface references, not prerequisites for defining remote worktree authority.
gui_related: false
gui_classification_reason: This is repository/worktree/remote authority, not visual presentation.
depends_on: [W-017, W-072, W-073]
unblocks: [ATS-011, GI-033]
acceptance_criteria:
  - Discovery receipts distinguish requested and effective local/remote identity.
  - Branch/worktree switches cannot reuse stale wrong-branch discovery indexes as fresh truth.
  - Exact verification cannot use unrelated local paths for remote or SSH-selected results.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: remote_worktree_authority_drift
reasoning_tier: high
context_scope: repo_worktree_remote_identity
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future DiscoveryService remote identity resolver]
node_compile_hint: {mode: worktree_remote_authority, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0054
  - pldg-20260622-001-fff:atom-0061
  - pldg-20260622-001-fff:atom-0069
  - pldg-20260622-001-fff:atom-0070
  - pldg-20260622-001-fff:atom-0079
  - pldg-20260622-001-fff:atom-0085
  - pldg-20260622-001-fff:atom-0091
  - pldg-20260622-001-fff:state/doc_impact_matrix.json#DIM-005
source_atom_ids: [atom-0054, atom-0061, atom-0069, atom-0070, atom-0079, atom-0085, atom-0091]
preserved_exact_tokens: ["SSH roots", "requested_remote_identity", "effective_remote_identity", "no local checkout", "no download-edit-upload authority", "no silent local fallback", "branch/worktree ref"]
negative_constraints:
  - Do not collapse remote and local identities.
  - Do not verify SSH discovery results against unrelated local checkouts.
  - Do not make discovery imply implementation worktree creation or execution safe points.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/storage-plan.md, Plans/FileSafe.md, Plans/Permissions_System.md]
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime worktree rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-b3fbf73ded6ce2be14dd9c88`: `worktree_exists` validity checks path existence, `.git` link or gitdir validity, `git rev-parse --is-inside-work-tree`, expected repo id, expected branch/ref when supplied, and permission policy. Result states are `exists_valid`, `missing`, `gitdir_missing`, `wrong_repo`, `wrong_branch`, `permission_denied`, and `unknown_error`.
- Repairs `sfk-be3c6367e06fceee5d56722a`: conflict-worktree persistence uses `worktree_conflict_state.v1:{project_id}:{worktree_id}`. In-memory hints and branch-name derivations are projections only.
- Repairs `sfk-6bbb00970054c395801c3aab`: Source Control graph, AI commit batching, and conflict assistant commands are enabled only when repo identity is valid, worktree status is fresh, no protected-branch mutation is pending, and permission snapshot allows the requested command. Disabled reason codes are `repo_missing`, `status_stale`, `protected_branch`, `permission_denied`, and `operation_in_progress`.

### Source Control graph and AI commit batching payloads and failure results (2026-11-25)

This section and the Conflict Assistant contract below complete `sfk-6bbb00970054c395801c3aab` for section 4.1. The activation rule and disabled reason codes above apply. Field types: `identity_id` and `timestamp` are the `Plans/source_control_contracts.schema.json` `$defs` of those names; `full_oid` is a full 40- or 64-hex commit object id; `repo_relative_path` is a forward-slash path under the repo root with no `..` segment. The registered underscore aliases `cmd.source_control.graph_focus`, `cmd.source_control.graph_filter` and `cmd.source_control.suggest_commit_groups` normalize respectively to `cmd.source_control.graph.focus`, `cmd.source_control.graph.filter` and `cmd.source_control.suggest_commit_batches` before payload validation and idempotency evaluation. Each uses its canonical handler, state projection, result id and receipt. Preserve the invoked alias in dispatch provenance. The catalog's `cmd.source_control.graph.focus/filter/layout` is shorthand for the command family.

**Wire contract.** These tables are the plain-language view of the strict schemas that `Plans/Wiring_Matrix.production.json` (rows `catalog.source_control_graph_focus_canonical`, `catalog.source_control_graph_filter_canonical`, `catalog.source_control_graph_layout`, `catalog.source_control_suggest_commit_batches`, `catalog.source_control_accept_commit_group` and their alias rows) and `Plans/projects_refresh_command_bindings.json` bind to these commands; where the two differ, the schema wins.
- Request: `Plans/source_control_contracts.schema.json#/$defs/source_control_command_request_v2` selects the exact canonical branch for each graph and batching command: `source_graph_focus_request_v2`, `source_graph_filter_request_v2`, `source_graph_layout_request_v2`, `commit_batch_suggest_request_v2` or `commit_batch_accept_request_v2`. Each branch is `additionalProperties: false` and carries `schema_id: "pm.source_control.command_request.v2"`, `schema_version: "2.0.0"`, `command_id` (the canonical id), the payload fields in the tables below, `idempotency_key` and `return_context_ref`. These five ids use the direct v2 branches. A request that fails the schema is refused at dispatch with the wiring row's `UICommandError` and produces no result; the `payload_invalid` failure code below covers owner checks the schema cannot express.
- Result: `Plans/source_control_contracts.schema.json#/$defs/source_control_command_result_v2` with `command_id` (canonical), `operation_id`, `status`, `owner_result_ref`, `inspection: null`, `local_config_before_sha256: null`, `local_config_after_sha256: null`, `native_result_evidence` (null except where accept records Git stage evidence), `network_effect_performed: false` and `return_context_ref`. The `outcome`, `failure_code` and per-command fields in the tables below are the owner result `source_view_command_owner_result_v1` (same schema file) that `owner_result_ref` names; batches are `commit_batch_v1`.
- `status` mapping: every success outcome (`focused`, `applied`, `suggested`, `no_changes`, `staged_for_review`) is `succeeded`. Failures with `repo_identity_invalid`, `projection_stale`, `status_stale`, `permission_denied` or `stage_selection_mismatch` are `blocked`. `backend_unsupported` is `unsupported`, `stage_effect_unknown` is `unknown`, and other failures map to `failed`.
- Effect: each dispatch records its `<command id>.dispatch_receipt` no-persist receipt, and `expected_event_types` stays `[]`.

**Graph commands.** They change Project view state only, never repository state, refs, the index or files.

| Command | Payload (all fields required unless marked `?`) | Result on success |
|---|---|---|
| `cmd.source_control.graph.focus` | `project_id: identity_id`, `repo_id: identity_id`, `target_kind: "branch" \| "commit" \| "worktree" \| "run"`, `target_ref: string` (branch name, `full_oid`, `worktree_id` or `run_id`, matching `target_kind`), `projection_id?: identity_id` | `outcome: "focused"`, `projection_id: identity_id`, `node_ref: string` (the `source_graph_projection` node now selected) |
| `cmd.source_control.graph.filter` | `project_id`, `repo_id`, `branches?: string[]` (at most 64), `worktree_ids?: identity_id[]` (at most 64), `worktree_overlay: boolean`, `ownership: "any" \| "run_owned" \| "user_owned"`, `status?: ("ahead" \| "behind" \| "diverged" \| "conflicted")[]` | `outcome: "applied"`, `projection_id`, `returned_count: integer >= 0` |
| `cmd.source_control.graph.layout` | `project_id`, `repo_id`, `density: "compact" \| "expanded"` | `outcome: "applied"` |

Graph failure results are `outcome: "failed"` with one `failure_code` from this closed set:

| `failure_code` | When | Retry | How it settles |
|---|---|---|---|
| `payload_invalid` | payload fails the shape above | none | prior focus, filter and layout unchanged |
| `repo_identity_invalid` | `repo_id` does not resolve to the current durable repo identity | none | unchanged; the `repo_missing` disabled reason is shown |
| `target_not_found` | focus target absent from the repo or the current projection | none | prior focus kept; inline reason names the target |
| `projection_stale` | `source_graph_projection.currentness.state` is `stale` or past `expires_at_utc` | one automatic projection refresh, then one retry | if still stale: unchanged, stale banner with a Refresh action |
| `graph_parse_failed` | the repo graph cannot be parsed | none | graph surface degrades to branch list and history (section 4.1 disabled fallback) |

Filter and layout write Project view state only on `applied`; a failed command writes nothing.

**AI commit batching.** Suggestions are advisory and never stage, commit or change the index.

**Unborn HEAD.** Both batching commands require `head_commit_present`: `HEAD` resolves to a commit. While `HEAD` is unborn (a new repository, or an orphan branch, before its first commit) Suggest and Accept are shown disabled with reason `head_unborn`, which this section adds to the disabled reason codes above for these two commands only, and no request is dispatched. `expected_head_oid` stays a required `full_oid` with no null form, because the Accept stage steps bind `expected_git_state.head_oid` in `Plans/git_adapter_command_contracts.schema.json`, which also requires a commit OID. A request that reaches the owner after `HEAD` became unborn fails `status_stale` and changes nothing. The graph commands and the `changes.staged` compare of an unborn repository (`Plans/GitHub_Integration.md`, compare operands) are not affected.

| Command | Payload | Result on success |
|---|---|---|
| `cmd.source_control.suggest_commit_batches` | `project_id`, `repo_id`, `worktree_id: identity_id`, `scope: "staged" \| "unstaged" \| "both"`, `expected_head_oid: full_oid`, `status_generation: integer >= 0`, `max_batches?: integer 1..20` (default 8). Aggressiveness, tone and cross-directory grouping come from the Settings ladder (section 4.1), not the payload. | `outcome: "suggested"` with `suggestion_set_id: identity_id`, `created_at: timestamp`, `batches: [{ batch_id: identity_id, paths: repo_relative_path[]` (whole files), `hunk_selections: [{ path: repo_relative_path, hunk_ids: string[]` (at least 1) `}]`, `draft_message: string`, `rationale: string }]` (1 to `max_batches`; each batch has at least one entry in `paths` or `hunk_selections`; a path appears once per batch and in no other batch); or `outcome: "no_changes"` with an empty `batches` when the scope has no changes |
| `cmd.source_control.accept_commit_group` | `project_id`, `repo_id`, `worktree_id`, `suggestion_set_id`, `batch_id`, `expected_head_oid: full_oid`, `status_generation: integer >= 0`, `include_untracked?: boolean` (required when the selected batch contains whole-file paths) | `outcome: "staged_for_review"` verifies the exact reviewed selection in the index, preserves staging outside it, fills the commit box with its `draft_message`, and leaves commit to a separate action. `stage_result_refs` holds one ref per actual stage step. A verified `staged`-scope batch already in the index returns `staging_disposition: "already_staged"` and empty `stage_result_refs`. Accept is Git-only and returns `backend_unsupported` on Jujutsu |

The owner retains the Suggest scope and the exact reviewed diff operands in the suggestion-set snapshot. Under FileSafe, the matching writer lease and currentness guards, verify the entire batch before any stage dispatch. For `staged` scope, verify each selected whole-file entry or hunk against the reviewed `HEAD <-> index` diff and keep the index as-is, including when the same path has extra unstaged edits. Dispatch neither whole-file nor hunk staging in that case. Verify that the current index still contains the exact selection before setting the draft message.

For `unstaged` or `both`, prove that each planned stage step applies only its reviewed selection and retains unrelated staged content. Check the Git index entry each whole-file operation would produce, including content, mode or deletion, and resolve each hunk against the exact current index-to-worktree diff. Recheck the operands at the effect boundary. If preflight cannot guarantee that exact effect, fail `stage_selection_mismatch` before dispatching any stage step. If a recheck detects a change after an earlier step, stop and apply the rollback and reconciliation rules below. Stage the whole-file `paths[]` in one `cmd.git.stage` request and dispatch one `cmd.git.stage_hunks { path, hunk_ids }` per hunk-selection entry. Whole-file paths stay on the whole-file command (UCC-167).

For the whole-file stage step, resolve `status_selection_ref` to the status snapshot and exact whole-file paths of the selected suggestion set and batch. Under the same Git `repo_id` and `workspace_id`, bind the snapshot's expected workspace revision (`expected_git_state`), currentness and the matching writer lease. Set `whole_file_only=true`, carry the caller's explicit `include_untracked` decision from this Accept request and declare exactly the untracked subset of the batch's `paths[]` as `untracked_paths_declared`. When a whole-file batch lacks a decision or includes untracked files that the decision disallows, stop before any stage step with `permission_denied`. These admission checks also apply when accepting an already indexed whole-file selection. Refuse stale status, revision or currentness and mismatched lease authority before any stage step. Apply the Source Control owner's whole-file checks under `Plans/Source_Control_System.md#section=Git Adapter Command Contracts - 2026-09-27 (ACT011/014/015/018/019/020/021)`.

A suggestion set lives in Project view state until accepted, discarded, or superseded by a new set or by a status change (new `HEAD` or `status_generation`), which marks it stale. An unresolved stage effect fences the exact set and batch from reuse, as described below. Batching failure results are `outcome: "failed"` with one `failure_code` from this closed set:

| `failure_code` | Commands | When | Retry | How it settles |
|---|---|---|---|---|
| `payload_invalid` | both | payload fails the shape above | none | nothing changes |
| `status_stale` | both | `HEAD` differs from `expected_head_oid` or is unborn, `status_generation` is not current, or Accept's stage selection, expected revision or currentness no longer matches | none automatic; the user refreshes status and runs again | nothing changes; an earlier suggestion set is shown as stale |
| `permission_denied` | both | permission snapshot refuses the command, or Accept lacks valid writer-lease or untracked-file admission for the exact batch | none | nothing changes; disabled reason `permission_denied` |
| `assistant_unavailable` | suggest | no assistant provider or model is configured or reachable | none automatic; user may run again | nothing changes; manual staging remains available |
| `assistant_failed` | suggest | the model call errors or times out | one automatic retry with the same inputs | if the retry fails: nothing changes, no partial batches are shown |
| `output_invalid` | suggest | model output does not parse into the result shape, names a path outside the scope's diff, or puts a path in two batches | one automatic retry with the same inputs | if the retry fails: nothing changes, no partial batches are shown |
| `suggestion_not_found` | accept | `suggestion_set_id` or `batch_id` is unknown, discarded or stale | none | nothing changes |
| `stage_selection_mismatch` | accept | preflight cannot verify the exact reviewed selection in the index or prove that all planned stage steps will produce it | none automatic | keep the index and commit box unchanged and offer review of the current diff |
| `stage_failed` | accept | a `cmd.git.stage` or `cmd.git.stage_hunks` step fails and the owner verifies that the index is at its pre-accept state, whether unchanged or restored | none (section 3.0.1 governs Git retries inside the stage step) | the suggestion set stays selectable while its selection is still current |
| `stage_effect_unknown` | accept | a stage step reports an unknown effect or rollback to the pre-accept index cannot be verified | `retry_allowed=false`; use the Source Control owner's reconciliation | result `unknown`; retain `suggestion_set_id`, `batch_id` and any available `stage_result_refs`. Preserve the observed index state, withhold the commit-box message and fence acceptance of the suggestion set until owner reconciliation establishes the actual effect. A changed index makes the set stale; any fresh Accept requires current selection and authority |
| `backend_unsupported` | accept | the worktree's backend is Jujutsu, so Git staging does not apply (UCC-167 forbids routing Git staging through Jujutsu) | none | nothing changes; status `unsupported` |

Acceptance: (1) each graph command with a valid payload returns its success result and leaves `git status --porcelain` and every ref unchanged; (2) each graph `failure_code` row is produced by its stated cause and leaves prior view state unchanged; (3) `suggest_commit_batches` on a repo with changes returns at least one batch whose paths are all in the scope's diff and the index is unchanged; (4) a forced model timeout yields one retry then `assistant_failed` with no batches shown; (5) changing `HEAD` between suggest and accept yields `status_stale` on accept with the index unchanged; (6) a stage failure returns `stage_failed` only when the owner verifies the pre-accept index; an unknown stage effect or an unverified restoration returns `stage_effect_unknown` / `unknown`, keeps Accept disabled until reconciliation and leaves the commit message unchanged; (7) for `unstaged` or `both` when every step can reproduce the reviewed change, accepting a batch with only whole-file `paths` (including an untracked and a binary file) dispatches exactly one `cmd.git.stage` with that batch’s status selection, revision, lease and explicit untracked admission, and no `cmd.git.stage_hunks`, and a batch with only `hunk_selections` dispatches one `cmd.git.stage_hunks` per entry and no `cmd.git.stage`; (8) every request and result for these commands validates against `source_control_command_request_v2` and `source_control_command_result_v2`, and every `owner_result_ref` target against `source_view_command_owner_result_v1`, with `scripts/pm-new-contracts-verify.py` passing; (9) an accept-only code on Suggest and a suggest-only code on Accept both fail validation; (10) in a repository with staged changes and an unborn `HEAD`, Suggest and Accept are disabled with `head_unborn` and dispatch nothing, and a request whose `HEAD` became unborn after dispatch returns `status_stale` with the index unchanged.

Also verify the alias and canonical Suggest invocations with the same key and payload reach one owner operation. For `staged` scope, with distinct HEAD, index and working-file versions, the reviewed index version stays staged and Accept reports `already_staged` with no stage calls. Verify the same preservation for staged hunk selections. If a planned stage would include content outside the reviewed selection, Accept returns `stage_selection_mismatch` without staging any part of the batch.

### Conflict Assistant command payloads and results

The four catalog actions under "Source Control review and conflict commands" use the `conflict_assistant_request_v2` branch of `source_control_command_request_v2`. Every request carries the v2 envelope, `project_id`, `repo_id`, `worktree_id`, `status_generation` and `conflict_selection_ref`. The ref binds one conflict operation and the current conflict projection selection. For a file selection, send its repo-relative `path` and `conflict_id` together. Open Conflict Assistant may instead use the selected group ref alone. Editors and mutations require one file. The Git-only mutation rule and Jujutsu read-only or built-in view behavior follow DL-056 and SCS-006. A merge, rebase or worktree conflict awaiting this exact selection is the target of the action. `operation_in_progress` blocks only an incompatible operation.

| Command | Additional request fields | Verified success |
|---|---|---|
| `cmd.source_control.open_conflict` | File selection or conflict group | `opened` with the exact `route_ref` |
| `cmd.source_control.open_merge_editor` | File selection and the CV-360 placement fields `where`, `mode`, `by`, `background` | `opened` with the built-in merge editor's `route_ref` to the shared opening result |
| `cmd.source_control.resolve_conflict_side` | File selection, optional `hunk_id`, `resolution_side` of `ours\|theirs\|base\|manual`, `confirmation_ref`, and `manual_result_ref` for `manual` only | `side_applied` with `effect_receipt_ref` after the exact confirmed file or hunk content is written and verified. The index and resolution status are unchanged |
| `cmd.source_control.mark_conflict_resolved` | File selection | `marked_resolved` with `effect_receipt_ref` after checking the exact saved content for conflict markers and verifying removal of that file's unmerged index entries |

Side application and marking revalidate the exact conflict selection and current contents under FileSafe and the same Git writer lease before effect. A manual result ref names the exact built-in editor result for the confirmed target and revision. Mark Resolved performs its own marker check and currentness validation even after an earlier side application. Preserve other files and the active operation. Section 7.4 governs any worktree conflict-fence clear after verified resolution of the whole worktree. For conflicts of `cmd.source_control.branch.merge` the assistant also shows Call off merge, which sends that command with `merge_step` `call_off` (`Plans/Source_Control_System.md#SCS-107`); it is no fifth assistant action. The low-level `cmd.git.conflict_apply_resolution` keeps its separate `ours\|theirs\|both` contract.

The `source_control_command_result_v2` envelope carries an `owner_result_ref` to `conflict_assistant_owner_result_v1`, with the same command, operation and selection identity. Success maps to `succeeded`. On `failed`, the following closed codes map to the indicated outer status.

| Failure code | Commands | Result |
|---|---|---|
| `conflict_not_found`, `status_stale`, `permission_denied`, `protected_branch`, `operation_in_progress` | all, when the applicable owner admission fails | `blocked`, with no effect |
| `editor_unavailable` | Open Merge Editor | `unsupported`, with the text review fallback |
| `conflict_surface_read_only_on_jujutsu` | mutations on Jujutsu | `unsupported`, with the safe next action `inspect` |
| `confirmation_required` | Resolve Conflict Side with missing current approval for the exact action | `blocked`, with no effect |
| `conflict_markers_remaining` | Mark Conflict Resolved | `blocked`, with the index and conflict fence intact |
| `route_unavailable` | open actions | `failed` when the initiating context or route cannot be opened |
| `write_failed` | mutations | `failed` only when the owner verifies the pre-command file and index state |
| `write_effect_unknown` | mutations | `unknown`, preserve observed state and fence redispatch until reconciliation verifies the effect |

The two open actions return their route. Open Merge Editor forwards the CV-360 placement fields to the shared opening module (DR-071). CV-361 governs its existing `workspace.layout_changed` effect when the layout changes. A reveal with no layout change returns its route without an event. Each mutation returns its exact owner result and uses the existing dispatch receipt. No conflict mutation EventRecord is admitted through this binding. No failure automatically retries. Preserve the initiating Client and return context for every dispatch regardless of later focus changes. Acceptance exercises the group and file routes, each side choice with explicit approval, a stale or cross-worktree selection, markers remaining, the Jujutsu refusal, and an unknown effect with no retry or fence clear. Validating a request with the low-level Git choice `both`, a manual selection without its result ref, or a hunk selection for Mark Resolved must fail.

## Cozy Shelves Panel Reconciliation Addendum - 2026-07-27

The winning Cozy Shelves left-rail concept (`Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html` and `c2-cozy-shelves-files.html`, illustrative source lineage only; no HTML, CSS, or class names from those files are canon) exposed spec gaps this doc must close as the Git/worktree policy owner: the mandated "persisted worktree panel filters" (section 4.0) never enumerated filterable dimensions; the concept fixture term `blocked_by_gate` has no home in the reserved lifecycle vocabulary; the `locked` flag (section 4.0) has no lock/unlock command surface or provenance rule; `cmd.git.worktree.remove` has no graduated confirmation ladder; and the worktree row has no ruling on what the unified expander row contract shows collapsed versus expanded. The five PlanUnits below close those gaps. The implementation base is the c2 concept files patched in place (user decision 2026-07-27). The unified expander row contract (collapsed-by-default rows, single accessible header button with aria-expanded, fixed body slot order, body height cap, blocked reasons outside the collapsible body, shared confirm surface for destructive actions) is owned outside this doc and is consumed by reference here, never redefined. No existing PlanUnit block, preserved exact token, canonical text, or retired bridge is edited; supersession is expressed only through the new units' explicit amendment notes. This addendum creates no WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

### W-075 - Worktree Panel Filter Taxonomy And Chip Presentation

```yaml
plan_unit_id: W-075
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  The persisted worktree panel filters mandated by section 4.0 filter on exactly four dimensions:
  lifecycle state (reserved, active, blocked_preserved, released, orphaned), owner class (thread,
  orchestrator-lane, manual, agent-role), row flags (locked, prunable, dirty, repairable), and
  blocked-reason family (approval-gated, policy-blocked, preflight-blocked, auth-blocked,
  governance-blocked, stale-data-blocked). Owner class is a display/filter classification projected
  from the canonical package/lane ownership and effective-scope precedence truth; it never replaces
  those vocabularies as ownership canon. Filters present as toggleable chips above the worktree list;
  multi-select within a dimension is OR, across dimensions is AND; active chip selection persists per
  project with the panel state alongside the existing sort mode, hide-stale toggle, and ownership
  display mode, and rehydrates on startup. A zero-result filter state shows an explicit filtered-empty
  explainer with a clear-filters action, distinct from the true zero-worktrees empty state. Amended
  2026-10-09 (DL-162): in the left rail each filter dimension presents as one dropdown in the chat
  picker style, the owner-class one labelled Owner, instead of a row of chips (FinalGUISpec F3-622);
  the dimensions, the OR and AND rules and the persistence above are unchanged. Ordinary
  sort/hide/filter presentation defaults use admitted Everywhere/Computer/Project settings; selected
  worktree, viewport, exact compare targets and conflict content remain owner runtime/view records.
  Per-Project panel state remains isolated and No project has no invented worktree inventory.
gui_related: true
gui_classification_reason: This defines the visible filter controls and persisted filter behavior of the Worktrees topology panel.
depends_on: [W-032, W-070]
unblocks: []
acceptance_criteria:
- Filters cover exactly the four dimensions with the enumerated values and no invented lifecycle states.
- Filter selection persists per project and rehydrates with the worktree panel state.
- Filtered-empty and zero-worktrees states render distinct explainers.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this
  PlanUnit.
- Layered presentation defaults cannot copy runtime selection, compare identity or conflict contents to another
  Project.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future worktree panel filter persistence and filtered-empty tests.
risk_class: worktree_panel_filter_drift
reasoning_tier: standard
context_scope: worktree_panel_filters
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control Worktrees panel]
node_compile_hint: {mode: worktree_panel_filter_taxonomy, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (source-lineage-only)
- Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
- Plans/WorktreeGitImprovement.md:437-439
- Plans/WorktreeGitImprovement.md:297
- user decision 2026-07-27
- Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; filters present as dropdowns, FinalGUISpec F3-622)
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; S8; N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
source_atom_ids: []
preserved_exact_tokens: ["persisted worktree panel filters", "hide-stale", "blocked_preserved", "owner class", "filtered-empty"]
negative_constraints:
  - Do not add filter dimensions beyond lifecycle state, owner class, row flags, and blocked-reason family without a new PlanUnit.
  - Do not let owner class supersede package/lane ownership or effective-scope precedence as ownership canon.
compatibility_only_notes:
  - "Slint compatibility: filter chips render as opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; any glass treatment uses a pre-blurred wallpaper asset only."
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/storage-plan.md, Plans/FinalGUISpec.md]
```

### W-076 - Concept Vocabulary Reconciliation Blocked By Gate

```yaml
plan_unit_id: W-076
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  blocked_by_gate is a concept fixture term from the Cozy Shelves prototype, never a lifecycle state. Any worktree the
  concept labeled blocked_by_gate maps to lifecycle state blocked_preserved carrying a canonical blocked_reason_code
  from the reason-family layer (approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked,
  stale-data-blocked) or the payload codes dirty_worktree / worktree_conflict, plus ordered allowed_action_ids[].
  The reserved lifecycle vocabulary stays exactly reserved, active, blocked_preserved, released, orphaned; locked
  remains a row flag, not a lifecycle state. No UI surface, storage key, event payload, or projection may introduce
  blocked_by_gate as a state value.
gui_related: true
gui_classification_reason: This governs which state values the worktree state chip and blocked explainers may display.
depends_on: [W-017, W-033]
unblocks: []
acceptance_criteria:
  - blocked_by_gate appears nowhere as a lifecycle state in UI, storage, events, or projections.
  - Every concept blocked_by_gate fixture maps to blocked_preserved plus a canonical blocked_reason_code and ordered allowed_action_ids[].
  - locked renders as a flag badge, never as the lifecycle state chip value.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future lifecycle-state vocabulary lint over UI fixtures and payload schemas.
risk_class: worktree_lifecycle_vocabulary_drift
reasoning_tier: standard
context_scope: worktree_lifecycle_vocabulary
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control Worktrees panel]
node_compile_hint: {mode: worktree_vocabulary_reconciliation, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (source-lineage-only)
  - Plans/WorktreeGitImprovement.md:297
  - Plans/WorktreeGitImprovement.md:301
  - user decision 2026-07-27
source_atom_ids: []
preserved_exact_tokens: ["blocked_by_gate", "blocked_preserved", "blocked_reason_code", "allowed_action_ids[]"]
negative_constraints:
  - Do not register blocked_by_gate as a lifecycle state, storage value, or event payload state.
  - Do not promote row flags into lifecycle states.
compatibility_only_notes: []
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Contracts_V0.md, Plans/storage-plan.md]
```

### W-077 - Worktree Lock And Unlock Surface With Provenance

```yaml
plan_unit_id: W-077
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  The locked row flag gains a command surface: cmd.git.worktree.lock and cmd.git.worktree.unlock (minted in the
  UI_Command_Catalog Cozy Shelves reconciliation). Lock requires a reason string, stored and displayed with the lock.
  Every lock records provenance as user or run-owned. While a run, lane, or package owns a worktree, the system
  auto-locks it with run-owned provenance referencing the owner; the cleanup reaper may release run-owned locks whose
  owning run has terminally ended, and must never release user locks. A user lock and a run-owned lock can stand on one
  worktree at the same time, each with its own reason and provenance, so a person can add a lock while the run works.
  Releasing or unlocking one leaves the other, and the worktree reads locked until the last one is gone.
  The same two commands lock and unlock a Jujutsu workspace (Jared, 2026-12-22). A Jujutsu workspace has no worktree_id;
  its repo_id and workspace_id name it (JJI-001, JJI-002). The command then says scm_backend: jujutsu and carries the
  workspace_id. It carries no worktree_id, no worktree_lifecycle_state and no operation ID, because no Jujutsu command
  runs for it. The lock record of a Git worktree names its worktree_id, the lock record of a Jujutsu workspace names its
  repo_id and workspace_id, and no request and no record names both. Jujutsu has no lock of its own, so there the lock is
  Puppet Master's own record. Every way in Puppet Master to prune, remove or reuse the workspace reads that record before
  any effect and refuses with workspace_locked, the lock reason and its provenance: cmd.jujutsu.workspace.remove
  (JJI-003), cmd.source_control.workspace.remove, and cmd.jujutsu.operation.undo or cmd.jujutsu.operation.restore when
  Jujutsu would no longer know the workspace afterwards.
  The release of a run-owned lock
  says nothing about cleanup: W-097 decides how long the lane stays retained. Unlocking a user lock is an explicit user action
  through cmd.git.worktree.unlock and takes away only the user lock;
  unlock of a run-owned lock while the owner is live is refused with a blocked
  explanation naming the owner. Locked worktrees refuse prune/remove/reuse with the lock reason and provenance in the
  disabled explanation, consistent with the existing rule that unsafe actions are disabled with explanation rather
  than hidden.
gui_related: true
gui_classification_reason: Lock badges, lock reason display, and disabled explanations are user-visible worktree row surfaces.
depends_on: [W-032, W-033]
unblocks: []
acceptance_criteria:
  - cmd.git.worktree.lock requires and persists a reason string; the lock records user or run-owned provenance.
  - Run ownership auto-locks the worktree with run-owned provenance referencing the owner.
  - The reaper releases only run-owned locks of terminally ended owners and never user locks.
  - "A run owns the worktree and a person locks it: both locks stand. The run ends: the worktree stays locked with the reason of the person. Wrong: the lock is refused, or it is gone with the run."
  - "A person locks a Jujutsu workspace with a reason: it reads locked with that reason, and no Jujutsu command ran for it. They unlock it: it no longer reads locked. Wrong: the lock is refused because Git does not know this folder."
  - "A locked Jujutsu workspace is removed by cmd.jujutsu.workspace.remove, by cmd.source_control.workspace.remove, or by undoing the operation that added it: each one is refused before any effect with workspace_locked, and the screen shows the reason and who locked it. Wrong: one of them removes it, or says only that something went wrong."
  - "A lock request names a workspace_id and a worktree_id, or scm_backend: jujutsu and a worktree_lifecycle_state: it is refused with invalid_args. A Git request without scm_backend is accepted as before."
  - "The worktree already has a user lock: a second one is not offered. Wrong: two reasons of a person stand on it."
  - Locked worktrees surface lock reason and provenance in prune/remove/reuse disabled explanations.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future lock provenance and reaper-scope tests.
risk_class: worktree_lock_provenance_drift
reasoning_tier: high
context_scope: worktree_lock_lifecycle
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md, future worktree lock manager]
node_compile_hint: {mode: worktree_lock_surface, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Jared, 2026-12-22, choice 26: A, Keep works for Jujutsu folders the same way as for Git folders"
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (source-lineage-only)
  - Plans/WorktreeGitImprovement.md:439
  - Plans/UI_Command_Catalog.md Cozy Shelves Panel Reconciliation Addendum - 2026-07-27
  - user decision 2026-07-27
source_atom_ids: []
preserved_exact_tokens: ["cmd.git.worktree.lock", "cmd.git.worktree.unlock", "run-owned", "user lock", "reaper", "cmd.jujutsu.workspace.remove", "cmd.source_control.workspace.remove", "cmd.jujutsu.operation.undo", "cmd.jujutsu.operation.restore", "workspace_locked", "worktree_id", "workspace_id", "scm_backend"]
negative_constraints:
  - Never allow any automated process to release a user lock.
  - Do not hide lock-blocked actions; disable them with the lock reason and provenance.
compatibility_only_notes: []
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md, Plans/Executor_Protocol.md, Plans/storage-plan.md]
```

### W-078 - Worktree Remove Escalation Ladder Canon

```yaml
plan_unit_id: W-078
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  cmd.git.worktree.remove follows a graduated escalation ladder. A clean, unowned worktree removes after a single
  confirmation. At the common removal step, keep a detached checkout until its HEAD is reachable from a surviving
  durable ref. Recheck before removal, including for Doctor, uninstall and enabled assistant cleanup rules.
  Automatic cleanup skips dirty worktrees. Manual dirty removal requires explicit acceptance of the loss after
  the dirty-path preview. A run-owned or
  blocked_preserved worktree is not removable through the normal flow: the row presents the blocked_preserved posture
  with an explicit owner reference, and removal requires the recorded override policy with a double confirmation that
  names the owner and the consequence. The main worktree is never removable at any ladder step. All confirmations
  route through the shared confirm surface referenced by the unified expander row contract; this unit amends no prior
  unit and layers the ladder on top of the existing lineage-safety rules (W-033) and the active/blocked_preserved
  prune/remove prohibition with recorded override.
gui_related: true
gui_classification_reason: Confirmation dialogs, dirty-path previews, and blocked override flows are user-visible removal surfaces.
depends_on: [W-033]
unblocks: []
acceptance_criteria:
  - Clean unowned removal takes exactly one confirmation; dirty removal previews dirty paths in the confirmation.
  - Run-owned removal presents blocked_preserved with owner reference and requires the recorded override double confirmation.
  - The main worktree exposes no remove action at any ladder step.
  - All ladder confirmations use the shared confirm surface.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future remove-ladder confirmation and main-worktree guard tests.
risk_class: destructive_worktree_removal_drift
reasoning_tier: high
context_scope: worktree_remove_escalation
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control worktree actions]
node_compile_hint: {mode: worktree_remove_ladder, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (source-lineage-only)
  - Plans/WorktreeGitImprovement.md:224
  - Plans/WorktreeGitImprovement.md:439
  - user decision 2026-07-27
source_atom_ids: []
preserved_exact_tokens: ["cmd.git.worktree.remove", "dirty-path preview", "blocked_preserved", "recorded override", "main worktree"]
negative_constraints:
  - Never remove the main worktree.
  - Never bypass the override policy recording for run-owned or blocked_preserved removal.
  - Do not route ladder confirmations through any surface other than the shared confirm surface.
compatibility_only_notes: []
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md, Plans/Executor_Protocol.md]
```

### W-079 - Worktree Row Expander Consumption

```yaml
plan_unit_id: W-079
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Worktree rows consume the unified expander row contract owned outside this doc; this unit maps worktree content into
  that contract without redefining it. The collapsed header shows worktree name, branch, lifecycle state chip, owner
  dot, and relative last-activity time. The expanded body populates the contract's slots with ahead/behind counts,
  last commit summary, dirty file summary, disk size (computed asynchronously with a pending placeholder, never
  blocking expansion), absolute path, and the action strip. Blocked reasons stay visible outside the collapsible body
  per the contract, sourced from blocked_reason_code plus ordered allowed_action_ids[]. Orphaned worktrees render as a
  collapsed ORPHANED group beneath live rows, with Repair and Prune actions; Prune always presents a dry-run preview
  of what would be pruned before any confirmation, and destructive actions route through the shared confirm surface.
gui_related: true
gui_classification_reason: This is the visible collapsed/expanded content mapping of worktree rows and the orphaned group.
depends_on: [W-032, W-033]
unblocks: []
acceptance_criteria:
  - Collapsed header shows exactly name, branch, state chip, owner dot, and relative activity.
  - Expanded body shows ahead/behind, last commit, dirty summary, async disk size, absolute path, and action strip in the contract's slot order.
  - Blocked reasons render outside the collapsible body from blocked_reason_code plus ordered allowed_action_ids[].
  - Orphaned worktrees group collapsed with Repair and Prune, and Prune always shows a dry-run preview first.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future worktree row expander mapping and orphaned-group prune-preview tests.
risk_class: worktree_row_presentation_drift
reasoning_tier: standard
context_scope: worktree_row_expander
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control Worktrees panel]
node_compile_hint: {mode: worktree_row_expander_consumption, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (source-lineage-only)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
  - Plans/WorktreeGitImprovement.md:437-441
  - user decision 2026-07-27
source_atom_ids: []
preserved_exact_tokens: ["state chip", "owner dot", "ahead/behind", "ORPHANED", "dry-run preview", "allowed_action_ids[]"]
negative_constraints:
  - Do not redefine or fork the unified expander row contract; consume it by reference.
  - Never execute Prune without the dry-run preview step.
  - Do not block row expansion on disk size computation.
compatibility_only_notes:
  - "Slint compatibility: expander rows and the orphaned group render as opaque precomputed surfaces with transform-driven expansion; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; any glass treatment uses a pre-blurred wallpaper asset only."
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md]
```

## Corrected Runtime Integration Child-Worktree Addendum - 2026-08-13

The following units compile the corrected runtime packet's Child worktrees section into the Source Control owner. They define contracts only and create no WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts.

### W-080 - Child Worktree Ordered Custody And Isolation

```yaml
plan_unit_id: W-080
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Child worktrees follow an ordered fail-closed lifecycle: capture an immutable source baseline; durably record typed
  ownership and the intended worktree identity before any materialization; create and verify an isolated branch and
  workspace at that baseline; attach only that verified workspace to the child; then run the child. A child may mutate
  only its own worktree/index/branch within its granted write mode. Shared Git administration stays serialized through
  Source Control, and the child cannot mutate parent or sibling worktrees, refs, indexes, ownership, leases, results,
  safe points, or PM runtime metadata.
gui_related: false
gui_classification_reason: This is backend Source Control custody, materialization ordering, and execution isolation.
depends_on: [SIR-002, SIR-007, W-013, W-015, W-017, W-072]
unblocks: []
acceptance_criteria:
  - Baseline capture records full immutable OID, branch/detached state, Git/index/dirty/conflict observations, FileSafe digest, and compare target without mutation.
  - Durable ownership and lease identity exist before branch, directory, worktree, or Git administrative materialization.
  - Materialization and dispatch bind the exact Home Server, Execution Host, Execution Environment, Source Location, topology generation, and capability snapshot required by Shared Integration Runtime.
  - Child dispatch is refused until the isolated worktree identity and baseline postconditions verify.
  - Parent and sibling worktree, Git metadata, lease, result, safe-point, and runtime-metadata mutations are denied.
  - No WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future crash-at-every-boundary ownership-before-materialization and sibling-isolation fixtures.
risk_class: child_worktree_custody_or_sibling_contamination
reasoning_tier: high
context_scope: child_worktree_ordered_custody
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control worktree manager]
node_compile_hint: {mode: child_worktree_ordered_custody, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md#Child-worktrees
preserved_exact_tokens: ["capture baseline", "record ownership before materialization", "create isolated workspace", "prevent sibling metadata mutation"]
negative_constraints:
  - Never materialize a child worktree before durable ownership is recorded.
  - Never substitute the main worktree or a sibling allocation after an isolation failure.
  - Never grant child shells general write authority over shared Git administration or PM ownership metadata.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Shared_Integration_Runtime.md, Plans/orchestrator-subagent-integration.md, Plans/Executor_Protocol.md]
```

### W-081 - Child Result Custody And Approved Integration

```yaml
plan_unit_id: W-081
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Every child terminal or interrupted disposition captures a durable content-addressed patch or verified-empty result,
  branch and full result OID, changed-file summary, and FileSafe digest outside the disposable worktree before cleanup
  eligibility. Non-thread child integration uses cmd.git.worktree.merge only after exact-result approval, fresh target
  observation, permission admission, and FileSafe protection. Failed integration remains
  integration_failed_preserved: patch/result custody survives independently, and referenced branch/worktree state stays
  blocked_preserved until verified successor custody or explicit recovery permits release.
gui_related: false
gui_classification_reason: This is backend result preservation, integration admission, and failure recovery behavior.
depends_on: [W-009, W-019, W-022, W-080]
unblocks: []
acceptance_criteria:
  - Completion, failure, cancellation, timeout, and interruption all produce a durable result or verified-empty receipt before cleanup eligibility.
  - Integration occurs only after approval bound to exact child result and target identities.
  - Failed integration preserves the patch/result outside the worktree and records exact reason/evidence without claiming success.
  - Retry uses a new idempotent integration attempt with fresh target, permission, approval, and FileSafe observations.
  - No WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts are created by this PlanUnit.
  - "Integration through cmd.git.worktree.merge passes the W-096 managed-path admission before the target ref moves. A child result that carries a managed plan change stays preserved outside the worktree and is blocked with the two W-096 choices. A child result without one integrates."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future integration conflict, stale-target, permission-drift, crash, and patch-survival fixtures.
risk_class: child_result_loss_or_unapproved_integration
reasoning_tier: high
context_scope: child_worktree_result_integration
implementation_surfaces: [Plans/WorktreeGitImprovement.md, future Source Control integration coordinator]
node_compile_hint: {mode: child_result_custody_and_integration, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md#Child-worktrees
preserved_exact_tokens: ["capture patch/branch/result", "integrate if approved", "preserve patch after failed integration", "cmd.git.worktree.merge", "integration_failed_preserved"]
negative_constraints:
  - Never treat approval as proof of successful integration.
  - Never clean up the sole surviving child result or reset away a failed integration.
  - Do not use cmd.chat.worktree.merge unless a real Assistant thread binding exists.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/FileSafe.md, Plans/Permissions_System.md, Plans/UI_Command_Catalog.md]
```

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096

### W-082 - Child Worktree Typed Lease Lifecycle

```yaml
plan_unit_id: W-082
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  A child-worktree lease is a typed durable resource with exact owner/runtime, repository, worktree,
  branch, baseline, topology/source, write-mode, time, policy, cleanup, result, integration, and
  reconciliation identity coordinated by the shared LeaseCoordinator. Holder, generation, epoch,
  topology generation, and Source Location fence every create, attach, renew, capture, merge, release,
  and cleanup. Renewal is an atomic same-holder compare-and-swap that cannot widen scope. Expiry
  blocks new dispatch/mutation and starts reconciliation; it never proves owner death or authorizes
  cleanup. Release is idempotent, fence-checked, requires terminal child and durable
  result/integration disposition, and is distinct from physical prune/remove. PM Project worktree
  leases keep actual Project/repository/backend identity. A rootless app attempt has an app execution
  lease/context under SIR, not a nullable Project worktree lease or main-worktree allocation.
gui_related: false
gui_classification_reason: This is a backend typed lease and concurrency-control contract.
depends_on: [SIR-007, W-015, W-016, W-017, W-080, W-081]
unblocks: []
acceptance_criteria:
  - Lease records include Shared Integration Runtime scope/resource/holder/mode/generation/epoch/time/policy/cleanup/terminal fields plus the Worktree-owned identity and result extension.
  - Stale holder, generation, epoch, topology generation, or Source Location cannot renew, release, overwrite results, reconcile a replacement lease, or mutate a worktree.
  - Expiry preserves work and result custody while reconciliation determines current truth.
  - Release changes ownership eligibility without deleting the branch, worktree, or result artifact.
  - No WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future generation-CAS, renewal race, expiry-during-transaction, replayed-release, and cleanup-race fixtures.
risk_class: child_worktree_lease_aba_or_expiry_cleanup
reasoning_tier: high
context_scope: child_worktree_typed_lease
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/Shared_Integration_Runtime.md, future Source Control lease store]
node_compile_hint: {mode: child_worktree_typed_lease, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md#Child-worktrees
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N6/N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens: ["LeaseCoordinator", "lease_id", "holder", "generation", "epoch", "TopologyGeneration", "SourceLocationId", "expires_at", "renew_by", "cmd.git.worktree.release"]
negative_constraints:
  - Never infer lease release from process exit, timestamp expiry, branch name, or path absence.
  - Never let renewal widen holder, owner, repository, worktree, branch, topology, source, resource policy, write mode, or permission scope.
  - Never equate ownership release with physical cleanup.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Shared_Integration_Runtime.md, Plans/storage-plan.md]
```

### W-083 - Restart Reconciliation And Safe Child Cold Revival

```yaml
plan_unit_id: W-083
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Startup reconciliation precedes child dispatch, lease renewal, integration, and cleanup, comparing
  durable lease and owner records with exact topology/source identity, Git common-dir inventory,
  worktree/gitdir/branch/OIDs, baseline/result hashes, active Git operation, FileSafe journals and
  holds, runtime liveness, resource admission, and permission visibility. Domain findings feed the
  shared bounded recovery outcomes rather than inventing peer terminal states. Persisted child cold
  revival is allowed only after exact durable context and workspace identity, non-conflicting
  ownership, current permissions/capabilities, and remaining budget/deadline verify. Revival advances
  the lease generation and creates a new runtime identity; expired credentials, PIDs, terminals,
  language servers, MCP sessions, streams, in-memory locks, and hidden provider state are never
  revived. Rootless app continuation reconciles its own exact Computer/root/attempt record and never
  enters a main worktree; conversion only admits a new destination backend route after its owner
  checks.
gui_related: false
gui_classification_reason: This is backend restart recovery and safe runtime reconstruction behavior.
depends_on: [SIR-007, SIR-011, W-008, W-052, W-064, W-082]
unblocks: []
acceptance_criteria:
  - Startup reconciliation completes or explicitly blocks before dispatch, renew, integration, or cleanup.
  - Nonterminal Source Control and FileSafe transactions resume or classify from owner journals rather than heuristics.
  - Worktree findings resolve through resumed, replayed, rolled_back, cleaned, quarantined, manual_recovery_required, or terminal_unknown_with_disclosure; absence of evidence never becomes success.
  - Cold revival creates a new generation and runtime/session identity after all safety predicates verify.
  - Unsafe or unverifiable continuation preserves patch/branch/result and starts a fresh attempt or recovery path without using the main worktree.
  - No WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future restart fault matrix and safe/unsafe cold-revival fixtures.
risk_class: restart_reconciliation_or_stale_child_revival
reasoning_tier: high
context_scope: child_worktree_restart_revival
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/Shared_Integration_Runtime.md, future Source Control reconciler]
node_compile_hint: {mode: child_worktree_restart_and_cold_revival, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md#Child-worktrees
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N6/N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens: ["cleanup/reconcile after restart", "persisted child cold revival", "ObservableWork", "manual_recovery_required", "terminal_unknown_with_disclosure", "new runtime identity"]
negative_constraints:
  - Never settle an interrupted transaction from path existence, PID absence, branch name, or expiry alone.
  - Never revive expired credentials, process/session identities, in-memory locks, or hidden provider state.
  - Never cold-revive into the main worktree.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Shared_Integration_Runtime.md, Plans/orchestrator-subagent-integration.md, Plans/FileSafe.md, Plans/Permissions_System.md]
```

### W-084 - Child Worktree Command FileSafe And Permissions Boundary

```yaml
plan_unit_id: W-084
unit_type: constraint
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Project-scope child worktree operations reuse cmd.git.worktree.create, cmd.git.worktree.merge, and
  cmd.git.worktree.release; no cmd.worktree.* peer namespace is minted. cmd.chat.worktree.* remains a
  thread-scoped wrapper only for a real Assistant thread binding. Permissions admits the exact
  actor/runtime, action class, repository/worktree/branch target, generation, and write mode. FileSafe
  independently owns canonical path/scope and filesystem mutation admission, fencing, safe points,
  rollback, equality, and recovery. Source Control owns Git identity, lease/materialization binding,
  administrative serialization, result capture, integration, and Git postconditions; neither owner's
  success substitutes for the other. A no-project chat is allowed independently, but PM Project
  worktree commands require a real destination Project and Git/JJ-supported owner route. Conversion
  grants no automatic bind, merge, cleanup or copied lease authority.
gui_related: false
gui_classification_reason: This defines backend command namespace and cross-owner security boundaries, not a visual surface.
depends_on: [SIR-007, W-005, W-022, W-080, W-081, W-082]
unblocks: []
acceptance_criteria:
  - Child runtime flows use registered project-scope commands and never mint cmd.worktree.* peers.
  - Chat wrappers are accepted only for operations with a real thread binding and do not bypass project-scope admission.
  - Permission evidence is exact-target and generation-bound and cannot be copied from a parent, sibling, prior generation, or wrapper.
  - A shared runtime lease, resource admission, or user-visible approval never substitutes for independent Permissions and FileSafe decisions.
  - FileSafe and Source Control each verify their owned preconditions/postconditions without substituting one check for the other.
  - No WorkNodes, NodeSeeds, executable queues, runtime resources, implementation files, or governance-seal artifacts are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future command-registry no-peer, wrapper-scope, permission-drift, and FileSafe/SCM boundary fixtures.
risk_class: child_worktree_command_or_security_boundary_drift
reasoning_tier: high
context_scope: child_worktree_command_filesafe_permissions
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md, Plans/FileSafe.md, Plans/Permissions_System.md]
node_compile_hint: {mode: child_worktree_command_security_boundary, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md#Child-worktrees
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N6/N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens: ["cmd.git.worktree.create", "cmd.git.worktree.merge", "cmd.git.worktree.release", "cmd.chat.worktree.*", "FileSafe", "Permissions"]
negative_constraints:
  - Do not mint cmd.worktree.* commands.
  - Do not use thread wrappers for project, run, lane, package, node, attempt, or child scope without a real thread binding.
  - Do not treat Source Control verification as FileSafe approval or FileSafe approval as Git postcondition proof.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md, Plans/FileSafe.md, Plans/Permissions_System.md, Plans/Shared_Integration_Runtime.md]
```

## Command payload definitions (DL-333, 2026-11-05)

### W-095 - Project-Scope Worktree Command Payload Definitions

```yaml
plan_unit_id: W-095
unit_type: command_contract
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  Typed payload definitions for the project-scope git worktree commands that UI_Command_Catalog
  UCC-054..UCC-055 register (DL-333). The definitions block below gives each active command its
  args, owner result and narrowed error and disabled-reason codes in pm.command_payload_definitions.v1.
  The catalog keeps ids, labels, availability and aliases; the strict schema overlay keeps the common
  envelope and the closed code sets. GitHub_Integration worktree disabled states map to closed codes
  through the UCC-230 owner_state_code_map (DL-333 resolution 6); the closed set is not expanded.
  release carries the W-082 lease fences its caller expects in expected_lease, remove, prune, reuse
  and recover carry them whenever the worktree has a lease, and create carries them whenever it
  materializes a reserved lease, so the owner can refuse a stale fence.
  cmd.git.worktree.open records the assistant alias cmd.chat.worktree.open_files (CV-160).
  create records the compatibility spelling cmd.worktree.provision and release records cmd.worktree.release,
  the two worktree compatibility intents of CS-066 and UCC-145.
  Amended 2026-11-09 (DL-471): the same block also defines the external-list commands
  cmd.git.worktree.merge (UCC-132), cmd.git.worktree.open_topology and cmd.git.worktree.repair
  (UCC-231). Merge retains W-081/W-082/W-084 exact-result, lease and independent protection fences.
  The topology view is decided by DL-471 Q-ID6; DL-471 Q-ID7b decides to keep repair unavailable until its exact operation is defined. An undefined repair returns handler_unavailable without mutation, never an inferred destructive action.
  cmd.git.worktree.lock and cmd.git.worktree.unlock take one of two forms (DL-2642): the Git form names a worktree_id and its worktree_lifecycle_state, the Jujutsu form says scm_backend: jujutsu and names a workspace_id, and a mixture is refused.
  Plans/Decision_Log.md#DL-471, Q-ID5d decided by the owner: [cmd.git.worktree.merge], owner_request = "none". the typed UI args cross the owner boundary directly.
  Plans/Decision_Log.md#DL-471, Q-ID6 decided by the owner: [cmd.git.worktree.open_topology], command_kind = "shell_view". reveal this repository's existing topology projection.
  Plans/Decision_Log.md#DL-471, Q-ID6 decided by the owner: [cmd.git.worktree.open_topology], response_kind = "local_projection". existing topology projection and dispatch receipt only.
  Plans/Decision_Log.md#DL-471, Q-ID6 decided by the owner: [cmd.git.worktree.open_topology], disabled_reason_codes = ["not_configured"]. not_configured for missing repository tooling.
  Plans/Decision_Log.md#DL-471, Q-ID7b decided by the owner: [cmd.git.worktree.repair], command_kind = "domain_action". conservatively mutation-capable; refuse handler_unavailable without mutation until its exact owner repair operation is admitted.
  Plans/Decision_Log.md#DL-471, Q-ID7b decided by the owner: [cmd.git.worktree.repair], disabled_reason_codes = ["blocked_state_required", "stale_projection", "permission_required"]. reuse the existing UCC-230 worktree state mappings and stale/permission fences.
  Plans/Decision_Log.md#DL-471, Q-ID7b decided by the owner: [cmd.git.worktree.repair], owner_request = "none". no fabricated owner request; return handler_unavailable until an admitted exact repair operation exists.
  Amended 2026-12-01 (DL-2612): manual cmd.git.worktree.remove admits explicit folder-specific confirmed-loss removal (dirty_loss_confirmed = true after the W-078 dirty-path preview for the exact target_worktree_id, expected_path, and expected_branch), so dirty_worktree and untracked_files are not unconditional disabled states for manual remove; unconfirmed dirty dispatch, automatic dirty removal, changed targets (stale_projection), detached-HEAD reachability failures, and unresolved ownership or activity remain refused. The same block defines cmd.git.worktree.cleanup_assistant (UCC-054, UCC-055; command_kind = domain_action, response_kind = owner_operation, owner_request = none, disabled_reason_codes = [not_configured, permission_required, blocked_state_required, stale_projection]) for Settings Clean up now (branching.worktrees.cleanup-now), sweeping eligible assistant worktrees after rechecking enabled rules, W.7 protections, W.8 archive/ancestry evidence, and detached-HEAD reachability, keeping branches and commits, and returning WorktreeCleanupAssistantResultV1 {removed, kept, unlinked, receipt_ref}.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible project-scope worktree commands (Worktrees rows, Review mode, destructive confirmations, lock actions).
depends_on: [UCC-230, UCC-054, UCC-055, UCC-058, GI-041, W-007, W-075, W-077, W-078, W-082, W-084, CV-160, CS-066, UCC-145, DL-333, DL-341, DL-2642]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to W-095 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets; GitHub_Integration owner states are mapped, never added.
  - "A lock or unlock of a Jujutsu workspace validates with repo_id, scm_backend: jujutsu and workspace_id. With a worktree_id beside it, it does not."
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.git.worktree.list, cmd.git.worktree.select, cmd.git.worktree.open, cmd.git.worktree.compare, cmd.git.worktree.create, cmd.git.worktree.remove, cmd.git.worktree.prune, cmd.git.worktree.request_prune, cmd.git.worktree.cleanup_assistant, cmd.git.worktree.reuse, cmd.git.worktree.recover, cmd.git.worktree.focus_lineage, cmd.git.worktree.release, cmd.git.worktree.lock, cmd.git.worktree.unlock, cmd.git.worktree.merge, cmd.git.worktree.open_topology, cmd.git.worktree.repair]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token (cmd.git.worktree.open_files, cmd.git.worktree.switch, cmd.chat.worktree.open_files, cmd.worktree.provision, cmd.worktree.release, retired cmd.git.worktree.open_other).
  - Do not define the thread-scoped cmd.chat.worktree.* family here; UCC-230 routes it to ACD-637.
  - Do not expand the closed disabled-reason set with GitHub_Integration owner states; they map through the UCC-230 owner_state_code_map and stay display detail.
owner_boundary_notes:
  - "Registration of cmd.git.worktree.lock, cmd.git.worktree.merge, cmd.git.worktree.unlock: Plans/UI_Command_Catalog.md#UCC-132. This unit refers to that registration and makes no second one."
  - "Registration of cmd.git.worktree.open_topology, cmd.git.worktree.repair: Plans/UI_Command_Catalog.md#UCC-231. This unit refers to that registration and makes no second one."
owner_hints: [Plans/UI_Command_Catalog.md, Plans/GitHub_Integration.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: W-095
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.git.worktree.merge
      ucc_units: [UCC-132]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id: {type: id, required: true, default: none, provenance: canon, source: "W-084 requires a real destination Project for PM Project worktree commands; UCC-230 common project_id type id"}
        repo_id: {type: id, required: true, default: none, provenance: canon, source: "UCC-230 project-scope worktree identity repo_id, always"}
        worktree_id: {type: id, required: true, default: none, provenance: canon, source: "UCC-132 Merge Worktree requires worktree_selected; UCC-230 types worktree_id as id"}
        worktree_lifecycle_state: {type: string, required: true, default: none, provenance: canon, constraints: {min_length: 1, max_length: 256}, source: 'Plans/Decision_Log.md#DL-471, Q-ID5a decided by the owner: nonempty owner state string of at most 256 characters, rechecked at dispatch.'}
        result_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: required result_ref identifies the immutable result, full OID, patch or verified-empty receipt and digest.'}
        baseline_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: required baseline_ref to the immutable baseline.'}
        target_observation_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: required ref bound to the exact target and generation, freshness rechecked.'}
        approval_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: required immutable approval ref tied to this result, baseline and target.'}
        permission_snapshot_id: {type: id, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: require that id and independently re-admit Permissions at the exact target/generation.'}
        confirmation_ref: {type: ref, required: true, default: none, provenance: canon, source: "UCC-132 merge registration requires two_step confirmation; UCC-230 common confirmation_ref is ref"}
        protection_receipt_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5b decided by the owner: required exact-target protection receipt revalidated by FileSafe.'}
        expected_lease: {type: contract, ref: Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease, required: false, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5c decided by the owner: optional full typed observed lease record; owner requires it whenever its selected worktree has a lease and compares lease_id, holder, generation, epoch, topology generation and Source Location, refusing absent/mismatched fences without mutation.'}
        topology_generation:
          type: integer
          required: false
          default: none
          constraints: {minimum: 0}
          provenance: canon
          source: >-
            W-082 requires comparison of the caller's observed topology generation whenever the selected
            worktree has a lease; the name and type follow W-095's topology_generation fence and
            Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope. Placement is
            decided by DL-471 Q-ID5e (Jared, 2026-11-09, "Two separate fields (Recommended)"): a sibling arg
            beside the complete expected_lease. The owner requires it whenever the selected worktree has a
            lease, independently of caller omission of expected_lease; absent or unequal observed/current
            fences refuse merge without mutation.
        source_location_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: >-
            W-082 requires comparison of the caller's observed Source Location whenever the selected worktree
            has a lease; the name and type follow W-095's source_location_id fence and the UCC-230 id rule.
            Placement is decided by DL-471 Q-ID5e (Jared, 2026-11-09, "Two separate fields (Recommended)"): a
            sibling arg beside the complete expected_lease. The owner requires it whenever the selected
            worktree has a lease, independently of caller omission of expected_lease; absent or unequal
            observed/current fences refuse merge without mutation. Compare the full lease's lease_id,
            holder_identity_ref, generation and epoch plus these two observed extension fences against the
            same current owner observation before mutation.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeMergeResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection, permission_required]
      aliases: []
    - command_id: cmd.git.worktree.open_topology
      ucc_units: [UCC-231]
      command_kind: shell_view
      response_kind: local_projection
      args:
        repo_id: {type: id, required: true, default: none, provenance: canon, source: "UCC-230 project-scope worktree identity repo_id, always; GitHub_Integration Worktree Topology Commands registers open_topology"}
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured]
      aliases: []
    - command_id: cmd.git.worktree.repair
      ucc_units: [UCC-231]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id: {type: id, required: true, default: none, provenance: canon, source: "UCC-230 project-scope worktree identity repo_id, always"}
        worktree_id: {type: id, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: require the exact selected worktree id.'}
        worktree_lifecycle_state: {type: string, required: true, default: none, constraints: {min_length: 1, max_length: 256}, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: bounded nonempty owner state string, rechecked.'}
        target_worktree_id: {type: id, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: required id equal to worktree_id.'}
        expected_path: {type: path, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: required FileSafe-normalized path, equality rechecked by the owner.'}
        expected_branch: {type: string, required: true, default: none, constraints: {min_length: 1, max_length: 256}, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: required bounded branch identity; detached worktrees remain refused pending an exact representation.'}
        confirmation_text: {type: string, required: true, default: none, constraints: {min_length: 1, max_length: 256}, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: required bounded exact-target confirmation string checked by the owner.'}
        permission_snapshot_id: {type: id, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7a decided by the owner: required id with fresh independent Permissions and FileSafe admission.'}
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeRepairResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection, permission_required]
      aliases: []
    - command_id: cmd.git.worktree.list
      ucc_units: [UCC-054]
      command_kind: shell_view
      response_kind: local_projection
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, permission_denied, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured]
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: >-
            Canon states no command_kind for this row. The row only shows the worktree inventory with its
            stale/blocked ownership projection state (UI_Command_Catalog.md:699) and changes no durable state.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            Follows the shell_view choice: the wiring row catalog.git_worktree_list names no request or result
            schema, only a no-persist dispatch receipt, so no owner result is carried.
        - key: disabled_reason_codes
          choice: [not_configured]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false
            (UI_Command_Catalog.md:699); the row renders stale and blocked state instead of being disabled by it.
      aliases: []
    - command_id: cmd.git.worktree.select
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_row_available (UI_Command_Catalog.md:700) per UCC-230 identity_typing"
        filter_state:
          type: object
          required: false
          default: none
          fields:
            lifecycle_state:
              type: list
              required: false
              default: none
              item: {type: enum, values: [reserved, active, blocked_preserved, released, orphaned]}
              constraints: {unique_items: true}
              provenance: gap
              gap_note: >-
                The values are W-075's lifecycle state dimension, spelled as canon spells them
                (WorktreeGitImprovement.md:5304). Canon names no field for the dimension: lifecycle_state
                is its snake_case name. unique_items is a choice (a chip is on or off); absent or empty means
                the dimension does not filter.
            owner_class:
              type: list
              required: false
              default: none
              item: {type: enum, values: [thread, orchestrator-lane, manual, agent-role]}
              constraints: {unique_items: true}
              provenance: gap
              gap_note: >-
                The values are W-075's owner class dimension in canon's own spelling, hyphens kept
                (WorktreeGitImprovement.md:5304-5305). Canon names no field: owner_class is the dimension's
                snake_case name; unique_items as for lifecycle_state.
            row_flags:
              type: list
              required: false
              default: none
              item: {type: enum, values: [locked, prunable, dirty, repairable]}
              constraints: {unique_items: true}
              provenance: gap
              gap_note: >-
                The values are W-075's row flags dimension (WorktreeGitImprovement.md:5305). Canon names no
                field: row_flags is the dimension's snake_case name; unique_items as for lifecycle_state.
            blocked_reason_family:
              type: list
              required: false
              default: none
              item: {type: enum, values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]}
              constraints: {unique_items: true}
              provenance: gap
              gap_note: >-
                The values are W-075's blocked-reason family dimension in canon's own spelling
                (WorktreeGitImprovement.md:5306-5307). Canon names no field: blocked_reason_family is the
                dimension's snake_case name; unique_items as for lifecycle_state.
          provenance: gap
          gap_note: >-
            The row says select "persists selected worktree/filter state per project" (UI_Command_Catalog.md:700)
            and names no field. W-075 fixes the filters: exactly four dimensions with enumerated values, OR within a
            dimension and AND across dimensions, persisted per project with the panel state
            (WorktreeGitImprovement.md:5302-5311). The object has one optional list per dimension, and the OR/AND
            rule is the owner's evaluation of it. The field name filter_state and the dimension field names are not
            canon. Absent means the persisted filter selection is unchanged.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeSelectResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Select persists the selected worktree and filter state per
            project (UI_Command_Catalog.md:700), and that persisted selection gates every worktree_selected
            command, so it is a durable owner selection. The other reading, shell_view
            with a local_projection response like cmd.git.worktree.list, also fits canon: W-075 keeps the selected
            worktree an owner runtime/view record (WorktreeGitImprovement.md:5317-5318). UCC-230 lists select as a
            domain_action that does not mutate worktree state (not_mutating, DL-341).
        - key: omitted:worktree_lifecycle_state
          choice: omitted
          gap_note: >-
            The overlay requires worktree_lifecycle_state only "when mutating worktree state"
            (UI_Command_Catalog.md:8851), and UCC-230 lists select under not_mutating (DL-341), so the field is
            left out.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_row_available false (UI_Command_Catalog.md:700), and
            stale_projection is the 2.0B projection-freshness clause.
      aliases: []
    - command_id: cmd.git.worktree.open
      ucc_units: [UCC-054, UCC-058]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:701) per UCC-230 identity_typing"
        focus_target:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: >-
            No field names the open focus or target. The alias cmd.git.worktree.open_files supplies a "File
            Manager focus" argument (UI_Command_Catalog.md:702 and the Cozy Shelves alias table row at :12495), and
            the retired cmd.git.worktree.open_other folded a "target argument" into open (alias table row at
            :12496); neither names the field or its values. Choice: absent means the worktree root itself (the
            row's own behavior, :701); present is a target surface name. The bounds 1..256 are not canon. A typed
            union of focus targets is the alternative, and no canon enumerates one.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: navigation_wrapper
          gap_note: >-
            Canon states no command_kind for this row. It opens or focuses the selected worktree root
            (UI_Command_Catalog.md:701), a route/open like cmd.testing.open_receipt.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            A route/open with no owner result: the wiring row catalog.git_worktree_open names no request or result
            schema, only a dispatch receipt or route/open disposition.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_selected or worktree_path_resolvable false
            (UI_Command_Catalog.md:701), and stale_projection is the 2.0B clause.
        - key: aliases
          choice: [cmd.git.worktree.open_files, cmd.git.worktree.switch, cmd.chat.worktree.open_files]
          gap_note: >-
            UCC-054 makes cmd.git.worktree.switch a compatibility alias for "select plus open"
            (UI_Command_Catalog.md:714) and names no single target. It is recorded on open, not on select, because
            the alias ends in the open (the select is the selection open already requires, precondition
            worktree_selected, :701), and one alias token is recorded on one definition. open_files is open's alias
            (:702, :12495). GitHub_Integration.md:2215 lists switch among its Command IDs; the catalog, which keeps
            aliases, makes it an alias, and this definition follows the catalog. cmd.chat.worktree.open_files is
            recorded here too. Canon conflict: CV-160 lets it route to the canonical assistant worktree commands
            (Contracts_V0.md:1889, :11253), but none of the six opens files, while the catalog routes Open Files
            through this project-scope command (UI_Command_Catalog.md:773) and lets the thread-scoped family
            normalize to project-scope worktree operations (:718). The catalog keeps aliases, so this definition
            takes its side.
      aliases:
        - {command_id: cmd.git.worktree.open_files, kind: compatibility_alias,
           source: "UCC-054 compatibility_only_notes; UI_Command_Catalog.md:702 and the Cozy Shelves alias table row cmd.git.worktree.open_files (:12495, open plus File Manager focus argument)"}
        - {command_id: cmd.git.worktree.switch, kind: compatibility_alias,
           source: "UCC-054 compatibility_only_notes; UI_Command_Catalog.md:714 (compatibility alias for select plus open until callers migrate)"}
        - {command_id: cmd.chat.worktree.open_files, kind: compatibility_alias,
           source: "CV-160 acceptance (Contracts_V0.md:11253) and the 7.1 registration note (:1889); the catalog's Open Files route through cmd.git.worktree.open (UI_Command_Catalog.md:773); UCC-230 non_definition_tokens targets it to this command"}
    - command_id: cmd.git.worktree.compare
      ucc_units: [UCC-054]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:703) per UCC-230 identity_typing"
        compare_target:
          type: object
          required: true
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [base_branch, other_worktree, pr_target, commit_range]
              provenance: gap
              gap_note: "the union discriminator; canon names the four members in prose only (UI_Command_Catalog.md:703), so the field and its value spellings are not canon"
            base_branch:
              type: string
              required: false
              default: none
              constraints: {min_length: 1, max_length: 256}
              required_when: {field: kind, in: [base_branch]}
              provenance: gap
              gap_note: "the base branch member; the SCM status payload names a base_branch field (WorktreeGitImprovement.md:297) but gives no type or bounds, and no canon names it as a compare argument; the bounds are not canon"
            other_worktree_id:
              type: id
              required: false
              default: none
              required_when: {field: kind, in: [other_worktree]}
              provenance: gap
              gap_note: "the other-worktree member; no field name in canon"
            pr_target:
              type: ref
              required: false
              default: none
              required_when: {field: kind, in: [pr_target]}
              provenance: gap
              gap_note: "the PR target member; no field name in canon"
            commit_range:
              type: object
              required: false
              default: none
              required_when: {field: kind, in: [commit_range]}
              fields:
                from_commit_oid: {type: string, required: true, default: none, constraints: {pattern: "^[0-9a-f]{40}([0-9a-f]{24})?$"}, provenance: gap, gap_note: "range start; no field name in canon, named after canon's *_commit_oid fields (head_commit_oid, baseline_commit_oid, WorktreeGitImprovement.md:297). Full object ids only: 40 hex characters (SHA-1) or 64 (SHA-256); a short id is refused. The pattern is not canon."}
                to_commit_oid: {type: string, required: true, default: none, constraints: {pattern: "^[0-9a-f]{40}([0-9a-f]{24})?$"}, provenance: gap, gap_note: "range end; as from_commit_oid"}
              provenance: gap
              gap_note: "the commit-range member; no field name in canon"
          provenance: gap
          gap_note: >-
            The compare target is a union (base branch | another worktree | PR target | commit range,
            UI_Command_Catalog.md:703). Canon names an optional compare_target in the SCM status payload
            (WorktreeGitImprovement.md:297) but gives it no shape, discriminator or member fields. Choice: a tagged
            object, kind plus the one member field that kind requires. Alternatives: (a) the compare_origin ref the
            chat consumer uses for branch-to-branch review (WorktreeGitImprovement.md:121, ACD-058); (b) leaving the
            target to Review mode settings (WorktreeGitImprovement.md:452) and keeping only the selection. W-075
            keeps exact compare targets owner runtime/view records (WorktreeGitImprovement.md:5317-5318), which
            either reading respects.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: navigation_wrapper
          gap_note: >-
            Canon states no command_kind for this row. It opens Review mode for the selected worktree
            (UI_Command_Catalog.md:703), a route/open into the diff-centric Source Control lens
            (WorktreeGitImprovement.md:452).
        - key: response_kind
          choice: local_projection
          gap_note: >-
            A route/open with no owner result: the wiring row catalog.git_worktree_compare names no request or
            result schema.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_selected or compare_target_resolvable false
            (UI_Command_Catalog.md:703), and stale_projection is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.create
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.create as mutating (DL-341). Values: two of the reserved lifecycle state names (WorktreeGitImprovement.md:299) spelled as W-075 spells them (WorktreeGitImprovement.md:5304), the two a worktree that does not exist yet can enter"
        path:
          type: path
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row says "Creates a new git worktree at specified path" (UI_Command_Catalog.md:704) but names no
            field. Choice: the caller-specified worktree path, required because the row fixes the location as
            specified. FileSafe owns normalization at run time (DL-333 resolution 11: no literal default for path).
        branch_ref:
          type: ref
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity branch_ref (UCC-230 row_groups; ref per identity_typing); W-007 creation verifies existing branches and reuses safe ones (WorktreeGitImprovement.md:1231)"
        base_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            W-007 fixes the semantics ("the configured base branch or explicit ref", WorktreeGitImprovement.md:1231)
            but names no payload field. Choice: absent means the configured base branch; present is the explicit
            ref.
        expected_lease:
          type: object
          required: false
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeCreateResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required, blocked_state_required, stale_projection]
      owner_state_codes:
        - {owner_state: dirty_worktree, code: blocked_state_required}
        - {owner_state: untracked_files, code: blocked_state_required}
        - {owner_state: protected_branch, code: blocked_state_required}
        - {owner_state: missing_remote, code: not_configured}
        - {owner_state: permission_denied, code: permission_required}
        - {owner_state: operation_in_progress, code: blocked_state_required}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Creating a worktree is a durable mutation
            (UI_Command_Catalog.md:704), UCC-230 lists it as mutating (DL-341), and W-084 binds child flows to this
            command.
        - key: field:worktree_lifecycle_state
          choice: the lifecycle state the new worktree enters, reserved or active
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say, for create, whether it
            is an observed or a target state; a worktree that does not exist yet has no observed state, so on
            create the field is the state the created worktree enters, while on the other seven mutating commands
            it is the state observed at dispatch. Canon gives no create-time state (WorktreeGitImprovement.md has
            none). The values are narrowed to reserved and active, the two states a new worktree can enter:
            blocked_preserved needs a blocked episode, released follows lineage-safe completion, archival or a
            recorded override (UI_Command_Catalog.md:711), and orphaned marks a worktree whose owner is gone, and
            none of these exists before the worktree does.
        - key: field:branch_ref
          choice: absent means the owner derives the branch per W-007
          gap_note: >-
            The overlay names branch_ref as an optional identity of the group, and W-007 implies a branch input
            (verify existing branches, reuse safe ones), but canon does not say what create does when it is absent.
        - key: field:expected_lease
          choice: a create that materializes a reserved lease presents that reservation's lease edition; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch, or an absent expected_lease where its record holds a reservation for the worktree or run the envelope names, with stale_projection, before anything is materialized; a create with no reservation omits it
          gap_note: >-
            W-082 fences every create with holder, generation, epoch, topology generation and Source Location
            (WorktreeGitImprovement.md:5653, :5666; the lease section, :888), and only the current reservation
            generation may invoke cmd.git.worktree.create (:866), after ownership is recorded as the typed lease
            (:865); W-084 sends child flows through this command (:5749). The owner's own lease record supplies
            only the current side of that comparison, and canon names no field for the caller's side.
            Optional, as on cmd.git.worktree.remove, because a create without a reservation (a Manual worktree,
            GitHub_Integration.md:160) has no lease to present.
        - key: disabled_reason_codes
          choice: [not_configured, permission_required, blocked_state_required, stale_projection]
          gap_note: >-
            The GitHub_Integration Worktree Topology disabled states, which cover cmd.git.worktree.create
            (GitHub_Integration.md:2215-2217), map through the UCC-230 owner_state_code_map to
            blocked_state_required (dirty_worktree, untracked_files, protected_branch, operation_in_progress),
            not_configured (missing_remote) and permission_required (permission_denied). The choice is the rest:
            not_configured also covers git_available false, blocked_state_required covers worktree_limit_reached
            (UI_Command_Catalog.md:704), and stale_projection is the 2.0B clause.
      aliases:
        - {command_id: cmd.worktree.provision, kind: compatibility_alias,
           source: "Commands_System.md:4087 (compatibility spelling, not registered; canonical command cmd.git.worktree.create) and the catalog's candidate compatibility and rejection table (UI_Command_Catalog.md:14253, alias intent, no new row); a thread-scoped caller may use only the existing thread wrapper (DRY_Rules.md:2312; Shared_Integration_Runtime.md:352); UCC-230 non_definition_tokens targets it to this command"}
    - command_id: cmd.git.worktree.remove
      ucc_units: [UCC-054, UCC-055]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:705) per UCC-230 identity_typing"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.remove as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720)"
        expected_lease:
          type: object
          required: false
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
        expected_owner:
          type: object
          required: false
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class the surface observed; canon's words are the prose 'lane/run/package refs' (UI_Command_Catalog.md:720), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            Safe worktree action commands "carry enough repo_id, worktree_id, optional safe_point_id, lane/run/package
            refs, blocked/recovery lineage, and blocked reason payloads to preserve stale-run and crashed-session
            safety" (UI_Command_Catalog.md:720), but canon names no field for the lane/run/package ref. Choice: the
            run, lane or package owner the dispatching surface observed, a tagged object shaped like
            cmd.git.worktree.reuse's new_owner; absent means the surface observed no run, lane or package owner. The
            owner compares it with its own record before it mutates and refuses a mismatch with stale_projection, so
            a stale view of the owner cannot act. The field names are not canon.
        expected_lineage_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry the blocked/recovery lineage but names no
            field. Choice: a ref to the blocked episode or recovery lineage record the dispatching surface observed;
            absent means it observed none. The owner compares it as it compares expected_owner. The name is not
            canon.
        expected_blocked_reason:
          type: object
          required: false
          default: none
          fields:
            family:
              type: enum
              required: true
              default: none
              values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]
              provenance: gap
              gap_note: "the blocked-reason family the surface observed, in W-075's own spelling (WorktreeGitImprovement.md:5306-5307); canon names no field for it"
            reason_ref:
              type: ref
              required: false
              default: none
              provenance: gap
              gap_note: "a ref to the full blocked reason record the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry blocked reason payloads but names no field
            or shape. Choice: the blocked reason the dispatching surface observed, as its W-075 blocked-reason family
            plus an optional ref to the full reason record; absent means the surface observed the worktree not
            blocked. The owner compares it as it compares expected_owner. The names are not canon.
        target_worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GitHub_Integration.md:2217 Worktree Topology Commands destructive confirmation field target_worktree_id (id per the UCC-230 *_id typing); the confirm-surface subject, the same worktree as worktree_id"
        expected_path:
          type: path
          required: true
          default: none
          provenance: gap
          gap_note: "GitHub_Integration.md:2217 names the destructive confirmation field expected_path and makes it required, but states no type. Choice: the vocabulary's path type; FileSafe normalizes it at run time (DL-333 resolution 11)."
        expected_branch:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "GitHub_Integration.md:2217 names the destructive confirmation field expected_branch and makes it required, but states no type or bounds. Choice: a branch-name string of 1..256 characters."
        confirmation_text:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "GitHub_Integration.md:2217 names the destructive confirmation field confirmation_text and makes it required, but states no type or bounds. Choice: a string of 1..256 characters."
        permission_snapshot_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GitHub_Integration.md:2217 Worktree Topology Commands destructive confirmation field permission_snapshot_id (id per the UCC-230 *_id typing)"
        override_record_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            Manual remove is forbidden while the worktree is active or blocked_preserved "unless explicit override
            policy allows it and records the override" (UI_Command_Catalog.md:719; UCC-055 negative_constraints),
            and W-078 requires run-owned or blocked_preserved removal to go through "the recorded override policy"
            with a double confirmation (WorktreeGitImprovement.md:5464-5465). No field names the recorded override.
            Choice: a ref to the recorded override, present only on the override ladder step.
        dirty_loss_confirmed:
          type: boolean
          required: false
          default: none
          provenance: canon
          source: >-
            Plans/WorktreeGitImprovement.md#W-078, Plans/assistant-chat-design.md#ACD-345, Plans/UI_Command_Catalog.md
            section 2.5C (UCC-054/UCC-055), and Plans/Decision_Log.md#DL-2612: manual removal of a dirty worktree
            (tracked edits or untracked files) is admitted only when dirty_loss_confirmed is true after the
            folder-specific dirty-path preview for this exact target_worktree_id, expected_path, expected_branch, and
            confirmation_text; automatic cleanup never sets this and always skips dirty worktrees; absent or false
            refuses dirty removal with blocked_state_required, changed targets fail with stale_projection, and
            detached-HEAD reachability failures or unresolved ownership/activity remain blocked_state_required.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeRemoveResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required, blocked_state_required, stale_projection]
      owner_state_codes:
        - {owner_state: protected_branch, code: blocked_state_required}
        - {owner_state: missing_remote, code: not_configured}
        - {owner_state: permission_denied, code: permission_required}
        - {owner_state: operation_in_progress, code: blocked_state_required}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Removal after gates (UI_Command_Catalog.md:705) and the W-078
            escalation ladder are durable mutations, and UCC-230 lists remove as mutating (DL-341).
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: field:expected_lease
          choice: when the surface observed a lease on the worktree it presents that lease edition; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch, or an absent expected_lease where its record holds a lease, with stale_projection, without mutation
          gap_note: >-
            W-082 fences every cleanup with holder, generation, epoch, topology generation and Source Location,
            and a stale one cannot mutate a worktree (WorktreeGitImprovement.md:5653, :5666; the lease section,
            :888); remove is physical cleanup, which follows release (:870, :891). The owner's own lease record
            supplies only the current side of that comparison, and canon names no field for the caller's side.
            Optional, unlike on cmd.git.worktree.release, because a worktree can have no lease at all (the
            Manual owner label, GitHub_Integration.md:160).
        - key: disabled_reason_codes
          choice: [not_configured, permission_required, blocked_state_required, stale_projection]
          gap_note: >-
            The Worktree Topology Commands disabled states protected_branch, missing_remote, permission_denied, and
            operation_in_progress (GitHub_Integration.md:2217) map through the UCC-230 owner_state_code_map to
            blocked_state_required, not_configured, and permission_required (DL-333 resolution 6). Reconciled under
            W-078, ACD-345, UCC-054/UCC-055, and DL-2612: dirty_worktree and untracked_files are not unconditional
            disabled states for manual cmd.git.worktree.remove because the manual flow opens the folder-specific
            dirty-path preview and admits explicit confirmed-loss removal (dirty_loss_confirmed: true); unconfirmed
            dirty dispatch, automatic dirty removal, W-077 locks, active/blocked_preserved state without override,
            detached-HEAD reachability failures, and unresolved ownership or activity remain blocked_state_required,
            git_available false is not_configured, and changed targets or stale observations fail with
            stale_projection.
      aliases: []
    - command_id: cmd.git.worktree.cleanup_assistant
      ucc_units: [UCC-054, UCC-055]
      command_kind: domain_action
      response_kind: owner_operation
      identity_exemptions:
        - field: worktree_lifecycle_state
          decision: DL-2612
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        permission_snapshot_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "Plans/WorktreeGitImprovement.md#W-084 and Plans/UI_Command_Catalog.md section 2.5C (UCC-054/UCC-055): fresh independent Permissions and FileSafe admission for the mutating cleanup sweep"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeCleanupAssistantResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required, blocked_state_required, stale_projection]
      owner_state_codes:
        - {owner_state: permission_denied, code: permission_required}
        - {owner_state: operation_in_progress, code: blocked_state_required}
      aliases: []
    - command_id: cmd.git.worktree.prune
      ucc_units: [UCC-054, UCC-055]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:706) per UCC-230 identity_typing"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.prune as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720)"
        expected_lease:
          type: object
          required: false
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
        expected_owner:
          type: object
          required: false
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class the surface observed; canon's words are the prose 'lane/run/package refs' (UI_Command_Catalog.md:720), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            Safe worktree action commands "carry enough repo_id, worktree_id, optional safe_point_id, lane/run/package
            refs, blocked/recovery lineage, and blocked reason payloads to preserve stale-run and crashed-session
            safety" (UI_Command_Catalog.md:720), but canon names no field for the lane/run/package ref. Choice: the
            run, lane or package owner the dispatching surface observed, a tagged object shaped like
            cmd.git.worktree.reuse's new_owner; absent means the surface observed no run, lane or package owner. The
            owner compares it with its own record before it mutates and refuses a mismatch with stale_projection, so
            a stale view of the owner cannot act. The field names are not canon. The approved
            request may carry the same context; the payload carries what the surface saw when it executes it.
        expected_lineage_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry the blocked/recovery lineage but names no
            field. Choice: a ref to the blocked episode or recovery lineage record the dispatching surface observed;
            absent means it observed none. The owner compares it as it compares expected_owner. The name is not
            canon.
        expected_blocked_reason:
          type: object
          required: false
          default: none
          fields:
            family:
              type: enum
              required: true
              default: none
              values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]
              provenance: gap
              gap_note: "the blocked-reason family the surface observed, in W-075's own spelling (WorktreeGitImprovement.md:5306-5307); canon names no field for it"
            reason_ref:
              type: ref
              required: false
              default: none
              provenance: gap
              gap_note: "a ref to the full blocked reason record the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry blocked reason payloads but names no field
            or shape. Choice: the blocked reason the dispatching surface observed, as its W-075 blocked-reason family
            plus an optional ref to the full reason record; absent means the surface observed the worktree not
            blocked. The owner compares it as it compares expected_owner. The names are not canon.
        approved_request_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            GI-041 makes the approved request the command's subject ("it requires the approved request as its
            subject"; direct prune execution without an approved request is invalid, GitHub_Integration.md:2600-2604)
            but names no field. Choice: a ref to the approved prune request that cmd.git.worktree.request_prune
            produced: the value of WorktreeRequestPruneResultV1.prune_request_ref once that request is approved.
        target_worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GI-041 canonical_text destructive confirmation field target_worktree_id (GitHub_Integration.md:2601; id per the UCC-230 *_id typing)"
        expected_path:
          type: path
          required: true
          default: none
          provenance: gap
          gap_note: "GI-041 names the destructive confirmation field expected_path (GitHub_Integration.md:2601) and its acceptance criterion requires all five, but canon states no type. Choice: the vocabulary's path type; FileSafe normalizes it at run time (DL-333 resolution 11)."
        expected_branch:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "GI-041 names the destructive confirmation field expected_branch (GitHub_Integration.md:2601) but states no type or bounds. Choice: a branch-name string of 1..256 characters."
        confirmation_text:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "GI-041 names the destructive confirmation field confirmation_text (GitHub_Integration.md:2601) but states no type or bounds. Choice: a string of 1..256 characters."
        permission_snapshot_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "GI-041 canonical_text destructive confirmation field permission_snapshot_id (GitHub_Integration.md:2601; id per the UCC-230 *_id typing)"
        override_record_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            Manual prune is forbidden while the worktree is active or blocked_preserved "unless explicit override
            policy allows it and records the override" (UI_Command_Catalog.md:719; UCC-055 negative_constraints;
            WorktreeGitImprovement.md:299). No field names the recorded override. Choice: a ref to the recorded
            override, present only when the override policy applies, as on cmd.git.worktree.remove.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreePruneResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required, blocked_state_required, stale_projection]
      owner_state_codes:
        - {owner_state: dirty_worktree, code: blocked_state_required}
        - {owner_state: untracked_files, code: blocked_state_required}
        - {owner_state: protected_branch, code: blocked_state_required}
        - {owner_state: missing_remote, code: not_configured}
        - {owner_state: permission_denied, code: permission_required}
        - {owner_state: operation_in_progress, code: blocked_state_required}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Prune after gates (UI_Command_Catalog.md:706) is a durable
            mutation, and UCC-230 lists it as mutating (DL-341).
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: field:expected_lease
          choice: when the surface observed a lease on the worktree it presents that lease edition; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch, or an absent expected_lease where its record holds a lease, with stale_projection, without mutation
          gap_note: >-
            W-082 fences every cleanup with holder, generation, epoch, topology generation and Source Location,
            and a stale one cannot mutate a worktree (WorktreeGitImprovement.md:5653, :5666; the lease section,
            :888); prune is physical cleanup, which follows release (:870, :891). The owner's own lease record
            supplies only the current side of that comparison, and canon names no field for the caller's side.
            Optional, unlike on cmd.git.worktree.release, because a worktree can have no lease at all (the
            Manual owner label, GitHub_Integration.md:160).
        - key: disabled_reason_codes
          choice: [not_configured, permission_required, blocked_state_required, stale_projection]
          gap_note: >-
            GI-041's six disabled states (GitHub_Integration.md:2602-2603) map through the UCC-230
            owner_state_code_map to blocked_state_required, not_configured and permission_required (DL-333
            resolution 6). The choice is the rest: the W-077 locked refusal and the row's other preconditions
            (UI_Command_Catalog.md:706) are blocked_state_required, git_available false is not_configured, and
            stale_projection is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.request_prune
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:707) per UCC-230 identity_typing"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720); GI-041 gates the request form on safe-point awareness (GitHub_Integration.md:2598), and the cmd.git.worktree.prune that executes the request carries the same optional field"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeRequestPruneResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. It is its own command since DL-333 resolution 5, the
            approval-request phase of the two-phase prune flow (GI-041): it writes a durable prune request without
            mutating the worktree, and UCC-230 lists it as a domain_action under not_mutating (DL-341).
        - key: omitted:worktree_lifecycle_state
          choice: omitted
          gap_note: >-
            The overlay requires worktree_lifecycle_state only "when mutating worktree state"
            (UI_Command_Catalog.md:8851); the row says the command acts "without mutating it" (:707), GI-041 says
            "request_prune never mutates worktree state", and UCC-230 lists it under not_mutating (DL-341).
        - key: disabled_reason_codes
          choice: [not_configured, permission_required, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. GI-041 gates the request form on ownership badges, admin
            override policy, prune protection defaults and safe-point awareness (GitHub_Integration.md:2597-2598);
            those map to permission_required and blocked_state_required. not_configured covers git_available false
            (UI_Command_Catalog.md:707), and stale_projection is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.reuse
      ucc_units: [UCC-054, UCC-055]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:708) per UCC-230 identity_typing"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.reuse as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720)"
        expected_lease:
          type: object
          required: false
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
        expected_owner:
          type: object
          required: false
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class the surface observed; canon's words are the prose 'lane/run/package refs' (UI_Command_Catalog.md:720), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            Safe worktree action commands "carry enough repo_id, worktree_id, optional safe_point_id, lane/run/package
            refs, blocked/recovery lineage, and blocked reason payloads to preserve stale-run and crashed-session
            safety" (UI_Command_Catalog.md:720), but canon names no field for the lane/run/package ref. Choice: the
            run, lane or package owner the dispatching surface observed, a tagged object shaped like
            cmd.git.worktree.reuse's new_owner; absent means the surface observed no run, lane or package owner. The
            owner compares it with its own record before it mutates and refuses a mismatch with stale_projection, so
            a stale view of the owner cannot act. The field names are not canon. On reuse it is
            the current owner being replaced; new_owner is the incoming one.
        expected_lineage_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry the blocked/recovery lineage but names no
            field. Choice: a ref to the blocked episode or recovery lineage record the dispatching surface observed;
            absent means it observed none. The owner compares it as it compares expected_owner. The name is not
            canon.
        expected_blocked_reason:
          type: object
          required: false
          default: none
          fields:
            family:
              type: enum
              required: true
              default: none
              values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]
              provenance: gap
              gap_note: "the blocked-reason family the surface observed, in W-075's own spelling (WorktreeGitImprovement.md:5306-5307); canon names no field for it"
            reason_ref:
              type: ref
              required: false
              default: none
              provenance: gap
              gap_note: "a ref to the full blocked reason record the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry blocked reason payloads but names no field
            or shape. Choice: the blocked reason the dispatching surface observed, as its W-075 blocked-reason family
            plus an optional ref to the full reason record; absent means the surface observed the worktree not
            blocked. The owner compares it as it compares expected_owner. The names are not canon.
        new_owner:
          type: object
          required: true
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class of the union; canon's words are the prose 'run/lane/package owner' (UI_Command_Catalog.md:708), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference; no field name in canon"
          provenance: gap
          gap_note: >-
            The new owner is a run | lane | package union (UI_Command_Catalog.md:708) with no field or
            discriminator. Choice: a tagged object, kind plus owner_ref. The 2.5C rule that safe actions carry
            "lane/run/package refs" (UI_Command_Catalog.md:720) names the same concepts without field names.
        override_record_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            Manual reuse is forbidden while the worktree is active or blocked_preserved "unless explicit override
            policy allows it and records the override" (UI_Command_Catalog.md:719; UCC-055 negative_constraints),
            and "Manual /prune/reuse remains blocked while ownership is active or blocked_preserved unless override
            policy records the ownership change" (WorktreeGitImprovement.md:299). No field names the recorded
            override. Choice: a ref to the recorded override, present only when the override policy applies, as on
            cmd.git.worktree.remove.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeReuseResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Rebinding a clean worktree to a new owner after gates
            (UI_Command_Catalog.md:708) is a durable ownership mutation, and UCC-230 lists it as mutating (DL-341).
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: field:expected_lease
          choice: when the surface observed a lease on the worktree it presents that lease edition; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch, or an absent expected_lease where its record holds a lease, with stale_projection, without mutation
          gap_note: >-
            W-082 fences every attach with holder, generation, epoch, topology generation and Source Location,
            and a stale one cannot mutate a worktree (WorktreeGitImprovement.md:5653, :5666; the lease section,
            :888); reuse rebinds the worktree to a new owner, a scope change that needs an explicit ownership
            transfer or a new lease (:889). The owner's own lease record supplies only the current side of that
            comparison, and canon names no field for the caller's side.
            Optional, unlike on cmd.git.worktree.release, because a clean worktree can have no lease at all (the
            Manual owner label, GitHub_Integration.md:160).
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false;
            blocked_state_required covers ownership_resolvable, worktree_clean or lineage_gate_passed false
            (UI_Command_Catalog.md:708) and the W-077 locked refusal; stale_projection is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.recover
      ucc_units: [UCC-054, UCC-055]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:709) per UCC-230 identity_typing"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.recover as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720); safe-point restore is a named lifecycle trigger (WorktreeGitImprovement.md:299)"
        expected_lease:
          type: object
          required: false
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
        expected_owner:
          type: object
          required: false
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class the surface observed; canon's words are the prose 'lane/run/package refs' (UI_Command_Catalog.md:720), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            Safe worktree action commands "carry enough repo_id, worktree_id, optional safe_point_id, lane/run/package
            refs, blocked/recovery lineage, and blocked reason payloads to preserve stale-run and crashed-session
            safety" (UI_Command_Catalog.md:720), but canon names no field for the lane/run/package ref. Choice: the
            run, lane or package owner the dispatching surface observed, a tagged object shaped like
            cmd.git.worktree.reuse's new_owner; absent means the surface observed no run, lane or package owner. The
            owner compares it with its own record before it mutates and refuses a mismatch with stale_projection, so
            a stale view of the owner cannot act. The field names are not canon. Recover
            reads the stored lineage itself (UI_Command_Catalog.md:709), and ownership may resolve to unknown
            ownership; these fields carry what the surface saw, so the owner can tell a view older than its record.
        expected_lineage_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry the blocked/recovery lineage but names no
            field. Choice: a ref to the blocked episode or recovery lineage record the dispatching surface observed;
            absent means it observed none. The owner compares it as it compares expected_owner. The name is not
            canon.
        expected_blocked_reason:
          type: object
          required: false
          default: none
          fields:
            family:
              type: enum
              required: true
              default: none
              values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]
              provenance: gap
              gap_note: "the blocked-reason family the surface observed, in W-075's own spelling (WorktreeGitImprovement.md:5306-5307); canon names no field for it"
            reason_ref:
              type: ref
              required: false
              default: none
              provenance: gap
              gap_note: "a ref to the full blocked reason record the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry blocked reason payloads but names no field
            or shape. Choice: the blocked reason the dispatching surface observed, as its W-075 blocked-reason family
            plus an optional ref to the full reason record; absent means the surface observed the worktree not
            blocked. The owner compares it as it compares expected_owner. The names are not canon.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeRecoverResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Reopening or rebinding from stored lineage, with the unknown
            ownership marking (UI_Command_Catalog.md:709), is a durable recovery mutation, and UCC-230 lists it as
            mutating (DL-341).
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: field:expected_lease
          choice: when the surface observed a lease on the worktree it presents that lease edition; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch, or an absent expected_lease where its record holds a lease, with stale_projection, without mutation
          gap_note: >-
            W-082 fences reconciliation as it fences release: a stale holder, generation, epoch, topology
            generation or Source Location cannot reconcile a replacement lease or mutate a worktree
            (WorktreeGitImprovement.md:5653, :5666; the lease section, :888, :892). The owner's own lease record
            supplies only the current side of that comparison, and canon names no field for the caller's side.
            Optional, unlike on cmd.git.worktree.release, because recover runs where ownership may not resolve
            after restart (UI_Command_Catalog.md:709), so the surface may have observed no lease.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_selected false (UI_Command_Catalog.md:709), and stale_projection
            is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.focus_lineage
      ucc_units: [UCC-054]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:710) per UCC-230 identity_typing"
        lineage_target:
          type: enum
          required: false
          default: none
          values: [owner_run, branch_lineage, receipt, orphaned_tombstone]
          provenance: gap
          gap_note: >-
            Which lineage context to focus ("owner run, branch lineage, receipt, or /orphaned tombstone context",
            UI_Command_Catalog.md:710) has no field, and canon spells the members in prose only, so these value
            spellings are not canon. Choice: an enum, absent when the command focuses the row's default lineage
            context; orphaned_tombstone stands for the "/orphaned tombstone" prose. A typed ref per member is the
            alternative.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: navigation_wrapper
          gap_note: >-
            Canon states no command_kind for this row. It focuses a lineage context without mutating it
            (UI_Command_Catalog.md:710), a route/open.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            A route/open with no owner result: the wiring row catalog.git_worktree_focus_lineage names no request or
            result schema.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_selected false (UI_Command_Catalog.md:710), and stale_projection
            is the 2.0B clause.
      aliases: []
    - command_id: cmd.git.worktree.release
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:711) per UCC-230 identity_typing"
        worktree_lifecycle_state:
          type: enum
          required: true
          default: none
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.release as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        safe_point_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity safe_point_id; safe worktree action commands carry optional safe_point_id (UI_Command_Catalog.md:720); safe-point-preserved worktrees stay reserved until an explicit release (WorktreeGitImprovement.md:295)"
        expected_lease:
          type: object
          required: true
          default: none
          fields:
            lease_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the lease the surface observed: the Worktree lease extension's lease_id (WorktreeGitImprovement.md:886; W-082 preserved token, :5682), typed id by the UCC-230 _id rule; canon does not make it an arg"
            holder_identity_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the holder the surface observed, W-082's holder fence (WorktreeGitImprovement.md:5653) under the shared lease record's name holder_identity_ref (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease generation the surface observed, W-082's generation fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's generation, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            epoch:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the lease epoch the surface observed, W-082's epoch fence (WorktreeGitImprovement.md:5653), named and typed as the shared lease record's epoch, an integer from 0 (Plans/shared_runtime_contracts.schema.json#/$defs/runtime_resource_lease); canon does not make it an arg"
            topology_generation:
              type: integer
              required: true
              default: none
              constraints: {minimum: 0}
              provenance: gap
              gap_note: "the TopologyGeneration the lease binds (WorktreeGitImprovement.md:884), W-082's topology generation fence (:5653), spelled and typed as the shared command request envelope's topology_generation (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope); canon does not make it an arg"
            source_location_id:
              type: id
              required: true
              default: none
              provenance: gap
              gap_note: "the SourceLocationId the lease binds exactly (WorktreeGitImprovement.md:884), W-082's Source Location fence (:5653), spelled as the shared command request envelope's source_location_id (Plans/shared_runtime_command_contracts.schema.json#/$defs/command_request_envelope) and typed id by the UCC-230 _id rule; canon does not make it an arg"
          provenance: gap
          gap_note: >-
            W-082 names the lease fences (holder, generation, epoch, topology generation and Source Location,
            WorktreeGitImprovement.md:5653) and the Worktree lease extension names lease_id (:886), but canon
            names no arg that carries the values a caller expects, and no typed carrier binds them for a
            worktree command: the shared runtime_resource_lease is the lease record itself and has no topology
            generation or Source Location, and the UICommand envelope carries none of the six. Choice: one
            object holding the six values the dispatching surface observed, each named as canon's lease
            records name it; the object's name and shape are not canon.
        expected_owner:
          type: object
          required: false
          default: none
          fields:
            kind:
              type: enum
              required: true
              default: none
              values: [run, lane, package]
              provenance: gap
              gap_note: "the owner class the surface observed; canon's words are the prose 'lane/run/package refs' (UI_Command_Catalog.md:720), so the field and its value spellings are not canon"
            owner_ref:
              type: ref
              required: true
              default: none
              provenance: gap
              gap_note: "the run, lane or package reference the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            Safe worktree action commands "carry enough repo_id, worktree_id, optional safe_point_id, lane/run/package
            refs, blocked/recovery lineage, and blocked reason payloads to preserve stale-run and crashed-session
            safety" (UI_Command_Catalog.md:720), but canon names no field for the lane/run/package ref. Choice: the
            run, lane or package owner the dispatching surface observed, a tagged object shaped like
            cmd.git.worktree.reuse's new_owner; absent means the surface observed no run, lane or package owner. The
            owner compares it with its own record before it mutates and refuses a mismatch with stale_projection, so
            a stale view of the owner cannot act. The field names are not canon. The W-082
            lease fences travel in expected_lease; this field adds the run, lane or package owner the surface
            saw.
        expected_lineage_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry the blocked/recovery lineage but names no
            field. Choice: a ref to the blocked episode or recovery lineage record the dispatching surface observed;
            absent means it observed none. The owner compares it as it compares expected_owner. The name is not
            canon.
        expected_blocked_reason:
          type: object
          required: false
          default: none
          fields:
            family:
              type: enum
              required: true
              default: none
              values: [approval-gated, policy-blocked, preflight-blocked, auth-blocked, governance-blocked, stale-data-blocked]
              provenance: gap
              gap_note: "the blocked-reason family the surface observed, in W-075's own spelling (WorktreeGitImprovement.md:5306-5307); canon names no field for it"
            reason_ref:
              type: ref
              required: false
              default: none
              provenance: gap
              gap_note: "a ref to the full blocked reason record the surface observed; no field name in canon"
          provenance: gap
          gap_note: >-
            UI_Command_Catalog.md:720 asks safe worktree actions to carry blocked reason payloads but names no field
            or shape. Choice: the blocked reason the dispatching surface observed, as its W-075 blocked-reason family
            plus an optional ref to the full reason record; absent means the surface observed the worktree not
            blocked. The owner compares it as it compares expected_owner. The names are not canon.
        override_record_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row releases ownership after "lineage-safe completion, archival, or an explicit recorded override"
            (UI_Command_Catalog.md:711), but no field names the recorded override. Choice: a ref to the recorded
            override, present only on the explicit-override path.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeReleaseResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, blocked_state_required, stale_projection]
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: >-
            Canon states no command_kind for this row. Releasing runtime ownership changes durable ownership
            eligibility (UI_Command_Catalog.md:711; W-082 keeps release distinct from physical cleanup), and UCC-230
            lists it as mutating (DL-341).
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: disabled_reason_codes
          choice: [not_configured, blocked_state_required, stale_projection]
          gap_note: >-
            Canon names no disabled set for this row. not_configured covers git_available false,
            blocked_state_required covers worktree_selected or ownership_resolvable false (UI_Command_Catalog.md:711),
            and stale_projection is the 2.0B clause.
        - key: field:expected_lease
          choice: the caller presents the lease edition it observed; the owner compares lease_id, holder, generation, epoch, topology generation and Source Location with its current lease record and refuses any mismatch with stale_projection, without mutation
          gap_note: >-
            W-082 fences every release with holder, generation, epoch, topology generation and Source Location,
            and a stale one cannot release (WorktreeGitImprovement.md:5653, :5666); the lease section makes
            release compare all applicable fences and generation-checked (:888, :891). The owner's own lease
            record supplies only the current side of that comparison: after a same-holder renewal advances the
            generation (:889), a release prepared for the earlier generation would otherwise carry the same args
            as one prepared for the current one. Canon names no field for the caller's side, and no existing
            typed carrier binds it.
            Required here, because release releases runtime ownership (UI_Command_Catalog.md:711), and runtime
            ownership is recorded as the typed lease before anything is created (WorktreeGitImprovement.md:865;
            W-082, :5653), so a worktree with runtime ownership to release has a lease the surface observed. A
            worktree with no lease (the Manual owner label, GitHub_Integration.md:160) has no runtime ownership
            to release; canon does not say whether release is offered on one.
      aliases:
        - {command_id: cmd.worktree.release, kind: compatibility_alias,
           source: "Commands_System.md:4088 (compatibility spelling, not registered; canonical command cmd.git.worktree.release) and the catalog's candidate compatibility and rejection table (UI_Command_Catalog.md:14253, alias intent, no new row); DRY_Rules.md:2313 and Shared_Integration_Runtime.md:353 normalize it to this command; UCC-230 non_definition_tokens targets it to this command"}
    - command_id: cmd.git.worktree.lock
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        scm_backend:
          type: enum
          required: false
          default: git
          values: [git, jujutsu]
          provenance: gap
          gap_note: "which of the two forms this request takes. The two values are those of Plans/source_control_contracts.schema.json#/$defs/scm_backend, but canon names no such argument on a worktree command. Left out means git, so a Git request stays as it was (DL-2642)"
        worktree_id:
          type: id
          required: false
          default: none
          required_when: {field: scm_backend, in: [git]}
          forbidden_when: {field: scm_backend, in: [jujutsu]}
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_selected (UI_Command_Catalog.md:712; Cozy Shelves Worktree and GitHub PR row cmd.git.worktree.lock, :12628) per UCC-230 identity_typing"
        workspace_id:
          type: id
          required: false
          default: none
          required_when: {field: scm_backend, in: [jujutsu]}
          forbidden_when: {field: scm_backend, in: [git]}
          provenance: canon
          source: "W-077 canonical_text: 'its repo_id and workspace_id name it'; JJI-002 names the workspace_id of a Jujutsu workspace"
        worktree_lifecycle_state:
          type: enum
          required: false
          default: none
          required_when: {field: scm_backend, in: [git]}
          forbidden_when: {field: scm_backend, in: [jujutsu]}
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.lock as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
        reason:
          type: string
          required: true
          default: none
          constraints: {min_length: 1}
          provenance: canon
          source: "W-077 canonical_text: 'Lock requires a reason string, stored and displayed with the lock' (WorktreeGitImprovement.md:5414); a required reason is non-empty"
      identity_exemptions:
        - field: worktree_lifecycle_state
          decision: DL-2642
          reason: "a Jujutsu workspace has no Git worktree lifecycle state (W-077)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeLockResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [stale_projection]
      judgments:
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: omitted:lock_provenance
          choice: omitted
          gap_note: >-
            W-077 says "Every lock records provenance as user or run-owned" (WorktreeGitImprovement.md:5415) but names
            no field. This command is the user's lock action; run-owned locks are the system's auto-lock while a run,
            lane or package owns the worktree. So the owner records user provenance from the envelope actor_ref, and
            the payload carries no provenance field.
        - key: omitted:expected_lease
          choice: omitted
          gap_note: >-
            W-082's lease fences guard create, attach, renew, result capture, merge, release and cleanup
            (WorktreeGitImprovement.md:5652-5654; the lease section, :888); a lock is not among them, so canon does not
            require the caller's expected lease edition here. W-082's acceptance criterion bars a stale lease
            holder from mutating a worktree (:5666); a user lock is not made under a lease, so it does not reach
            this command. A run-owned lock is the system's auto-lock while
            a run, lane or package owns the worktree (W-077, :5415), not this user action.
        - key: omitted:expected_operation_id
          choice: omitted
          gap_note: >-
            JJI-003 has every Jujutsu mutation carry the expected operation. A lock of a Jujutsu workspace is Puppet
            Master's own record and runs no Jujutsu command (W-077), so no operation can be stale and the payload names none.
      aliases: []
    - command_id: cmd.git.worktree.unlock
      ucc_units: [UCC-054]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity repo_id (always); UCC-230 envelope common optional repo_id restated required"
        scm_backend:
          type: enum
          required: false
          default: git
          values: [git, jujutsu]
          provenance: gap
          gap_note: "which of the two forms this request takes. The two values are those of Plans/source_control_contracts.schema.json#/$defs/scm_backend, but canon names no such argument on a worktree command. Left out means git, so a Git request stays as it was (DL-2642)"
        worktree_id:
          type: id
          required: false
          default: none
          required_when: {field: scm_backend, in: [git]}
          forbidden_when: {field: scm_backend, in: [jujutsu]}
          provenance: canon
          source: "overlay UCC-054..UCC-055 optional identity worktree_id; made required by the row precondition worktree_locked (UI_Command_Catalog.md:713; Cozy Shelves Worktree and GitHub PR row cmd.git.worktree.unlock, :12629): the locked worktree is the subject, per UCC-230 identity_typing"
        workspace_id:
          type: id
          required: false
          default: none
          required_when: {field: scm_backend, in: [jujutsu]}
          forbidden_when: {field: scm_backend, in: [git]}
          provenance: canon
          source: "W-077 canonical_text: 'its repo_id and workspace_id name it'; JJI-002 names the workspace_id of a Jujutsu workspace"
        worktree_lifecycle_state:
          type: enum
          required: false
          default: none
          required_when: {field: scm_backend, in: [git]}
          forbidden_when: {field: scm_backend, in: [jujutsu]}
          values: [reserved, active, blocked_preserved, released, orphaned]
          provenance: canon
          source: "overlay UCC-054..UCC-055 required identity worktree_lifecycle_state when mutating; UCC-230 lists cmd.git.worktree.unlock as mutating (DL-341). Values: WorktreeGitImprovement.md:299 spelled as W-075 spells them (:5304)"
      identity_exemptions:
        - field: worktree_lifecycle_state
          decision: DL-2642
          reason: "a Jujutsu workspace has no Git worktree lifecycle state (W-077)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:WorktreeUnlockResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [stale_projection, permission_required]
      judgments:
        - key: field:worktree_lifecycle_state
          choice: the worktree's lifecycle state as observed at dispatch, which the owner compares before it mutates
          gap_note: >-
            Canon requires the field when a command mutates worktree state but does not say whether it is the
            observed or the target state.
        - key: error_codes
          choice: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
          gap_note: >-
            The narrowing rule adds blocked_state_required only when the disabled reasons include it, and the
            row's disabled reasons are stale_projection and permission_required (Cozy Shelves row
            cmd.git.worktree.unlock, UI_Command_Catalog.md:12629). W-077 says unlock of a run-owned lock while the
            owner is live "is refused with a blocked explanation naming the owner" (WorktreeGitImprovement.md:5418-5419);
            that refusal happens at dispatch, so blocked_state_required is added for it to travel in.
        - key: omitted:expected_lease
          choice: omitted
          gap_note: >-
            W-082's lease fences guard create, attach, renew, result capture, merge, release and cleanup
            (WorktreeGitImprovement.md:5652-5654; the lease section, :888); an unlock is not among them, so canon does not
            require the caller's expected lease edition here. W-082's acceptance criterion bars a stale lease
            holder from mutating a worktree (:5666); a user unlock is not made under a lease, so it does not
            reach this command. Unlocking a run-owned lock while its owner is live
            is refused from the owner's own lock record (W-077, :5418-5419), not from a caller-supplied fence.
        - key: omitted:expected_operation_id
          choice: omitted
          gap_note: >-
            JJI-003 has every Jujutsu mutation carry the expected operation. A lock of a Jujutsu workspace is Puppet
            Master's own record and runs no Jujutsu command (W-077), so no operation can be stale and the payload names none.
      aliases: []
  results:
    WorktreeSelectResultV1:
      fields:
        worktree_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the worktree now selected"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt; the wiring row requires a receipt effect (catalog.git_worktree_select, cmd.git.worktree.select.dispatch_receipt)"}
    WorktreeCreateResultV1:
      fields:
        worktree_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the created worktree"}
        worktree_path: {type: path, required: true, default: none, provenance: gap, gap_note: "the worktree path as materialized; named after the SCM status payload field worktree_path (WorktreeGitImprovement.md:297), which states no type"}
        branch_name: {type: string, required: true, default: none, constraints: {min_length: 1, max_length: 256}, provenance: gap, gap_note: "the branch the worktree was created on; named after the SCM status payload field branch_name (WorktreeGitImprovement.md:297), which states no type or bounds"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_create)"}
    WorktreeRemoveResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_remove)"}
    WorktreeCleanupAssistantResultV1:
      fields:
        removed: {type: integer, required: true, default: none, constraints: {minimum: 0}, provenance: canon, source: "Plans/Settings_System.md Workspace cleanup Clean up now result count and Plans/Decision_Log.md#DL-2612: number of eligible assistant worktree folders removed while preserving branches and commits"}
        kept: {type: integer, required: true, default: none, constraints: {minimum: 0}, provenance: canon, source: "Plans/Settings_System.md Workspace cleanup Clean up now result count and Plans/Decision_Log.md#DL-2612: number of assistant worktrees kept because no enabled rule matched, a W.7/W.8 protection applied, or the folder had tracked edits or untracked files (a per-folder skip, never a disabled reason for the sweep)"}
        unlinked: {type: integer, required: true, default: none, constraints: {minimum: 0}, provenance: canon, source: "Plans/Settings_System.md Workspace cleanup Clean up now result count and Plans/Decision_Log.md#DL-2612: number of unlinked worktree folders left alone for Source Control or Doctor review"}
        receipt_ref: {type: ref, required: true, default: none, provenance: canon, source: "Plans/WorktreeGitImprovement.md#W-095 and Plans/Wiring_Matrix.production.json catalog.git_worktree_cleanup_assistant: dispatch receipt for the cleanup sweep"}
    WorktreePruneResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_prune)"}
    WorktreeRequestPruneResultV1:
      fields:
        prune_request_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the produced prune request, the subject cmd.git.worktree.prune executes once approved, where it is the value of approved_request_ref (GI-041, GitHub_Integration.md:2599-2600)"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_request_prune)"}
    WorktreeReuseResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_reuse)"}
    WorktreeRecoverResultV1:
      fields:
        worktree_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the recovered or rebound worktree; ownership may resolve to the unknown ownership marking (UI_Command_Catalog.md:709)"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_recover)"}
    WorktreeReleaseResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_release)"}
    WorktreeLockResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_lock)"}
    WorktreeMergeResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID5d decided by the owner: required custody-preserving operation receipt identifying the verified outcome, approved result and exact target. Failure preserves W-081 result custody, never a success-shaped receipt.'}
    WorktreeRepairResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: canon, source: 'Plans/Decision_Log.md#DL-471, Q-ID7b decided by the owner: operation receipt on an admitted successful repair only; handler_unavailable is a UICommandResponse error with no fabricated owner result.'}
    WorktreeUnlockResultV1:
      fields:
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.git_worktree_unlock)"}
```

## Addendum — Managed planning paths in Git operations (2026-12-02)

### W-096 - Managed Planning Paths At Git Effect Boundaries

```yaml
plan_unit_id: W-096
unit_type: invariant
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: |-
  This is the common managed-path rule for Puppet Master Git writers. Resolve the paths for the exact Project and repository binding. The managed set is .puppet-master/project/** (the entire package projection, POA-052), .puppet-master/plans/** and its configured unit-plan outputs (M-062), and the interview outputs .puppet-master/interview/requirements-complete.md (M-062 and MiscPlan §9.1.14), .puppet-master/interview/test-strategy.md and its machine-readable companion .puppet-master/interview/test-strategy.json (N2-044 and N2-067), and .puppet-master/interview/gui-testing-plan.md when that fallback is used (N2-057). Apply the same managed-path rule to both test-strategy files. OSI-034 reads the JSON from the bound working tree when present, independent of Git tracking or commit state. For each managed logical Markdown or text path, including configured locations, include its adjacent <path>.docset/** subtree under the Document Packaging Policy and POA-011. Derive that exact sibling from the logical path when binding and inspecting; the pointer file need not have changed. A live working-tree planning writer must declare its other exact managed paths to this same rule before emitting them. .puppet-master/start-chain/ and the old .puppet-master/requirements/ writer are retired staging routes. Sibling evidence, unrelated interview/research outputs, root state files and explicit exports outside the managed set follow their ordinary rules.

  Under the admitted writer lease and index currentness fence, every Puppet Master-made commit selects its staged changes with managed paths excluded, including previously staged entries. The fence covers greenfield baselines, tier commits, the Source Control Commit action, and commits made by merge or finalization. Check the selected staged delta against pinned HEAD, the pinned empty-tree baseline when HEAD is unborn, or the amended commit's parent for an amend. Unstage only managed entries staged by Puppet Master. Preserve the person's working files and index, including staging outside the commit's selection, and preserve a reviewed tracking removal for this exact Git state. If safe selection is unavailable, refuse. A local exclude supplies no admission.

  Apply the same admission before any change makes commits reachable or publishes them. It covers Assistant Merge §W.8.3 with or without a pre-merge test in every strategy (squash, merge commit, or rebase then --ff-only), §W.9.2 and §W.9.3, project-scope cmd.git.worktree.merge, cmd.source_control.branch.merge (SCS-107), cmd.source_control.remote.sync local reconciliation under SCS-025 and W-073, and H-016 and W-072 finalization. It also covers every GI-031 push and PR create or update, cmd.git.push, cmd.source_control.remote.publish, cmd.forge.review.create, cmd.forge.review.merge and its cmd.source_control.pr.merge alias, and the §W.8.6 cmd.chat.worktree.pr auto-push before the PR operation. Pin the receiving ref for a push and the proposed PR base for a PR. For a new ref use the verified promotion baseline. A published branch still needs the PR-base inspection. For cmd.forge.review.merge (including cmd.source_control.pr.merge), inspect the review's exact outgoing range (the FGI-004 review_revision head_revision against the pinned current target) before dispatching the merge request, bind the existing confirmation.expected_revision_ref to that exact inspected head with no new provider field so the Forge owner submits the merge conditioned on that head, and refuse when the selected provider cannot condition the merge on the inspected head so Puppet Master cannot hold admission before the target advances.

  Check the prospective squash tree. For a history-preserving update, including a fast-forward or merge commit, inspect every newly reachable commit for managed changes, including an edit reverted later in that history. Inherited unchanged paths pass. cmd.source_control.branch.merge inspects the incoming commits before it starts, so a merge that stops at conflicts has passed this check already, and its preview carries the person's answer, so that they see what Leave out leaves over before they press Merge (SCS-107); the commit that finishes it is checked as pm_commit. Let native Git execute its normal hooks. The final fence inspects the exact commit Git produced after the hooks ran under the writer lease, before the target ref advances. For history-preserving merges this includes the exact candidate's newly reachable history. Advance the target ref only after admission, and refuse if the writer cannot enforce that order. Keep the person's files and index throughout.

  A carried managed change blocks before effect and offers one exact recovery decision: "Leave out the plan-file changes" (default) or "Keep them as my own files" (explicit). Leave-out preserves working files and source history, rebuilds without the carried changes, and rechecks the rebuilt identity and any required test gate. Keep binds express human consent to the reviewed candidate or range and exact paths at both the commit and ref update boundaries. Keep excludes every other managed entry and later regenerations still follow the managed-path rule. Refuse when the reviewed consent no longer matches or either choice cannot be applied safely. Revalidate the exact identity, writer lease and currentness before effect. Tests, test overrides, grants and default choices supply no consent.

  Publish a reviewed tracking removal as reviewed_tracking_removal with ordinary publication authority. Its consent_ref resolves directly to the completed stop_tracking_managed_plans_result operation_receipt_ref, which supplies the exact removed paths, prior blobs, preview binding and observed HEAD. The deletion commit descends from that HEAD under its exact commit authority, and the push range carries that deletion commit for the bound target and covers only those deletions. Inspect every outgoing commit for other managed changes.

  Issue one W-096 managed_path_admission_record per attempted boundary in Plans/git_adapter_command_contracts.schema.json. It binds the boundary kind, its own result kind and ID, requested target, observed destination OID, inspected identity, inspected and carried paths, decision, consent and outcome. The inspection identity is a candidate commit, outgoing range or prospective tree. A recovery records a distinct rebuilt identity of the same kind. An early refusal records the requested destination, reason and only observed identities. Resolve the exact pm.w096.admission/<record_id> reference from H-016 evidence_refs. A successful finalization or promotion agrees with the admission outcome and the admitted or recovered commit or range head. Skipped finalization and not_applicable promotion need no record.

  The existing result owns each effect. For records without an evidence-reference list, join from the admission record by the exact boundary kind and result identity: source_control_operation_receipt (Plans/source_control_contracts.schema.json#/$defs/operation_receipt, receipt_id) for cmd.git.commit, WorktreeMergeResultV1 (receipt_ref resolving its source_control_contracts operation_receipt) for cmd.git.worktree.merge, git_command_receipt (command_instance_id, with the branch_merge boundary) for cmd.source_control.branch.merge, ChatWorktreeMergeResultV1 (exact merge_ref and receipt_ref resolving its UICommandResponse dispatch receipt and ACD-619 merged or merge_failed payload), ChatWorktreePrResultV1 (exact optional pr_ref and receipt_ref resolving its UICommandResponse dispatch receipt and ACD-620 pr_created or pr_failed payload, binding only the PR operation), GitRemotePublicationResultV2 (operation_id, including the §W.8.6 auto-push as a GI-031 push carried out through the Git adapter's remote publication under SCS-024), source_control_command_result_v2 (operation_id) and forge_command_result (operation_id, covering both pr_create_or_update and forge_review_merge). Resolve exactly one record per attempted boundary, with separate records for the §W.8.6 auto-push and PR creation. Do not report an admitted effect when the resolved record denies it.

  Source Control owns "Stop tracking Puppet Master's plan files". The pending tracking state is part of the authorized Source Control status projection for desktop, remote Clients and headless callers. It carries the exact binding, Git worktree, HEAD and index generation, managed paths still tracked, exclusion/refresh status and current availability or refusal reason. POA-052 consumes that projection for the notice. No notice, bind, rebind, refresh, automation grant or headless request implies consent.

  The single Source Control route cmd.source_control.stop_tracking_managed_plans takes the SCS-024 git_command_scope, exact selection from that status, and an explicit human confirmation ref bound to the preview_id of an immutable stop_tracking_managed_plans_preview. Under the Git writer lease and existing permission and FileSafe checks, preflight the bound worktree's own index, validate selected paths and review current HEAD, index and disk before making any change. Refuse the entire request on stale selection, missing or mismatched consent, invalid path, conflict, denied authority or an unsupported or unavailable writer. If a selected path has no index entry, it is unavailable. If the index blob matches neither HEAD nor disk, refuse and name the path, including when HEAD or disk is absent. A version absent from HEAD, the index or disk has a null blob OID. Never discard a staged-only version to perform tracking removal. JJI-004 still fences colocation.

  A successful action stages only the reviewed tracking removals in that index and preserves all files on disk and unrelated staged entries. It returns the affected paths and their prior blobs, observed HEAD, bound preview ref, post-index generation and operation receipt and refreshes the pending tracking projection. The person can review and commit the staged removal through the normal commit route. A refusal returns the exact reason and affected path where applicable with no partial change. An interrupted write with an unverified effect returns effect_unknown and uses existing reconciliation before retry. Replays return the same receipt under the existing idempotency and return-context rules. The native handler is unavailable until its owner evidence exists.
gui_related: true
gui_classification_reason: Defines the Source Control action and the choices shown when a merge or promotion carries plan changes.
split_recommended: false
depends_on: [W-022, W-072, SCS-024, JJI-004, M-011, M-062]
unblocks: []
acceptance_criteria:
  - "cmd.source_control.branch.merge of a branch that carries .puppet-master/project/plan.md is blocked before anything changes, with the two choices, while its preview carries no answer, and its branch_merge record says blocked. A branch without managed paths merges and has one admitted record. Wrong: the merge stops at a conflict elsewhere and the plan file stands in the working folder."
  - Automatic and user-initiated commits check pre-staged managed changes, including on tracked and re-included paths. Preserve the person's index and working files and permit their reviewed tracking removal.
  - Every named ref update or publication checks the exact effect identity under the lease. History-preserving updates inspect an intermediate edit even when later reverted. Squash checks the prospective tree and the exact post-hook commit before advancing the target. Tests and overrides leave that inspection in place.
  - Keep is scoped to the reviewed candidate and paths at commit and ref update. A reviewed tracking removal carries only authorized deletions. Each admission is bound to the applicable boundary result.
  - Stop tracking requires current file and index identities and explicit human consent. A staged-only blob yields a path-specific refusal with no index change, including when HEAD or disk is absent. In linked worktrees only the selected worktree's index changes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm_git_adapter_commands.py
  - Future Git commit, finalization, promotion and stop-tracking native owner fixtures
risk_class: plan_package_accidental_commit
reasoning_tier: high
context_scope: git_managed_planning_paths
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/plans_to_code_handoff.schema.json, Plans/git_adapter_command_contracts.schema.json, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: git_managed_planning_paths, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2617
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 19 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a branch can be merged into the current one in the app, with a preview first.'
preserved_exact_tokens:
  - .puppet-master/project/**
  - .puppet-master/plans/**
  - .puppet-master/interview/test-strategy.json
  - managed_path_admission_record
  - pm.w096.admission/<record_id>
  - stop_tracking_managed_plans_preview
  - Leave out the plan-file changes
  - Keep them as my own files
  - Stop tracking Puppet Master's plan files
  - cmd.source_control.stop_tracking_managed_plans
  - cmd.forge.review.merge
  - cmd.source_control.branch.merge
  - cmd.source_control.pr.merge
negative_constraints:
  - Never use the ignore file as evidence of a safe commit or promotion.
  - Never assume consent or overwrite a staged-only version.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Source_Control_System.md, Plans/FileSafe.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2617, ContractName:Plans/Source_Control_System.md#SCS-024, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/FileSafe.md, ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/MiscPlan.md#M-062, ContractName:Plans/newtools.md#N2-044, ContractName:Plans/newtools.md#N2-057, ContractName:Plans/newtools.md#N2-067, ContractName:Plans/orchestrator-subagent-integration.md#OSI-034, ContractName:Plans/Forge_Integrations.md#FGI-004

## Whole-plan gap addendum - 2026-12-22

### W-097 - When A Finished Lane Is Kept

```yaml
plan_unit_id: W-097
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  When the work in a lane ends, the lane and its worktree or Jujutsu workspace are retained and are not cleaned up
  as long as one of these four reasons holds.
  retained and cleanup_eligible are words of the cleanup, like archived and removed (M-077). The cleanup state is a
  field of its own beside the lifecycle state, which keeps exactly the five values of W-076. A worktree that is
  released can be retained.
  First: the work is finished and its review is open or its promotion is draft, eligible or paused_hitl (CV-315).
  Second: a weak_integration concern about the lane's package or seam is active or acknowledged.
  Third: another concern that is active or acknowledged, or a corroboration that is requested, collecting or
  escalated, names an output of this lane, such as a commit, a file or a receipt. An escalated corroboration has no
  decision yet, so it still counts until another record supersedes it. That record is the person's answer (DP-067),
  and the lane says that it waits for it.
  Fourth: a person keeps it. That is the user lock of W-077 (cmd.git.worktree.lock), and it holds until they unlock
  it. They can set it while the run still works, beside the lock of the run. A Jujutsu workspace is kept in the same
  way as a Git worktree. Jared decided this on 2026-12-22.
  The reasons of PS-054 and M-076 hold beside these four, such as an active run, a needed safe point or an open
  conflict.
  A run-owned lock is none of these reasons. When the reaper of W-077 releases it at the end of the run, a user lock
  stays, and the lane stays retained as long as one of the reasons holds.
  A retained lane shows every reason that holds, with a way to that review, promotion, concern or corroboration.
  When the last reason ends, the lane becomes cleanup_eligible. That deletes nothing: archiving and removing stay
  their own steps with their own preview (M-077, W-069).
  Age is no reason to clean up a retained lane (PS-054). When the projection a reason comes from is stale, degraded
  or unavailable, the reason counts as holding until the record itself is read again (CV-315, SP-233).
  A cleanup reads the reasons again from their records right before it removes something, and a reason that came up
  since the preview stops it for that lane. This unit only says what is kept. The Workspace Cleanup Manager of M-084
  alone cleans up.
gui_related: true
gui_classification_reason: The reasons and the way to each of them are shown on the lane and in the cleanup preview.
split_recommended: false
depends_on: [DL-026, W-070, W-069, W-077, PS-054, M-076, M-077, SP-009, SP-233, OP-004, CV-315, DP-067, DP-068, W-076, M-084]
unblocks: []
acceptance_criteria:
  - "The lane is finished and its review is open: retained, with that review named. Wrong: cleanup_eligible because nothing runs."
  - "The promotion is approved and no other reason holds: cleanup_eligible, and the worktree is still there. Wrong: the approval deletes it."
  - "A weak integration concern of the seam is acknowledged and not resolved: retained. Wrong: acknowledged counts as done."
  - "A corroboration about a commit of this lane is collecting: retained. It ends as escalated: still retained, and the lane says that it waits for the person. The person answers, or it ends as confirmed or denied: this reason is over. Wrong: escalated counts as decided and the worktree is gone."
  - "The run has ended and the reaper has released its run-owned lock while the review is open: retained. Wrong: the released lock makes the lane cleanup_eligible."
  - "A person has locked the Git worktree, and it is 90 days old: retained. Wrong: an age limit removes it."
  - "A person has locked a Jujutsu workspace: retained, with the same reason and the same button as a Git worktree. They unlock it and no other reason holds: cleanup_eligible. Wrong: Keep is missing there, or the workspace is only kept as long as nobody confirms its removal."
  - "A person locks the Git worktree while the run works, and the run ends: the lock of the run goes, the lock of the person stays and the lane is retained. Wrong: the lock command is refused because the run holds a lock, or the end of the run takes both."
  - "The lifecycle state of a worktree is released and its promotion is still open: it reads released and retained, and no cleanup offers it. Wrong: retained stands as a sixth lifecycle state, or released counts as free to remove."
  - "A finished lane in a Jujutsu workspace with an open review: retained like one in a Git worktree. Wrong: only Git worktrees are kept."
  - "Two reasons hold and one ends: retained with the other one. Wrong: cleanup_eligible after the first."
  - "The list of concerns is unavailable: retained, and the lane says that this reason could not be read. Wrong: no concern found, so it is cleaned."
  - "A concern is recorded between the preview and the removal: this lane is not removed. Wrong: the old preview decides."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: lane_cleaned_before_its_work_is_judged
reasoning_tier: high
context_scope: lane_cleanup_retained_reasons
implementation_surfaces:
  - Plans/WorktreeGitImprovement.md
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: lane_cleanup_retained_reasons
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 26: A, Keep works for Jujutsu folders the same way as for Git folders"
  - Plans/Decision_Log.md#DL-026
  - "Plans/Decision_Log.md DL-019: Identity migration, help clusters, and retained cleanup (entry text)"
preserved_exact_tokens:
  - "W-097"
  - "retained"
  - "cleanup_eligible"
  - "weak_integration"
  - "cmd.git.worktree.lock"
  - "run-owned"
  - "escalated"
negative_constraints:
  - "Lane cleanup must not be immediate when retained conditions are active."
  - "Do not treat the end of retained as permission to remove."
owner_hints:
  - Plans/WorktreeGitImprovement.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-026, ContractName:Plans/WorktreeGitImprovement.md#W-070, ContractName:Plans/WorktreeGitImprovement.md#W-077, ContractName:Plans/Permissions_System.md#PS-054, ContractName:Plans/MiscPlan.md#M-077, ContractName:Plans/Contracts_V0.md#CV-315, ContractName:Plans/Decision_Policy.md#DP-067
