# GitHub Integration -- Spec


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Source Control and worktree handshake


### GitHub stable account identity


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.

<!--
PUPPET MASTER -- GITHUB INTEGRATION SPEC

ABSOLUTE NAMING RULE:
- Platform name is "Puppet Master" only.
- If older naming exists, refer to it only as "legacy naming" (do not quote it).

LOCKED DECISIONS (DO NOT CHANGE IN THIS DOC):
- GitHub operations: GitHub API provider only; no external auth-shell dependency
- Default auth flow: OAuth device-code (realm: github_api)
- No secrets in seglog/redb/Tantivy or logs; secrets live only in OS credential store
- Local git operations use the local `git` binary (not the GitHub API)
- SSH remote execution: git commands run on the remote via SSH subprocess
- All interactive UI elements dispatch UICommand IDs; no business logic in the UI layer
-->

## Change Summary

- **2026-02-25:** Remediation pass for §B. Added conditional PR/Issues panel visibility
  behavior (optional surface with deterministic disabled state), expanded PR/Issues/Actions
  failure-state tables, and added explicit Actions run/log summary contract fields.
- **2026-02-25:** Initial creation. Covers IDE Git Panel (§A), GitHub API integration
  (§B), SSH Remote Dev Servers (§C), and no-wizard Project Management flows (§D).
  All decisions resolved deterministically; no open questions.

---

## SSOT References (DRY)

The following canonical documents govern this spec. This document MUST NOT redefine schemas or contracts owned by those sources; it adds the IDE UX layer on top of them.

ContractRef: ContractName:Plans/DRY_Rules.md, PolicyRule:Decision_Policy.md§2

| Reference | Purpose |
|---|---|
| `Plans/Spec_Lock.json` | Locked decisions (`github_operations`, `auth_model`) |
| `Plans/DRY_Rules.md` | DRY + ContractRef rule (canonical) |
| `Plans/Contracts_V0.md` | Canonical contracts: EventRecord, UICommand, AuthState |
| `Plans/Glossary.md` | Canonical terminology |
| `Plans/Decision_Policy.md` | Deterministic defaults; tie-break policy |
| `Plans/Architecture_Invariants.md` | INV-002 (no secrets in storage), INV-010 (naming), INV-003/004/011/012 (UI rules) |
| `Plans/GitHub_API_Auth_and_Flows.md` | GitHub auth contract and API call flows (SSOT for auth; this doc adds IDE UX layer only) |
| `Plans/WorktreeGitImprovement.md` | Git/worktree implementation details and gap fixes |
| `Plans/FileManager.md` | File Manager panel and IDE-style editor |
| `Plans/chain-wizard-flexibility.md` | Wizard/project intent-based workflow definitions |
| `Plans/UI_Command_Catalog.md` | Stable UI command IDs (canonical SSOT) |
| `Plans/Progression_Gates.md` | GATE-003 (invariants), GATE-009 (ContractRef), GATE-010 (wiring) |
| `Plans/Crosswalk.md` | Primitive ownership boundaries |
| `Plans/storage-plan.md` | redb/seglog/Tantivy storage rules |

> This document intentionally does **not** redefine `AuthState`, `AuthPolicy`, `AuthEvent`, GitHub device-code polling semantics, token storage rules, or GitHub API call contracts.
> Those are canonical in `Plans/GitHub_API_Auth_and_Flows.md` and `Plans/Contracts_V0.md`.

---

> **Anti-Drift Compliance:**
> - All operational statements require `ContractRef:` annotations (ContractRef: Plans/DRY_Rules.md, Plans/Progression_Gates.md#GATE-009).
> - Architecture invariants apply, especially secrets and naming (ContractRef: Plans/Architecture_Invariants.md#INV-002, Plans/Architecture_Invariants.md#INV-010).
> - Ambiguity resolved deterministically via `Plans/Decision_Policy.md` §2 (ContractRef: PolicyRule:Decision_Policy.md§2).
> - GitHub API operations use `github_api` realm only; not `copilot_github` (ContractRef: Plans/GitHub_API_Auth_and_Flows.md §auth-realm-split).
> - `github_api` and `copilot_github` tokens and `/state` are never cross-consumed; GitHub Copilot provider account switching must not change GitHub API, Git transport, or local worktree authority.

---

## Canonical owner and consumer reconciliation

This section reconciles GitHub integration consumer semantics with the canonical owner specifications in Plans/Contracts_V0.md, Plans/Executor_Protocol.md, and Plans/Models_System.md.

### Source Control and GitHub Actions surface split

GitHub Integration owns two distinct user-facing surfaces. **Source Control** is the Git-first repo/worktree surface for `Changes`, `History`, `Graph`, `Worktrees`, `Branches / Stash`, review/compare, conflicts, worktree-native recovery, and `/safe` local repo actions. **GitHub Actions** is the GitHub-hosted workflow/admin/runtime surface for workflow runs, logs, dispatch, workflow files, and repository Actions settings. The legacy `Git (GitHub)` wording is a migration alias only and must not collapse hosted Actions behavior back into Source Control. (Amended 2026-10-09, DL-163: the Source Control section set per engine is owned by `Plans/Source_Control_System.md#SCS-005`; in the left rail Git shows `Changes`, `Worktrees`, `History` with its graph and `Branches` with its stashes, and Jujutsu its own five views, as `Plans/FinalGUISpec.md#F3-623` says.)

Four GitHub-adjacent concepts stay separate. `GitHub Copilot` is a provider capability and is out of scope as a user-facing GitHub Integration GUI surface for this research pass. `GitHub API` is internal integration plumbing for GitHub-hosted features, not a visible GUI panel. `GitHub Actions` is the user-facing hosted workflow surface and may use the GitHub Actions VS Code extension as a functional parity baseline without copying its visual design. `Source Control` is the user-facing repo-control surface and may use VS Code Source Control as a functional parity baseline without copying its visual design.

Source Control is the canonical SCM panel contract, even when GitHub-hosted features are nearby. Its `Changes` subview includes staged/unstaged/untracked groups, diff preview mode, stage/unstage/discard/commit/push/pull/fetch/sync, stash flows, branch switch/create, incoming/outgoing status, `/committing`, `/outgoing`, `/fetch/pull/push`, merge-conflict handling with inline actions, and multiple SCM providers while Git remains built-in. `History`, `Graph`, and `Worktrees` are dedicated sub-tabs, not buried health/settings utilities; worktree review, recovery, and conflict flows deep-link back to this Source Control surface. The high-level Source Control ownership chain includes `/compare/stage/unstage/discard/stash/history/graph/worktrees` rather than scattering those git-native flows across chat, FileManager, or Progression Gates.

Source Control accordion section headers are interactive controls with `accessible-role: button` and `accessible-label: "{section_name}, {item_count} items, {expanded|collapsed}"`, where `section_name` is the visible section name and `item_count` is the current filtered count.

Source Control compare-target defaults are deterministic: opening a file diff from the unstaged list defaults to `index <-> working tree`; opening from the staged list defaults to `HEAD <-> index`; opening an untracked file defaults to `empty <-> working tree`; opening from commit history defaults to `selected commit <-> first parent`; and opening a conflicted file defaults to three-way conflict review with `base`, `ours`, `theirs`, and `result`.

Compare/open identity consumption and run-aware compare-origin forwarding: GitHub compare/open pivots carry canonical compare identity instead of reconstructing targets from local UI state. The `compare_origin` value is closed to `changes.unstaged`, `changes.staged`, `history.commit_parent`, `conflict.review`, `worktree.branch_compare`, `actions.run_commit_range`, `blocked.dirty_worktree`, and `recovery.safe_point_retry` for GitHub Integration consumers. Each origin records its scope, the relevant `project_id` (Project scope only), `repo_id`, `worktree_id`, branch/head/baseline or run commit-range refs, and owner run/node/attempt refs when available; an application or pre-registration pivot also records its actual Server/Computer, source context and verified account (the `compare_origin` record in "Compare, Graph Patch, And Pinned Workflow Schemas" below types every field); if an origin cannot be revalidated, the UI opens review in a degraded historical mode or blocks mutation rather than silently substituting the current branch.

Scope/repository/account identity is explicit. Project contexts retain their exact Project/repository/account keys; admitted application or pre-registration contexts use the tagged application partition plus actual Server/Computer, thread/session or source-context and independently verified repository/account identities. A null Project never becomes an empty Project key, focus fallback or shared cross-account cache. `selected_repo_id` remains exact target state; `provider_accounts` and `provider_accounts.*` consume owner-held shared account identities and explicit per-context selection under the Settings resolver and MA-074, omitting Project when absent; wizard-blocked recovery stores blocked-episode `detail_ref` attachments rather than a standalone integration object.

The multi-context Source Control model never assumes a single repo context: multi-lane execution may span worktrees, branches, or hosted refs pointing at different states, and GitHub Integration carries the active repo/worktree/run binding instead of flattening those contexts into one current branch.

Requested/effective identity propagation into GitHub docs: GitHub auth, admin, readiness, and history surfaces disclose requested versus effective execution identity by consuming `Plans/Contracts_V0.md` runtime identity fields. Source Control, GitHub Actions Current Branch, Workflows, Settings, run history, compare/review, and recovery views show Requested account, Requested binding, Effective account, Switch reason, and execution role whenever an account or hosted-admin capability affects availability, mutation authority, audit history, or recovery. GitHub Integration does not redefine those fields locally; it stores only the GitHub resource refs, capability/readiness refs, and route/open context needed to display and audit the same identity snapshot.

`Plans/GitHub_Integration.md` / `/GitHub_Integration.md` consumes `Plans/GitHub_API_Auth_and_Flows.md` / `/GitHub_API_Auth_and_Flows.md` identity and degraded-capability contracts in `/UI` surfaces so stable account identity, effective GitHub account, and degraded capability state stay visible in runtime/UI parity.

The owner-level gaps in GitHub Integration require live canonical repair or explicit retirement evidence before a row can be treated as transferred; annotations alone are not sufficient.

Identity display and audit records expose the stronger requested/effective/provider/account split as `/effective/provider/account` and `/record` views; non-runtime `/integration` and `/page/artifact` surfaces disclose the same identity snapshot instead of inventing local display-only account fields.

Search result routing in multi-run seams preserves `focused_run_id` or records an explicit user/runtime change to that focus; it must never switch focused run context silently.

`recovery.safe_point_retry` opens a confirmation before restore or retry mutation. The confirmation names the repo, worktree, branch, expected baseline/head, `safe_point_id`, affected files summary, owner run/node/attempt, and the action that will follow restore, such as `restore_safe_point_then_retry`; declining leaves the blocked episode unchanged. FileSafe remains the mutation guard owner, and `Plans/Contracts_V0.md` remains the owner for `safe_point.created`, `safe_point.restored`, and restore outcome events.

Run-aware `compare-origin` forwarding applies when GitHub Integration opens `/admin/readiness/history`, the Worktree topology view, or Dedicated review mode and guided conflict assistant: the surface preserves the same `compare_origin` payload, requested/effective identity snapshot, and origin-specific refs from Source Control or GitHub Actions into the opened review, conflict, safe-point retry, or run commit-range context.

The GitHub Actions IA has three stable subviews: `Current Branch`, `Workflows`, and `Settings`; `Current Branch / Workflows / Settings` is the SSOT split for hosted workflow/admin behavior, and the legacy route token `/Workflows/Settings` maps to the GitHub Actions Settings subview. `Current Branch` shows branch-scoped workflow readiness, latest runs, status checks, rerun/cancel/pin controls, and links back to Source Control branch state. `Workflows` owns workflow inventory, run history/detail, log follow, dispatch, `workflow_dispatch` forms, generated workflow visibility, and workflow authoring help. `Settings` owns Actions readiness and admin state, including secrets, variables, `/environments`, permissions, runner labels, pinned workflows, and capability/auth diagnostics. The legacy `/local-repo` and `Git (GitHub)` labels are compatibility entrypoints that route to Source Control for local repository state and GitHub Actions for hosted workflow state.

GitHub Integration owns GitHub Actions and hosted-repo ConfigKey schema details only for GitHub-specific Settings, readiness, workflow, admin, and source-control preferences. Shared storage key catalog rules remain imported from `Plans/storage-plan.md`, and ConfigKey entries here must not duplicate Contracts event names, Permissions policy schema, usage rollup logic, or FileSafe safe-point behavior.

`Pinned critical workflows` and `Critical workflow pinning / health badges` are owned by `GitHub Actions > Workflows`. Users can pin or unpin high-value workflows with `cmd.github.actions.pin` and `cmd.github.actions.unpin`; compatibility `cmd.actions.pin` aliases must resolve to the canonical commands. Pinned workflow records store workflow id/path/name, repo binding, branch/worktree context when relevant, health badge window, noisy-workflow suppression preference, `notify-on-failure` preference, and `/event/storage` provenance. `/build/deploy`, `/deploy`, release, and other critical workflow badges may appear in Current Branch, dashboards, receipts, and Orchestrator mirrors, but they link back to GitHub Actions as owner. `/tradeoffs`: over-pinning can turn the surface into noise, so pinned-workflow health badges must expose stale or `/renamed` workflow state and let the user unpin without hiding historical receipts.

`Replay from last known good` belongs to GitHub Actions failure triage and workflow history. It compares a failed run against the last successful run on the same workflow and branch, records the known-good run id, cached comparison target id, comparison window length, and `run-history` comparison command, and can `/include` commit diff, env, and `/config` metadata when the user enables those details. If no known-good run exists, the UI says so and offers same-branch history or manual compare selection. GitHub reruns use original commit/ref semantics; replay UI must not imply that a rerun tests the latest branch head unless a new dispatch actually occurs.

`Current Branch` semantics are explicit when multiple worktrees, branches, or background runs exist (`/branches/background`). The active branch/worktree binding is shown, background run status remains visible without stealing focus, and Actions readiness distinguishes requested admin/runtime action vs effective scopes, `/rate-limit/repo` linkage, and repository capability. Environment-gated readiness has canonical blocked reasons and recovery CTAs. Workflow generation/template defaults do not override live-admin state: workflow generation owns authored defaults, while live GitHub Actions Settings owns repository-level secrets, variables, environments, permissions, and runner state. Workflow generation vs `live-admin` precedence follows explicit source-of-truth rules: generated files are source-of-truth for authored workflow content, while hosted repository settings are source-of-truth for admin capability. `Settings > Advanced > CI / GitHub Actions` owns Settings-resolved workflow template defaults and generated YAML defaults only; `GitHub Actions > Current Branch` owns branch-context readiness plus run-trigger controls, `GitHub Actions > Workflows` owns workflow inventory and run detail, and `GitHub Actions > Settings` owns context-bound hosted admin state. Actions-specific recovery CTAs route to the owning subview rather than duplicating admin controls in Source Control or a project-global settings page. Repository-level Actions admin changes create durable audit receipts even when not tied to a run.

Actions readiness refreshes on project open, branch/worktree switch, `workflow-file` save, panel open, dispatch-form open, and pre-dispatch only when no fresher event-driven observation exists. Manual refresh remains available, but readiness is not timer-only and not `/timer` driven. The `Local-to-remote workflow loop` validates dispatchability before and after push by preserving required inputs, required secrets, branch eligibility, generated template mapping, cached `dispatch-form` state, `to-remote` status, and `/dispatch` readiness without persisting secret values. The `Actions-to-code correlation` pivot (`to-code`) links a run, `/job/step`, failing-step card, or failed check back to commit range, changed files, branch/worktree mapping, active worktree, source line context, and related Source Control review/diff context when available.

Actions readiness triggers are concrete: opening `GitHub Actions > Current Branch`, opening a dispatch form, opening `GitHub Actions > Settings`, saving a workflow file under `.github/workflows/`, changing worktree or branch context, and completing secrets/variables/environments CRUD all re-evaluate readiness before mutation. Readiness is event-driven plus bounded refresh, not timer-only and not manual-only. Stale readiness snapshots are visibly labeled stale and cannot authorize rerun, dispatch, or an Orchestrator step that depends on Actions dispatch or an Actions-gated release flow. Fixing Actions auth from any surface routes to `GitHub Actions > Settings`; `Current Branch` always reveals the active branch/worktree context; environment approval wait states are wait/blocked states rather than failures; manual workflow-file edits affect readiness without requiring template regeneration; and admin changes such as secret updates create durable receipts without storing secret values. Readiness stores `/status/last`, `admin-scope`, `hidden-value` handling, selected scope, and `cmd.github.actions.validate_dispatch_readiness`; when admin or `hosted-admin` scopes are missing, the GUI shows read-only inventory, browser handoff, and `/scope-based` limits rather than implying values can be read.

Actions-to-code correlation is a remediation bridge, not canonical proof by log parsing. Required state includes preferred diff target, auto-open failing file hints, show heuristic matches toggle, correlation confidence threshold, changed-files source preference, and auto-open nearest worktree toggle. Receipts for workflow runs, jobs, and steps join `run_id`, `/commits`, commit range, changed files, branch refs, worktree refs, and `/failing` step metadata. Commands include `cmd.github.actions.open_run`, `cmd.github.actions.open_job`, `cmd.github.actions.open_step_logs`, `cmd.github.actions.open_related_diff`, and `cmd.github.actions.open_related_worktree`; `cmd.github.actions.open_related_diff/open_related_worktree`, `/open_related_worktree`, `open_related_diff`, and `open_related_worktree` are canonical quick pivots from GitHub Actions into Source Control. `/event/storage` and `/events/storage` store the run/job/step ref, last-opened run/job/step focus, correlation candidates, selected branch-diff, and worktree mapping, but never turn log-to-file inference into canonical truth. Orchestrator blocked or failing workflow cards that cite workflow refs use this as the default remediation bridge. If exact file correlation is unavailable, fall back to commit range plus workflow file diff with an explicit uncertainty label; if there are multiple candidates, show candidate worktrees/commits rather than auto-opening one. `/tradeoffs`: log-to-file and monorepo attribution are probabilistic, especially after force-pushes, so heuristic matches must stay labeled.

`Run impact mapping` is owned by GitHub Actions run detail and mirrored by Orchestrator receipts. A run impact map shows `/branch/commit/PR`, branch, PR, worktree, container publish, deploy chain, and `Secrets / variables / environments readiness` implications for the selected run/job/step. Related objects may auto-pin only as view state, never as an `auto-write` to repository or workflow state. If mapping evidence is incomplete, GitHub Actions shows a `partial impact map` with the derived-artifacts toggle, preferred impact categories, retention boundary, and `/download` fallback instead of presenting heuristic linkage as complete truth.

GitHub Actions capability and readiness uses GitHub `APIs` for rerun, `/cancel/secrets/variables/environments`, workflow dispatch, logs, and related-diff pivots. Secret readiness is name/scope-based and scope-based; GitHub-hosted secret values are not value-inspection-based after creation, so `Secrets / variables readiness` reports missing names, scopes, and environment linkage rather than pretending to inspect secret values.

`Failure triage view` is the GitHub Actions run-detail GUI pane for compressing a failed run into the failing job, failing step, last relevant logs, changed files, likely next action, and retained metadata. It owns `step-log`, `fail-step`, `log-download`, job-level and step-level log access, `/collapsed` versus expanded log state, `auto-expand` failing-step behavior, and `/open-in-browser` fallback when logs are unavailable, truncated, or rate-limited. `/tiers` determine how much log detail is fetched by default before the user expands or downloads more evidence. `/events/storage` records the last failing run/job/step ref, log timestamp, truncation state, and downloaded artifact ref without treating log excerpts as canonical product state.

GitHub Actions repro loops share the Debug investigation budget rule: a strategy-tier change resets `repro_attempts_per_strategy_tier` only and does not reset `wall-clock` or `no-new-evidence` budgets.

`Replay from last known good` and failure comparison use `cmd.github.actions.compare_last_success`. The command records the baseline run id and exposes same-branch history, manual compare selection, and `/include` options for commit diff, environment, and `/config` metadata. If no prior success exists, the GUI says so rather than fabricating a known-good baseline.

`Workflow authoring assistance` is a GitHub Actions Settings and workflow-editor capability, not a generic YAML textarea. It provides `language-service` validation, completion, syntax hints, integrated docs, `remote-repo` support disclosure, `/proxy` behavior where provider access is mediated, and `/generation` links back to workflow template generation. The GUI may assist YAML authoring and preview `/apply`, but `/event/storage` must store validation/completion metadata only, not canonical workflow contents before the user accepts an edit.

Actions readiness blocked-state taxonomy is canonical. Candidate GitHub Actions readiness reason details include `actions_no_github_remote`, `actions_auth_required`, `actions_auth_expired`, `actions_missing_scope_runtime`, `actions_missing_scope_admin`, `actions_workflow_not_dispatchable`, `actions_missing_secret`, `actions_missing_variable`, `actions_missing_environment`, `actions_environment_review_required`, `actions_environment_wait_timer`, `actions_branch_rule_mismatch`, `actions_dispatch_input_invalid`, and `actions_workflow_file_invalid`. These hosted readiness details layer onto shared blocked payload metadata; they do not redefine `blocked_reason_code`, and `actions_auth_expired` maps to the shared `failure_class = auth_expired` posture when auth refresh cannot recover. Every blocked state exposes ordered `allowed_action_ids[]`, preserves the active workspace-tab repo/branch or detached HEAD context, and prevents the view from silently aggregating multiple worktrees into one branch stream.

`attention_required` and `blocked` remain distinct presentation and runtime states; resurfacing responds to meaningful state change, not every scheduler tick or unchanged hosted readiness refresh.

Hosted Git governance blockers use policy-specific reasons rather than a generic branch-rule mismatch. Direct push denied by protected branch or `branch-rule`, force-push denied, required PR or merge queue required, required status checks not satisfied, required signed commits or `/tags` not satisfiable by the current flow, and actor bypass not granted each produce distinct blocked reasons. This closes the governance blind-spot for retired or `/renamed` target lifecycle states where stale refs would otherwise look like ordinary branch mismatch. Each receipt records `policy_snapshot_ref`, original target ref/resource, whether a create-branch fallback or PR/hosted-flow handoff was offered, and whether the attempted mutation was left blocked or transformed into a governance-compliant fallback.

Source Control remains worktree-native. It exposes `/compare/lineage/recovery` pivots for each repo or worktree row, including review mode, conflict assistant, blocked-state presentation, and deep links to the Orchestrator lane/run/package context. Rerun, cancel, pin, and workflow-admin controls stay in GitHub Actions unless the Source Control row is only mirroring a deep link to the hosted owner.

The Source Control worktree topology view layers worktree ownership/status over branch lineage rather than duplicating a plain commit graph. It must show which worktree, branch, owner, and run/package context owns or blocks each topology row, while still allowing commit-graph navigation to remain a lower-level lineage tool.

Worktree safety and ownership are visible in Source Control. `Worktrees` rows show ownership badges, admin override policy, prune protection defaults, safe-point awareness, and `cmd.git.worktree.request_prune`, `cmd.git.worktree.release`, and `cmd.git.worktree.recover` actions; `Changes` shows warnings when the active worktree is blocked or owned elsewhere. Receipts and run state carry explicit worktree ownership references, Orchestrator run lifecycle claims/releases worktree ownership, recovery flows preserve lineage to blocked episodes, and restart recovery marks `unknown ownership` rather than silently unlocking a worktree when ownership cannot be resolved.

`strong` Source Control actions that may discard local state, remove artifacts or `/worktrees`, revoke accepted state, or materially change live execution show scope, consequence, and confirmation boundaries before execution.

`Worktrees` rows are first-class Source Control objects, not settings-only utilities. Each row preserves compare/open/recover/prune/lineage actions as `/open/recover/prune/lineage`, displays dirty plus `/conflict/orphaned/stale` state, and keeps recoverable lineage visible even when the row points to a historical or orphaned checkout. `Changes`, `History`, and `Graph` may deep-link into that row state, but Source Control remains the owner for GUI worktree recovery and compare review.

The Source Control Worktrees section uses single-column expandable rows in narrow panes. A compact row shows the theme worktree glyph, branch name, expand chevron, and status plus owner label (`Thread: <thread_title>`, `Orch: <tier_label>`, or `Manual`); expanded rows add Path, Base, Age, and actions for Open Files, Compare, Merge, Remove, Create PR, and Open Thread/Open Lane as applicable. The Worktrees filter bar offers `All | Threads | Orchestrator | Agents | Manual`, defaults to `All`, keeps actual worktree/filter selection in its exact scope and consumes any admitted default preference through Settings; a default never shares operational rows or a selected Project binding. The Source Control accordion uses a two-level scroll model: expanded sections scroll internally under max-height while the outer accordion scrolls when combined sections exceed the panel; below narrow widths, filter controls may degrade to icon-only controls while preserving accessible labels.

Hosted-repo, remote, and workflow lifecycle states are first-class. GitHub Actions records `active`, `renamed_redirected`, `transferred`, `deleted`, `archived`, `remote_mismatch`, and workflow-level `historical_only` without collapsing them into a generic missing state. An archived repo is a canonical hosted-state reason: read-only history `/surfaces` remain available, mutating actions disable deterministically, and blocked-by-archive actions are marked historical/non-resumable (`/non-resumable`); `/recreate` remains disabled unless the repo later unarchives. Workflow receipts retain immutable workflow/run ids plus the last-known workflow path/display name, original hosted ref, and latest resolved ref when available. Deleted workflow definitions surface `historical_only` and never silently bind to a different current workflow with the same filename. Deep links reopen through the latest validated ref when it is safe; otherwise they show the historical target with a relink CTA.

Actions capability disclosure separates hosted-only mutation boundaries from local file editing. The UI can show can view runs but cannot dispatch, can dispatch but cannot manage secrets, and readiness checks are name/scope based and do not verify secret values. These limitations are shown as effective capability state, not as hidden controls.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Orchestrator_Page.md#Source Control boundary, ContractName:Plans/newtools.md, ContractName:Plans/FinalGUISpec.md

### Runtime status and owner cross-references

GitHub Integration is a consumer of runtime status, bridge classification, tool dispatch, FileSafe, and storage startup contracts. It keeps explicit `/cross-ref` anchors to `### HTTP/status to failure-class mapping`, `### 5.1 Universal kill conditions (all strategies)`, `### 5.2 HTE-specific kill conditions`, `### 8.3 Startup and shutdown`, `## 6. Potential problems and solutions`, and the historical `### 15.12 Integration Checklist` so Actions, Source Control, and hosted-repo controls do not invent local status taxonomies.

Hosted Git and GitHub Actions surfaces display canonical runtime outcomes from their owners. Legacy `stop.*` wording is stale or compatibility-only where it conflicts with the canonical `kill.*` family; pre-dispatch denial remains `kill.*`, post-response overrun remains `done.*`, and GitHub UI labels must not collapse those classes into generic failure.

Bridge-side GitHub flows consume provider-facade status mapping rather than redefining it locally: rate-limit and quota statuses preserve the failure-class mapping, bridge-side replay/cancel state keeps required usage-field attribution, and GitHub receipts keep `/path` plus `/status` evidence without discarding usage, account, model, or run identity.

Usage and cost displays mirrored into GitHub run, receipt, or readiness surfaces defer to `Plans/FinalGUISpec.md` for adaptive sub-dollar precision and `/truncation` display rules; GitHub Integration stores the relevant refs and status evidence rather than inventing alternate rounding.

Tool and storage gates apply before hosted mutation. GitHub Actions dispatch, rerun, cancel, secret/variable/environment mutation, and Source Control hosted actions must respect the Tools `/listener` and OAuth/listener failure semantics, FileSafe path checks, storage logical-root selection, startup lock-path, and read-only degraded state when the active store cannot safely open for writes.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Tools.md, ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md

### Consumer propagation

**Route and open integration**:
- GitHub Integration is a consumer of route_target and OpenSubject semantics.
- When a route_target resolves to a GitHub resource (e.g., `github://owner/repo/file.md`), GitHub Integration interprets the path, fetches the resource, and emits it to the active route (local file, artifact storage, etc.).
- When an OpenSubject references a GitHub concern (e.g., `github://owner/repo/issues/123`), GitHub Integration opens the issue and propagates its metadata (title, labels, state) to the orchestrator's concern record for unified help/escalation.
- GitHub `/jump` and search-result routes reuse the stable object identity model already proven by `assistant-chat-design.md`; they carry the object route target through GitHub Integration instead of degrading into text-search, path-only, or page-local jump state.
- `Orchestrator_Page.md` references in GitHub Integration are same-file supersession pointers to the current Orchestrator owner surface, not evidence that an outdated page spec can override the live route, concern, or Source Control consumer contract.
- Graph patch flows use explicit `graph_patch_request` and `graph_patch_result` records: the request carries patch point, triggering `/concern` refs, requested structural change summary, affected generation, and requester identity before GitHub Integration exposes review or apply actions.
- GitHub HITL consumers treat `HITL`, request-centric `tier-boundary`, and older approval wording as compatibility inputs; live GitHub workflow actions project the blocked `/runtime` overlay with canonical blocked episode and allowed-action identity before approval or mutation.

**Approval scope in GitHub workflows**:
- GitHub Integration respects the active execution_unit_context's approval_scope.
- If approval_scope is 'require_approval' and a GitHub PR review is pending, the approval_id is tied to the GitHub PR review ID so resumption can query the PR status.
- GitHub check runs and CI status are tied to execution_unit_id so the orchestrator can correlate CI outcomes with execution units.

**Actions observation freshness**:
- GitHub Integration treats a scheduled workflow with no fresh observation as stale or unknown until GitHub reports a concrete run, skipped outcome, failed outcome, or missed-run signal.
- Absence of a fresh Actions observation MUST NOT by itself mark the workflow `skipped/failed`, and the resulting receipt keeps the shared `wait_state_class?`, `timeout_class?`, and observation timestamps from Plans/Contracts_V0.md.

**Generalized security carry-through**:
- Legacy target `GitHub_Integration.md ### C.3` is represented by this owner section after section compaction. FID-04 generalized security behavior applies to GitHub remote, SSH, Actions, and repository operations: no GitHub consumer flow may bypass FileSafe, permission, credential, redaction, or projection-trust gates merely because the action is initiated from a GitHub surface.
- Reserve `hard_gate` for exceptional concern-affecting operations: admin repair, privacy `/redaction`, cross-run lineage rewrites, and cross-scope lineage rewrites that could materially change audit interpretation.
- Remote path guard for `GitHub_Integration.md ### C.3`: all paths received from remote file-change notifications, dirty-staging writes, file watcher events or `.gitmodules`/gitmodules parsing are canonicalized and validated against the exact admitted Project/cache root or, for an admitted application read, the explicitly granted source-context root before filesystem use. Normalized path identity, traversal and symlink checks are mandatory; an app read grant cannot authorize a Project write. This applies to all inbound path sources, not just submodule paths, and treats `cache_root`, `project_root`, `file-change`, and `dirty-staging` as security-relevant inputs.
- SSH remote execution and reconnect authority for `GitHub_Integration.md §C` is live in this owner section: GitHub remote operations use the remote SSH subprocess model, keep the 30s keepalive, allow one bounded auto-retry (`one-auto-retry` legacy token), then require explicit `Reconnect` before more remote execution or mutation. LSP and FileManager consumers may display the degraded state, but they do not redefine this reconnect budget.
- Remote-search is transport-only in GitHub Integration: hosted and SSH-backed remote flows consume the storage-owned staging, verification, and re-anchor rules in `Plans/storage-plan.md`, and do not define alternate remote-search layout, dirty-layer clearing, or search-snapshot authority locally.

### C.3 Remote Project Context

Remote Git/non-Git search acceleration is remote-admin/user-visible transport, not a fallback path. GitHub Integration owns remote cache/admin disclosure and consumes the storage-owned `/staging/verification/re-anchor/remote-admin` contract from `Plans/storage-plan.md`; no-silent-local-fallback remains mandatory.

### C.4 Tool & Provider Execution on Remote

Remote tool/provider execution uses the same GitHub remote context, remote SSH/reconnect budget, path guard, and storage verification anchors before mutating or reporting search/cache state.

**Account identity and GitHub permissions**:
- GitHub Integration consumes the runtime identity's GitHub_AuthContext (see Plans/GitHub_API_Auth_and_Flows.md).
- All GitHub API calls include the effective_account_id so the audit trail shows which account performed the operation.
- If a GitHub operation requires a different account context (e.g., cross-org access), GitHub Integration triggers a capability check through the runtime identity resolution flow, not a silent re-auth.

**Provider and model in GitHub context**:
- GitHub Integration may invoke providers (e.g., GitHub Copilot, GPT-4) as part of analysis (code review, test generation, etc.).
- Provider selection follows the scoped settings model in Plans/Models_System.md, with GitHub-specific precedence (e.g., prefer GitHub Copilot for GitHub-hosted code).
- Model selection is tied to the active Persona and execution_unit_type, not to the repository or organization.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Models_System.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md

## Owner / Consumer Map

`Plans/GitHub_Integration.md` remains the owner doc for Source Control and GitHub Actions user-facing integration, hosted workflow/admin/runtime surfaces, Source Control worktree UI, GitHub route/open propagation, remote GitHub transport disclosure, and GitHub consumer safety carry-through. Cross-doc consumers must preserve the owner boundaries in the source body and ContractRefs rather than recreating GitHub-local auth, status, storage, FileSafe, model, or command contracts.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### GI-002 - Locked Decisions, SSOT, And Anti-Drift Boundary

```yaml
plan_unit_id: GI-002
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub Integration preserves canonical owner-section requirements, stable account identity, SSOT references, anti-drift compliance, github_api realm separation, no-secret storage, local git and SSH subprocess decisions, and UICommand dispatch boundaries while refusing to redefine contracts owned by GitHub API auth, Contracts, storage, or UI command catalogs.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "github_api and copilot_github tokens and their state are never cross-consumed, so a token taken from one realm is not used in the other."
- "No secret for the account is held in seglog, redb, Tantivy or the logs, the secrets live only in the OS credential store, and the account identity stays stable."
- "The document does not redefine schemas or contracts owned by SSOT sources such as GitHub API auth, Contracts, storage or the UI command catalogs."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: locked_decisions_ssot_antidrift_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0004
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0006
preserved_exact_tokens:
- github_api
- copilot_github
- seglog/redb/Tantivy
- local `git` binary
- SSH subprocess
- UICommand
- AuthState
- GitHub_API_Auth_and_Flows.md
- ContractRef
negative_constraints:
- This document MUST NOT redefine schemas or contracts owned by SSOT sources.
- github_api and copilot_github tokens and /state are never cross-consumed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- GitHub_API_Auth_and_Flows owns auth contracts; Contracts_V0 owns EventRecord/UICommand/AuthState; storage-plan owns storage rules; UI_Command_Catalog owns stable UI command IDs.
owner_hints:
- Plans/GitHub_Integration.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/DRY_Rules.md, PolicyRule:Decision_Policy.md§2'
```

### GI-003 - Source Control And GitHub Actions Surface Boundary

```yaml
plan_unit_id: GI-003
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: 'GitHub Integration separates Source Control, GitHub Actions, GitHub Copilot, and GitHub API: Source Control owns Git-first repo/worktree GUI behavior, GitHub Actions owns hosted workflow/admin/runtime GUI behavior, GitHub API remains internal plumbing, and legacy Git (GitHub) labels cannot collapse hosted behavior into Source Control.'
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: source_control_github_actions_surface_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Source Control
- GitHub Actions
- Git (GitHub)
- GitHub Copilot
- GitHub API
- VS Code Source Control
- VS Code extension
negative_constraints:
- Hosted Actions behavior must not collapse back into Source Control.
- GitHub API is internal integration plumbing, not a visible GUI panel.
- Functional parity baselines must not copy visual design.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
split_recommendation_reason: GitHub_Integration-S0008 contains many surface, readiness, workflow, and worktree atoms split across GI-003 through GI-021.
```

### GI-004 - Source Control SCM Views, Accessibility, And Compare Defaults

```yaml
plan_unit_id: GI-004
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Source Control exposes Changes, History, Graph, Worktrees, Branches/Stash, diff preview, staging, commit, sync, stash, branch, incoming/outgoing, conflict, and multi-SCM provider behavior; accordion headers are accessible buttons and compare defaults are deterministic by origin. Amended 2026-10-09 by DL-163, this is the Git view's section list; the section set per engine is owned by Plans/Source_Control_System.md SCS-005, and the left rail shows each engine's sections as its own tab strip (FinalGUISpec F3-623), Jujutsu with no staging or stash.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: source_control_scm_views_accessibility_compare_defaults
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
- Plans/Decision_Log.md#DL-163 (2026-10-09; section set per engine owned by SCS-005, rail tabs per F3-623)
preserved_exact_tokens:
- Changes
- History
- Graph
- Worktrees
- Branches / Stash
- 'accessible-role: button'
- accessible-label
- index <-> working tree
- HEAD <-> index
- empty <-> working tree
- selected commit <-> first parent
- three-way conflict review
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Source Control is the canonical SCM panel contract; git-native flows must not scatter across chat, FileManager, or Progression Gates.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-005 - Compare-origin Routing And Multi-context Binding

```yaml
plan_unit_id: GI-005
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub compare/open pivots carry closed compare_origin identity, project/repo/worktree/run refs, account scoping, multi-lane context, and active repo/worktree/run binding instead of reconstructing targets from local UI state or flattening multiple contexts into a single branch.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For a Project compare opened from unstaged changes, the pivot records compare_origin as changes.unstaged and binds the verified repo_id, the Project’s project_id and the worktree_id."
- "On an admitted application compare pivot that reads GitHub data, the top-level project_id is absent and verified_account_id identifies the account independently verified for the actual Server and host."
- "When a saved origin is no longer current but its exact operands remain reviewable from immutable commits or verified snapshots, historical review is read-only. If the operands cannot be recovered, the pivot is blocked, and neither case permits mutation."
- "With concurrent lanes bound to different repositories or worktrees, each compare pivot uses its own recorded repo/worktree/run binding even if the other lane’s branch is now focused."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: compare_origin_routing_multi_context_binding
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- compare_origin
- changes.unstaged
- changes.staged
- history.commit_parent
- conflict.review
- worktree.branch_compare
- actions.run_commit_range
- blocked.dirty_worktree
- recovery.safe_point_retry
- project_id
- repo_id
- worktree_id
- selected_repo_id
negative_constraints:
- If an origin cannot be revalidated, the UI opens degraded historical mode or blocks mutation rather than silently substituting the current branch.
- The multi-context Source Control model never assumes a single repo context.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-006 - Requested Effective Identity Display And Audit Snapshot

```yaml
plan_unit_id: GI-006
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub auth, admin, readiness, history, Source Control, Actions subviews, run history, compare/review, and recovery surfaces disclose requested and effective execution identity by consuming runtime identity fields and storing only resource, capability, readiness, and route/open refs needed for the same audit snapshot.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: requested_effective_identity_display_audit_snapshot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Requested account
- Requested binding
- Effective account
- Switch reason
- execution role
- effective/provider/account
- record
- stable account identity
- degraded capability state
negative_constraints:
- GitHub Integration does not redefine runtime identity fields locally.
- Non-runtime /integration and /page/artifact surfaces must not invent local display-only account fields.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Consumes GitHub_API_Auth_and_Flows identity/degraded-capability contracts and Contracts_V0 runtime identity fields.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-007 - Focus Preservation And Safe-point Retry Confirmation

```yaml
plan_unit_id: GI-007
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Search routing preserves focused_run_id, safe-point retry opens an explicit restore/retry confirmation with repo, worktree, branch, baseline/head, safe_point_id, affected files, owner run/node/attempt, and follow-up action, and run-aware compare-origin forwarding preserves identity and refs into review/conflict/safe-point contexts.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Search result routing never switches the focused run context silently, and focused_run_id stays on the run the user focused."
- "A safe-point retry opens an explicit restore/retry confirmation carrying the repo, worktree, branch, baseline/head, safe_point_id, affected files, owner run/node/attempt and the follow-up action."
- "Declining the safe-point retry leaves the blocked episode unchanged."
- "Run-aware compare-origin forwarding keeps the compare_origin identity and refs when it moves into a review, conflict or safe-point context."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: focus_preservation_safe_point_retry_confirmation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- focused_run_id
- recovery.safe_point_retry
- safe_point_id
- restore_safe_point_then_retry
- safe_point.created
- safe_point.restored
- compare_origin
- Dedicated review mode
- guided conflict assistant
negative_constraints:
- Search result routing must never switch focused run context silently.
- Declining safe-point retry leaves the blocked episode unchanged.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- FileSafe remains the mutation guard owner; Contracts_V0 owns safe_point.created, safe_point.restored, and restore outcome events.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-008 - GitHub Actions IA And Settings ConfigKey Boundary

```yaml
plan_unit_id: GI-008
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub Actions has Current Branch, Workflows, and Settings as stable subviews, routes compatibility entrypoints to the correct owner surface, and owns only GitHub-specific Settings, readiness, workflow, admin, and source-control ConfigKey schema details while importing shared storage rules.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: github_actions_ia_settings_configkey_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Current Branch
- Workflows
- Settings
- /Workflows/Settings
- /local-repo
- Git (GitHub)
- ConfigKey
- secrets
- variables
- /environments
- runner labels
negative_constraints:
- ConfigKey entries here must not duplicate Contracts event names, Permissions policy schema, usage rollup logic, or FileSafe safe-point behavior.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- GitHub Actions > Current Branch owns branch-context readiness and run controls; Workflows owns inventory/run detail; Settings owns hosted admin state.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-009 - Pinned Critical Workflows And Health Badge Provenance

```yaml
plan_unit_id: GI-009
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Pinned critical workflows are owned by GitHub Actions > Workflows, use canonical pin/unpin commands and compatibility aliases, store workflow/repo/branch/worktree/badge/preference/provenance records, and expose stale or renamed workflow state without hiding historical receipts.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: pinned_critical_workflows_health_badge_provenance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Pinned critical workflows
- Critical workflow pinning / health badges
- cmd.github.actions.pin
- cmd.github.actions.unpin
- cmd.actions.pin
- /event/storage
- /build/deploy
- /deploy
- /renamed
- notify-on-failure
negative_constraints:
- Pinned workflow health badges must expose stale or /renamed workflow state and let the user unpin without hiding historical receipts.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-010 - Replay Last Known Good And Compare Last Success

```yaml
plan_unit_id: GI-010
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Replay from last known good belongs to GitHub Actions failure triage/history, compares failed runs against same-workflow same-branch successes, records baseline and comparison metadata, exposes compare options, and never implies rerun tests latest branch head unless a new dispatch occurs.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With no known-good run on the same workflow and branch, the replay view says so and offers same-branch history or manual compare selection instead of showing a baseline."
- "A rerun keeps its original commit and ref semantics, so the replay view never states that a rerun tests the latest branch head unless a new dispatch occurs."
- "A replay comparison records the known-good run id, the cached comparison target id, the comparison window length and the run-history comparison command, and runs through cmd.github.actions.compare_last_success."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: replay_last_known_good_compare_last_success
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Replay from last known good
- known-good run id
- cached comparison target id
- comparison window length
- run-history
- cmd.github.actions.compare_last_success
- same-branch history
- manual compare selection
negative_constraints:
- GitHub reruns use original commit/ref semantics; replay UI must not imply a rerun tests latest branch head unless a new dispatch occurs.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-011 - Current Branch Readiness And Live-admin Precedence

```yaml
plan_unit_id: GI-011
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  Current Branch shows active branch/worktree binding, background run status, Actions readiness, admin/runtime scopes, rate-limit/repo linkage, capability, environment-gated wait/blocked states, and recovery CTAs while live GitHub Actions Settings remains source of truth for hosted admin state.
  Amended 2026-10-17 (DL-228): Current Branch lists this branch's runs first, under a Current branch head
  naming the branch and its worktree and counting readiness over its own runs, then the other branches' runs
  in their own shelf below, still in view; a background run never takes focus. The branch is the one Source
  Control's branch menu names (Jared's 2026-10-10 rail answer, DL-162).
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An environment approval that is waiting shows on Current Branch as a wait/blocked state with its recovery CTA, not as a failure."
- "Actions readiness on Current Branch distinguishes the requested admin or runtime action from the effective scopes, and shows read-only inventory with browser handoff when admin scope is missing."
- "Live GitHub Actions Settings stays the source of truth for hosted admin state, so a generated workflow or template default never overrides a repository secret, variable, environment, permission or runner setting."
- "Current Branch lists this branch's runs first under a Current branch head naming the branch and its worktree, then the other branches' runs in their own shelf below, and a background run never takes focus."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: current_branch_readiness_live_admin_precedence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Current Branch
- /branches/background
- /rate-limit/repo
- live-admin
- Settings > Advanced > CI / GitHub Actions
- environment-gated readiness
- wait/blocked states
- durable audit receipts
negative_constraints:
- Workflow generation/template defaults do not override live-admin state.
- Actions-specific recovery CTAs route to the owning subview rather than duplicating admin controls elsewhere.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-012 - Actions Readiness Refresh And Dispatch Capability Disclosure

```yaml
plan_unit_id: GI-012
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Actions readiness is event-driven plus bounded refresh on project, branch/worktree, workflow-file, panel, dispatch-form, and admin CRUD events; stale readiness cannot authorize mutation, dispatchability is validated without persisting secrets, and capability disclosure shows scope/value limits honestly.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A stale readiness snapshot does not authorize a rerun, a dispatch or a dependent Orchestrator step."
- "Readiness refreshes on project, branch/worktree, workflow-file, panel, dispatch-form and admin CRUD events, so it is neither timer-only nor manual-only."
- "Dispatchability is validated without persisting secrets, and a secret value created earlier is neither stored nor value-inspected afterwards."
- "Capability disclosure reports the caller's scope as effective capability state rather than as hidden controls, so a caller who can view runs but cannot dispatch sees dispatch unavailable and a caller who can dispatch but cannot manage secrets sees secret management unavailable."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: actions_readiness_refresh_dispatch_capability_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- workflow-file save
- dispatch-form
- event-driven plus bounded refresh
- cmd.github.actions.validate_dispatch_readiness
- hidden-value
- read-only inventory
- browser handoff
- /scope-based
- Local-to-remote workflow loop
- /dispatch
negative_constraints:
- Readiness is not timer-only and not manual-only.
- Stale readiness snapshots cannot authorize rerun, dispatch, or dependent Orchestrator steps.
- Secret values are not stored or value-inspected after creation.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-013 - Actions To Code Correlation Bridge

```yaml
plan_unit_id: GI-013
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Actions-to-code correlation links runs, jobs, steps, failed checks, command pivots, commit ranges, changed files, branch/worktree refs, and related diffs/worktrees as a remediation bridge while labeling heuristic uncertainty and preserving candidate choices.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: actions_to_code_correlation_bridge
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- to-code
- cmd.github.actions.open_run
- cmd.github.actions.open_job
- cmd.github.actions.open_step_logs
- cmd.github.actions.open_related_diff
- cmd.github.actions.open_related_worktree
- /open_related_worktree
- /failing
- heuristic matches
negative_constraints:
- Actions-to-code correlation is a remediation bridge, not canonical proof by log parsing.
- If exact file correlation is unavailable, show uncertainty; if multiple candidates exist, show candidates rather than auto-opening one.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-014 - Run Impact Mapping Evidence Boundary

```yaml
plan_unit_id: GI-014
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Run impact mapping belongs to GitHub Actions run detail and Orchestrator receipts, shows branch/commit/PR, worktree, deploy chain, publish, and readiness implications, and marks incomplete evidence as partial rather than complete truth.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: run_impact_mapping_evidence_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Run impact mapping
- /branch/commit/PR
- deploy chain
- Secrets / variables / environments readiness
- partial impact map
- derived-artifacts toggle
- /download
- retention boundary
negative_constraints:
- Related objects may auto-pin only as view state, never as an auto-write to repository or workflow state.
- Heuristic linkage must not be presented as complete truth.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-015 - Failure Triage Log Access And Repro Budget

```yaml
plan_unit_id: GI-015
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Failure triage view compresses failed runs into failing job/step, logs, changed files, likely next action, metadata, log access/fallback state, tiered fetching, and stored refs while GitHub Actions repro loops follow Debug investigation budget reset rules.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A strategy-tier change resets repro_attempts_per_strategy_tier only and leaves the wall-clock and no-new-evidence budgets untouched."
- "The failure triage view of a failed run names the failing job/step, the logs, the changed files, the likely next action, the log access or fallback state and the stored refs."
- "Log excerpts are not canonical product state, so a stored excerpt does not stand in for the run's state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: failure_triage_log_access_repro_budget
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Failure triage view
- step-log
- fail-step
- log-download
- /collapsed
- auto-expand
- /open-in-browser
- /tiers
- repro_attempts_per_strategy_tier
- wall-clock
- no-new-evidence
negative_constraints:
- Log excerpts are not canonical product state.
- A strategy-tier change resets repro_attempts_per_strategy_tier only and does not reset wall-clock or no-new-evidence budgets.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-016 - Workflow Authoring Assistance Metadata Boundary

```yaml
plan_unit_id: GI-016
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Workflow authoring assistance is a GitHub Actions Settings/workflow-editor capability with language-service validation, completion, docs, remote-repo disclosure, proxy mediation, generation links, and preview/apply behavior that stores metadata only before accepted edits.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Before the user accepts an edit, event storage holds validation and completion metadata only, not canonical workflow contents."
- "Workflow authoring assistance is a GitHub Actions Settings/workflow-editor capability with its own language service, not a generic YAML textarea."
- "Preview/apply applies an edit only after the user accepts it, and stores metadata only before that point."
- "Language-service validation, completion and docs serve the editor, with remote-repo disclosure and proxy mediation around remote repositories."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: workflow_authoring_assistance_metadata_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- Workflow authoring assistance
- language-service
- remote-repo
- /proxy
- /generation
- preview /apply
- validation/completion metadata
negative_constraints:
- Workflow authoring assistance is not a generic YAML textarea.
- Event storage must store validation/completion metadata only, not canonical workflow contents before the user accepts an edit.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-017 - Actions Blocked-state Taxonomy And Attention Semantics

```yaml
plan_unit_id: GI-017
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Actions readiness blocked-state taxonomy uses canonical actions_* reason details layered onto shared blocked metadata, maps auth expiration to shared failure class, exposes ordered allowed actions and active repo/branch context, and keeps attention_required distinct from blocked.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An Actions readiness block reports a canonical actions_* reason detail layered onto the shared blocked metadata, so the detail and the shared metadata appear together."
- "Auth expiration maps to the shared failure class rather than to an Actions-only class."
- "attention_required stays distinct from blocked, so an episode in attention_required is not reported as blocked."
- "The view exposes the ordered allowed actions from allowed_action_ids together with the active repo/branch context of the blocked episode."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: actions_blocked_state_taxonomy_attention_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- actions_no_github_remote
- actions_auth_required
- actions_auth_expired
- actions_missing_scope_runtime
- actions_missing_scope_admin
- actions_workflow_not_dispatchable
- actions_missing_secret
- actions_missing_variable
- actions_missing_environment
- actions_environment_review_required
- actions_environment_wait_timer
- actions_branch_rule_mismatch
- actions_dispatch_input_invalid
- actions_workflow_file_invalid
- allowed_action_ids[]
- attention_required
- blocked
negative_constraints:
- Hosted readiness details do not redefine blocked_reason_code.
- The view must not silently aggregate multiple worktrees into one branch stream.
- Resurfacing responds to meaningful state change, not every scheduler tick.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-018 - Hosted Git Governance Blockers And Policy Receipts

```yaml
plan_unit_id: GI-018
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Hosted Git governance blockers use policy-specific reasons and receipts for protected branch, force-push, required PR/merge queue/status/signed commit/tag, actor bypass, lifecycle, fallback, and mutation outcome instead of generic branch-rule mismatch.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A protected-branch or force-push blocker reports its policy-specific reason rather than a generic branch-rule mismatch."
- "An actor bypass blocker is reported under its own policy-specific reason, separate from the required status check, signed commit and tag reasons."
- "A receipt records separately whether a create-branch fallback or a PR/hosted-flow handoff was offered and whether the attempted mutation was left blocked or transformed, so an offered fallback can appear with the mutation still blocked."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: hosted_git_governance_blockers_policy_receipts
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- branch-rule
- force-push
- merge queue
- required status checks
- signed commits
- /tags
- actor bypass
- policy_snapshot_ref
- create-branch fallback
- PR/hosted-flow handoff
negative_constraints:
- Hosted Git governance blockers use policy-specific reasons rather than a generic branch-rule mismatch.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-019 - Source Control Worktree Topology Ownership And Safety

```yaml
plan_unit_id: GI-019
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Source Control remains worktree-native with compare/lineage/recovery pivots, topology ownership over branch lineage, ownership badges, worktree safety warnings, run lifecycle claims/releases, restart recovery unknown ownership, and strong-action confirmations.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Ending an Orchestrator run with a worktree still needed by a safe point keeps its ownership claim. Release requires durable result custody and integration disposition and clearance of all remaining worktree holds."
- "After restart, a worktree whose owner cannot be reconciled shows unknown ownership and stays locked against an implicit release."
- "Before a strong Source Control action executes, its confirmation identifies its scope and consequences."
- "On a GitHub binding, Source Control can mirror a deep link to rerun, cancel, pin or workflow administration. The hosted controls belong to GitHub Actions."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: source_control_worktree_topology_ownership_safety
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- /compare/lineage/recovery
- Worktree topology view
- ownership badges
- admin override policy
- prune protection defaults
- safe-point awareness
- cmd.git.worktree.request_prune
- cmd.git.worktree.release
- cmd.git.worktree.recover
- unknown ownership
- strong
negative_constraints:
- Rerun, cancel, pin, and workflow-admin controls stay in GitHub Actions unless Source Control is mirroring a deep link.
- Strong Source Control actions show scope, consequence, and confirmation boundaries before execution.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-020 - Worktrees Responsive Row Layout And Project Filter

```yaml
plan_unit_id: GI-020
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Worktrees rows are first-class Source Control objects with narrow-pane single-column expandable rows, row labels, actions, per-project All/Threads/Orchestrator/Agents/Manual filter persistence, and two-level accordion scroll behavior.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: worktrees_responsive_row_layout_project_filter
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- single-column expandable rows
- theme worktree glyph
- 'Thread: <thread_title>'
- 'Orch: <tier_label>'
- Manual
- All | Threads | Orchestrator | Agents | Manual
- worktree_filter
- two-level scroll model
- icon-only controls
negative_constraints:
- Worktrees rows are first-class Source Control objects, not settings-only utilities.
- worktree_filter persists per project and does not share across projects.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-021 - Hosted Repo Workflow Lifecycle States And Capability Limits

```yaml
plan_unit_id: GI-021
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Hosted-repo, remote, and workflow lifecycle states are first-class, archived/deleted/historical-only states disable mutation deterministically, receipts retain immutable identifiers and refs, deep links reopen only through safe validated refs, and capability disclosure separates hosted-only mutation boundaries from local editing.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A hosted repo, remote or workflow in archived, deleted or historical-only state disables mutation deterministically, so dispatch and admin mutation are not available in that state."
- "A deleted workflow definition never binds to a different current workflow that happens to share the filename."
- "A receipt keeps the immutable identifiers and refs of the repo, remote or workflow it describes."
- "A deep link reopens through the latest validated ref when that ref is safe, and when it is unsafe the link shows the historical target with a relink CTA instead of opening an unvalidated live target."
- "Capability limitations appear as the effective capability state rather than as hidden controls."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: hosted_repo_workflow_lifecycle_states_capability_limits
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0008
preserved_exact_tokens:
- active
- renamed_redirected
- transferred
- deleted
- archived
- remote_mismatch
- historical_only
- /non-resumable
- /recreate
- can view runs but cannot dispatch
- can dispatch but cannot manage secrets
negative_constraints:
- Deleted workflow definitions never silently bind to a different current workflow with the same filename.
- Capability limitations are shown as effective capability state, not hidden controls.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-022 - Runtime Outcome Taxonomy And Bridge Status Cross-refs

```yaml
plan_unit_id: GI-022
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub Integration consumes runtime status, bridge classification, tool dispatch, FileSafe, and storage startup contracts via explicit cross-ref anchors, displays canonical runtime outcomes, and treats legacy stop.* wording only as stale or compatibility input when it conflicts with kill.* and done.* families.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: runtime_outcome_taxonomy_bridge_status_crossrefs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0009
preserved_exact_tokens:
- HTTP/status to failure-class mapping
- Universal kill conditions
- HTE-specific kill conditions
- Startup and shutdown
- Potential problems and solutions
- Integration Checklist
- kill.*
- done.*
- stop.*
negative_constraints:
- Actions, Source Control, and hosted-repo controls must not invent local status taxonomies.
- GitHub UI labels must not collapse kill/done classes into generic failure.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Tools.md, ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md'
```

### GI-023 - Hosted Mutation Gates And Usage Cost Display Deferral

```yaml
plan_unit_id: GI-023
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Hosted mutation dispatch, rerun, cancel, admin mutation, and Source Control hosted actions respect Tools listener, OAuth/listener failure semantics, FileSafe path checks, storage logical roots/startup locks/read-only degradation, and usage/cost display rules owned by FinalGUISpec.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Hosted dispatch, rerun, cancel and admin mutation respect the Tools listener and the OAuth/listener failure semantics before they execute."
- "A hosted mutation respects the FileSafe path checks, the storage logical-root selection, the startup lock and the read-only degraded state before execution."
- "GitHub Integration invents no usage rounding of its own: usage and cost display follow the rules owned by FinalGUISpec."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: hosted_mutation_gates_usage_cost_display_deferral
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0009
preserved_exact_tokens:
- Tools /listener
- OAuth/listener failure semantics
- FileSafe path checks
- storage logical-root selection
- startup lock-path
- read-only degraded state
- adaptive sub-dollar precision
- /truncation
negative_constraints:
- Hosted mutation must respect tool, file-safety, storage, and degraded-state gates before execution.
- GitHub Integration must not invent alternate usage rounding.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Tools.md, ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md'
```

### GI-024 - GitHub Route Open Resource Propagation And Object Jump Identity

```yaml
plan_unit_id: GI-024
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub Integration consumes route_target and OpenSubject semantics, resolves github:// resources and concerns into active routes and orchestrator concern records, preserves stable object identity for /jump/search-result routes, and treats Orchestrator references as supersession pointers rather than override evidence.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: github_route_open_resource_propagation_object_jump_identity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0010
preserved_exact_tokens:
- route_target
- OpenSubject
- github://owner/repo/file.md
- github://owner/repo/issues/123
- /jump
- stable object identity
- Orchestrator_Page.md
- same-file supersession pointers
negative_constraints:
- GitHub /jump and search-result routes must not degrade into text-search, path-only, or page-local jump state.
- Outdated page specs cannot override live route, concern, or Source Control consumer contracts.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-025 - Graph Patch Review Records And Apply Exposure

```yaml
plan_unit_id: GI-025
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Graph patch flows use explicit graph_patch_request and graph_patch_result records carrying patch point, concern refs, structural change summary, affected generation, and requester identity before GitHub Integration exposes review or apply actions.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Review is exposed only for a complete graph_patch_request in the requested or validated patch state. Apply requires a validated graph_patch_result matching that request by request_id and graph_patch_id, with the request’s affected_generation_id still current."
- "Omitting the patch point, concern_refs, structural_change_summary, affected_generation_id or requester_identity leaves the graph patch request incomplete for review. The concern_refs array itself may be empty."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: graph_patch_review_records_apply_exposure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0010
preserved_exact_tokens:
- graph_patch_request
- graph_patch_result
- patch point
- triggering /concern refs
- requested structural change summary
- affected generation
- requester identity
- review or apply actions
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-026 - Approval HITL Compatibility And Actions Observation Freshness

```yaml
plan_unit_id: GI-026
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub workflow approval and observation consumers preserve approval_scope, approval_id, PR review ID, execution_unit_id, compatibility HITL/tier-boundary inputs, blocked runtime overlays, and wait/timeout timestamps while scheduled workflows remain stale or unknown until concrete hosted observation exists.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Approval and observation consumers preserve approval_scope, approval_id, the PR review ID, execution_unit_id, the HITL/tier-boundary inputs, the blocked runtime overlays and the wait/timeout timestamps."
- "A scheduled workflow stays stale or unknown until a concrete hosted observation exists for it."
- "Absence of a fresh Actions observation does not by itself mark the workflow skipped or failed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: approval_hitl_compatibility_actions_observation_freshness
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0010
preserved_exact_tokens:
- approval_scope
- require_approval
- approval_id
- GitHub PR review ID
- execution_unit_id
- HITL
- tier-boundary
- blocked /runtime overlay
- wait_state_class?
- timeout_class?
- stale or unknown
negative_constraints:
- Absence of a fresh Actions observation MUST NOT by itself mark the workflow skipped/failed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-027 - Security Carry-through Path Guard SSH Reconnect And Remote Search Authority

```yaml
plan_unit_id: GI-027
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub remote, SSH, Actions, and repository operations carry FileSafe, permission, credential, redaction, projection-trust, hard_gate, remote path guard, SSH keepalive/reconnect, and storage-owned remote-search authority instead of bypassing gates or defining alternate remote search behavior locally.
gui_related: false
gui_classification_reason: This unit defines runtime, security, ownership, identity, or transport behavior, not GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "No GitHub consumer flow bypasses the FileSafe, permission, credential, redaction or projection-trust gates merely because the action starts from a GitHub surface."
- "A path received from a remote file-change notification, a dirty-staging write, a file watcher event or gitmodules parsing is canonicalized and validated against the exact admitted Project/cache root, or for an admitted application read the explicitly granted source-context root, with normalized traversal and symlink checks before filesystem use, and an app read grant does not authorize a Project write."
- "An SSH remote operation keeps the 30s keepalive and allows one bounded auto-retry, then requires explicit Reconnect before more remote execution or mutation."
- "Remote search stays transport-only in GitHub Integration: it consumes the storage-owned staging, verification and re-anchor rules and defines no local remote-search layout, dirty-layer clearing or search-snapshot authority."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: security_carrythrough_path_guard_ssh_reconnect_remote_search_authority
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0010
preserved_exact_tokens:
- FID-04
- hard_gate
- starts_with(project_root)
- starts_with(cache_root)
- cache_root
- project_root
- file-change
- dirty-staging
- 30s keepalive
- one-auto-retry
- Reconnect
- remote-search
- staging, verification, and re-anchor
negative_constraints:
- No GitHub consumer flow may bypass FileSafe, permission, credential, redaction, or projection-trust gates merely because the action is initiated from a GitHub surface.
- Remote-search is transport-only in GitHub Integration and must not define alternate remote-search layout, dirty-layer clearing, or search-snapshot authority locally.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-028 - Remote Project Search Acceleration Disclosure

```yaml
plan_unit_id: GI-028
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Remote Git/non-Git search acceleration is remote-admin/user-visible transport; GitHub Integration owns remote cache/admin disclosure, consumes storage-owned staging/verification/re-anchor/remote-admin contracts, and keeps no-silent-local-fallback mandatory.
gui_related: true
gui_classification_reason: This unit defines user-visible Source Control, GitHub Actions, readiness, workflow, routing, or remote-disclosure behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Remote Git and non-Git search acceleration is remote-admin and user-visible transport, and it is not a fallback path for local search."
- "No-silent-local-fallback remains mandatory: a remote search that cannot proceed surfaces that state instead of quietly running against a local mirror."
- "GitHub Integration owns the remote cache and admin disclosure and consumes the storage-owned staging, verification, re-anchor and remote-admin contracts rather than defining its own."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: remote_project_search_acceleration_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0011
preserved_exact_tokens:
- /staging/verification/re-anchor/remote-admin
- remote cache/admin disclosure
- no-silent-local-fallback
- remote Git/non-Git search acceleration
negative_constraints:
- Remote search acceleration is not a fallback path.
- no-silent-local-fallback remains mandatory.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-029 - Remote Tool Execution Context And Verification Anchors

```yaml
plan_unit_id: GI-029
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: Remote tool/provider execution uses GitHub remote context, remote SSH/reconnect budget, path guard, and storage verification anchors before mutating or reporting search/cache state.
gui_related: false
gui_classification_reason: This unit defines runtime, security, ownership, identity, or transport behavior, not GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Remote tool and provider execution establishes the GitHub remote context, the remote SSH/reconnect budget, the path guard and the storage verification anchors before it mutates anything."
- "A remote execution that reports search or cache state does so only after those same anchors are established."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: remote_tool_execution_context_verification_anchors
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0012
preserved_exact_tokens:
- remote tool/provider execution
- remote SSH/reconnect budget
- path guard
- storage verification anchors
- search/cache state
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Models_System.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md'
```

### GI-030 - Effective GitHub Account Capability Check And Provider Selection

```yaml
plan_unit_id: GI-030
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: GitHub Integration consumes GitHub_AuthContext, includes effective_account_id in API calls, uses runtime identity resolution for cross-account capability checks, and follows scoped provider/model settings tied to Persona and execution_unit_type rather than repository or organization.
gui_related: false
gui_classification_reason: This unit defines runtime, security, ownership, identity, or transport behavior, not GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad GI-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Cross-org access triggers a runtime identity capability check rather than a silent re-auth."
- "An API call carries effective_account_id taken from the GitHub_AuthContext the integration consumes."
- "Provider and model selection follows the scoped settings tied to the active Persona and execution_unit_type, not the repository or organization."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: github_integration_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: effective_github_account_capability_provider_selection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0012
preserved_exact_tokens:
- GitHub_AuthContext
- effective_account_id
- capability check
- runtime identity resolution flow
- GitHub Copilot
- GPT-4
- Plans/Models_System.md
- Persona
- execution_unit_type
negative_constraints:
- Cross-org access must trigger runtime identity capability checks, not silent re-auth.
- Model selection is tied to active Persona and execution_unit_type, not repository or organization.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/GitHub_Integration.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Models_System.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md'
```

### GI-001 - GitHub Integration Source-Preserving Bridge Retired

```yaml
plan_unit_id: GI-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: The former GitHub_Integration doc-level source-preserving bridge is retired after Phase 2B atomized GitHub_Integration-S0002, S0004, S0006, and S0008 through S0012 into GI-002 through GI-030 and structurally dispositioned S0001, S0003, S0005, S0007, S0013, S0014, and S0016. GI-001 remains only as migration lineage for GitHub_Integration-S0015 and must not re-own atomized source coverage or use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: This retired bridge records migration lineage only; product GUI coverage is owned by fine-grained GitHub Integration PlanUnits GI-002 through GI-030.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- GI-001 no longer uses source_preserving_planunit compile mode.
- GI-002 through GI-030 own product coverage for atomized GitHub Integration spans.
- Structural spans are explicit coverage dispositions, not product coverage owned by GI-001.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:GitHub_Integration-S0015
preserved_exact_tokens:
- GI-001
- source_preserving_planunit
- source_preserving_bridge_retired
- GitHub_Integration-S0001
- GitHub_Integration-S0016
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
negative_constraints:
- GI-001 must not re-own atomized GitHub_Integration product coverage.
- GI-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this retired bridge.
compatibility_only_notes:
- GI-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The broad GitHub Integration source-preserving bridge was retired in Phase 2B batch 077.
owner_boundary_notes:
- GI-002 through GI-030 own atomized GitHub Integration product coverage.
- GitHub_Integration-S0015 maps only to retired bridge lineage.
owner_hints:
- Plans/GitHub_Integration.md
```

## Migration Coverage

Original hash: `3fd236bf9f6ce0c2780dc77e155b225db95206c07d8e83b7baa89d8fc939f8a3`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batch 077 atomized `GitHub_Integration-S0002`, `GitHub_Integration-S0004`, `GitHub_Integration-S0006`, and `GitHub_Integration-S0008` through `GitHub_Integration-S0012` into `GI-002` through `GI-030`, repeating dense source lineage where the original source span contains multiple safe atoms. `GitHub_Integration-S0001`, `GitHub_Integration-S0003`, `GitHub_Integration-S0005`, `GitHub_Integration-S0007`, `GitHub_Integration-S0013`, `GitHub_Integration-S0014`, and `GitHub_Integration-S0016` are structural or migration-history dispositions. `GitHub_Integration-S0015` maps to retired bridge lineage `GI-001`; `GI-001` no longer uses source-preserving compile mode, and `Plans/GitHub_Integration.md` has no remaining source-preserving product coverage. This batch did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### GI-031 - Optional GitHub Promotion For Plans-To-Code Execution

```yaml
plan_unit_id: GI-031
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  GitHub integration is an optional promotion/output layer for plans-to-code execution. When configured, it handles auth, remote state, push, pull request creation, PR status, and GitHub Actions checks after local Executor/source-control receipts establish local truth. Local source-control/worktree state remains execution truth and local-only project completion must not require GitHub. GitHub receipts consume repo_id, branch/head state, baseline/head commits, changed files, PR refs, Action/check refs, conflicts, merge/promotion result, and rollback context from Executor and WorktreeGitImprovement.
  GitHub optional promotion records PR and GitHub Actions evidence only when configured.
  Every push and every pull request create or update passes the W-096 managed-path admission before its effect, including when the source already exists or this invocation made no commit. The push inspects the range for its receiving ref. The pull request inspects its own range against the proposed PR base, even after a successful push. An H-016 promotion records the exact W-096 reference in evidence_refs. A standalone push and the Forge review command bind their own typed results by the W-096 rule.
gui_related: true
gui_classification_reason: PR, status, checks, and promotion results are user-visible GitHub/source-control surfaces.
depends_on: [GI-030, W-072, EP-100, W-096]
unblocks: [EP-103, RAP-029, POA-048]
acceptance_criteria:
  - Local source-control truth is established before GitHub promotion output.
  - GitHub is not required for local-only completion.
  - PR and GitHub Actions status are recorded only when configured and authenticated.
  - "Push a branch whose new commits change a managed plan file and later revert it. The push is blocked before anything leaves the computer. The block names the file and offers the two W-096 choices. Choose Leave out the plan-file changes. The rebuilt range pushes and the working files are unchanged. A build that inspects only the last commit or the final tree fails this item."
  - "Create a pull request from a branch that is already published and carries a managed plan change against the proposed base. The request is blocked before the host is called, although no push was needed. Updating an existing pull request with such a change is blocked in the same way."
  - "Push a branch and open a pull request whose range leaves the managed plan files as they are on the base, and push a reviewed tracking removal. All pass."
  - "Each attempted push and pull request resolves exactly one managed_path_admission_record of its own. An H-016 promotion receipt carries it in evidence_refs as pm.w096.admission/<record_id>. A denied record never stands beside a result that reports the push or pull request as done."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future GitHub promotion receipt validation
risk_class: github_required_for_local_completion
reasoning_tier: standard
context_scope: plans_to_code_github_promotion
implementation_surfaces: [Plans/GitHub_Integration.md, Plans/GitHub_API_Auth_and_Flows.md, Plans/Executor_Protocol.md, Plans/WorktreeGitImprovement.md]
node_compile_hint: {mode: github_optional_promotion, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0038
  - pldg-20260617-001-plans-to-code-handoff:atom-0039
  - pldg-20260617-001-plans-to-code-handoff:dec-0015
  - "Plans/Decision_Log.md#DL-2617"
preserved_exact_tokens:
  - "GitHub optional"
  - "PR"
  - "GitHub Actions"
  - "local source-control truth"
  - "merge_or_promotion_receipt"
  - "managed_path_admission_record"
  - "pm.w096.admission/<record_id>"
negative_constraints:
  - Do not require GitHub for local-only project completion.
  - "Do not push or create or update a pull request before the W-096 admission of that exact range."
owner_hints:
  - Plans/GitHub_Integration.md
  - Plans/GitHub_API_Auth_and_Flows.md
  - Plans/Executor_Protocol.md
```

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/WorktreeGitImprovement.md#W-096


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### GI-032 - Optional GitHub, Repository Attachment, And Contribution PR Context

```yaml
plan_unit_id: GI-032
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: 'Project context supports greenfield, existing local project, existing Git repository, remote SSH project, and fork or external upstream contexts, with explicit repository and host facts. Planning intake can attach an existing local directory, Git repository, optional GitHub repository, or remote SSH host and project root, recording host, path, repository identity, currentness, and permissions. GitHub is optional for repository creation, fork, push, and PR workflows; local or remote Git and FileSafe remain valid without GitHub credentials, and repository/worktree state is execution truth. Clone, fork, repository creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset, and protected-branch operations require the applicable permission policy and durable receipts. For greenfield work, Planning Wizard can create a directory, initialize Git, select
  an initial branch, create an empty or baseline initialization commit, and optionally connect or create a GitHub repository when explicitly authorized. Contribution PR mode records upstream and fork identities, base and head branches, contribution policy, compatibility expectations, required checks, commit policy, and optional PR delivery without conflating those with implementation truth.
  P2 contribution persists original/upstream and fork repository IDs, instance and account, base/head branches or explicit JJ bookmark mappings, selected source inspection and access evidence, and exact fork/create/clone/bind receipts. FGI-024 owns the new guided chain and PJCT-010 recovery. Default team work is Make a change to offer on a separate branch; Work on it directly remains one visible choice away and uses fresh target authority.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Clone, fork, repository creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset and protected-branch operations require the applicable permission policy and durable receipts."
- "Planning intake can attach an existing local directory, a Git repository, an optional GitHub repository or a remote SSH host and project root, recording host, path, repository identity, currentness and permissions."
- "Local or remote Git and FileSafe stay valid without GitHub credentials, and local-only planning or build completion is not blocked solely because GitHub is unavailable."
- "Contribution PR mode records upstream and fork identities, base and head branches, contribution policy, compatibility expectations, required checks and commit policy without conflating them with implementation truth."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/GitHub_API_Auth_and_Flows.md
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0044
- pldg-20260618-001-prd-planning-wizard:atom-0068
- pldg-20260618-001-prd-planning-wizard:atom-0069
- pldg-20260618-001-prd-planning-wizard:atom-0070
- pldg-20260618-001-prd-planning-wizard:atom-0072
- pldg-20260618-001-prd-planning-wizard:atom-0076
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
source_atom_ids:
- atom-0044
- atom-0068
- atom-0069
- atom-0070
- atom-0072
- atom-0076
decision_refs:
- dec-0015
- dec-0014
correction_refs: []
preserved_exact_tokens:
- greenfield
- existing local project
- existing Git repository
- remote SSH
- fork or external upstream
- local path
- Git repository
- GitHub
- SSH
- GitHub optional
- execution truth
- authority
- receipt
- git init
- push
- PR creation
- baseline initialization commit
- upstream
- fork
- base branch
- head branch
- PR
negative_constraints:
- Do not block local-only planning or build completion solely because GitHub is unavailable.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/GitHub_Integration.md
- Plans/Permissions_System.md
- Plans/GitHub_API_Auth_and_Flows.md
- Plans/WorktreeGitImprovement.md
```

## Ledger Compile Addendum - pldg-20260622-001-fff

### GI-033 - Remote Git Cache Discovery Transport And Disclosure

```yaml
plan_unit_id: GI-033
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  GitHub Integration is a supporting consumer for remote Git/non-Git cache transport, disclosure, reconnect, staging/re-anchor, verification path, and no-silent-local-fallback alignment used by DiscoveryService. It consumes storage, worktree, FileSafe, and permission contracts for remote cache/admin disclosure and must not define an alternate discovery/search layout, alternate ranking policy, or product behavior owner for native discovery.
gui_related: true
gui_classification_reason: Remote/cache disclosure, reconnect, and admin states are user-visible integration surfaces.
depends_on: [GI-027, GI-028, GI-029, GI-032, SP-218, W-074, F2-191, PS-118]
unblocks: [ATS-011]
acceptance_criteria:
  - Remote Git/cache discovery disclosures align with storage/worktree/FileSafe/permission owner contracts.
  - GitHub Integration does not become the discovery behavior, search, or ranking owner.
  - No local substitution is presented as remote truth.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future remote cache disclosure tests.
  - Future no-local-substitution integration checks.
risk_class: remote_cache_consumer_drift
reasoning_tier: standard
context_scope: github_remote_discovery_consumer
implementation_surfaces: [Plans/GitHub_Integration.md, future remote Git cache adapter]
node_compile_hint: {mode: supporting_remote_cache_consumer, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0054
  - pldg-20260622-001-fff:atom-0061
  - pldg-20260622-001-fff:atom-0069
  - pldg-20260622-001-fff:atom-0079
  - pldg-20260622-001-fff:atom-0085
  - pldg-20260622-001-fff:atom-0091
  - pldg-20260622-001-fff:state/subagent_compile_proposals.json#Copernicus
source_atom_ids: [atom-0054, atom-0061, atom-0069, atom-0079, atom-0085, atom-0091]
preserved_exact_tokens: ["remote Git", "remote_cache", "SSH/reconnect", "verification paths", "staging/re-anchor", "no-silent-local-fallback", "alternate discovery/search layout"]
negative_constraints:
  - Do not define alternate discovery/search layout or ranking behavior in GitHub Integration.
  - Do not block local-only planning or build completion solely because GitHub is unavailable.
owner_hints: [Plans/GitHub_Integration.md, Plans/storage-plan.md, Plans/WorktreeGitImprovement.md, Plans/FileSafe.md, Plans/Permissions_System.md]
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### GI-034 - github_update_workflow

```yaml
plan_unit_id: GI-034
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  github_update_workflow (P1) is compiled as canonical Puppet Master intent for github_update_workflow: Add GitHubUpdateCurrentness and ReleaseTagVerifier The preserved PM gap/delta is: Need rate-limit-safe updater and release/action tag currentness guard The observed external-repo signal remains source-lineage evidence: OpenCode upgrade GitHub API 403 and stale github@latest action issues
gui_related: true
gui_classification_reason: Target docs include GUI/UI command or user-visible surfaces; mixed work is conservatively GUI-related.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Unauthenticated/authenticated API fallback tests
- stale tag detection
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Unauthenticated/authenticated API fallback tests
- stale tag detection
risk_class: p1_security_release_supply_chain_hardening
reasoning_tier: standard
context_scope: security_release_supply_chain
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/BinaryLocator_Spec.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: github_update_workflow
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0115
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0115
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0111/github_update_workflow@line=111
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0111/github_update_workflow
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:13
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0115
external_atom_id: extrepo-20260703-0111
source_row_id: github_update_workflow
priority: P1
finding_family: github_update_workflow
target_docs:
- Plans/GitHub_Integration.md
- Plans/BinaryLocator_Spec.md
- Plans/FinalGUISpec.md
owner_hints:
- Plans/GitHub_Integration.md
- Plans/BinaryLocator_Spec.md
- Plans/FinalGUISpec.md
preserved_exact_tokens:
- extrepo-20260703-0111
- github_update_workflow
- P1
negative_constraints: []
observed_signal: OpenCode upgrade GitHub API 403 and stale github@latest action issues
pm_current_coverage: Broad GitHub/Auth/Setup surfaces exist
pm_gap_or_delta: Need rate-limit-safe updater and release/action tag currentness guard
proposal_or_recommendation: Add GitHubUpdateCurrentness and ReleaseTagVerifier
compile_disposition: create_new_planunit
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum is canonical GitHub integration spec text for deferred non-runtime FABLE rows. It creates no WorkNodes, NodeSeeds, executable queues, runtime artifacts, implementation files, build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

### Actions Observation Transport

Repairs row `sfk-9e19da53b708f174b92bbe76`.

GitHub Actions readiness uses webhook delivery when configured and polling fallback otherwise. Polling interval defaults to `30000` ms while a run is active and `300000` ms while idle. Staleness state begins after two missed polling intervals or one webhook delivery failure plus one failed poll. Observation records carry `observation_id`, `workflow_run_id`, `transport`, `observed_state`, `observed_at_utc`, and `staleness_reason_code?`.

### Compare, Graph Patch, And Pinned Workflow Schemas

Repairs row `sfk-a27bc5c5401709bfa6f09922`.

Typed field tables (amended 2026-11-25; they replace the untyped field lists first written here on 2026-07-08). Common types: `identity_id` and `timestamp` are the `Plans/source_control_contracts.schema.json` `$defs` of those names; `full_oid` is a full 40- or 64-hex commit object id; `?` marks an optional field, and an optional field is omitted rather than sent as an empty string.

**`compare_origin` record.** `compare_origin` itself stays the closed value set of "Compare/open identity consumption and run-aware compare-origin forwarding" above; this record is the payload that carries it on every GitHub compare/open pivot.

| Field | Type | Rule |
| --- | --- | --- |
| `compare_origin` | enum `changes.unstaged` \| `changes.staged` \| `history.commit_parent` \| `conflict.review` \| `worktree.branch_compare` \| `actions.run_commit_range` \| `blocked.dirty_worktree` \| `recovery.safe_point_retry` | required |
| `scope` | `WorkflowScopeV2` (`Plans/shared_integration_runtime.schema.json#/$defs/WorkflowScopeV2`) | required. Project scope is `scope_kind: "project"` with the Project's immutable `project_id`. An admitted application or pre-registration pivot is `scope_kind: "application"`, `scope_partition: "app"`, `project_id: null`, and its `server_id` is the actual Server. Focus, an empty id, a sentinel Project, HOME or CWD never fills it. |
| `project_id`, `repo_id` | `identity_id` | `repo_id` is required and names the repository Source Control verified for this scope and host, never a focused or remembered selection; `project_id` is required for Project scope and equals `scope.project_id`, and is absent for application scope. |
| `execution_host_id` | string, 1..256 chars (`WorkflowCommandContextV1.execution_host_id`) | required for application scope: the actual Computer whose repository and worktree the operands read; optional for Project scope, where the Project binding supplies it |
| `source_context` | object `{ kind: "thread" \| "session" \| "source_context", ref: string` (1..256 chars) `}` | required for application scope: the thread, session or source context (for a pre-registration pivot opened before any message, its draft or onboarding source) that owns the pivot; optional for Project scope |
| `verified_account_id` | string, 1..256 chars | required whenever the pivot reads GitHub data (a `comparison_url`, `actions.run_commit_range`, or any remote ref or API read); absent only when every operand is local to the bound repository and no GitHub read happens. It is the GitHub account the pivot reads with: Project scope uses the Project's exact account key; application scope uses the account the account owner verified independently for this Server and host (MA-074, the `verified_account_id` of `Plans/multi_account_contracts.schema.json`). It is never taken from another Project, a shared cross-account cache or the current focus. |
| `worktree_id` | `identity_id` | required for `changes.*`, `conflict.review`, `worktree.branch_compare`, `blocked.dirty_worktree`, `recovery.safe_point_retry` |
| `path` | `relative_repo_path` per the Git adapter schema (`Plans/git_adapter_command_contracts.schema.json#/$defs/relative_repo_path`) | required for `changes.*` and `conflict.review`; optional for file-scoped pivots of other origins |
| `operands` | closed tagged union `{kind: "two_way", base: endpoint, head: endpoint}` or `{kind: "three_way", base: endpoint, ours: endpoint, theirs: endpoint, result: endpoint}` | required; the origin determines the shape and endpoint kinds below |
| `merge_base_sha` | `full_oid` | optional; records a resolved merge base for a commit pair |
| `comparison_url` | string, absolute `https://` URL on the bound forge host | optional |
| `owner_run_id`, `owner_node_id`, `owner_attempt_id` | `identity_id` | optional; required for `actions.run_commit_range` (`owner_run_id`) and `recovery.safe_point_retry` (all three) |
| `revalidation_state` | enum `current` \| `degraded_historical` \| `blocked` | required; `current` requires every recorded endpoint and owner join to revalidate; `degraded_historical` opens read-only only when the exact recorded operands remain reviewable from immutable commits or verified snapshots; `blocked` refuses the pivot when those operands cannot be recovered. Mutation is refused in either non-current state. |

Each `endpoint` is a closed tagged object with the required fields listed below. IDs and refs resolve through Source Control in the record's exact repository and, for local operands, worktree. All snapshot references are `non_secret_ref` from the Source Control schema. `generation` is an integer ≥ 0. Capturing a pivot records the owner snapshot before opening the view.

| `kind` | Other fields and freshness evidence |
| --- | --- |
| `commit` | `sha: full_oid`, `ref?: string`. Resolve the immutable commit in the bound repository. The optional ref records how it was selected, and reopening never substitutes that ref's new tip. A mutation requiring a live ref also checks the ref through its owner. |
| `index` | `status_snapshot_ref`, `generation`, `index_sha256` (lowercase hex SHA-256). Require the same exact worktree, current status generation and index fingerprint. |
| `working_tree` | `status_snapshot_ref`, `generation`, `content_sha256` (lowercase hex SHA-256 of the recorded file or scoped manifest). Require the same exact worktree, current generation and matching captured content, including untracked files. |
| `empty` | No additional fields. In an untracked comparison the matching worktree status snapshot must still identify the named path as untracked. |
| `conflict_stage` | `status_snapshot_ref`, `generation`, `index_sha256`, `stage: 1 \| 2 \| 3`, `blob_oid: string \| null` (full 40- or 64-hex blob OID, or known absent stage). Verify the named path's stage in the same conflict index snapshot and match its OID or known absence. Unreadable stages do not count as absent. |
| `safe_point` | `safe_point_ref: non_secret_ref`, `snapshot_ref: non_secret_ref`. Verify the FileSafe owner's exact safe-point identity, scope and retained snapshot for this recovery pivot. |

| Origin | Required operands |
| --- | --- |
| `changes.unstaged` | Two-way `index` → `working_tree`; for an untracked path use `empty` → `working_tree`. |
| `changes.staged` | Two-way `commit` (recorded HEAD) → `index`. A repository with an unborn HEAD uses `empty` → `index` only when the owner verifies the unborn state. |
| `history.commit_parent` | Two-way recorded first parent → selected commit. If the owner verifies the commit has no parent, the base is `empty`. |
| `conflict.review` | Three-way `conflict_stage` 1 as `base`, 2 as `ours`, 3 as `theirs`, and `working_tree` as `result`. The four operands bind to the same exact worktree, path and status snapshot. |
| `worktree.branch_compare`, `actions.run_commit_range` | Two-way commit pair selected by the worktree owner or recorded run range. |
| `blocked.dirty_worktree` | Two-way baseline of `commit`, `index` or `empty` as recorded by the blocked detail, then `working_tree`. |
| `recovery.safe_point_retry` | Two-way `safe_point` → `working_tree`, both scoped to the recorded recovery operation. |

A local snapshot mismatch, an untracked path becoming tracked, or a conflict stage or result changing makes the recorded pivot non-current. Open the saved comparison only if all recorded operands are still available. A newly selected branch, live worktree or UI focus never replaces an old operand.

**`graph_patch_request` record.** A graph patch changes a run graph generation, so this record binds to the `graph_patch` family of `Plans/Contracts_V0.md` ("Governance Runtime Records And Projection Trust"), which owns `graph_patch_id`, `patch_kind`, its states and transitions. Its fields are the five joins GI-025 requires.

| Field | Type | Rule |
| --- | --- | --- |
| `request_id` | `identity_id` | required; idempotency key |
| `graph_patch_id` | `identity_id` | required; the Contracts_V0 `graph_patch` record this request opens |
| `project_id` | `identity_id` | required |
| `repo_id` | `identity_id` | optional; present when the patched nodes bind to one repo |
| `patch_point` | object `{ graph_generation_id: identity_id, node_ref: string }` | required (GI-025 "patch point") |
| `concern_refs` | array of concern ids (`identity_id`), unique | required, may be empty (GI-025 "triggering /concern refs") |
| `structural_change_summary` | object `{ patch_kind: string` (a Contracts_V0 `graph_patch.patch_kind`), `requested_change_ref: string`, `affected_node_refs: string[]` (at least 1), `summary_text: string` (at most 2000 chars) `}` | required (GI-025 "requested structural change summary") |
| `affected_generation_id` | `identity_id` | required; must equal `patch_point.graph_generation_id` and be the current generation when the request is created (GI-025 "affected generation") |
| `requester_identity` | object `{ actor_kind: "user" \| "agent" \| "system", actor_id: identity_id, run_id?: identity_id }` | required (GI-025 "requester identity") |
| `created_at_utc` | `timestamp` | required |

**`graph_patch_result` record.**

| Field | Type | Rule |
| --- | --- | --- |
| `request_id`, `graph_patch_id` | `identity_id` | required; match the request |
| `state` | enum `validated` \| `applied` \| `rejected` \| `rolled_back` \| `superseded` \| `abandoned` (the Contracts_V0 `graph_patch` states after `requested`) | required; `rolled_back` and `superseded` are reached only from `applied`; `abandoned` is reached only from `requested` or `validated`, when the owning work is cancelled or abandoned (Contracts_V0 CV-315) |
| `applied` | boolean | required; true only when `state` is `applied` |
| `resulting_generation_id` | `identity_id` | required when `state` is `applied` |
| `decision_ref` | string | required for `applied`, `rejected`, `rolled_back` and `superseded` (Contracts_V0 CV-315: `applied -> rolled_back\|superseded` only with a decision and transition report) |
| `state_transition_report_ref` | string | required for `applied`, `rolled_back` and `superseded` |
| `error_code` | enum `generation_stale` \| `patch_point_not_found` \| `validation_failed` \| `decision_rejected` \| `permission_denied` | required when `state` is `rejected`, absent otherwise |
| `result_ref` | string | optional |
| `created_at_utc` | `timestamp` | required |

GitHub Integration exposes the review action only while a `graph_patch_request` with every required field exists and its patch is `requested` or `validated`, and the apply action only when the result `state` is `validated` and `affected_generation_id` is still current. An apply that reaches the owner while the patch is still `validated` but its generation is no longer current moves the patch `validated -> rejected` with `generation_stale`, and no generation changes. An apply that reaches the owner after the patch has already left `validated` (it is `applied`, `rejected`, `rolled_back`, `superseded` or `abandoned`) is refused as a request: the owner returns the patch's existing result unchanged and writes no transition, so an `applied` patch never becomes `rejected` and leaves `applied` only for `rolled_back` or `superseded` (Contracts_V0 CV-315). No error code is retried automatically; a new request with a new `request_id` against the current generation is the only retry. The 2026-07-08 list's `base_ref`, `patch_ref`, `target_paths[]`, `changed_paths[]` and `conflict_paths[]` are retired because a graph patch does not move a git ref; `requested_by` is now `requester_identity`.

**`pinned_workflow_record`.** Created by `cmd.github.actions.pin`, deleted by `cmd.github.actions.unpin`; historical receipts survive unpin.

| Field | Type | Rule |
| --- | --- | --- |
| `workflow_id` | integer >= 1 (GitHub workflow id) | required |
| `workflow_file_path` | string, repo-relative under `.github/workflows/`, ending `.yml` or `.yaml` | required |
| `workflow_name` | string | required |
| `repo_id` | `identity_id` | required |
| `branch`, `worktree_id` | string, `identity_id` | optional; present when the pin is branch- or worktree-scoped |
| `pinned_ref` | string | required |
| `pinned_sha` | `full_oid` or null | required; null exactly while no verification has ever succeeded, when the pin can only be `unverified`, `renamed`, `missing` or `unverifiable` (never `verified` or `stale`). The first `verified` observation sets it to the workflow file's commit at `pinned_ref`; from then on it is non-null and is replaced only by a later `verified` observation, so it always names the commit of the last successful verification. |
| `health_badge_window_runs` | integer 1..100, default 10 | required; how many most recent runs the health badge summarizes |
| `suppress_noisy` | boolean, default false | required |
| `notify_on_failure` | boolean, default false | required |
| `verification_state` | enum `unverified` \| `verified` \| `stale` \| `renamed` \| `missing` \| `unverifiable` | required; `unverified` is the state `cmd.github.actions.pin` creates, before the first Actions observation |
| `last_verified_at_utc` | `timestamp` or null | required; null until first verification, and null exactly when `pinned_sha` is null |
| `reason_code` | a canonical Actions blocked reason (GI-037 enum and the table below) | required when `verification_state` is `unverifiable`, absent otherwise |
| `provenance` | object `{ command_id: "cmd.github.actions.pin", receipt_ref: string, created_at_utc: timestamp }` | required; `receipt_ref` names the no-persist command receipt `cmd.github.actions.pin.dispatch_receipt` (`Plans/Wiring_Matrix.production.json` row `catalog.github_actions_pin`, `expected_event_types: []`). There is no persisted pin event, so the record carries no `event_ref`. |

`verification_state` starts at `unverified` and moves on each Actions observation ("Actions Observation Transport" above): `verified` when `workflow_id` resolves at `workflow_file_path` and the file's commit at `pinned_ref` is read, which sets `pinned_sha` and `last_verified_at_utc`; `stale` when the staleness rule there fires after at least one verification (before the first one, a missed observation leaves the pin `unverified`); `renamed` when `workflow_id` resolves at a different path (the badge shows the rename and `workflow_file_path` updates only after the user confirms); `missing` when `workflow_id` no longer exists; `unverifiable` when an Actions blocked reason prevents the read. Every non-`verified` state shows on the badge and keeps unpin available.

### Actions Blocked Reason Table

Repairs row `sfk-4ca6da4b81de5f8665c4ae9f`.

| reason_code | severity | retryable | user message |
| --- | --- | --- | --- |
| `actions_auth_missing` | blocked | yes | Connect a GitHub account with Actions access. |
| `actions_auth_expired` | blocked | yes | Refresh GitHub authentication. |
| `actions_workflow_disabled` | blocked | no | Enable the workflow in GitHub before retrying. |
| `actions_branch_protected` | blocked | no | Branch policy blocks this action. |
| `actions_rate_limited` | warning | yes | GitHub rate limit is active; retry later. |
| `actions_runner_unavailable` | warning | yes | No runner is available for this workflow. |
| `actions_observation_stale` | warning | yes | Refresh workflow status before deciding. |
| `actions_no_github_remote` | blocked | yes | This repository has no GitHub remote; add one in Source Control. |
| `actions_missing_scope_runtime` | blocked | yes | Reconnect GitHub with the Actions scope needed to run workflows. |
| `actions_missing_scope_admin` | blocked | yes | Reconnect GitHub with the admin scope needed for Actions settings. |
| `actions_workflow_not_dispatchable` | blocked | no | This workflow has no manual (workflow_dispatch) trigger. |
| `actions_missing_secret` | blocked | yes | Add the secret this workflow needs in Actions Settings. |
| `actions_missing_variable` | blocked | yes | Add the variable this workflow needs in Actions Settings. |
| `actions_missing_environment` | blocked | no | The deployment environment this workflow uses does not exist on GitHub. |
| `actions_environment_review_required` | warning | no | Waiting for a required reviewer to approve the environment. |
| `actions_environment_wait_timer` | warning | no | The environment wait timer is running; the job starts when it ends. |
| `actions_dispatch_input_invalid` | blocked | yes | Fix the highlighted workflow inputs and dispatch again. |
| `actions_workflow_file_invalid` | blocked | no | The workflow file has errors; fix it before running. |

Extended 2026-11-25 so the table covers every canonical code of GI-037's union: the seven rows above the extension plus the eleven GI-017 codes GI-037 keeps canonical unchanged. `severity` is `blocked` when the action cannot proceed, or `warning` when it may proceed or is waiting on GitHub. `retryable=yes` means Puppet Master offers Retry of the same action once that row's gate clears: after the named correction or refresh for sign-in, scopes, remote, secrets, variables, inputs or stale observations, and, for `actions_rate_limited` and `actions_runner_unavailable`, after a fresh observation shows that the limit has cleared (GitHub's retry time, when supplied, is the earliest point) or that a runner is available. Until the gate clears, Retry is shown disabled with the reason, and nothing is resubmitted automatically. `retryable=no` means the current result offers no Retry: a change on GitHub or in the workflow file must happen first, or, for `actions_environment_review_required` and `actions_environment_wait_timer`, the queued job proceeds by itself once the approval or timer completes. Availability is then re-evaluated from a fresh observation. The compatibility aliases `actions_auth_required` and `actions_branch_rule_mismatch` take the row of their canonical code (`actions_auth_missing`, `actions_branch_protected`) after normalization. Each row's recovery actions remain the blocked payload's ordered `allowed_action_ids[]`.

### Worktree Topology Commands

Repairs row `sfk-218bd2f9b09b060a43aa18b8`.

Command IDs: `cmd.git.worktree.open_topology`, `cmd.git.worktree.create`, `cmd.git.worktree.remove`, `cmd.git.worktree.prune`, `cmd.git.worktree.switch`, and `cmd.git.worktree.repair`.

Destructive commands require confirmation fields `target_worktree_id`, `expected_path`, `expected_branch`, `confirmation_text`, and `permission_snapshot_id`. Disabled states are `dirty_worktree`, `untracked_files`, `protected_branch`, `missing_remote`, `permission_denied`, and `operation_in_progress`.

Amended 2026-12-01 (DL-2612): for a manual `cmd.git.worktree.remove`, `dirty_worktree` and `untracked_files` do not disable the command. Remove opens the W-078 folder-specific dirty-path preview and proceeds only with the explicit manual dirty-loss confirmation bound to that exact preview target (W-095, UCC-055). Those two states still disable `cmd.git.worktree.prune` (GI-041) and every automatic cleanup.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
## FABLE Remaining Action Plan Audit-Lineage Notes (2026-07-08)

These rows are preserved as audit-lineage notes only. They do not prove repair by themselves; repaired status requires concrete canonical prose/schema/enum/command/algorithm evidence in this owner doc or an explicit non-repair disposition in `Plans/.audits/fable-20260706/owner_note_closure_fidelity_after.jsonl`. This note creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

- `registry_line 317` (explicitly_deferred; source line 1083; `sfk-a27bc5c5401709bfa6f09922`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [HIGH] L84-227: no field-level schema for `compare_origin`, `graph_patch_request/result`, or pinned-workflow record every payload named, never typed.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_END -->

## Cozy Shelves Panel Reconciliation Addendum - 2026-07-27

This addendum closes the GitHub Actions and Source Control spec gaps exposed by the winning Cozy Shelves left-rail concept (`Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html` and `c2-cozy-shelves-files.html`, source lineage only; no concept HTML, CSS, or class names are canon). It adds seven PlanUnits: in-rail run-to-job-to-step drill-down depth with failure-first compact expansion, the typed `workflow_dispatch` form contract, reconciliation of the blocked-reason enum divergence between GI-017 and the FABLE 2026-07-08 Actions Blocked Reason Table, a queued-reason sublabel vocabulary for queued jobs, the narrow-width IA for the three GitHub Actions subviews inside the ratified rail width envelope (240px minimum, 480px maximum, 280px default; 220px is test-only adversarial - user decision 2026-07-27), consumption of the scheduled-workflow observation freshness rule by rail rendering, and resolution of the `cmd.git.worktree.request_prune` / `cmd.git.worktree.prune` duality. The implementation base is the c2 concept files patched in place (user decision 2026-07-27). Row presentation consumes the unified expander row contract by reference from its owning shell spec (collapsed-by-default rows; header as a single accessible button with `aria-expanded`; body slot order kv-facts, status-detail, blocked-reason-detail, actions, overflow; roughly 200px body cap with internal scroll; blocked reasons always visible outside the collapsible body; destructive actions through the shared confirm surface); this doc does not re-own that contract. No existing PlanUnit block, preserved exact token, canonical text, or retired bridge is edited; supersession is expressed only through the new units' explicit amendment notes. This addendum creates no WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

### GI-035 - Rail Run-Job-Step Drill-Down Depth And Failure-First Expansion

```yaml
plan_unit_id: GI-035
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  GitHub Actions run detail renders to run-job-step depth inside the rail using failure-first compact
  expansion: expanding a run row shows successful jobs as single collapsed lines, auto-expands only failed
  jobs listing their failed steps plus the single in-progress step when one exists, and offers a show-all-steps
  toggle for the rest. The failing or in-progress step carries a bounded in-rail log excerpt of at most 5
  lines; full logs never render in the rail and instead reveal the bottom runtime zone owned by
  Plans/FinalGUISpec.md F3-153 via an Open full log handoff. When run_attempt is greater than 1, the expanded
  run gets a collapsed Previous attempts (N) child node that lazy-loads prior attempts only on expand, each
  attempt expandable to its own job list, and the current row is attempt-labeled. The expanded run carries an
  Artifacts strip listing artifact name, size, and expiry; expired artifacts render as inert tombstones
  (non-interactive, expiry date disclosed) rather than failing downloads, and in-progress runs show an
  available-after-completion placeholder instead of an empty strip. This refines the Failure triage view and
  its auto-expand failing-step behavior; log excerpts remain evidence, never canonical product state.
  Amended 2026-10-09 (DL-162): in the rail a run row shows its name on line 1 and number, ref and age with the state
  word on line 2, the state moving under them when they do not fit beside it; a failed run's failure line stays
  visible while the row is closed and wraps rather than being cut; job states draw as FinalGUISpec F3-619's glyphs
  (passed as done, failed, running as live, queued as pending, skipped as the stopped ring); and counts are spelled
  out with their words (4 passed · 2 failed · 1 running, the same wording in the banner and the Readiness fact).
gui_related: true
gui_classification_reason: Defines the user-visible in-rail run detail depth, expansion, log excerpt, attempts, and artifacts presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- Successful jobs render as one collapsed line each; only failed jobs auto-expand, showing failed steps plus at most one in-progress step.
- The in-rail log excerpt is capped at 5 lines and full logs open in the F3-153 bottom runtime zone, never inline in the rail.
- Previous attempts load lazily on expand only and never eagerly fetch attempt histories.
- Expired artifacts are inert tombstones with disclosed expiry; no download affordance is offered for them.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_actions_run_depth
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/FinalGUISpec.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: cozy_shelves_actions_run_depth
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
- "Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; Polish presentation of the remaining rail panels)"
preserved_exact_tokens:
- failure-first compact expansion
- Previous attempts
- run_attempt
- Artifacts
- Open full log
- F3-153
compatibility_only_notes:
- 'Slint compatibility: expansion states and log excerpts render on opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; glass appears only as pre-blurred wallpaper.'
negative_constraints:
- Full step logs must never render inline in the rail.
- Log-excerpt content must not be treated as canonical run state.
owner_hints:
- Plans/GitHub_Integration.md
- Plans/FinalGUISpec.md
```

### GI-036 - Typed Workflow Dispatch Form Contract

```yaml
plan_unit_id: GI-036
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  The workflow_dispatch form is typed, not a generic prompt sequence. It renders a ref picker defaulting to
  the current branch, boolean inputs as checkboxes, choice inputs as option menus, and string and number
  inputs as fields with declared defaults prefilled and required inputs visibly marked. Dispatch fires only
  from an explicit Run control; no interaction with the form (including opening the ref picker) may
  implicitly submit. Invalid or missing required inputs surface through the existing blocked-with-reason
  presentation (actions_dispatch_input_invalid) and readiness gating (cmd.github.actions.validate_dispatch_readiness)
  is preserved. Post-dispatch correlation is mandatory: on dispatch the branch-runs list inserts an optimistic
  queued row that is polled to resolution against the created run (workflow id, ref, and actor match) with a
  bounded attempt budget, then swaps in the real run row; if correlation exhausts its budget the row degrades
  to an explicit unresolved-dispatch state rather than disappearing. Workflows whose triggers are
  schedule-only expose no dispatch affordance at all - absence of workflow_dispatch renders no disabled
  button and no dispatch form entry point.
  Amended 2026-10-09 (DL-162): in the rail the dispatch form is a section of its run or workflow row, not a box
  inside a box, and a disabled Run shows its blocked reason as a line under it.
gui_related: true
gui_classification_reason: Defines the user-visible typed dispatch form, submit discipline, and post-dispatch correlation behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- Ref picker defaults to the current branch and input widgets match declared input types with required markers.
- Dispatch occurs only via the explicit Run control; no implicit submit path exists.
- Post-dispatch, an optimistic queued row appears and resolves to the real run or an explicit unresolved-dispatch state.
- Schedule-only workflows render no dispatch affordance, disabled or otherwise.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_actions_dispatch_form
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: cozy_shelves_actions_dispatch_form
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
- "Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; Polish presentation of the remaining rail panels)"
preserved_exact_tokens:
- workflow_dispatch
- actions_dispatch_input_invalid
- cmd.github.actions.validate_dispatch_readiness
- cmd.github.actions.dispatch
compatibility_only_notes:
- 'Slint compatibility: form fields render on opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; glass appears only as pre-blurred wallpaper.'
negative_constraints:
- Secret values are never persisted or echoed by dispatch-form state.
- No implicit or accidental submit path may exist in the dispatch form.
owner_hints:
- Plans/GitHub_Integration.md
- Plans/UI_Command_Catalog.md
```

### GI-037 - Actions Blocked-Reason Taxonomy Reconciliation

```yaml
plan_unit_id: GI-037
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  The FABLE 2026-07-08 Actions Blocked Reason Table names are canonical, and GI-017's older names are
  compatibility aliases: actions_auth_required is a compatibility alias of actions_auth_missing, and
  actions_branch_rule_mismatch is a compatibility alias of actions_branch_protected. The table's additional
  codes actions_workflow_disabled, actions_rate_limited, actions_runner_unavailable, and
  actions_observation_stale are absorbed into the canonical enum with their table severity and retryability.
  GI-017 codes with no table counterpart remain canonical unchanged: actions_no_github_remote,
  actions_auth_expired, actions_missing_scope_runtime, actions_missing_scope_admin,
  actions_workflow_not_dispatchable, actions_missing_secret, actions_missing_variable,
  actions_missing_environment, actions_environment_review_required, actions_environment_wait_timer,
  actions_dispatch_input_invalid, and actions_workflow_file_invalid. The canonical enum is this union; alias
  names may appear in stored or inbound payloads and must normalize to canonical names before presentation.
  This amends GI-017 by supersession note only - GI-017's text and preserved tokens are untouched, and the
  hosted Git governance policy-specific reasons remain a distinct family and are not collapsed into
  actions_branch_protected. Blocked payloads continue to carry blocked_reason_code plus ordered
  allowed_action_ids[], and these details still layer onto shared blocked metadata without redefining
  blocked_reason_code.
gui_related: true
gui_classification_reason: Governs the blocked-with-reason chips and recovery actions users see on Actions surfaces.
depends_on: [GI-017]
unblocks: []
acceptance_criteria:
- Exactly one canonical enum exists; actions_auth_required and actions_branch_rule_mismatch resolve as aliases and never appear as canonical presentation codes.
- The four absorbed table codes carry the table's severity and retryability semantics.
- Governance policy-specific reasons remain distinct from actions_branch_protected.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_actions_blocked_reasons
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: cozy_shelves_blocked_reason_reconciliation
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
preserved_exact_tokens:
- actions_auth_missing
- actions_branch_protected
- actions_workflow_disabled
- actions_rate_limited
- actions_runner_unavailable
- actions_observation_stale
- allowed_action_ids
compatibility_only_notes:
- actions_auth_required is a compatibility alias of actions_auth_missing.
- actions_branch_rule_mismatch is a compatibility alias of actions_branch_protected.
negative_constraints:
- Alias names must not surface as canonical codes in new payloads or UI presentation.
- This unit does not edit GI-017 or its preserved tokens; supersession is by this amendment note only.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-038 - Queued-Reason Sublabel Vocabulary

```yaml
plan_unit_id: GI-038
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  Queued or pending jobs carry an informational queued-reason sublabel drawn from the closed vocabulary
  waiting_on_deps, no_runner_online, no_runner_matches, and runners_busy, rendered as a single muted line
  under the job row. waiting_on_deps carries the ordered list of unmet dependency job names;
  no_runner_matches carries the unmatched runner label set. Queued-reason sublabels are wait-state
  presentation, not blocked states: they are distinct from the canonical actions_* blocked-reason enum, do
  not populate blocked_reason_code, and do not create attention_required or blocked presentation on their
  own. This generalizes the blocked-with-reason idiom from dispatch to the queued phase of the run lifecycle
  without merging the two taxonomies.
gui_related: true
gui_classification_reason: Defines the user-visible queued-job sublabel line in run detail.
depends_on: []
unblocks: []
acceptance_criteria:
- The vocabulary is closed to the four listed values with their declared payloads.
- Queued-reason sublabels never populate blocked_reason_code and never trigger blocked or attention_required presentation alone.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_actions_queued_reasons
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: cozy_shelves_queued_reason_sublabels
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
preserved_exact_tokens:
- waiting_on_deps
- no_runner_online
- no_runner_matches
- runners_busy
compatibility_only_notes: []
negative_constraints:
- Queued-reason values must not be added to the blocked-reason enum or reused as blocked_reason_code values.
owner_hints:
- Plans/GitHub_Integration.md
```

### GI-039 - GitHub Actions Narrow-Width Rail IA

```yaml
plan_unit_id: GI-039
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  Inside the left rail, the GitHub Actions subviews Current Branch, Workflows, and Settings render as the
  segmented tabs of the rail panel - one active subview at a time, no accordion stacking of subviews and no
  drill-in replacement navigation between them. The rail width envelope is 240px minimum, 480px maximum,
  280px default (user decision 2026-07-27; 220px exists only as a test-only adversarial width), following
  the FinalGUISpec responsive tier ladder (480px and above, 360-479, 280-359, 240 minimum). At narrower
  tiers segmented-tab labels may abbreviate or degrade toward glyphs while preserving full accessible
  labels. Within the active subview, run drill-down depth stays in-rail per the failure-first expansion
  contract with full logs escalating to the bottom runtime zone, and section stacks reuse the Source Control
  two-level scroll model (expanded sections scroll internally under max-height; the outer stack scrolls when
  combined sections exceed the panel). The Current Branch / Workflows / Settings ownership split is
  unchanged; this unit governs only their presentation inside the rail. Amended 2026-10-09 (DL-162):
  segmented-tab labels no longer abbreviate at any tier; they fit as FinalGUISpec F3-620 says (every full
  label, then the active tab's full label with glyphs for the others, then glyphs only), and each tab keeps
  its full accessible label.
gui_related: true
gui_classification_reason: Defines the user-visible subview navigation and width-tier behavior of the GitHub Actions rail panel.
depends_on: [GI-020]
unblocks: []
acceptance_criteria:
- The three subviews present as segmented tabs with exactly one active subview; no accordion or drill-in substitute IA.
- Behavior is specified across the 240-480px envelope with 280px default; nothing depends on widths below 240px outside test-only adversarial checks.
- Glyph-only tabs retain full accessible labels, and no tab label is abbreviated (DL-162).
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_actions_rail_ia
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: cozy_shelves_actions_rail_ia
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
- 'Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; tab labels fit by FinalGUISpec F3-620, never abbreviated)'
preserved_exact_tokens:
- Current Branch
- Workflows
- Settings
- segmented tabs
compatibility_only_notes:
- 'Slint compatibility: segmented tabs and tier transitions use opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; glass appears only as pre-blurred wallpaper.'
negative_constraints:
- Rail width ownership stays with FinalGUISpec; this unit consumes the ratified envelope and tier ladder without redefining shell-level clamps.
owner_hints:
- Plans/GitHub_Integration.md
- Plans/FinalGUISpec.md
```

### GI-040 - Scheduled-Workflow Observation Rule Consumption In Rail Rendering

```yaml
plan_unit_id: GI-040
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  Rail rendering consumes the existing Actions observation freshness rule: a scheduled workflow with no
  fresh observation renders as stale or unknown, and a stale observation is not failure evidence before the
  governing schedule timestamp has passed. Before that timestamp, absence of a fresh observation must not
  render the workflow row as skipped or failed; after it, failure or skip still requires a concrete run,
  skipped outcome, failed outcome, or missed-run signal reported by GitHub. The stale presentation state
  maps to actions_observation_stale (warning, retryable, refresh CTA), and receipts keep the shared
  wait_state_class?, timeout_class?, and observation timestamps from Plans/Contracts_V0.md. Pinned-workflow
  health badges for scheduled workflows follow the same rule and must not go red on staleness alone.
  Amended 2026-10-09 (DL-162): in the rail the pinned-workflow health badges draw as FinalGUISpec F3-619's glyph and
  word, stale as the stale clock, never a capsule.
gui_related: true
gui_classification_reason: Governs how scheduled-workflow rows and health badges render staleness versus failure.
depends_on: []
unblocks: []
acceptance_criteria:
- No scheduled-workflow row or badge renders failed or skipped from observation absence before the governing timestamp.
- Stale presentation uses actions_observation_stale with a refresh CTA and preserves the Contracts_V0 observation fields.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_scheduled_observation
implementation_surfaces:
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: cozy_shelves_scheduled_observation_consumption
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
- "Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; Polish presentation of the remaining rail panels)"
preserved_exact_tokens:
- actions_observation_stale
- wait_state_class?
- timeout_class?
compatibility_only_notes: []
negative_constraints:
- Observation absence is never synthesized into a failure or skip outcome by the UI.
owner_hints:
- Plans/GitHub_Integration.md
- Plans/Contracts_V0.md
```

### GI-041 - Worktree Prune Command Duality Resolution

```yaml
plan_unit_id: GI-041
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  cmd.git.worktree.request_prune and cmd.git.worktree.prune are two phases of one flow, not competing
  commands. cmd.git.worktree.request_prune is the request form: it is ownership-gated, subject to worktree
  ownership badges, admin override policy, prune protection defaults, and safe-point awareness, and it
  produces a prune request rather than mutating anything. cmd.git.worktree.prune executes an approved prune
  request: it requires the approved request as its subject, carries the destructive confirmation fields
  target_worktree_id, expected_path, expected_branch, confirmation_text, and permission_snapshot_id, routes
  through the shared confirm surface, and honors the disabled states dirty_worktree, untracked_files,
  protected_branch, missing_remote, permission_denied, and operation_in_progress. Direct prune execution
  without an approved request is invalid. Neither command supersedes the other; this states the relationship
  between the GI-019 request form and the FABLE 2026-07-08 Worktree Topology Commands executor without
  editing either source.
gui_related: true
gui_classification_reason: Governs the user-visible prune request and execution actions on Worktrees rows.
depends_on: [GI-019]
unblocks: []
acceptance_criteria:
- request_prune never mutates worktree state; prune executes only an approved request.
- prune carries the five destructive confirmation fields and honors the six disabled states.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: github_integration_drift
reasoning_tier: standard
context_scope: cozy_shelves_worktree_prune_duality
implementation_surfaces:
- Plans/GitHub_Integration.md
- Plans/UI_Command_Catalog.md
- Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: cozy_shelves_worktree_prune_duality
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html (Cozy Shelves concept; source-lineage-only)'
preserved_exact_tokens:
- cmd.git.worktree.request_prune
- cmd.git.worktree.prune
- permission_snapshot_id
compatibility_only_notes: []
negative_constraints:
- Neither prune command is retired or renamed by this unit; the request-then-execute relationship is the only change.
- Destructive execution must not bypass the shared confirm surface or the approved-request precondition.
owner_hints:
- Plans/GitHub_Integration.md
- Plans/UI_Command_Catalog.md
- Plans/WorktreeGitImprovement.md
```

## Existing Project creation intake and emit-only event obligations — GI-042

DL-039 `EMIT-PERSIST-026 = ACCEPT_EMIT_OBLIGATION_ONLY` keeps both exact events
`quarantined_not_admitted`. Their typed payload and command/result joins remain
candidate contracts; they authorize no EventRecord registration, persistence,
admitted-event replay, projection or checkpoint advance. This corrects the earlier
admission claim while preserving the fixed54 holding receipt and validator.

The existing `cmd.project.new_github_repo` normalizes to Project System's
`project_action_request`; PJCT-008 owns registration and terminal Project success.
GI-032 remains the remote-side-effect/durable-receipt boundary. GitHub API account
authorization is distinct from Copilot; GitHub remains optional. The approved owner
intent resolves account, organization/owner, options and target source binding.
No credentials, auth-bearing URLs, absolute local paths or mutable UI field bags
enter the event payload. The former catalog field-list summary is not a second DTO.

The send-only `github.repo.create_requested` payload describes one durably accepted
command intent by
`GitHubIntegration.repository_creation`, after current actor permission, explicit
remote-side-effect approval, GitHub API account authorization, source/FileSafe
preflight and registry-currentness checks, before API mutation. It does not mean
the repository or Project exists. Its candidate EventRecord v2 scope is application
with `project_id=null`, without permission to append that record. The typed payload is
`Plans/github_project_event_payloads.schema.json#/$defs/create_requested`.
Original request digest, operation ID, approved source/repository/Home Server refs,
actor and admission receipt bind later results. `admission_receipt_ref` is the
owner's command-intake receipt, never an Event Authority registration receipt.
Account/Server resolution must be
authenticated by owners, not asserted by producers or Clients.

API creation and local source preparation retain their exact receipts. Only
PJCT-008 owns the `project.github_repo_bound` send-only obligation after atomic
commit/readback. Both
names were already required by one production-intent placement: these are separate
transitions, not two mandatory effects of every dispatch. Denied/cancelled/duplicate
intake emits no new requested event. Later failure preserves historical intake
without fabricating a bound event. Creation replay returns original owner truth
without re-running API/clone/registration or re-emitting either transition.
Neither send-only obligation authorizes persisted EventRecord emission.

Rows 0/1 of `Plans/github_project_event_admission.json` record explicit non-admission;
the retained filename grants no authority. Family/scope metadata, Case L storage and
hold-aware `RP-AUTHORITY-INDEFINITE` 1.0.0 are proposals for any separately authorized
future storage decision, not registered bindings or operative retention assignments.
No new physical family is introduced. Producer, actor/scope, request/result digest
and receipt joins are checked independently of admission. Closed metadata-only
candidate payloads have a 65,536 UTF-8 byte maximum and
`no_secrets`; no alias, legacy extension or migration is admitted. Unowned
thread/run/node/attempt and account envelope identities stay null. Correlation is
the original operation; the transition idempotency key hashes command, event type,
resolved Server, actor and request idempotency key. The separate payload digest
detects changed content under that key.

Every attempted EventRecord append or replay of either event is quarantined,
including valid candidates, duplicate/changed transport IDs and old retained
records. No event identity, operation binding or dedupe key is consumed; no fact is
projected and no existing checkpoint advances. Candidate validation remains separate
and checks exact original request, intake receipt, committed result and readback;
the no-admission denial must not make malformed-payload tests pass vacuously.
Command-result retry still resolves the original approved request and retained
owner receipts under GI-032/PJCT-008 without repeating remote or local effects.
That command behavior is distinct from, and does not enable, persisted-event replay.
Synthetic owner snapshots are not authenticated lookups or durability proof.

Static validation proves candidate joins and the explicit no-admission boundary,
preserving the pre-existing 92 event rows with these two absent. It does not turn
six withdrawn Testing/GitHub memberships into exclusions from the fixed54 holding
cohort. The global denominator stays `UNKNOWN_OPEN`; historical
kernel pins are not rewritten into a seal. Native authentication/receipt resolution,
API/clone/registry adapters, restart persistence, production dispatch and runtime
security evidence remain unimplemented/unproved.

### GI-042 - Existing GitHub creation intake and emit-only transitions

```yaml
plan_unit_id: GI-042
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  The existing GitHub Project-creation command joins approved application-scoped intake to PJCT-008 committed Project binding through the existing Project action family, explicit GitHub API authority and retained receipts; its two typed candidate event obligations remain quarantined_not_admitted under DL-039 and authorize no persisted append or replay.
  PJCT-008 keeps this exact GitHub compatibility handler and original application-scoped operation/event quarantine. Other services use PJCT-010 with FGI-023 and their own results, and never reuse this GitHub command as a generic wrapper. Protected sign-in and publication authority resolve through their existing owners, including PS-146/147.
gui_related: false
gui_classification_reason: Non-visual command, authority, event and replay integration.
depends_on: [GI-032, PJCT-001, PJCT-002]
unblocks: [PJCT-008]
acceptance_criteria:
- Approved intake has no invented Project and proves GitHub API account/actor, permission, remote approval, FileSafe and currentness bindings.
- Both candidates have closed metadata-only payloads and exact owner/scope/receipt joins; proposed retention/storage metadata grants no registered binding.
- Candidate validation rejects malformed/foreign/unauthorized bindings independently of the no-admission guard; valid candidates still cannot append or replay.
- Duplicate, changed-ID and restart inputs quarantine without consuming identity or changing existing checkpoint/projection state; command-result retry remains separately owner-routed.
- No new command, handler, physical family, UI design, native proof, readiness or global audit pass is inferred.
validation_surfaces: [Plans/github_project_event_admission.json, Plans/github_project_event_payloads.schema.json, Plans/github_project_event_fixtures.json, scripts/pm-github-project-integration.py, tests/test_pm_github_project_integration.py]
risk_class: duplicate_remote_effect_or_false_project_creation
reasoning_tier: high
context_scope: existing_github_creation_emit_obligations
implementation_surfaces: [Plans/GitHub_Integration.md, Plans/Project_System.md, Plans/event_family_registry.json]
node_compile_hint: {mode: static_owner_integration_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/GitHub_Integration.md#GI-032
- Plans/Project_System.md#3-actions-commands-and-results
- Plans/Wiring_Matrix.production.json#/entries/catalog.project_new_github_repo
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
negative_constraints: [No Copilot-as-GitHub-API authority., No credentials or content payloads., No provisional Project scope., No replayed effects., No event admission or persisted append/replay authorization., No holding-receipt or validator rewrite., No legacy admission or native/global certification claim.]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-039, ContractName:Plans/Project_System.md#PJCT-008, ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/storage-plan.md#case-l-5-eventrecord-persistence-legacy-normalization-and-dedupe

## Addendum — Managed planning paths at GitHub promotion (2026-12-02)

The rules of this addendum stand in GI-031 now. The admission itself is W-096.

ContractRef: ContractName:Plans/GitHub_Integration.md#GI-031, ContractName:Plans/WorktreeGitImprovement.md#W-096
