# Permissions System (Canonical SSOT)


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Requested/effective account identity contract
- Compatibility-only source vocabulary is noncanonical; live wording uses the owner terminology below.
> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.

## 0. Scope and SSOT status

This document is the **single canonical source of truth** for the Puppet Master permission system — the rules that govern when a tool invocation is allowed, requires user approval, or is denied. All other plan documents MUST reference this document by anchor (e.g., `Plans/Permissions_System.md#PERM-ACTIONS`) rather than restating permission action definitions, precedence rules, granular syntax, or default tables.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md

### SSOT references (DRY)
- Locked decisions: `Plans/Spec_Lock.json`
- Canonical contracts (events/tools/auth): `Plans/Contracts_V0.md`
- DRY + ContractRef rule: `Plans/DRY_Rules.md`
- Canonical terms: `Plans/Glossary.md`
- Deterministic ambiguity handling: `Plans/Decision_Policy.md` + `Plans/auto_decisions.jsonl`
- Tool registry + tool semantics: `Plans/Tools.md`
- FileSafe guards: `Plans/FileSafe.md`
- Run modes: `Plans/Run_Modes.md`
- Persona system: `Plans/Personas.md`
- OpenCode baseline (permissions): `Plans/OpenCode_Deep_Extraction.md` §7C
- GUI specification: `Plans/FinalGUISpec.md`
- CLI-bridged providers: `Plans/CLI_Bridged_Providers.md`

---

## Canonical data-shape reconciliation
### Required data shape

#### Acceptance carry-through
- Add requested_account_id alongside requested_account_policy
- Add requested_account_binding and govern provider_account_id as subordinate provider-native metadata
- Carry requested/effective account identity through runtime, bridged-provider, and permission envelopes
- Move OpenCode session IDs to provider-native correlation fields instead of canonical thread_id
- Define Approval Scope Key across actor/lane/run/account context and reuse it across permissions, HITL, doom-loop, and session approval caching
- Under `## Canonical data-shape reconciliation` -> `### Required data shape`, explicitly place `requested_account_id` alongside `requested_account_policy`.
- Define `requested_account_binding` and keep `provider_account_id` governed only as subordinate provider-native metadata rather than canonical account identity.
- Require requested/effective account identity to survive runtime, bridged-provider, and permission envelopes.
- State that OpenCode session IDs move into provider-native correlation fields instead of canonical `thread_id`.
- Define `approval_scope_key` across actor/lane/run/account context and require reuse across permissions, HITL, doom-loop, and session approval caching.

### P5 permission authority recovery

Permission prompts are no longer session-centric or under-bound: `ask -> deny unless HITL at current tier boundary` is a deprecated tier-era behavior, and the active blocked-overlay flow requires HITL, `/account`, `/lane/run/account`, shared-runtime, actor, lane, run, account, and operational identity scope on approval snapshots and approval caching.

Session-scoped approval logic, permission session cache, reject cascade, and OpenCode SSE/session isolation must resolve through actor/lane-aware boundaries: the explicit `/actor/lane` scope key includes actor, run, lane, account, and package/seam context before approval reuse; for an eligible Assistant Chat session grant, reuse in a new run of that chat compares the chat-session reuse projection of that key, which removes only run (section 6.1), while the key itself stays run-bound. The permission layer must not mix tier-boundary governance with tool-level HITL approval semantics; tier-boundary language is compatibility only, while tool-level approval, HITL approval, and blocked-state approval use the shared approval scope and permission snapshot fields.

Permission resolution and approval carryover/cascade are execution-entity scoped. Lane, package, `/lane/account`, effective-account, and effective account `/identity` facts remain part of the approval snapshot, and blocked cards must explain which effective account/identity would have executed before any `/cascade` or reject-cascade reuse applies.

Runtime artifact permission drill-through preserves `Plans/Runtime_Artifacts_Panel.md`, `/Runtime_Artifacts_Panel.md`, `/schema-family`, attempt-key, envelope family, and deterministic drill-through ownership when a permission prompt points into runtime artifacts.

Runtime state hooks must carry blocked_reason_code?, allowed_action_ids[]?, failure_class?, permission_snapshot_id?, provider_attempt_ref?, blocked_reason_code, allowed_action_ids, failure_class, permission_snapshot_id, and provider_attempt_ref so permission cards and blocked-state records share the same hook vocabulary.

Blocked-state approval actions map from canonical allowed_action_ids[] and allowed_action_ids, while graph approval actions target request_id; consumer surfaces must not split blocked-state authority away from request identity.

Worktree permission policy references `Plans/WorktreeGitImprovement.md`, `/WorktreeGitImprovement.md`, and per-subtask only as lineage; lane pools and parallel toggles must be reconciled before per-subtask worktrees can drive permission scope.

Decision policy integration preserves `Plans/Decision_Policy.md`, `/Decision_Policy.md`, and `/storage/runtime` deterministic policy ownership for executor, storage, and runtime surfaces that consume permission decisions.

Remote side effects and mode override use PS-146 through PS-148: `ask/plan -> deny` task-file mutation, Regular exact-effect approvals, task-scoped YOLO ordinary push/publication and needed repository creation without another human yes, plus the exact human-approved build-grant exception. Retained FileSafe, trust, secrets, capability, target/currentness, receiver/parent and Stop checks remain. No surface may forge human approval or revive an ordinary YOLO publication ask.

Provider-gap disclosure is separate from overrides: provider-gap states honored, skipped, and clamped describe requested/effective provider behavior and must not be collapsed into generic override wording.

Requested/effective permission display may stay compact only when requested == effective and no control was skipped or `/clamped`; if they differ, the permission UI must expand and `/disclose` the reason visibly on the owning surface.

Degraded-trust and projection-health are permission-visible trust inputs. Permission cards, approval surfaces, Orchestrator, Usage, widgets, and provider surfaces consume one degraded-trust / projection-health / concern bridge so stale, degraded, or restricted-trust render states cannot masquerade as fresh authority. Artifact and `/file` routing must support attempt_id and other runtime object ids directly, and read-only, historical, and restricted-trust rendering must be explicit in the permission disclosure.

DRY reference integrity remains permission-visible: `DRY_Rules.md`, DRY_Rules, ContractRef, ContractName, and cross-reference cleanup must stay internally consistent where permission cards link gates, anchors, or contract examples.

Route contracts keep line `/range` under OpenFile, and object-family-specific anchors must justify themselves instead of defaulting every special case into the base route contract.

GATE-003, GATE, owner-doc, and ContractRef syntax defects are hard owner-doc integrity failures, not style preferences, when permission or gate cards expose contract links.

Search permission surfaces distinguish global object search from tab-local filtering; tab-local and tab-local filtering narrow an already selected surface, while global object search crosses surfaces and needs separate permission disclosure.

Route-target and subject-open permissions approve the exact target they display. Permission cards must preserve route-target, subject-open, `/output`, OpenFile, path-based `/file` opens, `line?` / `range?` targeting when path-based, and editor-group realization as separate target facts instead of hiding them behind a generic file-open prompt.

Navigation approvals inherit the same layered target model: the shared target object comes first, specialized open `/navigation` verbs sit above it, and path-open is one specialization rather than the base primitive.

Small permission surfaces keep canonical terms and compact labels. Source Control remains worktree-first, graph badges and inspector chips stay dense, and `/contextual` help links expand to deeper explanations instead of renaming local jargon.

## 1. Definitions and scope
### 1.1 Path normalization invariants

Before any permission match, path comparison, or scope check, paths MUST be normalized in this order:
1. Expand `~` and `$HOME` to the real home-directory path.
2. Resolve an absolute path and eliminate `.` / `..` components.
3. Resolve symlinks with `realpath()`; this is the symlink-root canonicalization step.
4. Match only against the normalized canonical path.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md

Required behavior:
- `realpath()` failure is fail-closed. Broken symlink, permission error, or missing target means deny.
- PM MUST NOT compare against an unresolved path as fallback.
- Unexpanded `~` in a runtime path comparison is always a bug.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md

<a id="DEF-SCOPE"></a>
### 1.2 Tool registry/policy vs Permission rules

The permission system defines when a tool invocation is allowed, requires approval, or is denied. `Plans/Tools.md` defines what tools exist and how dispatch occurs. Tool policy consumes permission rules; permission rules do not depend on tool implementation details.

ContractRef: ContractName:Plans/Tools.md, Primitive:DRYRules

### 1.3 HTE vs DAE applicability

Permission rules apply in both execution strategies. In HTE, Puppet Master is the sole tool dispatcher. In DAE, Puppet Master enforces the resolved permission ceiling through pre-spawn policy injection and post-hoc reconciliation; DAE never creates an execution path that bypasses permission canon.

ContractRef: ContractName:Plans/Run_Modes.md#STRATEGY-HTE, ContractName:Plans/Run_Modes.md#STRATEGY-DAE, ContractName:Plans/Tools.md

Universal invariant: `policy.may_execute_tool()` MUST be applied before every tool dispatch regardless of nesting depth, child-run path, execution strategy, or provider surface. Child, subagent, or crew context is not a bypass.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/orchestrator-subagent-integration.md

### 1.4 Permission-state mutation and hook safety

Any mutable permission state shared across threads or async tasks MUST be protected by an `RwLock` / read-write lock. Unguarded mutation of allowlists, deny rules, session approvals, or cached effective policy state is prohibited.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/storage-plan.md

Hooks that modify tool arguments or effective invocation context MUST trigger a fresh permission evaluation on the modified arguments before dispatch. Hook execution can narrow permissions, but MUST NOT widen them after the original check has already passed. This is the post-hook permission re-check contract.

ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md

### 1.5 Executable capability surfaces and trust posture

Discovery is not execution approval. Any auto-discovered executable surface or executable-config entry must clear the permission system before PM loads or runs it. This is the permission-system-level executable-code gate for MCP servers, custom tools, executable configs, and plugin hooks.

ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md

The following are executable capability surfaces:
- plugin code and hook handlers
- custom tool executables or wrappers
- MCP server binaries or entry commands
- command templates that expand to shell execution
- formatter binaries and other post-write executables

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/FileSafe.md

Trust rules:
- first load or first execution requires explicit user approval on the owning surface
- config presence, package discovery, or catalog availability does not imply execution approval
- arg-touching hooks and other execution-modifying surfaces require signed artifacts, `/signing` evidence, or an explicitly elevated approval posture stronger than read-only plugins
- source or version change invalidates prior approval and requires a new decision

Shared `/network/trust` policy covers proxy mode `system`, `manual`, or `off`; `http_proxy`, `https_proxy`, `no_proxy`; proxy credential source from the OS credential store only; and per-domain/per-surface opt-out rules. Trust policy begins with the OS trust store and may add an app custom CA bundle or per-host CA override with validation and expiry reporting, independent of Unraid metadata.

ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Architecture_Invariants.md

### 1.6 Enterprise host, registry, and cluster policy outcomes

Enterprise `/air-gapped` behavior distinguishes four canonical outcomes instead of collapsing them into generic network failure: `offline_cached`, `network_blocked_by_policy`, `host_unreachable`, and `host_untrusted`. Hosted and `/runtime` surfaces may show read-only cached state with freshness markers when prior evidence exists, but cached state MUST NOT be presented as live authority or execution capability.

Enterprise and `/private` registry policy is resolved through `registry_hosts[]`. Each `registry_hosts` entry inherits the shared `/network/trust` posture, `/proxy` mode, app custom CA bundle, per-host CA override, validation and expiry reporting state, host policy, capability snapshot, and default push target from the owning registry contract.

Kubernetes policy is resolved through `k8s_host_policy`. It defines allowed contexts, clusters, namespaces, and `/verb` entries, including `apply`, `exec`, `port_forward`, and `logs`. Policy-denied but otherwise valid `/registry` or Kubernetes actions map to canonical blocked/`/denied` outcomes such as `network_blocked_by_policy`, `host_unreachable`, or `host_untrusted`; they MUST NOT be reported as generic network failure.

Plugin-added, MCP, custom-tool, and other `/extensibility` surfaces that contact external hosts inherit the same host policy, trust, proxy, and blocked-reason checks before dispatch. They may surface blocked `/cards/actions` through ordered `allowed_action_ids[]`, but they do not get plugin-private network exceptions.

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Plugins_System.md

## 2. Permission actions

<a id="PERM-ACTIONS"></a>

Exactly three permission actions exist. Every tool invocation resolves to exactly one action.

ContractRef: PolicyRule:Decision_Policy.md§2

### 2.1 `allow`

The tool invocation proceeds without user approval. FileSafe guards (`Plans/FileSafe.md`) still apply after permission resolution.

### 2.2 `ask`

The tool invocation is paused pending user approval. The user is presented with the invocation details and MUST choose one of the canonical resolution options: `deny`, `once`, `for session`, or `always` (see §6). If no user is available (headless/Orchestrator run), `ask` maps to `deny` unless a HITL/approval gate is active for the current blocked episode or package/seam decision point and can surface the ordered `allowed_action_ids[]` through the shared approval scope (`Plans/human-in-the-loop.md`).

### 2.3 `deny`

The tool invocation is blocked. The policy engine emits a `tool.denied` event (`Plans/Contracts_V0.md#EventRecord`) and returns an error to the agent. The tool is not executed.

### 2.4 Deterministic precedence across layers

Permission rules are evaluated in a strict layer precedence. The first layer that produces a defined rule for the invocation wins; higher-precedence layers shadow lower layers on a per-rule basis, but they do NOT replace the entire lower ruleset.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Personas.md#PERSONA-INJECTION, PolicyRule:Decision_Policy.md§2

| Priority | Layer | Source | Description |
|---|---|---|---|
| 1 | Mode override | `Plans/Run_Modes.md` | `ask` / `plan` clamp mutating capability; `yolo` applies only where policy allows. |
| 2 | Parent/run ceiling | runtime envelope | Parent execution ceiling and inherited restriction patterns. |
| 3 | Session cache | runtime | Prior explicit approvals scoped to the session. |
| 4 | Persona overrides | `Plans/Personas.md` | Named permission profile for the active Persona. |
| 5 | Project-level | `.puppet-master/permissions.toml` | Actual Project-local rules, subject to PS-144 origin acceptance. |
| 5b | Computer-level | owning Server/Execution Host rule records | Named Computer rules and host/path-bound Always choices. |
| 6 | Everywhere | settings-home writer; read-only user-config projection | User-wide defaults; legacy global normalizes before policy. |
| 7 | Defaults | this document | Hardcoded fallback table. |

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md

Child inheritance rules:
- Child runs inherit both action ceilings and restrictive argument-pattern rules from the parent chain.
- Inheritance is additive-downward and merge-not-replace: a child may narrow authority, but MUST NOT widen or replace away inherited restrictions.
- The permission chain remains Parent Agent -> Parent Session -> Child Session -> Child Agent, then Project/Computer/Everywhere/default layers. Grants compose only by the PS-148 intersection.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Executor_Protocol.md

When multiple rules for the same permission key are simultaneously applicable, the most specific scope wins before falling back to the broader layer order in §2.4. Scope specificity is:

`lane:{lane_id}` > `seam:{seam_id}` > `package:{package_id}` > project > computer > everywhere (legacy global)

Role-scoped account policy overrides use the same precedence chain. A rule may carry `allowed_roles`, `disallowed_roles`, `cooldown_policy_override`, and `switch_threshold_override`; these fields narrow which execution roles may use the account/pool and how cooldown or threshold switching applies, but they do not widen the parent/run permission ceiling.

Scope meanings:
- `package:{package_id}` applies only while execution is inside the identified package. A package scope inherits from the enclosing project scope unless explicitly overridden.
- `seam:{seam_id}` applies only at the named seam boundary, including cross-package transitions and other explicitly modeled boundary crossings.
- `lane:{lane_id}` applies only within the identified execution lane and is the narrowest durable scope in the standard precedence model.

This specificity order applies to session approvals, durable Project/Computer/Everywhere rules and inherited ceilings. Ties retain the §2.4 layer order and §3.1 last-match behavior. PS-144 safety-row resolution does not replace these per-rule semantics.

ContractRef: Plans/FinalGUISpec.md#10.8 Human-in-the-loop approvals, Plans/Tools.md#10.7A Web-operation approval summary rules

Required fields:
- execution_entity_id
- account_id
- permission_scope
- approval_carryover_scope

Canonical terms and values:
- execution_entity_id
- account_id
- permission_scope
- approval_carryover_scope

Labels:
- account

Behavioral rules:
- Permission resolution and approval carryover must be multi-lane and account-aware rather than session-only.

Permission carry-through:
- execution-entity
- effective-account
### 2.4A Requested vs effective permissioned capability state

The UI and runtime must distinguish requested state from effective state whenever permission, policy, platform, or health constraints change what is actually available.

This rule applies to:
- tool availability
- MCP server/tool availability
- browser trust/capability tiers
- project-scoped overrides after project switch
- Persona-selected profiles and overrides
- orchestration-level child inheritance and nested capability ceilings

Display rule:
- when requested and effective state differ, the effective state is what executes
- the UI must disclose the difference and its reason on the owning surface rather than forcing the user to infer it from missing controls or failed calls
- Approval UI shows the actual governing Project/Computer/Everywhere/Persona/session/user/Managed/mode source through the origin word and requested/effective reason. Historical global remains a normalized alias. Actual human, mode and build-grant authority are separately disclosed under PS-107/148.

<a id="PRECEDENCE-LAYERS"></a>

`#PRECEDENCE-LAYERS` is an anchor alias for the canonical precedence contract in §2.4. This subsection owns requested-vs-effective disclosure only; it does not redefine the layer table.

Rule: the same effective result produced by §2.4 is what the UI must show as executable capability.

Terminal-owned shell execution and reveal flows use the same `/requested-vs-effective` permission-model disclosure as every other privileged runtime action. `Plans/Permissions_System.md` owns the permission wording, while Section15 owns the terminal session, reveal, and PTY behavior; permission UI must not imply a terminal action is allowed when the effective permission or capability state is clamped.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md, PolicyRule:Decision_Policy.md§2

---

## 3. Granular rules

<a id="GRANULAR-RULES"></a>

A permission rule MAY be a simple action string (`"allow"`, `"ask"`, `"deny"`) or an object containing pattern-based sub-rules that match against invocation context (e.g., file path for `read`/`edit`, command string for `bash`, URL for `webfetch`).

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, PolicyRule:Decision_Policy.md§2

### 3.1 Wildcard syntax and matching
<a id="WILDCARD-SYNTAX"></a>

Pattern matching uses the following syntax:

| Token | Meaning |
|-------|---------|
| `*` | Matches zero or more characters |
| `?` | Matches exactly one character |

**Special case:** A pattern ending with ` *` (space + wildcard) makes the trailing portion optional. Example: `"git *"` matches both `"git"` and `"git status"`.

Tool-family prefix wildcards are valid for MCP/server-provided tools as well as built-ins. Enabling or disabling `github_*` affects every matched tool from the `github` server family, while more specific rules still win according to the precedence and last-match rules below.

**Ordering:** Within a single ruleset (object syntax), rules are evaluated in definition order; the last matching rule wins. This allows broad patterns followed by narrow exceptions.

**Authored selectors:** A durable rule's selector class and axis come from parsing the accepted rule under its owner edition, never from an originating invocation. A literal entry in the applicable table is `rule.exact`; a selector with an operative wildcard under that table's grammar, such as an action-only `github_*`, is `rule.family`. The class depends on the selector alone, not on context-pattern wildcards, so `bash` with `"git *"` stays exact (PS-113 section 2.3).

```toml
[bash]
"*" = "ask"
"git *" = "allow"
"rm *" = "deny"
```

## Ledger Compile Addendum - pldg-20260624-001-provider-updates

This addendum compiles accepted provider-update ledger atoms into provider permission and secret-custody requirements. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### PS-119 - Provider Secret Custody And Route Permission Boundaries

```yaml
plan_unit_id: PS-119
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Provider route credentials, OAuth/session state, API keys, subscription-backed auth, authorization URLs, local account roots, and provider-native tool access are governed by PM permission custody and secret redaction. Plans, ledgers, logs, runtime artifacts, usage rows, and GUI diagnostics may store credential locators, account/profile refs, redacted setup state, and proof metadata, but never raw secrets. Route permissions must distinguish direct API, CLI runtime, server bridge, subscription-backed, and provider-native tool access.
gui_related: true
gui_classification_reason: Permission prompts, setup diagnostics, and redacted provider state are visible GUI behavior.
depends_on: [CV-294, MA-062]
unblocks: [T-164, RAP-032, F3-400]
acceptance_criteria:
  - Provider credentials are referenced by non-secret locators or profile refs.
  - API keys, OAuth URLs, session tokens, and local account secrets are never persisted in Plans, ledgers, logs, usage rows, or runtime artifacts.
  - Provider-native tool access goes through permission snapshots and redaction profiles.
  - Subscription-backed routes have distinct permission/account states from API-key routes.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: provider_secret_leak
reasoning_tier: high
context_scope: provider_secret_custody
implementation_surfaces: [Plans/Permissions_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/Tools.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: provider_secret_custody_boundaries, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0055
  - pldg-20260624-001-provider-updates:atom-0120
  - pldg-20260624-001-provider-updates:atom-0137
source_atom_ids: [atom-0055, atom-0116, atom-0120, atom-0121, atom-0131, atom-0137, atom-0138]
preserved_exact_tokens: ["Dont put it in the ledger.", "API key", "OAuth", "authorization URL", "credential_locator", "credential_ref", "subscription-backed", "provider-native tools", "redaction_profile", "permission_snapshot_id"]
negative_constraints:
  - Do not store raw provider API keys, OAuth URLs, tokens, account identifiers, or local secrets in Plans, ledgers, logs, artifacts, or diagnostics.
  - Do not treat a subscription-backed route as equivalent to an API-key route for permission custody.
  - Do not bypass permission snapshots for provider-native tools.
owner_hints: [Plans/Permissions_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/Tools.md]
```

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, PolicyRule:Decision_Policy.md§2

**Case sensitivity:**
- path-based matching follows the canonical filesystem semantics of the resolved root after `realpath()`
- a project on a case-sensitive filesystem uses case-sensitive matching even if the host OS can also mount case-insensitive volumes
- a project on a case-insensitive filesystem uses case-insensitive path matching for path-based permission keys
- non-path tokens such as tool names, URL origins, and bash command prefixes remain bytewise case-sensitive unless their owning subsystem defines a narrower rule

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/WorktreeGitImprovement.md

If PM cannot determine a stable canonical root for a path comparison, it fails closed rather than guessing a case mode from the OS or current shell.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Executor_Protocol.md
### 3.2 Home expansion

<a id="HOME-EXPANSION"></a>

The characters `~` and `$HOME` are expanded to the user's home directory **only when they appear at the start of a pattern**. Mid-pattern occurrences are treated as literal characters.

### 3.3 External directory guard

<a id="EXTERNAL-DIR-GUARD"></a>

`external_directory` applies outside the actual admitted working roots: Project/worktree roots or the app chat folder plus Read and change grants. Default remains `ask`, including YOLO. PS-145 permits only FileSafe-on task-needed listed home-folder reads through its explicit exclusions; that exception grants no write root or Project mutation. Turning FileSafe off removes it.

An **external directory allowlist** defines paths that are pre-approved for external access. The allowlist is stored in the permissions config (§9). Paths on the allowlist bypass the `external_directory` guard.

Allowlist entries support wildcard syntax (§3.1). This options-only example uses the default guard action `ask`:

```toml
[guards.external_directory]
allowlist = [
  "~/.cargo/**",
  "/usr/local/include/**",
]
```

### 3.4 Pattern suggestion contract ("always" approval)

<a id="PATTERN-SUGGESTION"></a>

When a user responds `always` to an `ask` prompt (§6.2), the system derives a suggested approval scope from the invocation context and presents the user with scope-bound approval choices instead of silently minting a session-wide allow. Pattern suggestions are still derived from tool-specific context:

- **bash:** The command prefix (first word + space + `*`). Example: invocation `git commit -m "fix"` → pattern `"git *"`.
- **edit/read/glob/grep:** The directory prefix (`<dir>/**`). Example: invocation path `src/auth/login.rs` → pattern `"src/auth/**"`.
- **websearch/webresearch:** Wildcard discovery scope (`*`) or query/task-category scope when the advanced matcher is implemented, because the URL set is not known before discovery. The wildcard is tool-scoped and never grants unrelated network, file, shell, or mutation authority.
- **webfetch/webextract/webcrawl/webmap:** The normalized target origin and scope. Single-target reads and extraction use the concrete URL origin (`https://<domain>/*`); bounded crawl/map rules use the approved root origin plus an explicit crawl-scope discriminator, never a naked wildcard.
- Web approval pre-population is deterministic: `websearch` and `webresearch` pre-populate `*`; `webfetch` and `webextract` pre-populate `https://<actual-host>/*` derived from the URL; `webcrawl` and `webmap` pre-populate `https://<actual-root-host>/*` derived from `root_url`. The `/suggest` value is a user-editable pre-population convenience, not a lock.

The suggested pattern is displayed and editable before the person explicitly chooses This project, This computer or Everywhere; no scope is preselected and paths never offer Everywhere. Approval binds approval_scope_key plus its real owner identity: the existing Orchestrator blocked episode, or PS-145 app thread/tool/request/target. A suggested pattern is not a FileSafe approved-command entry and never grants a whole command prefix outside that guard.

### 3.4A Web-operation permission-key derivation
For canonical permission-key derivation, web operations use normalized suffixes rather than raw user-entered URLs:

- `webextract:{domain}` — extraction from a specific domain
- `webresearch:{query_category}` — research grouped by query category, where `query_category ∈ {general, code, docs, news}`
- `webcrawl:{domain}` — bounded crawl authority for a specific domain
- `webmap:{domain}` — site-structure mapping authority for a specific domain

Default web-operation posture remains `ask` where network web tools are enabled: `webextract`, `webresearch`, `webcrawl`, and `webmap` are explicit permission keys alongside `webfetch` and `websearch`. Extract/crawl/map approvals use granular URL/domain pattern rules; search/research may use query/task pattern rules only when the advanced matcher is implemented. Crawl/map fan-out must be visible in permission cards and audit payloads rather than hidden behind generic `webfetch`.

For any URL-derived web key, the runtime MUST extract the host, normalize it to the registrable domain, and use that canonical domain in the derived key. Example: `docs.example.com` normalizes to `example.com`.

Before any URL-derived web operation dispatches, the WebOperation permission check consumes the effective WebEgressPolicy: redirect policy, timeout/abort policy, proxy/trust policy, DNS-rebind check, SSRF/private-host/localhost policy, robots policy, crawl fanout/depth caps, cache/no-secret policy, and redaction profile. Private hosts, link-local IPs, localhost, file URLs, internal metadata endpoints, and DNS rebinding outcomes deny by default unless an explicit configured-provider endpoint or user-approved private-host policy applies. Robots denial, fanout cap, depth cap, cache bypass, and redaction-before-display outcomes are recorded as permission/audit evidence and surfaced in operation, denied, partial, approval, session, or batch cards.

WebOperation permission decisions are standalone receipts as well as nested operation metadata: each receipt preserves `permission_snapshot_id`, `decision`, `invocation_source`, optional `agent_reason`, and `tool_use_id` or `invocation_ref` so approval, denial, resumed, and headless-denied cards can explain whether the operation came from slash, palette, natural language, agent initiative, Goal Runtime, PRD Builder, Planning Wizard, or subagent work.

Wildcard matching for preset and policy authoring MAY use `web*:*` to represent all web-operation permission keys as a family. This wildcard is valid for preset definitions and other broad-scope policy surfaces but does not change the requirement that concrete approvals resolve to normalized derived keys.

ContractRef: ContractName:Plans/FinalGUISpec.md#15.7 Permission approval card widget

Approval-card summary rules:
- `websearch summary shows tool name + query preview`
- `webfetch/webextract summary shows tool name + target host/URL`
- `webresearch summary shows tool name + task summary + estimated source count when available`
- `webcrawl/webmap summary shows tool name + root URL + page/depth caps`

Session-approval rules:
- `Approving webcrawl For Session auto-approves crawl/map/extract/fetch for the same host pattern and same tool-key semantics`
- `Approving webresearch For Session does NOT create broad allow for unrelated tools`
- `MVP uses wildcard session approval for search/research; advanced query-pattern support is future only`
- `webfetch` format requests for `screenshot` or `pdf` require `session_granted` tier approval because they invoke browser-runtime capture beyond the default text fetch path.
- Browser-session permission tiers use canonical storage values `always_allowed`, `session_granted`, and `explicit_confirmation`; UI/source aliases `always-allowed`, `session-granted`, and `explicit-confirmation` are lineage labels only and do not revive the retired preview/browser `trust-tier` matrix or replace requested/effective capability disclosure.
- Browser implementation-readiness permissions stay anchored to SSOT ownership: `/design-decision` and `/UI` readiness checklists must cover permission posture, session model, agent contract, watchability, DevTools, artifact capture, persistence, lifecycle, packaging, platform guarantees, command routing, and acceptance criteria without making Permissions_System the owner for non-permission browser details.
- Legacy `auth_session` capture/share/clipboard permission text is retired. Protected `AuthBrowserSession` is structurally ineligible for screenshot, PDF, recording, DOM/PageRepresentation, console, network, storage/profile import or export, generic share, agent/tool access, and programmatic clipboard paths. Only the foreground human may interact with the allowed domain-scoped page; exterior consumers receive redacted lifecycle or denial metadata only.
- Query/task-granular and host-bound allow rules may become advanced-editor refinements later, but they must not block the base approval flow.
- `Once` shows "Approve only this invocation" and approves only the current web invocation.
- `For Session` for `websearch` and `webresearch` shows "Approve this tool for the rest of the current session" with suggested pattern `*`; this wildcard-only, tool-wide session behavior is tool-scoped and does not permit unrelated file/shell/network mutation tools.
- `For Session` for `webfetch` and `webextract` shows "Approve this host/site for the rest of the current session" and approves the normalized host/domain, while `webcrawl` and `webmap` approve the normalized root host/domain; the user-facing pattern suggestion uses host-scoped forms such as `https://host.example/*` or `https://docs.example.com/*`. For example, approving `webcrawl` For Session on `https://docs.example.com/start` approves later crawl/map/extract/fetch calls only when they match the same allowed host pattern and same tool-key semantics.
- The `/crawl/map/fetch` follow-on family shares the same normalized host/site matching rule when a `webcrawl` session approval grants follow-on read operations.
- Session web coverage verifies two real records independently (PS-113 section 2.4): the live session entry resolves back to its original granting admission and the person-approved declaration, which stay bound to their issuance map, and each follow-on carries only its own pre-dispatch admission with its own full key, target, tool, class and derived axis. Coverage compares the current context with the grant and tests the follow-on's actual effect against the declaration; it never projects two dissimilar tool keys to equality. Batch coverage, and a crawl declaration's covered reads, also require an affirmative owner classification of the full current effect, ordered browser actions included, as a host-scoped read. A non-read or unclassified effect is refused that coverage and goes through its normal authority checks, and the browser action tier stays an independent dispatch requirement.
- Always shows Create durable permission rule, lets the person explicitly choose This project/This computer/Everywhere without preselection and uses the selected canonical owner. No-project hides Project; paths never offer Everywhere; YOLO never creates Always.
- `Deny` shows "Reject this invocation" and invokes the `reject-all-pending` cascade: reject this invocation and reject any other pending asks in the same approval batch/session that share the same approval ask.

The approval summaries are rendered by `Plans/FinalGUISpec.md#15.7 Permission approval card widget` and the actual consumer sections that display the summaries.

Rules:
- URL-derived web keys normalize to registrable domain
## 4. Special guards

<a id="SPECIAL-GUARDS"></a>

Special guards are synthetic permission keys that are not tied to a specific tool but to a behavioral condition. They are evaluated in addition to tool-specific permissions.

ContractRef: PolicyRule:Decision_Policy.md§2

### 4.1 `doom_loop`

<a id="GUARD-DOOM-LOOP"></a>

**Trigger:** The same tool is called with identical input three consecutive times within a single run or session.

**Default action:** `ask`.

**Behavior:** When triggered, the policy engine pauses execution (or denies in headless mode) and surfaces a warning: "Tool `{name}` called 3× with identical input — possible loop." The user may approve (continue via `once`, `for session`, or `always`), deny this call, or abort the run.

**Configurable:** The repeat threshold (default 3) and the action (`allow`, `ask`, `deny`) are configurable via the `doom_loop` permission key.

### 4.2 `external_directory`

<a id="GUARD-EXTERNAL-DIR"></a>

**Trigger:** A tool invocation references a path outside its actual admitted working roots, with only the explicit PS-145 FileSafe-on listed home-read exception.

**Default action:** `ask`.

**Behavior:** The policy engine checks the path against the external directory allowlist (§3.3). If the path matches an allowlist entry, the guard is bypassed. Otherwise, the configured action applies.

**Configurable:** The action (`allow`, `ask`, `deny`) and the allowlist are configurable via the `external_directory` permission key and its `allowlist` sub-key.

### 4.3 `external_publish_side_effect`

**Trigger:** A run attempts a remote side effect that changes DockerHub publication state or managed Unraid template-repo remote state.

Covered operations:
- DockerHub repository creation
- DockerHub image push when initiated by an agent/autonomous flow rather than a direct user click
- creation of a managed remote template repository
- remote push of the managed Unraid template repository

**Default action:** `ask`

**Behavior:** Evaluate each exact effect through PS-146/147/148. Regular asks when that effect lacks authority; task-scoped YOLO ordinary publication/needed repository creation and exact approved build-grant operations proceed without another publication yes. Target, privacy, capability/auth, FileSafe, trust, currentness and reconciliation remain. A direct user click approves only its named effect; follow-on effects are separately evaluated in order and record actual human/mode/grant authority.

**Failure presentation:** When blocked or rejected, the runtime MUST surface an error object that identifies the blocked remote step, the guard name, and the exact recovery actions available from the current surface. Docker Manager and orchestrator surfaces MUST show the blocking reason inline; autonomous/chat-driven flows MUST also surface the block in chat/evidence output.

---

## 5. Tool permission keys


This section defines the canonical contract for tool permission keys.

ContractRef: Plans/FinalGUISpec.md#15.7 Permission approval card widget

Core rules:
- This section owns tool permission-key taxonomy and preset vocabulary.
- Approval-card summaries and session-approval behavior are owned by `## 6. Ask flow semantics`.
- The durable approval path owns permanent permission reuse. A `for session` grant lasts for the current session (every run of an Assistant Chat session, otherwise the run it was granted in; section 6.1), while an `always` grant is the only approval shape that can be reused permanently and must remain inspectable through the permission/audit surfaces.

Labels and values:
- tool permission keys

Permission rules:
- deny
- once
- for session
- always
- question default `allow` only when HITL is available
- read_only
- plan
- websearch
- webfetch
- webextract
- webresearch
- webcrawl
- webmap
- blocked_reason_code
- allowed_action_ids[]
- status: "unavailable"

Rules:
- summary-template and session-approval details are defined in `## 6. Ask flow semantics`

## 6. Ask flow semantics

This section defines the canonical contract for this surface.

ContractRef: Plans/FinalGUISpec.md#15.7 Permission approval card widget

Core rules:
- Web tool permission keys, approval-card summary templates, session-approval semantics, and their exact approval-card cross-reference target remain canonical in Permissions_System and must not be re-invented from thin tool descriptions or stale Ask UI links.
- TODO tool behavior is locked so todowrite and todoread use the normalized TODO schema, todowrite is not blanket auto-denied in ask/plan mode, and Deep Plan edits must resync the TODO projection before execution.
- Plan-mode permission behavior removes web tools from any blanket deny: read-only web tools remain ask-gated and are not `blanket-denied` as a family.
- Batch webfetch canon includes exact batch inputs, concurrency limits, shared-host permission flow, and the locked batch timeout formula.
- Permission canon must preserve the four-tier approval ladder, question default allow only when HITL is available, keep the six web tools independently visible and ask-gated in plan presets, allow strict read_only/no-network presets to deny them, and carry the blocked/unavailable payload fields through to permission-card consumers.
- Permission preset resolution is mode-dependent across skill, lsp, question, TODO, and web tools: Plan mode may allow information-gathering rows while denying state mutation, and read_only/no-network presets may still deny networked web rows explicitly.
- Preset breadth includes skill plus `/lsp/question/todo/web` carry-through; concrete permission keys remain `skill`, `lsp`, `question`, `todowrite`, `todoread`, and the six web operation keys.

### 6.1 Approval UX, recovery, and audit visibility

The approval UI preserves deny, once, for session and always. Once authorizes one invocation; for session is ephemeral under approval_scope_key. A For session approval lasts for the current session: in Assistant Chat that is every run of that chat session, until the session ends or the app restarts (`Plans/assistant-chat-design.md`); outside chat, the session is the run it was granted in. Only run leaves, and only in the chat-session reuse projection: the exact blocked-episode approval_scope_key with only run removed, used solely to decide whether an eligible grant (an Assistant Chat grant at approval_scope_level = session) covers a new run of the same chat, until that chat session ends or the app restarts. Thread, actor, lane, package/seam, project, account and mode stay in it, so an account or mode change, or a parallel lane, still gets no carryover. The full run-bound approval_scope_key stays the blocked-episode, audit and reject-cascade key (AC-PM07), every other comparison stays exact on it, and the drift rule and execution-time revalidation still apply, so drift in any other member invalidates reuse. Each new run's permission snapshot still freezes at run start (PS-097) and records these grants with source `session`; session-wide approval stays distinct from blocked-episode approval. Always is the durable person-choice path through the canonical Project/Computer/Everywhere rule owner with explicit, non-preselected place and pattern; paths never offer Everywhere and no-project hides This project. It never arises from YOLO, a message or a build grant. PS-144 owns origin acceptance/copy and durable rule creation; PS-145 owns app request identity; PS-148 distinguishes actual human, mode and grant authority. FileSafe exact approved-command lists are separate owner records, not implicit side effects of generic permission approval. The chat-session reuse projection is the verified projection of PS-113 section 3.3: resolve the original and fresh source joins under their authenticated editions, verify both and reserialize each full key before removing exactly `r`; it is comparison-only, never on disk, and absent for a runless source, once, durable matching, audit, pending-ask recovery and reject cascade. Declared web session coverage follows PS-113 section 2.4 instead of ordinary equality.

Blocked-action recovery MUST be direct rather than a passive error string for permission policy, FileSafe, unavailable MCP, unavailable providers or services, and headless ask denial. The blocked payload carries `blocked_reason_code` plus ordered `allowed_action_ids[]`; UI surfaces render only those canonical actions, mapping permission blocks to approval or permission settings, FileSafe blocks to approval or FileSafe settings, unavailable MCP to integration authentication or configuration surfaces, unavailable providers to switch provider or `/model` or open Authentication or `/Health`, and headless ask denial to a message that interactive approval was unavailable plus the user action that can resume execution.

Permission prompts, denials, approvals, and blocked outcomes MUST write the same operational evidence to the audit stream and expose it in two complementary user-facing places: concise, collapsible in-thread transparency and a dedicated log/audit inspector for richer search, filtering, drill-down, and on-demand payload reads. Chat transparency must not be the only place to inspect operational history, and the dedicated inspector must not replace lightweight thread transparency. Amended 2026-10-31 (DL-270): the dedicated log/audit inspector is the log and audit inspector of F3-148, and a row will open the record inspector (F3-666) once its own production wiring row lands; pm inspect, pm tail and pm export read the same permission and audit records. On-demand payload reads resolve a payload reference through the payload store (SP-337) under the same redaction profile.

`question`, `todowrite`, `todoread`, and user-facing `task` behavior stays in the tool and child-run owner contracts. The permission layer owns their allow/ask/deny posture, inherited ceilings, blocked/unavailable payloads, and audit visibility; it does not redefine their schemas locally. `todo-tool` availability for delegated task/subagent defaults resolves through the `todowrite` and `todoread` permission posture.

Fields:
- todowrite
- todoread
- todowrite can create, reorder, update statuses/notes
- todoread returns current normalized list for active thread/run
- Remove `todowrite` from blanket `ask/plan` mode auto-deny
- editing Deep Plan markdown (the rich artifact) MUST update the normalized TODO projection BEFORE execution begins
ContractRef: ContractName:Plans/assistant-chat-design.md#8.1 Canonical planning model, ContractName:Plans/storage-plan.md#4.3 Plan and TODO state, ContractName:Plans/Contracts_V0.md#1.1 Assistant worktree seglog events

Permission rules:
- deny
- once
- for session
- always
- blocked_reason_code
- allowed_action_ids[]
- status: "unavailable"
- single confirmation prompt showing all unique domains in the batch
- For Session grants all listed domains for that session

Rules:
- websearch summary shows tool name + query preview
- webfetch/webextract summary shows tool name + target host/URL
- webresearch summary shows tool name + task summary + estimated source count when available
- webcrawl/webmap summary shows tool name + root URL + page/depth caps
- Approving webcrawl For Session auto-approves crawl/map/extract/fetch for the same host pattern
- Approving webresearch For Session does NOT create broad allow for unrelated tools
- MVP uses wildcard session approval for search/research; advanced query-pattern support is future only
- `urls: string[]` (required; min 1, max 50)
- `concurrency?: number` (default 3; max 10
- `continue_on_error?: boolean` (default true
- "For Session" grants all listed domains for that session
- Batch-level timeout is LOCKED as `individual_timeout × min(url_count, 5)`, cap 600s (10 min)
- question default `allow` only when HITL is available
- read_only
- plan
- websearch
- webfetch
- webextract
- webresearch
- webcrawl
- webmap

ContractRef: Plans/human-in-the-loop.md#Shared approval-ladder alignment (2026-04-04)

Required fields:
- approval_scope_key
- blocked_sequence
- execution_entity_id
- lane_id
- package_id
- account_id

Canonical terms and values:
- approval_scope_key
- blocked_sequence

Labels:
- Deny
- Once
- For session
- Always

Behavioral rules:
- Approval scope must not silently become same-session if lanes are parallel.
- Chat blocked action buttons derive from ordered `allowed_action_ids[]`.
- Session-wide approval policy must remain distinct from blocked-episode approval.
- Permission-blocked recovery surfaces expose `deny`, `approve_once`, `approve_for_session`, `approve_always`, and `open_permissions` as applicable, corresponding to approve once/for session/always/open permissions in user-facing copy.
- FileSafe-blocked recovery surfaces expose `approve_once`, `filesafe_add_rule`, and `open_filesafe_settings` as applicable, corresponding to approve once/add rule/open FileSafe settings in user-facing copy.

Permission carry-through:
- lane/package/account scope
- `approval_scope_key`
- ordered `allowed_action_ids[]`
## 7. Deterministic defaults

This section defines the canonical contract for this surface.

Plan mode and the Read-only preset are distinct permission concepts. Plan mode must not be treated as `deny-all-except-read`; it may allow information-gathering tools such as read/search/question/web operations and external-read web work while still denying project mutation. Read-only remains the narrower preset when the desired outcome is inspection without network or mutation authority.

Read-only may explicitly set `websearch`, `webresearch`, `webfetch`, `webextract`, `webcrawl`, and `webmap` to `deny` for a strict offline/no-network preset. Entering `plan` mode must not auto-deny those web operations as a family, and `read_only` and `plan` must not be treated as synonyms. Permission settings surfaces render the web tool rows individually, and granular editor help includes host/domain pattern examples such as `https://docs.rs/*` and `https://developer.mozilla.org/*`. Session-approval help explains that search/research may use `*` wildcard scope, while extract/crawl/map/read use host-scoped patterns such as `/crawl/map/read` for the approved host. Provider-specific settings explain that API keys are required for Exa, Tavily, and Firecrawl where configured, not needed for DuckDuckGo fallback, and that provider ordering changes fallback behavior.

Automation-first is the baseline permission posture for non-interactive execution. Compatibility defaults such as HTE-by-default, visible-first local runs, `regular`, `/HTE`, and `visual_mode = auto` must not silently prefer visible runs or mandatory approvals when the effective policy supports automation-first execution; mandatory approval flows remain explicit exceptions surfaced through blocked payloads and allowed_action_ids[].

Owner-level gate wording must stay deterministic. Phrases such as `Execution contract (recommended)`, `targeted for future enforcement`, or other non-deterministic gate language are compatibility notes only and do not weaken required owner-doc enforcement once a permission gate owns the rule.

Permission rules:
- deny
- once
- for session
- always
- blocked_reason_code
- allowed_action_ids[]
- status: "unavailable"

Rules:
- question default `allow` only when HITL is available
- read_only
- plan
- websearch
- webfetch
- webextract
- webresearch
- webcrawl
- webmap

## 8. Resolution algorithm

### 8.0 Composition with precedence layers

The resolution algorithm composes the strict layer precedence from §2.4 with the dispatch checks in this section. The flow is:
1. Build the exact application/Project scope, thread/run/Computer/Host/Environment/roots, tool/final arguments, target, mode, parent/receiver ceiling, Persona, session, Project/Computer/Everywhere rules and capability snapshot.
2. Apply the mode layer from §2.4 as the first permission candidate: `ask` and `plan` clamp mutating tools to `deny`; `yolo` clamps tool permissions to `allow` where provider/runtime policy permits. Later non-bypassable guards and capability checks may still return blocked/denied outcomes, but they do not rewrite the recorded mode-layer decision.
3. Resolve the effective rule for each permission key through §2.4 layer order plus scope specificity, with inherited parent/run ceilings, role-scoped account policy, and session-cache approvals narrowing authority but never widening it.
4. Apply PS-146 publication/Y1 or PS-147 exact build authority once, then intersect all PS-148 retained guards/capability checks: full command/root/FileSafe, source/executable trust, network/provider disclosure, auth, target/currentness, resource ownership, storage writer and Stop/revocation. Ordinary publication has no second human yes in YOLO.
5. Persist requested/effective permission evidence, including `requested_permission_state`, `effective_permission_state`, `downgrade_reason`, `approval_scope_key`, `permission_snapshot_id?`, `blocked_reason_code`, and ordered `allowed_action_ids[]` when applicable.
6. If an approved hook mutates arguments or execution context, re-run §2.4 rule resolution and all applicable guards on the modified invocation before dispatch.
7. Dispatch only when the final effective decision is `allow` and all guards pass; `ask`, `deny`, blocked, unavailable, or capability-failed outcomes emit audit evidence and do not call the underlying tool.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md

### 8.1 Banned-command full-string check

Banned-command evaluation MUST scan the full command string, not just the first token. The scan includes shell metacharacters and substitution forms such as `;`, `&&`, `||`, `|`, `$()`, and backticks.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Tools.md

A command that passes a first-token allowlist but contains a banned destructive sequence in its arguments is still denied. First-token-only checking is prohibited.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md

### 8.2 Hook re-check and execution-path invariance

Resolution happens before dispatch and again after any arg-touching hook mutation. The dispatch layer MUST NOT call the underlying tool implementation until both checks pass on the final argument set.

ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md

Required order:
1. Normalize request context and candidate paths.
2. Evaluate `policy.may_execute_tool()` on the original invocation.
3. Run arg-touching hooks, if any.
4. Re-run permission checks on the modified invocation.
5. Dispatch only if the re-check passes.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md

### 8.3 Shell environment isolation routing

Environment isolation for shell/session processes is jointly owned by `Plans/orchestrator-subagent-integration.md` and `Plans/Tools.md`. The permission layer consumes that invariant when evaluating agent/crew execution context, but does not define shell lifecycle behavior itself.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Tools.md

Cleanup-sensitive approval and retention checks are permission-visible. If active-run ownership, unresolved blocked recovery, required safe-point restore, unresolved conflict inspection, or newer lineage dependency still exists, the target remains `retained`, `suspect`, or `restoring`, not cleanup_eligible; approval cards must not offer destructive cleanup as if age alone made it safe.

## 9. Persistence and storage

<a id="PERSISTENCE"></a>

Permission configuration has Everywhere, Computer, Project and Persona owner homes plus the ephemeral session layer. PS-144 defines sole writers, read-only mirrors, origin metadata and atomic revision admission; runtime effective config is a projection.

ContractRef: PolicyRule:Decision_Policy.md§2, ContractName:Plans/Personas.md#STORAGE-LAYOUT

| Layer | Location | Format | Lifetime |
|-------|----------|--------|----------|
| **Everywhere** | Settings-home writer; read-only `~/.config/puppet-master/permissions.toml` projection | Owner rule record / TOML compatibility | Until explicit edit/revoke |
| **Computer** | Owning Server/Execution Host app rule family, tagged Computer key | Owner rule record | Until explicit edit/revoke |
| **Project** | `<project_root>/.puppet-master/permissions.toml` | TOML | Until explicit edit/revoke |
| **Persona** | Existing library profiles at `~/.config/puppet-master/permission-profiles/<profile_id>.toml` and declared whole Project versions | Owner profile record / TOML | Until explicit edit/revoke |
| **Session** | In-memory approval cache under exact scope key | Runtime | Current run/session; cleared on restart |

Durable approvals use `cmd.permissions.create_project_rule`, `cmd.permissions.create_computer_rule` or the existing `cmd.permissions.create_global_rule` spelling normalized to Everywhere. The person selects the exact level/key and pattern; paths never go Everywhere. Persist rule_id, tool_pattern, action, scope_key, created_at, created_by_thread_id and issuer/origin/version/acceptance/revision metadata at the sole owner under CAS. rule_id remains the stable revoke/update key. rule_id is an RFC 9562 UUID in its lowercase hyphenated form (`^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`): a create request carries a newly generated one or null, in which case the owner generates it (this applies to `cmd.permissions.create_project_rule` and the global spelling, whose request is `Plans/automation_authority_contracts.schema.json#/$defs/permission_rule_command_request_v2`); `cmd.permissions.create_computer_rule` is wired to `computer_rule_create_request` (the `computer_rule_request` shape), which has no `rule_id` field, so for a computer rule the owner always generates the rule_id and returns it in `computer_rule_create_result.rule_id`; the owner refuses a create whose rule_id already names a rule it holds, live or revoked; rule_id is never derived from tool_pattern, scope or level, never changes for the life of the rule, and is never reused after revoke or delete. The UUID form binds creates only: a rule created before it keeps its original rule_id (for example `rule-a`) as its stable key, the owner never rewrites that key to a UUID, and `cmd.permissions.update_rule`, `reorder_rule`, `delete_rule` and `revoke` accept any existing rule_id of 1 to 256 characters unchanged (`permission_rule_command_request_v2`; a `created` result always carries the UUID). User-config and simpler TOML views are projections, never second writers. PS-144 owns selected-rule/profile copy contributions and destination revalidation. A new durable rule's scope_key serializes under PS-113 sections 1.3 and 3.1: `k to f sh` plus only the selected level's scope restrictions, with creation actor, level, rule_id, audit, CAS revision, issuer and origin kept outside the key. Revoke by approval_scope_key resolves the exact stored scope_key inside one bound owner scope and revision, makes no change on zero matches, reports ambiguity and requires the explicit rule_id route on more than one live match, and carries the one resolved rule_id with its original revision and hash into the existing closed write request, as PS-113 section 1.3 says.

### 9.1 TOML format

Each block below is a separate TOML example. Simple per-tool permissions use scalar actions:

```toml
[tools]
read = "allow"
edit = "ask"
bash = "ask"
webfetch = "allow"
```

Granular per-tool rules use tables:

```toml
[tools.bash]
"*" = "ask"
"git *" = "allow"
"npm *" = "allow"
"rm *" = "deny"

[tools.read]
"*" = "allow"
"*.env" = "deny"
"*.env.*" = "deny"
"*.env.example" = "allow"
```

Special guard actions without options:

```toml
[guards]
doom_loop = "ask"
external_directory = "ask"
external_publish_side_effect = "ask"
```

Special guard options using the default `ask` action for both guards:

```toml
[guards.external_directory]
allowlist = [
  "~/.cargo/**",
  "/usr/local/include/**",
]

[guards.doom_loop]
threshold = 3
```

Every load, including restart, authenticates the owner source and parses it with the parser registered for that owner grammar and edition, directly from the current source, never from a stored selector or companion (PS-113 section 2.3, Durable selector). A live edit invalidates every cached match taken from the earlier revision. An unmappable legacy rule falls back conservatively: an allow or ask needs a fresh visible ask for every possible match, and a deny keeps denying across its broadest plausible match set, or throughout the coverage when it cannot be bounded. For every existing live rule the match set, effective decision, order, scope, rule_id and key stay the same before and after reload under unchanged authority. Guards keep their own grammar.

### 9.2 Config key in redb

The resolved permission set for the active session (merged from all layers) is also persisted to redb as part of `config:v1` under the key `tool_permissions` for compatibility with the existing config schema defined in `Plans/Tools.md` §10.1 (chapter `Implementation plan: permissions (spec for implementers)`, subsection `10.1 Config schema`; Tools.md numbers `## 10.` twice, so the heading name decides, per its Section 10 Numbering Supersession). The TOML files are the durable source of truth; the redb key is a projection.

ContractRef: ContractName:Plans/Tools.md

---

## 10. GUI requirements
### 10.10 Effective-state disclosure requirements

Permission disclosure must align with the shared requested/effective state model and the shared projection-state vocabulary.

Disclosures must separate:
- inherited / overridden
- requested
- effective
- honored / skipped / clamped
- `projection_freshness`
- `projection_health`

ContractRef: ContractName:Plans/Decision_Policy.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md

Rules:
- stale or degraded projections do not become authoritative just because they are visible in the UI
- mutating actions must revalidate or gate when permission-relevant projections are stale, degraded, or unavailable
- blocked/recovery action visibility must use `allowed_action_ids[]` and blocked-episode identity rather than legacy request-era fields

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/human-in-the-loop.md, ContractName:Plans/FinalGUISpec.md

### 10.10A Debug Automation Profile disclosure

When a Debug Automation Profile is requested or active, the UI must disclose both requested and effective state.

Required disclosure fields are:
- `investigation_id`
- grant origin (`front_door_approval`, `revalidated_after_resume`, or `not_granted`)
- scope summary (project/worktree, target kind, bound runtime identities)
- requested capability groups
- effective capability groups
- degraded or blocked capability groups with explicit reason codes
- expiry / revocation state

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

Surface rules:
- the active Debug thread header shows whether the profile is active, degraded, or blocked
- detailed inspectors and the Permissions surface show requested/effective capability groups and the layer that clamped or denied them
- recovery banners must disclose when a resumed investigation lost prior grants and now requires revalidation
- high-risk actions that remain outside the profile must continue to surface explicit confirmation UI instead of being described as silently covered by the profile

ContractRef: ContractName:Plans/human-in-the-loop.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/assistant-chat-design.md

### 10.10B Debug profile target binding and reason codes

The Debug Automation Profile is run-scoped. It is not a new global `/static` permission profile family and must not be appended to the existing global, project, Persona, or default profile layers as durable static policy. Permission disclosure records whether the active run received the profile through front-door approval, resume revalidation, or no grant, and the profile expires with the investigation/run scope unless a separate durable permission rule is explicitly approved.

Debug Investigation Context headers include `stop_reason_code`, `attention_required_reason_code`, `blocked_reason_code`, and `budget_kind` whenever the relevant state exists. Target binding is deterministic: PM auto-selects exactly one highest-precedence target when a single winner exists, reuses the thread-linked target when that is the deterministic tie-breaker, or enters `attention_required` with `attention_required_reason_code = target_selection_required` when multiple same-tier candidates remain. PM must not guess a target under the Debug Automation Profile. Automated debug resolution requires `verification_strength=strong`; weaker or missing verification remains `attention_required`, `failed`, or `failed_cleanup` according to the investigation state.

Implementation-era numeric defaults may be tuned during `/prototyping`, but optional future enhancements remain non-blocking follow-ons unless promoted through the normal planning process. For remote MVP coverage, any Debug profile section that touches dev sessions, terminal `/output` surfaces, tool permissions, or remote execution must show requested/effective capability differences rather than implying broad remote authority.

### 10.1 Dedicated Permissions tab

A **Permissions** tab in Settings MUST provide the following sections as collapsible cards.

### 10.2 Global defaults + per-tool overrides

A two-section layout:

1. **Global wildcard default:** A single dropdown (`Allow` | `Ask` | `Deny`) that sets the fallback action for any tool without an explicit rule. Default: `Ask`.
2. **Per-tool overrides:** A table listing all known tools (built-in canonical names from §5 + MCP-discovered tools). Each row: tool name, category badge, permission dropdown (`Allow` | `Ask` | `Deny`), and an expand chevron for granular rules.

Permission origin is inline. Each effective permission row shows the Computer or Project name, or Everywhere, opening Details with requested/effective values and the narrowing reason (PS-144, DL-283). `/inheritance/fallback` remains an internal provenance path, never visible inherit/override wording.

### 10.3 Granular rule editor

When a tool row is expanded (§10.2), the granular rule editor appears:

- An ordered list of `{pattern, action}` entries.
- "Add rule" button appends a new row with empty pattern and `Ask` default.
- Drag handles for reordering (last-match-wins, so order matters).
- Delete button per row.
- Pattern input supports wildcard syntax (§3.1); inline help tooltip shows `*` and `?` semantics.

### 10.4 Presets

This section defines the canonical contract for this surface.

Core rules:
- Permission canon must preserve the four-tier approval ladder, question default allow only when HITL is available, keep the six web tools independently visible and ask-gated in plan presets, allow strict read_only/no-network presets to deny them, and carry the blocked/unavailable payload fields through to permission-card consumers.

Permission rules:
- deny
- once
- for session
- always
- blocked_reason_code
- allowed_action_ids[]
- status: "unavailable"

Rules:
- question default `allow` only when HITL is available
- read_only
- plan
- websearch
- webfetch
- webextract
- webresearch
- webcrawl
- webmap
- Read-only preset reconciliation: allow `read` plus `/grep/glob/list/codesearch/chatsearch/logsearch/skill/lsp(ro)`, where `lsp(ro)` means read-only LSP operations only, plus `/question/todoread/todowrite/capabilities.get`; ask `webfetch` plus `/websearch/logread/task`; deny `edit` plus `/bash/repo.import/media.generate`.
- Full preset reconciliation: allow the read/search/skill/lsp/question/todo family; ask `edit`, `bash`, `repo.import`, `media.generate`, `webfetch`, `websearch`, `logread`, and `task`. Preset tables and mode-override text must agree so plan-mode wording does not imply blanket denial of tools expected during planning/research.
### 10.5 External directory allowlist manager

A dedicated card for managing the external directory allowlist (§3.3):

- Scrollable list of allowlisted paths with wildcard support.
- "Add path" button with a text input + optional native directory picker.
- Per-row delete button.
- Home expansion display: show the resolved path next to `~` patterns.

### 10.6 `doom_loop` policy display/config

A card showing:

- Current action (`allow` | `ask` | `deny`) with dropdown to change.
- Repeat threshold (spinner, default 3, range 2–10).
- Explanation text: "Triggers when the same tool is called with identical input N consecutive times."

### 10.7 Per-Persona override editor

A card for managing Persona-specific permission profiles:

- List of named permission profiles (from `~/.config/puppet-master/permission-profiles/`).
- "Create profile" button opens a permission editor (same layout as §10.2 + §10.3) scoped to the new profile.
- Each profile row shows: profile name, tool count with overrides, edit/delete buttons.
- When editing a Persona in the Personas management card (`Plans/Personas.md` §4), the `default_permissions_profile` dropdown is populated from this profile list.

### 10.8 Scope selector

A toggle or tab strip selects This project, This computer or Everywhere for the named context. Package, Seam and Lane are offered only when their real Project owner exists. With no Project, This project and nested scopes are hidden/disabled with the owner reason; Computer and eligible non-path Everywhere writes remain possible. Durable Always never preselects a scope, and a file/directory/executable-location rule never offers Everywhere.

Changes go through the selected owner's canonical command and revision CAS, not a UI-private file save. The effective value uses the origin word (Computer/Project name/Everywhere) opening Details, with requested/effective and the narrowing reason. PS-144 owns this selector; Settings renders the shared row/panel grammar.

The Settings GUI, command-palette, API/CLI, and automation surfaces all mutate permission rules through the same canonical permission commands and storage records. GUI-only affordances must not become the sole management path for durable approval creation, revocation, or inspection.

### 10.9 ELI5/Expert copy

Permissions UI elements follow the app-level Interaction Mode (Expert/ELI5) toggle per `Plans/FinalGUISpec.md` §7.4.0.

- **ELI5:** Simplified view showing only per-tool dropdowns and presets. Granular rules, profile editor, and allowlist manager are hidden.
- **Expert:** Full view with all sections visible.

Tooltip keys: `tooltip.permissions.*` prefix.

## 10A. Security model

### 10A.1 Trust boundaries and threat model

The permissions system spans four explicit trust boundaries:

1. user intent and explicit approval surfaces
2. Puppet Master runtime policy, projection, and audit machinery
3. tool execution backends
4. external services reached by tools

Threat model summary:
- **Prompt injection:** model output or external content attempts to smuggle tool names, arguments, or approval intents that the runtime did not independently authorize.
- **Privilege escalation:** the model or a child run requests broader permissions than its current ceiling, scope, or durable grants allow.
- **Data exfiltration:** tools attempt to send project/user data to unauthorized files, hosts, domains, or remote services.

### 10A.2 Capability gates and sandbox boundaries

Permissions are necessary but not sufficient. A tool is executable only when it is both capability-registered and permission-allowed; unregistered tools remain non-runnable even if a rule says `allow`.

Sandbox/capability boundary rules:
- Shell execution obeys the selected HTE/DAE strategy. YOLO requires an admitted DAE-safe path; absence never permits unsandboxed direct-host execution.
- File tools use actual Project or PS-145 application working roots, normalized Host/Environment identity and exclusions. Home-read consent does not make a write root or admit direct Project mutations.
- web-oriented tools must respect configured domain allowlists and web-operation scope keys in addition to normal permission decisions.

### 10A.3 Audit trail

Every permission outcome that matters operationally — grant, deny, or prompt — MUST be written to seglog once that producer family is individually admitted by Event Authority; until that admission the outcome is not presented as canonical event history, no substitute event name is minted for it, and the runtime still never executes merely because its audit append failed. The audit record MUST include at least `tool_pattern`, `decision`, `scope`, and `requesting_context`, enabling later review of durable-rule creation, inherited narrowing, and denied/externalized execution attempts.

---

## 11. OpenCode baseline and Puppet Master deltas

External OpenCode behavior is reference-only. Puppet Master permission canon is defined here.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md

### 11.1 Baseline status

External examples may inform terminology, but design-evidence from outside PM does not override PM-native terminology, PM's approval ladder, preset matrix, or batch permission behavior.

### 11.2 Puppet Master deltas

- PM uses `deny | once | for session | always`
- PM keeps read-only and plan web operations at `ask`
- batch web approvals list all unique domains in scope and treat `For Session` as a grant for those domains for the session

### 11.3 Acceptance alignment

<a id="AC-PM07"></a>
**AC-PM07:** The `deny` response rejects the current blocked episode and may reject other pending asks only when their `approval_scope_key` exactly matches.

---

## 12. Acceptance criteria

<a id="ACCEPTANCE"></a>

These criteria are testable assertions that MUST hold for any conforming implementation.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Progression_Gates.md

<a id="AC-PM01"></a>
**AC-PM01:** The resolution algorithm (§8) MUST be deterministic: given identical inputs (tool name, invocation context, config, mode, session state), the result MUST always be the same.

<a id="AC-PM02"></a>
**AC-PM02:** Preserve §2.4 per-rule precedence: Persona, Project, Computer layer 5b, Everywhere then defaults, intersected with parent/receiver and Managed ceilings. Resolve the safety-profile row through PS-144 without replacing rule matching.

<a id="AC-PM03"></a>
**AC-PM03:** Within a single ruleset, last-match-wins ordering (§3.1) MUST be applied. A rule appearing later in the list MUST override an earlier matching rule.

<a id="AC-PM04"></a>
**AC-PM04:** The `doom_loop` guard (§4.1) MUST trigger when the same tool is called with identical input 3 consecutive times (configurable threshold). The default action MUST be `ask`.

<a id="AC-PM05"></a>
**AC-PM05:** external_directory uses actual Project/app roots and allowlist plus only PS-145 FileSafe-on listed home-read exception. Test FileSafe-off, symlink/excluded paths, read-only grants and no outside-project mutation, in Regular and YOLO.

<a id="AC-PM06"></a>
**AC-PM06:** Always binds the actual current owner request (Orchestrator blocked episode or PS-145 typed app request). Reuse requires an exact approval_scope_key or explicit person-created Project/Computer/Everywhere durable rule under PS-144. Never a blind session-wide allow, preselected scope or Everywhere path rule.

<a id="AC-PM08"></a>
**AC-PM08:** Default `.env` deny rules (§7.1) MUST deny reading `.env` and `.env.*` files while allowing `.env.example`.

<a id="AC-PM09"></a>
**AC-PM09:** The GUI Permissions tab (§10) MUST display all tool permission keys from §5, support granular rule editing (§10.3), and persist changes to the selected scope's config file (§10.8).

<a id="AC-PM10"></a>
**AC-PM10:** yolo supplies an ordinary allow candidate, including PS-146 push/publication; final dispatch still requires PS-148 retained gates and exact Y1/grant evidence. ask/plan deny task-file mutation while their admitted owner planning/To-Do records remain distinct. No duplicate publication yes or fabricated human receipt.

<a id="AC-PM11"></a>
**AC-PM11:** create_project_rule/create_computer_rule/create_global_rule persist owner rules with stable rule_id (a lowercase hyphenated RFC 9562 UUID; two rules with the same tool_pattern get different rule_ids, and a create reusing an existing or revoked rule_id is refused; a rule whose rule_id predates the UUID form is still updated and revoked by that rule_id), metadata and revision; survive restart and revoke through cmd.permissions.revoke. Revoke by approval_scope_key resolves the exact stored scope_key in one bound owner scope and revision: no change on zero matches, an ambiguity report and the explicit rule_id route on more than one live match, and a stale selection fails at the owner's CAS even if another rule now matches uniquely (PS-113 section 1.3). No preselected Always scope, no orphan Project or Everywhere path rule, no copied source consent.

<a id="AC-PM12"></a>
**AC-PM12:** Web-operation permission keys (§3.4A) MUST derive `webextract:{domain}`, `webresearch:{query_category}`, `webcrawl:{domain}`, and `webmap:{domain}` from canonical normalized inputs, using registrable-domain normalization for URL-derived keys.

<a id="AC-PM13"></a>
**AC-PM13:** Scope specificity is lane > seam > package > project > computer > everywhere (global alias normalized); package inherits Project. App context omits inapplicable Project rungs and never loses exact thread/run/Computer authority.

<a id="AC-PM14"></a>
**AC-PM14:** Context creation MUST run the seven-step narrowing flow in §8.0, and per-invocation dispatch MUST still execute the real-time precedence evaluation in §2.4 for each tool call within that context.

<a id="AC-PM15"></a>
**AC-PM15:** Permission execution MUST be capability-gated as well as permission-gated, and seglog audit entries (§10A.3) MUST record each grant, deny, and prompt decision with `tool_pattern`, `decision`, `scope`, and `requesting_context`.

---

*Document created for planning only; no code changes.*
## 12A. DockerHub / Unraid remote-side-effect guard addendum

This addendum extends §§4, 5, and 7 for DockerHub publication and managed Unraid template-repo flows.

### 12A.1 `external_publish_side_effect`

`external_publish_side_effect` is a special guard for remote side effects that change publication visibility, remote repository state, or remote distribution state.

Covered operations include:

- DockerHub repository creation
- DockerHub image push when initiated by an agent/autonomous flow rather than a direct user click
- creation of a managed remote template repo
- remote push of the managed Unraid template repo

### 12A.2 Behavior

- after_build chooses timing only. Build approval alone is local; each later remote effect still evaluates external_publish_side_effect with exact target and currentness.
- Regular asks for an unapproved exact effect. PS-146 task-scoped YOLO permits ordinary image/package/template push and needed repository creation without another yes. PS-147 permits listed build actions; protected exceptions remain in PS-148.
- Source/visibility/private-default, capability/auth, FileSafe/trust, currentness, resource ownership and Stop still run. Session Always is never an unbounded global publication grant.
- A direct click approves only its named effect. Separate effects have separate admissions and receipts in execution order; they need not each display a human dialog when mode/grant authority already covers them.
- For example, Regular Push image does not by itself approve a missing repository create or template push; an admitted YOLO task evaluates and performs each needed publication effect without those extra ordinary asks, recording actual authority and outcomes.

### 12A.3 Failure behavior

When the guard is rejected:

- local build results remain intact
- local template generation/editing remains intact
- remote side effects do not execute
- the agent/runtime MUST surface a corrected error describing which remote step was blocked

### 12A.4 Canonical key/default additions

Add the following entry to the §5 tool/special-guard key list:

| Key | Category | Scope | Notes |
|---|---|---|---|
| `external_publish_side_effect` | Guard | Remote publication and remote repo mutation | Regular ask; PS-146 YOLO publication and PS-147 exact build authority; retained gates still apply |

Add the following entry to the §7 defaults table:

| Key | Default | Rationale |
|---|---|---|
| `external_publish_side_effect` | `ask` in Regular | PS-146 mode-aware ordinary publication and PS-147 build authority never remove target, privacy, capability, secret or currentness checks |

## Runtime blocked-Outcome Integration Addendum (2026-03-08)

### 1. Policy-denied outcomes are blocked outcomes

When the permission layer prevents execution, the runtime must treat the result as blocked/denied rather than generic failure.

This includes:
- deny rules
- user rejection of `ask`
- headless `ask -> deny`
- `external_publish_side_effect` blocks

### 2. Recovery-option payloads

Permission outcomes that surface to runtime/UI must include canonical blocked-state actions and family identity.

Minimum fields:
- `blocked_family` (`blocked_policy` | `blocked_approval` | `blocked_preflight` | `blocked_governance`)
- `blocked_reason_code`
- `guard_name?`
- `allowed_action_ids[]`
- `approval_scope_key?`
- `approval_target_ref?`
- `permission_snapshot_id?`
- `runtime_identity_context?`
- `revalidation_required?`
- `executed: false`

Rules:
- `allowed_action_ids[]` is canonical; prose-only recovery hints are non-conforming
- Runtime payload field names are closed: legacy `recovery_options[]` and `allowed_actions[]` are compatibility aliases only and MUST NOT replace `allowed_action_ids[]` in new blocked or recovery payloads.
- approval surfaces in chat/dialogs/cards must summarize the exact target, scope, and drift boundary for the request
- UI labels may vary, but the exposed actions must map to the canonical semantics: one-shot approval, reusable scope/session approval when policy allows, and deny/decline
- `blocked_preflight` is used for stale target, undeclared host, drift, or capability/preflight failures discovered before dispatch; these outcomes do not masquerade as `failure_class`
- payload consumers must render blocked family + action ids without inventing local enum families or alias field names
- Domain-sensitive operational sessions use permission classes instead of one generic run-command approval. Read-only inspection, interactive shell `/exec`, and network tunnel exposure are separate classes for `docker exec`, `docker attach`, `kubectl exec`, and `kubectl port-forward`; approvals for one class do not imply approval for another.
- Domain classes remain separate from generic tool allow. PS-146 permits task-scoped YOLO ordinary Git push/image/package/template publish/needed repo create, plus exact leased force-push on a PM-created work branch. Prune, remote branch/repository delete, destructive discard and Kubernetes delete/exec still ask unless explicitly within a human-approved PS-147 grant on verified grant-created resources. CI/workflow admin, Docker exec/attach, tunnels, protection changes and other classes keep their own exact authority; no namespace/name implies permission. PS-148 composes final admission and prohibits a duplicate ordinary YOLO publication yes.
- `/queued` and background approval requests bind to the exact queued attempt, target, guard, and preflight snapshot. Approval may pause one node, block the whole run, or block only a follow-on step according to the blocked payload, but resumption always re-runs preflight when the target, policy, or permission snapshot may have changed.
- Policy-denied, approval-missing, and preflight-failed outcomes remain distinct: `blocked_policy`, `blocked_approval`, and `blocked_preflight` choose different copy, recovery actions, and retry paths instead of collapsing into a generic blocked reason.
- Mutating actions use a per-target in-flight operation key for `/dedupe` across the main window, detached windows, Dashboard, and Orchestrator shortcuts. Identical operations coalesce, while conflicting operations surface `operation_in_progress` with the owning target/action context.
- Every mutating action revalidates stable target identity immediately before execution, including stale table rows, stale cards, and stale `/selections`. If the selected target has materially changed, the action aborts with `state_changed_refresh_required` and requires refresh or reselection.
- Remote-side-effect transports may end as `indeterminate_remote_outcome` when the server-side action might have succeeded but the client lost confirmation. The receipt preserves `requested`, `transport_lost`, and later `reconciled` states, and the UI exposes a `Refresh remote state` recovery CTA rather than labeling the action simply failed.

Policy-field defaults and closed enums:

| Field | Default | Allowed values |
| --- | --- | --- |
| `network_access_policy` | `ask` | `deny`, `ask`, `allow_project_declared`, `allow_session`, `allow_all` |
| `secret_access_policy` | `ask` | `deny`, `ask`, `allow_named_secret`, `allow_session_named_secret` |
| `destructive_command_policy` | `ask` | `deny`, `ask`, `allow_once`, `allow_session_for_target` |
| `filesystem_write_policy` | `ask_project` | `deny`, `ask_project`, `allow_project`, `allow_declared_paths` |
| `database_test_data_policy` | `deny_real` | `deny_real`, `ask_sandbox`, `allow_sandbox` |

Recovery reason-code minima: `blocked_policy`, `blocked_approval`, `blocked_preflight`, `state_changed_refresh_required`, `operation_in_progress`, `indeterminate_remote_outcome`, `budget_exhausted`, and `permission_snapshot_stale`.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md

A permission snapshot captures the resolved permission state at attempt start for auditability, immutability, and replay-safe approval logic.

After any approval, policy, mode, or project change, a retry creates a new permission snapshot; the prior snapshot stays frozen for historical audit and never mutates in place.

**Historical exact Project snapshot illustration:** The following shape and its original enum/hash recipe stay immutable for existing Project records. New Computer/Everywhere resolved sources use PS-144 versioned successor definitions; application evidence uses PS-145 separately versioned union. Do not rewrite historical payloads or make required node fields nullable to admit app work.
```json
{
  "snapshot_id": "uuid",
  "attempt_id": "uuid",
  "node_id": "uuid",
  "captured_at": "ISO-8601 timestamp",
  "approval_scope_key": "string?",
  "approval_target_ref": "string?",
  "requested_account_binding": "string?",
  "effective_account_binding": "string?",
  "account_switch_event_ref": "string?",
  "permission_decision_context": {
    "decision_context_ref": "string?",
    "mode_override": "string?",
    "preflight_snapshot_ref": "string?",
    "policy_source_ref": "string?"
  },
  "actor_surface_context": {
    "actor_kind": "assistant | interviewer | builder | orchestrator | subagent | user | system",
    "execution_role": "string?",
    "surface_id": "string?",
    "surface_route": "string?",
    "project_id": "string?",
    "thread_id": "string?",
    "run_id": "string?"
  },
  "runtime_identity_context": {
    "requested_platform": "string",
    "effective_platform": "string",
    "provider_family_id": "string?",
    "requested_runtime_identity": "string?",
    "effective_runtime_identity": "string?",
    "host_ref": "string?",
    "transport_host_ref": "string?",
    "upstream_provider_ref": "string?",
    "repo_id": "string?",
    "worktree_id": "string?"
  },
  "resolved_permissions": {
    "<permission_key>": {
      "requested_permission_state": "allow | deny | ask | unset",
      "effective_permission_state": "allow | deny | ask",
      "downgrade_reason": "string?",
      "resolution": "allow | deny | ask",
      "source": "preset | project | user_override | session",
      "effective_value": true
    }
  }
}
```

`stop_reason_code` values consumed by permission-adjacent blocked receipts are `user_stopped`, `policy_denied`, `budget_exhausted`, `safe_point_required`, `permission_snapshot_stale`, and `indeterminate_remote_outcome`. `blocked_reason_code` values are the canonical shared blocked-state codes owned by the Contracts_V0 canonical enum families, such as `waiting_approval`, `permission_denied`, `filesafe_blocked`, `network_blocked_by_policy`, `host_untrusted` and `external_side_effect_blocked`; this document defines no separate blocked_reason_code set. `budget_kind` values are the canonical `wall_time`, `model_tokens`, `cost`, `attempt_count`, `retry_count`, `tool_call_count`, `parallel_agent_count` and `context_window` values of the closed runtime enums.

**Rules:**
1. The snapshot is created before `attempt.started` becomes durable; when a run has no narrower attempt record yet, the effective permission snapshot is frozen before run start becomes durable.
2. The snapshot is immutable after creation; later approval, policy, mode, project, account, target, or runtime-identity changes create a new snapshot and a new attempt/run lineage entry before retry or resume.
3. Approval reuse is valid only while `approval_scope_key`, `approval_target_ref`, and the relevant runtime identity context still match. For an eligible Assistant Chat session grant in a new run of the same chat, `approval_scope_key` matches through the chat-session reuse projection (section 6.1), which removes only run; every other member still must match. Both source joins are verified and each full key is reserialized before that comparison (PS-113 section 3.3), and declared web session coverage follows PS-113 section 2.4. Drift invalidates the prior approval instead of silently reusing it.
4. Historical run, attempt, chat, and audit views show the frozen permission snapshot that governed that execution; current Settings state must not be presented as historical effective permission state.
5. Requested and effective permission states are both preserved per permission key. `requested_permission_state` records the state before clamping by mode, role, account, FileSafe, headless posture, or runtime capability; `effective_permission_state` records the state actually enforced. When the effective state is narrower than requested, `downgrade_reason` records the canonical reason code or policy source that caused the clamp.
6. `actor_surface_context` identifies the actor and surface that requested the snapshot so approval, blocked, and audit surfaces can distinguish Assistant, Interviewer, builder, Orchestrator, subagent, user, and system requests without inferring that context from prose.
7. `permission_decision_context` records the target, mode, preflight, and policy context used to make the permission decision; consumers may index those refs but must not collapse them into the runtime identity block.
8. `transport_host_ref` names the host or transport boundary that carried the operation, while `upstream_provider_ref` names the provider or adapter whose policy/account state influenced execution. They may match for local providers but remain separate when a bridge, proxy, tunnel, or hosted provider is involved.
9. `Plans/storage-plan.md` owns the durable key family and joins for this record. This document owns the permission snapshot payload schema, its permission-specific enum sets (`/enums`), and its interpretation rules. Contracts_V0 owns the shared runtime enum families.
10. Chat, provider, and storage surfaces may reference these fields, but they MUST NOT redefine the nested snapshot schema locally.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

ContractRef: Plans/Contracts_V0.md#6-hitlrequest Canonical blocked-episode approval anchor

Required fields:
- run_id
- node_id
- blocked_sequence
- execution_entity_id
- lane_id
- package_id
- account_id
- allowed_action_ids

Carry `attempt_id` only if the blocked episode has an attempt.

Canonical terms and values:
- run_id
- node_id
- blocked_sequence
- attempt_id
- execution_entity_id
- lane_id
- package_id
- account_id
- allowed_action_ids

Behavioral rules:
- Permission snapshots must preserve blocked-episode identity and scoped approval dimensions together.

Permission carry-through:
- lane/package/account scope
- ordered `allowed_action_ids[]`
### External side-effect wakeup chain

When HITL approval resolves an `external_side_effect_blocked` state:

1. The approval handler MUST emit a `prerequisite_resolved` event with `wake_reason: approval_resolved` and the `node_id` / `attempt_id` of the blocked node.
2. The event bus delivers this to the scheduler.
3. The scheduler runs a wakeup pass and transitions the node from blocked to runnable.

This is an immediate event-driven wakeup, not polling-based.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md

### Target-bound domain approvals and preflight revalidation

Domain approval and preflight decisions close the historical blind-spot where an action name was approved without the exact mutable target. SCM approvals carry `project_id`, `repo_id`, optional `worktree_id`, `/worktree/context`, `branch`, and `commit`; GitHub Actions approvals carry `repo_remote`, optional `workflow_id`, `run_id`, and `/environment`; Docker approvals carry `runtime`, `registry_host`, `namespace`, `/repository`, and optional `image_ref`; Kubernetes approvals carry `kube_context`, `namespace`, optional `workload_ref`, and optional `resource_ref`. Permission evaluation runs static policy, cheap capability or `/precondition` preflight, approval request only while still actionable, and full execution-time `/revalidate` immediately before mutation. Each approval records a `preflight_revision`; any stale-preflight evidence or changed target identity invalidates reuse and returns the action to blocked state.

## Source Control, GitHub Actions, and Docker Manager Permission Addendum (2026-03-12)


External-side-effect and admin-gated behavior for this packet uses canonical permission and blocked-state rules.

Required mappings:
- GitHub Actions rerun/cancel/dispatch and admin CRUD operations may require explicit capability and may surface blocked outcomes when approval or auth prerequisites are missing
- Docker Hub repository creation, image push, managed template-repo create/push, and Kubernetes mutating actions use the external-side-effect guard model when they produce hosted or remote side effects
- requested vs effective capability disclosure must remain visible whenever a surface control is disabled by partial auth or policy state

ContractRef: ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/Decision_Policy.md

### Provider exposure, remote-side-effect provenance, and privileged sessions

Provider/LLM exposure rules apply before any diff, conflict hunk, workflow log, container log, manifest snippet, inspect output, workflow YAML preview, manifest diff, discovered URL, or screenshot is sent to provider-backed features. Such exposure requires explicit permission, `/data-class` labeling, per-feature opt-in, local-only fallback, and `secret-scrub` before provider transmission. Secret scrubbing only before local persistence is insufficient for `LLM` or other provider features.

Review, diff, export, `/evidence/history`, and provider features distinguish ephemeral in-memory view, scrubbed persisted blob, and user-exported file. Anything persisted, indexed, screenshotted through `/screenshots`, exported, or included in evidence/history records the redaction profile, whether mandatory scrub ran, and whether display may hide details.

Remote receipts keep approval_source = explicit confirm/cached permission/policy auto-allow/browser fallback and executing_subsystem = git/GitHub API/docker CLI/kubectl/SSH remote with effective account and opaque credential handle. The PS-107/148 versioned authority supplement distinguishes actual human decision, task mode and prior build grant; policy auto-allow in YOLO never means a human clicked. Bind grant/issuer/revision/ownership refs where applicable, exact target/request/preflight/currentness, and truthful attempted/blocked/unknown/reconciled outcomes. Historical receipts are not rewritten.

Sensitive metadata minimization covers remote URLs, private repo names, registry namespaces, Docker Hub account identity, kube context names, namespace/workload names, discovered service URLs, port-forward endpoints, screenshots, and downloaded scrubbed artifacts. Exports and screenshots mask sensitive metadata by default unless the user explicitly chooses a fuller export profile. Amended 2026-10-31 (DL-270): pm export, pm db dump, pm inspect, pm tail and the in-app record inspector (SP-339) apply this same default masking and redaction profile; a fuller view needs the explicit fuller profile.

`/logout/project-delete`, unlink, and project-delete cleanup clear or invalidate non-secret residue that can still identify the user or project: validation snapshots, last-used account identity, workflow admin receipts, registry capability snapshots, kube context selections, discovered endpoints, and downloaded scrubbed artifacts. Amended 2026-10-31 (DL-270): downloaded scrubbed artifacts and other large bodies are payload-store entries (SP-337), so cleanup releases the project's references and lets reference-counted garbage collection reclaim them, honouring retention holds, legal holds and backups; it never deletes pack files or blobs directly. Project-scoped Parquet archive partitions and Tantivy and DuckDB derived data (SP-341) are dropped or rebuilt without the project.

Session-style privileged operations include `docker exec/attach`, `kubectl exec`, `kubectl port-forward`, remote SCM-over-SSH mutation sessions, and browser/device auth handoffs. Persist bounded metadata only: actor, target, started/ended timestamps, credential realm, transport, local bind address/port when relevant, and requested vs effective state. Do not persist interactive transcript or `stdin` by default.

Build/deploy secret-handling uses no-persist/no-echo rules for docker build secrets, build args, compose env files, registry auth helpers, kube Secret manifests, and generated deployment YAML containing sensitive values. Secret resources are never rendered back in full, indexed, or included in receipts/evidence beyond kind/name/namespace and redacted status. ConfigMap rendering follows a separate configurable redaction policy because it may contain sensitive plaintext.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/Permissions_System.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### PS-002 - Permission SSOT Authority And Compatibility Header

```yaml
plan_unit_id: PS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Plans/Permissions_System.md owns the canonical permission system SSOT, owner-section live specification framing, compatibility-only source vocabulary handling, and the requirement that other docs reference permission anchors rather than restating action definitions, precedence, granular syntax, or defaults."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "PS-002 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_ssot_authority
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0003
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0004
preserved_exact_tokens:
- "Permissions System (Canonical SSOT)"
- "Canonical owner-section requirements"
- "Requested/effective account identity contract"
- "Compatibility-only source vocabulary is noncanonical"
- "single canonical source of truth"
- "Plans/Permissions_System.md#PERM-ACTIONS"
- "Puppet Master"
negative_constraints:
- "Other plan documents must reference permission anchors rather than restating permission action definitions, precedence rules, granular syntax, or default tables."
preserved_contractrefs:
- "ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md"
compatibility_only_notes:
- "Compatibility-only source vocabulary is noncanonical; live wording uses the owner terminology below."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/DRY_Rules.md"
- "Plans/Contracts_V0.md"
- "Plans/Decision_Policy.md"
```

### PS-003 - Permission SSOT Reference Catalog

```yaml
plan_unit_id: PS-003
unit_type: reference
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The Permissions SSOT reference catalog preserves the governing references for Spec Lock, Contracts, DRY, Glossary, Decision Policy, Tools, FileSafe, Run Modes, Personas, OpenCode baseline permissions, GUI specification, and CLI-bridged providers."
gui_related: true
gui_classification_reason: "This unit is GUI-related only because the reference catalog preserves the GUI specification reference; it does not itself define a GUI implementation."
split_recommended: false
depends_on:
- PS-002
unblocks: []
acceptance_criteria:
- "PS-003 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_reference_catalog
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0005
preserved_exact_tokens:
- "SSOT references (DRY)"
- "Plans/Spec_Lock.json"
- "Plans/Contracts_V0.md"
- "Plans/DRY_Rules.md"
- "Plans/Glossary.md"
- "Plans/Decision_Policy.md"
- "Plans/auto_decisions.jsonl"
- "Plans/Tools.md"
- "Plans/FileSafe.md"
- "Plans/Run_Modes.md"
- "Plans/Personas.md"
- "Plans/OpenCode_Deep_Extraction.md"
- "Plans/FinalGUISpec.md"
- "Plans/CLI_Bridged_Providers.md"
negative_constraints:
- "The reference catalog must not be read as permission behavior that supersedes the owner sections."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
- "Plans/Tools.md"
- "Plans/FileSafe.md"
```

### PS-004 - Requested Account Binding And Approval Scope Data Shape

```yaml
plan_unit_id: PS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission data shape requires requested_account_id beside requested_account_policy, requested_account_binding, subordinate provider_account_id metadata, provider-native OpenCode session IDs instead of canonical thread_id, and approval_scope_key across actor, lane, run, and account context."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-002
unblocks: []
acceptance_criteria:
- "PS-004 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The permission data shape carries requested_account_id beside requested_account_policy and requested_account_binding."
- "provider_account_id appears as subordinate provider-native metadata, not as canonical account identity."
- "An OpenCode session id lives in a provider-native correlation field instead of canonical thread_id."
- "approval_scope_key spans the actor, lane, run and account context."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_account_identity_shape
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0006
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0007
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0008
preserved_exact_tokens:
- "Canonical data-shape reconciliation"
- "Required data shape"
- "Acceptance carry-through"
- "requested_account_id"
- "requested_account_policy"
- "requested_account_binding"
- "provider_account_id"
- "thread_id"
- "approval_scope_key"
- "HITL"
- "doom-loop"
negative_constraints:
- "provider_account_id is subordinate provider-native metadata, not canonical account identity."
- "OpenCode session IDs must move to provider-native correlation fields instead of canonical thread_id."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Contracts_V0.md"
- "Plans/CLI_Bridged_Providers.md"
```

### PS-005 - Actor Lane Approval Scope Key Boundary

```yaml
plan_unit_id: PS-005
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Approval scope is actor/lane-aware across actor, run, lane, account, package/seam context, shared runtime identity, HITL, and blocked-overlay flow; session-centric and tier-boundary approval language is compatibility-only."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-004
unblocks: []
acceptance_criteria:
- "PS-005 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An approval is scoped by actor and lane across the actor, run, lane, account and package/seam context."
- "Session-centric and tier-boundary approval language survives only as compatibility."
- "The permission layer keeps tier-boundary governance apart from tool-level HITL approval semantics."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: approval_scope_key_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "P5 permission authority recovery"
- "/actor/lane"
- "/account"
- "/lane/run/account"
- "shared-runtime"
- "actor"
- "lane"
- "run"
- "account"
- "package/seam"
- "ask -> deny unless HITL at current tier boundary"
negative_constraints:
- "The permission layer must not mix tier-boundary governance with tool-level HITL approval semantics."
preserved_contractrefs: []
compatibility_only_notes:
- "Session-scoped approval logic, permission session cache, reject cascade, and OpenCode SSE/session isolation must resolve through actor/lane-aware boundaries."
stale_retired_dispositions:
- "ask -> deny unless HITL at current tier boundary is deprecated tier-era behavior."
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-006 - Execution Entity Approval Snapshot And Carryover

```yaml
plan_unit_id: PS-006
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission resolution, approval carryover, and approval cascade are execution-entity scoped, with lane, package, lane/account, effective-account, and effective account identity facts preserved in approval snapshots and blocked-card explanations."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-005
unblocks: []
acceptance_criteria:
- "PS-006 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Permission resolution, approval carryover and approval cascade are scoped to the execution entity rather than to the session."
- "Where lanes are parallel, approval carryover does not silently become same-session."
- "The approval snapshot and the blocked-card explanation preserve the lane, package, lane/account and effective account identity facts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: execution_entity_approval_snapshot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "execution-entity scoped"
- "Lane"
- "package"
- "/lane/account"
- "effective-account"
- "/identity"
- "approval snapshot"
- "/cascade"
- "reject-cascade"
negative_constraints:
- "Approval carryover must not silently become same-session when lanes are parallel."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-007 - Runtime Artifact Drill Through And Permission State Hooks

```yaml
plan_unit_id: PS-007
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Runtime artifact permission drill-through preserves runtime artifact ownership and hook vocabulary so permission cards and blocked-state records share blocked_reason_code, allowed_action_ids, failure_class, permission_snapshot_id, and provider_attempt_ref."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-005
- PS-006
unblocks: []
acceptance_criteria:
- "PS-007 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission card and a blocked-state record share blocked_reason_code, allowed_action_ids, failure_class, permission_snapshot_id and provider_attempt_ref."
- "The drill-through does not fork the hook vocabulary between the two surfaces."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: runtime_artifact_permission_drillthrough
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "Plans/Runtime_Artifacts_Panel.md"
- "/Runtime_Artifacts_Panel.md"
- "/schema-family"
- "attempt-key"
- "envelope family"
- "blocked_reason_code"
- "allowed_action_ids[]"
- "failure_class"
- "permission_snapshot_id"
- "provider_attempt_ref"
negative_constraints:
- "Permission cards and blocked-state records must not fork the hook vocabulary."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Runtime_Artifacts_Panel.md"
- "Plans/Contracts_V0.md"
- "Plans/storage-plan.md"
```

### PS-008 - Blocked Action Identity And Cross Owner Policy Routing

```yaml
plan_unit_id: PS-008
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Blocked-state approval actions map from canonical allowed_action_ids while graph approval actions target request_id; worktree and decision-policy routing remain lineage-aware without splitting blocked-state authority away from request identity."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-005
unblocks: []
acceptance_criteria:
- "PS-008 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A blocked-state approval action maps from the canonical allowed_action_ids, while a graph approval action targets request_id."
- "A consumer surface does not split blocked-state authority away from request identity."
- "Worktree and decision-policy routing stay lineage-aware."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: blocked_action_identity_policy_route
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "allowed_action_ids[]"
- "allowed_action_ids"
- "request_id"
- "Plans/WorktreeGitImprovement.md"
- "/WorktreeGitImprovement.md"
- "lane pools"
- "parallel toggles"
- "Plans/Decision_Policy.md"
- "/storage/runtime"
negative_constraints:
- "Consumer surfaces must not split blocked-state authority away from request identity."
preserved_contractrefs: []
compatibility_only_notes:
- "Per-subtask worktree references are lineage until lane pools and parallel toggles are reconciled."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/WorktreeGitImprovement.md"
- "Plans/Decision_Policy.md"
```

### PS-009 - Mode Override And Remote Side Effect Authority

```yaml
plan_unit_id: PS-009
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Mode override and remote-side-effect admission use PS-146 through PS-148. ask/plan deny task-file
  mutation; regular keeps effect-specific asks; yolo authorizes task-scoped ordinary git push, publication
  and needed repository creation without another human yes. Retained guards, exact targets, currentness, Y1
  and separately human-approved build grants remain enforced at final dispatch on every surface.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-005
- PS-146
- PS-148
unblocks: []
acceptance_criteria:
- PS-009 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "In ask or plan mode a task-file mutation is denied."
- "In regular mode the effect-specific asks stay in place."
- "In yolo mode a task-scoped ordinary git push, publication and needed repository creation proceed without another human yes."
- "Retained guards, exact targets, currentness and the separately human-approved build grants are still enforced at final dispatch on every surface."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: mode_override_remote_side_effect
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- ask/plan -> deny
- /plan
- /approval
- external_publish_side_effect
- side-effect
- non-bypassable approval
negative_constraints:
- No wrapper may reinstate an ordinary publication ask in YOLO or record mode authority as a human approval.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Mode override semantics reconcile ask/plan to deny, approval, external_publish_side_effect,
  side-effect, and non-bypassable remote publication approval so mutating remote side effects cannot diverge
  by surface or mode.'
owner_hints:
- Plans/Permissions_System.md
```

### PS-010 - Provider Gap And Requested Effective Disclosure

```yaml
plan_unit_id: PS-010
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Provider-gap disclosure remains distinct from overrides, and requested/effective permission display may stay compact only when requested equals effective and no control was skipped or clamped."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-009
unblocks: []
acceptance_criteria:
- "PS-010 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The requested and effective permission display stays compact only while requested equals effective and no control was skipped or clamped."
- "A provider-gap state is disclosed as a provider gap, not as a generic override."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: provider_gap_requested_effective_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "Provider-gap disclosure"
- "honored"
- "skipped"
- "clamped"
- "requested == effective"
- "/clamped"
- "/disclose"
negative_constraints:
- "Provider-gap states must not be collapsed into generic override wording."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-011 - Permission Trust And Projection Health Disclosure

```yaml
plan_unit_id: PS-011
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Degraded-trust and projection-health are permission-visible trust inputs consumed by permission cards, approval surfaces, Orchestrator, Usage, widgets, and provider surfaces; stale, degraded, and restricted-trust render states cannot appear as fresh authority."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-007
- PS-010
unblocks: []
acceptance_criteria:
- "PS-011 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A stale, degraded or restricted-trust render state does not appear as fresh authority on a permission card, approval surface, Orchestrator, Usage, widget or provider surface."
- "Degraded-trust and projection-health reach permission cards and approval surfaces as permission-visible trust inputs."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_trust_projection_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "degraded-trust"
- "projection-health"
- "permission-visible trust inputs"
- "attempt_id"
- "/file"
- "read-only"
- "historical"
- "restricted-trust"
- "fresh authority"
negative_constraints:
- "Stale, degraded, or restricted-trust render states cannot masquerade as fresh authority."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- "Stale or degraded projections do not become authoritative just because they are visible in the UI."
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-012 - Route Search And Target Approval Facts

```yaml
plan_unit_id: PS-012
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission cards approve the exact route, search, subject-open, output, file, navigation, line, range, and editor-group facts they display instead of collapsing them into generic file-open prompts."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-011
unblocks: []
acceptance_criteria:
- "PS-012 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission card approves the exact route, search, subject-open, output, file, navigation, line, range and editor-group facts it displays."
- "A permission card does not hide route, search and target facts behind a generic file-open prompt."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: route_search_target_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "line /range"
- "OpenFile"
- "object-family-specific anchors"
- "tab-local"
- "global object search"
- "route-target"
- "subject-open"
- "/output"
- "line?"
- "range?"
- "editor-group"
- "/navigation"
negative_constraints:
- "Permission cards must not hide route, search, and target facts behind a generic file-open prompt."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-013 - Compact Permission Surface Terminology

```yaml
plan_unit_id: PS-013
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Small permission surfaces keep canonical compact terms and labels while Source Control stays worktree-first, graph badges and inspector chips remain dense, and contextual help expands explanations without renaming local jargon."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-012
unblocks: []
acceptance_criteria:
- "PS-013 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: compact_permission_surface_terms
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0009
preserved_exact_tokens:
- "Small permission surfaces"
- "canonical terms"
- "compact labels"
- "Source Control"
- "worktree-first"
- "graph badges"
- "inspector chips"
- "/contextual"
negative_constraints:
- "Contextual help links expand to deeper explanations instead of renaming local jargon."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-014 - Path Normalization And Fail Closed Matching

```yaml
plan_unit_id: PS-014
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Before any permission match, paths expand home references, resolve absolute components and symlinks through realpath, match only canonical paths, and fail closed on broken symlinks, permission errors, missing targets, unresolved paths, or unexpanded runtime home tokens."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-002
unblocks: []
acceptance_criteria:
- "PS-014 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Before a permission match, a path expands home references and resolves absolute components and symlinks through realpath, and only canonical paths are matched."
- "A broken symlink, a permission error, a missing target, an unresolved path or an unexpanded runtime home token fails closed."
- "An unresolved path is never compared as a fallback."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: path_normalization_fail_closed
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0011
preserved_exact_tokens:
- "Definitions and scope"
- "Path normalization invariants"
- "DEF-SCOPE"
- "realpath()"
- "symlink-root canonicalization"
- "~"
- "$HOME"
- "PM MUST NOT compare against an unresolved path as fallback"
- "fail-closed"
negative_constraints:
- "realpath() failure is fail-closed."
- "PM must not compare against an unresolved path as fallback."
- "Unexpanded ~ in a runtime path comparison is always a bug."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md"
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FileSafe.md"
- "Plans/Executor_Protocol.md"
- "Plans/Architecture_Invariants.md"
```

### PS-015 - Tool Registry Boundary And HTE DAE Enforcement

```yaml
plan_unit_id: PS-015
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permissions owns when a tool invocation is allowed, asks, or is denied, while Tools owns dispatch; HTE uses Puppet Master as sole dispatcher and DAE enforces the resolved permission ceiling through pre-spawn policy injection and post-hoc reconciliation."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-002
unblocks: []
acceptance_criteria:
- "PS-015 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Permissions decides whether a tool invocation is allowed, asks or is denied, while dispatch stays with Tools."
- "DAE enforces the resolved permission ceiling through pre-spawn policy injection and post-hoc reconciliation, and creates no execution path that bypasses permission canon."
- "Child, subagent or crew context is not a bypass."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: tool_registry_execution_strategy_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0013
preserved_exact_tokens:
- "Tool registry/policy vs Permission rules"
- "HTE vs DAE applicability"
- "policy.may_execute_tool()"
- "HTE"
- "DAE"
- "pre-spawn policy injection"
- "post-hoc reconciliation"
- "Child, subagent, or crew context is not a bypass"
negative_constraints:
- "DAE never creates an execution path that bypasses permission canon."
- "Child, subagent, or crew context is not a bypass."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Tools.md, Primitive:DRYRules"
- "ContractRef: ContractName:Plans/Run_Modes.md#STRATEGY-HTE, ContractName:Plans/Run_Modes.md#STRATEGY-DAE, ContractName:Plans/Tools.md"
- "ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/orchestrator-subagent-integration.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Tools.md"
- "Plans/Run_Modes.md"
- "Plans/Architecture_Invariants.md"
- "Plans/orchestrator-subagent-integration.md"
```

### PS-016 - Mutable Permission State And Hook Recheck Safety

```yaml
plan_unit_id: PS-016
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Mutable permission state shared across threads or async tasks requires an RwLock/read-write lock, and hooks that modify arguments or context must trigger a fresh permission evaluation on modified arguments before dispatch."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-015
unblocks: []
acceptance_criteria:
- "PS-016 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Permission state shared across threads or async tasks sits behind a read-write lock, and no allowlist, deny rule, session approval or cached effective policy is mutated without it."
- "A hook that modifies arguments or context triggers a fresh permission evaluation on the modified arguments before dispatch."
- "A hook may narrow permissions but must not widen them once the original check has passed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_mutation_hook_safety
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0014
preserved_exact_tokens:
- "Permission-state mutation and hook safety"
- "RwLock"
- "read-write lock"
- "allowlists"
- "deny rules"
- "session approvals"
- "post-hook permission re-check contract"
negative_constraints:
- "Unguarded mutation of allowlists, deny rules, session approvals, or cached effective policy state is prohibited."
- "Hook execution can narrow permissions, but must not widen them after the original check has already passed."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/storage-plan.md"
- "ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Architecture_Invariants.md"
- "Plans/storage-plan.md"
- "Plans/Plugins_System.md"
- "Plans/Tools.md"
```

### PS-017 - Executable Capability Surfaces And Network Trust

```yaml
plan_unit_id: PS-017
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Discovery is not execution approval: plugin code, custom tools, MCP server binaries, command templates, formatter binaries, arg-touching hooks, and network trust settings must clear permission and trust posture before load or execution."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-016
unblocks: []
acceptance_criteria:
- "PS-017 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Plugin code, a custom tool, an MCP server binary, a command template or a formatter binary clears its permission and trust posture before it loads or executes."
- "A source or version change invalidates the earlier approval and needs a new decision."
- "Config presence, package discovery or catalog availability does not by itself approve execution."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: executable_capability_trust_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0015
preserved_exact_tokens:
- "Executable capability surfaces and trust posture"
- "Discovery is not execution approval"
- "plugin code"
- "custom tool executables"
- "MCP server binaries"
- "command templates"
- "formatter binaries"
- "/network/trust"
- "system"
- "manual"
- "off"
- "http_proxy"
- "https_proxy"
- "no_proxy"
- "OS credential store"
- "custom CA bundle"
negative_constraints:
- "Config presence, package discovery, or catalog availability does not imply execution approval."
- "Source or version change invalidates prior approval and requires a new decision."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md"
- "ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/FileSafe.md"
- "ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Architecture_Invariants.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Plugins_System.md"
- "Plans/Tools.md"
- "Plans/FinalGUISpec.md"
- "Plans/FileSafe.md"
- "Plans/Architecture_Invariants.md"
```

### PS-018 - Enterprise Host Registry And Kubernetes Policy Outcomes

```yaml
plan_unit_id: PS-018
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Enterprise host, private registry, Kubernetes, plugin-added, MCP, and custom-tool external-host actions inherit shared host policy, trust, proxy, and blocked-reason checks with canonical outcomes instead of generic network failure."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-017
unblocks: []
acceptance_criteria:
- "PS-018 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An enterprise host, private registry or Kubernetes action inherits the shared host policy, trust and proxy checks, and reports a canonical blocked reason instead of a generic network failure."
- "A policy-denied but otherwise valid registry or Kubernetes action is not reported as a generic network failure."
- "Plugin-added, MCP and custom-tool surfaces get no plugin-private network exception."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: enterprise_host_policy_outcomes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0016
preserved_exact_tokens:
- "Enterprise host, registry, and cluster policy outcomes"
- "/air-gapped"
- "offline_cached"
- "network_blocked_by_policy"
- "host_unreachable"
- "host_untrusted"
- "registry_hosts[]"
- "k8s_host_policy"
- "apply"
- "exec"
- "port_forward"
- "logs"
- "allowed_action_ids[]"
negative_constraints:
- "Policy-denied but otherwise valid registry or Kubernetes actions must not be reported as generic network failure."
- "Plugin-added, MCP, custom-tool, and other extensibility surfaces do not get plugin-private network exceptions."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Plugins_System.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Containers_Registry_and_Unraid.md"
- "Plans/Contracts_V0.md"
- "Plans/Plugins_System.md"
```

### PS-019 - Permission Action Triad

```yaml
plan_unit_id: PS-019
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Exactly three permission actions exist: allow proceeds without approval, ask pauses pending canonical user resolution options, and deny blocks execution, emits tool.denied, and returns an error."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-002
unblocks: []
acceptance_criteria:
- "PS-019 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "allow proceeds without approval, ask pauses pending the canonical user resolution options, and deny blocks execution and returns an error."
- "A deny emits the tool.denied event."
- "Every tool invocation resolves to exactly one of the three actions, and the denied tool is not executed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_action_triad
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0017
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0018
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0019
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0020
preserved_exact_tokens:
- "Permission actions"
- "PERM-ACTIONS"
- "allow"
- "ask"
- "deny"
- "Exactly three permission actions exist"
- "deny"
- "once"
- "for session"
- "always"
- "tool.denied"
negative_constraints:
- "Every tool invocation resolves to exactly one action."
- "The denied tool is not executed."
preserved_contractrefs:
- "ContractRef: PolicyRule:Decision_Policy.md§2"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Decision_Policy.md"
- "Plans/FileSafe.md"
- "Plans/Contracts_V0.md"
- "Plans/human-in-the-loop.md"
```

### PS-020 - Precedence Layers And Child Inheritance

```yaml
plan_unit_id: PS-020
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Permission rules retain strict mode, parent/run, session and Persona precedence followed by
  Project, Computer layer 5b, Everywhere and defaults. Computer is inserted between Project and Everywhere;
  legacy global normalizes to everywhere before policy. Per-rule specificity and last-match behavior remain
  Permissions-owned. Safety profile row resolution consumes SSYS-059 more_careful with Computer custom-profile
  fallback, rather than replacing this rule resolver. All grants intersect parent/receiver ceilings, managed
  policy and PS-148 retained guards; a child only narrows.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-019
- PS-144
- PS-148
unblocks: []
acceptance_criteria:
- PS-020 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Rule lookup runs strict mode, parent/run, session and Persona first, then Project, Computer and Everywhere, and then defaults."
- "A grant intersects the parent and receiver ceilings, the managed policy and the retained guards."
- "A child narrows authority and never widens or replaces away an inherited restriction."
- "A higher-precedence layer shadows a lower one per rule without replacing the whole lower ruleset."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_precedence_layers
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0021
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S13/S15/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Deterministic precedence across layers
- Mode override
- Parent/run ceiling
- Session cache
- Persona overrides
- Project-level
- Global-level
- Defaults
- ask / plan
- yolo
- merge-not-replace
- Parent Agent -> Parent Session -> Child Session -> Child Agent
- Computer
- Everywhere
- more_careful
negative_constraints:
- Higher-precedence layers shadow lower layers on a per-rule basis but do not replace the entire lower ruleset.
- A child may narrow authority, but must not widen or replace away inherited restrictions.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Personas.md#PERSONA-INJECTION, PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Executor_Protocol.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/Run_Modes.md
- Plans/Personas.md
- Plans/Tools.md
- Plans/orchestrator-subagent-integration.md
- Plans/Executor_Protocol.md
```

### PS-021 - Scope Specificity And Account Aware Carryover Fields

```yaml
plan_unit_id: PS-021
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Scope specificity remains lane before seam before package before project, then computer, then
  everywhere (legacy global). Role-scoped account policy and execution_entity_id/account_id/permission_scope/approval_carryover_scope
  still narrow the parent ceiling. No-project contexts skip Project/package/seam/lane rungs that lack an actual
  owner; the Computer and explicit Everywhere choices remain available under PS-144.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-020
- PS-144
unblocks: []
acceptance_criteria:
- PS-021 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Scope specificity orders lane before seam before package before project, then computer, then everywhere."
- "A role-scoped account policy override and the execution_entity_id, account_id, permission_scope and approval_carryover_scope fields narrow the parent ceiling and never widen it."
- "A no-project context skips the Project, package, seam and lane rungs that lack an owner, while the Computer and explicit Everywhere choices stay available."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: scope_specificity_account_carryover
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0021
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- lane:{lane_id}
- seam:{seam_id}
- package:{package_id}
- allowed_roles
- disallowed_roles
- cooldown_policy_override
- switch_threshold_override
- execution_entity_id
- account_id
- permission_scope
- approval_carryover_scope
- effective-account
negative_constraints:
- Permission resolution and approval carryover must be multi-lane and account-aware rather than session-only.
- Role-scoped account policy override fields narrow authority but do not widen the parent/run permission ceiling.
preserved_contractrefs:
- 'ContractRef: Plans/FinalGUISpec.md#10.8 Human-in-the-loop approvals, Plans/Tools.md#10.7A Web-operation
  approval summary rules'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/FinalGUISpec.md
- Plans/Tools.md
```

### PS-022 - Requested Vs Effective Capability Disclosure

```yaml
plan_unit_id: PS-022
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "UI and runtime distinguish requested from effective permissioned capability state for tools, MCP, browser trust, project overrides, Persona profiles, and child ceilings, and disclose the governing layer on the owning surface."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-020
- PS-021
unblocks: []
acceptance_criteria:
- "PS-022 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The UI and the runtime show requested state apart from effective state for a tool, an MCP server or tool, browser trust, a project override, a Persona profile and a child ceiling."
- "The owning surface names the layer that governs the effective state."
- "The permission UI does not imply a terminal action is allowed while the effective permission or capability state is clamped."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: requested_effective_capability_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0022
preserved_exact_tokens:
- "Requested vs effective permissioned capability state"
- "PRECEDENCE-LAYERS"
- "#PRECEDENCE-LAYERS"
- "requested state"
- "effective state"
- "MCP server/tool availability"
- "browser trust/capability tiers"
- "/requested-vs-effective"
- "Section15"
- "terminal action"
negative_constraints:
- "The PRECEDENCE-LAYERS alias does not redefine the layer table."
- "Permission UI must not imply a terminal action is allowed when the effective permission or capability state is clamped."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md, PolicyRule:Decision_Policy.md§2"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Run_Modes.md"
- "Plans/Tools.md"
- "Plans/Section15_MVP_Promoted_Features_Spec.md"
```

### PS-023 - Granular Permission Rule Object Shape

```yaml
plan_unit_id: PS-023
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Granular permission rules may be simple action strings or objects containing pattern-based sub-rules that match invocation context such as file path, bash command string, or URL."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-019
unblocks: []
acceptance_criteria:
- "PS-023 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A granular permission rule is either a simple action string or an object whose pattern-based sub-rules match invocation context such as a file path, a bash command string or a URL."
- "Which invocation contexts a sub-rule may name beyond file path, bash command string and URL has provenance: gap; gap_note: PS-023 gives those three as examples without a closed list."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: granular_permission_rule_object
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0023
preserved_exact_tokens:
- "Granular rules"
- "GRANULAR-RULES"
- "allow"
- "ask"
- "deny"
- "file path"
- "read"
- "edit"
- "bash"
- "URL"
- "webfetch"
negative_constraints: []
preserved_contractrefs:
- "ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, PolicyRule:Decision_Policy.md§2"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/OpenCode_Deep_Extraction.md"
- "Plans/Decision_Policy.md"
```

### PS-024 - Wildcard Matching Ordering And Case Mode

```yaml
plan_unit_id: PS-024
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Wildcard matching defines star, question mark, optional trailing command portions, tool-family prefixes, definition-order last-match wins, path case sensitivity from resolved root semantics, and fail-closed behavior when stable roots cannot be determined."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-014
- PS-023
unblocks: []
acceptance_criteria:
- "PS-024 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Among matching wildcard rules the last rule in definition order wins."
- "Path case sensitivity follows the semantics of the resolved root, and where a stable canonical root cannot be determined the comparison fails closed instead of guessing a case mode."
- "Wildcard syntax covers star, question mark, optional trailing command portions and tool-family prefixes."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: wildcard_matching_case_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0024
preserved_exact_tokens:
- "Wildcard syntax and matching"
- "WILDCARD-SYNTAX"
- "*"
- "?"
- "git *"
- "github_*"
- "last matching rule wins"
- "case-sensitive"
- "case-insensitive"
- "bytewise case-sensitive"
- "fail closed"
negative_constraints:
- "If PM cannot determine a stable canonical root for a path comparison, it fails closed rather than guessing a case mode."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, PolicyRule:Decision_Policy.md§2"
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/WorktreeGitImprovement.md"
- "ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Executor_Protocol.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/OpenCode_Deep_Extraction.md"
- "Plans/FileSafe.md"
- "Plans/WorktreeGitImprovement.md"
- "Plans/Architecture_Invariants.md"
- "Plans/Executor_Protocol.md"
```

### PS-025 - Home Expansion Pattern Rule

```yaml
plan_unit_id: PS-025
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Home expansion applies only when ~ or $HOME appear at the start of a pattern; mid-pattern occurrences remain literal characters."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-024
unblocks: []
acceptance_criteria:
- "PS-025 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A pattern that begins with ~ or $HOME has that prefix expanded to the home directory."
- "A ~ or $HOME in the middle of a pattern stays a literal character and is not expanded."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: home_expansion_pattern_rule
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0025
preserved_exact_tokens:
- "Home expansion"
- "HOME-EXPANSION"
- "~"
- "$HOME"
- "start of a pattern"
- "literal characters"
negative_constraints:
- "Mid-pattern ~ and $HOME occurrences must be treated as literal characters."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-026 - External Directory Guard And Allowlist

```yaml
plan_unit_id: PS-026
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'external_directory compares canonical paths with the actual invocation''s working roots: a
  Project''s admitted roots, or the application chat folder plus places explicitly granted Read and change.
  Outside-root access checks the existing allowlist then configured allow/ask/deny, default ask, with no YOLO
  bypass. PS-145 permits only task-needed, visibly listed non-secret home-folder reads while FileSafe is on;
  that read exception creates no write root and excludes all Project folders, PM private data and credential/sign-in/mail/password-manager
  roots. FileSafe off removes the home-read exception. A source Project is read through project tools and can
  never be directly mutated from another scope, even by an external-directory approval.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-014
- PS-024
- PS-025
- PS-145
unblocks: []
acceptance_criteria:
- PS-026 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "An outside-root access checks the existing external-directory allowlist and then the configured allow, ask or deny, defaulting to ask, with no YOLO bypass."
- "The home-folder read exception covers only task-needed, visibly listed non-secret reads while FileSafe is on and creates no write root, and a listed non-secret file inside a Project folder, PM private data or a credential, sign-in, mail or password-manager root gets no home-read exception."
- "Turning FileSafe off removes the home-read exception."
- "A source Project reached from another scope is read through project tools and is never directly mutated, even with an external-directory approval."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_directory_guard_allowlist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0026
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N3/N6/N19
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- External directory guard
- EXTERNAL-DIR-GUARD
- external_directory
- 'Default: ask'
- external directory allowlist
- ~/.cargo/**
- /usr/local/include/**
negative_constraints:
- Only the explicit PS-145 read exception or a valid scoped root/allowlist may satisfy external_directory;
  mode alone never does.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N3/N6/N19: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Any tool invocation referencing a path outside active project working roots triggers
  the external_directory permission key with default ask, except paths on the external directory allowlist,
  whose entries support wildcard syntax.'
owner_hints:
- Plans/Permissions_System.md
```

### PS-027 - Always Approval Pattern Suggestions

```yaml
plan_unit_id: PS-027
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "An always approval derives a suggested scope from invocation context for bash, edit/read/glob/grep, webfetch/websearch, and webextract/webresearch/webcrawl/webmap, presents scope-bound choices, and binds canonical approval to approval_scope_key plus blocked-episode identity."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-005
- PS-023
- PS-026
unblocks: []
acceptance_criteria:
- "PS-027 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An always approval derives a suggested scope from the invocation context and presents scope-bound choices."
- "An always approval binds approval_scope_key plus its real owner identity: the existing Orchestrator blocked episode, or the PS-145 app thread, tool, request and target, rather than a UI session id."
- "The system does not silently mint a session-wide allow."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_205
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: always_approval_pattern_suggestion
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0027
preserved_exact_tokens:
- "Pattern suggestion contract (\"always\" approval)"
- "PATTERN-SUGGESTION"
- "always"
- "bash"
- "edit/read/glob/grep"
- "webfetch/websearch"
- "webextract/webresearch/webcrawl/webmap"
- "https://<domain>/*"
- "https://<actual-host>/*"
- "approval_scope_key"
- "blocked-episode identity"
negative_constraints:
- "The system must not silently mint a session-wide allow."
- "The canonical approval anchor is approval_scope_key plus blocked-episode identity rather than a UI session id."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-028 - Web Operation Derived Key Taxonomy

```yaml
plan_unit_id: PS-028
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Web operation permission keys derive from normalized domains and query categories rather than raw user-entered URLs, with explicit webextract, webresearch, webcrawl, webmap, and broad web*:* authoring vocabulary."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-023
- PS-024
- PS-027
unblocks: []
acceptance_criteria:
- "PS-028 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A web-operation permission key derives from the normalized domain or the query category, not from the raw user-entered URL."
- "A concrete web approval resolves to a normalized derived key even when it was authored through a wildcard family."
- "webextract keys use the domain, and webresearch keys use the query category."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: web_operation_key_derivation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0028
preserved_exact_tokens:
- "Web-operation permission-key derivation"
- "webextract:{domain}"
- "webresearch:{query_category}"
- "webcrawl:{domain}"
- "webmap:{domain}"
- "query_category ∈ {general, code, docs, news}"
- "web*:*"
- "registrable domain"
- "docs.example.com"
- "example.com"
negative_constraints:
- "Concrete approvals must resolve to normalized derived web permission keys."
- "Wildcard family authoring does not change the requirement that concrete approvals resolve to normalized derived keys."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FinalGUISpec.md#15.7 Permission approval card widget"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Tools.md"
- "Plans/FinalGUISpec.md"
```

### PS-029 - Web Operation Approval Visibility

```yaml
plan_unit_id: PS-029
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Default web-operation posture remains ask where network web tools are enabled, six web tools stay explicit, and extract/crawl/map fan-out is visible in permission cards and audit payloads rather than hidden behind generic webfetch."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-028
unblocks: []
acceptance_criteria:
- "PS-029 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "With network web tools enabled and no more specific policy applied, the default web-operation posture is ask."
- "For extract, crawl or map, the permission card and audit payload both expose the operation’s fan-out under its own tool identity."
- "An owner-defined contract alone cannot activate query/task pattern rules for search or research. Both an implemented matcher and validation evidence are also required."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: web_operation_approval_visibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0028
preserved_exact_tokens:
- "Default web-operation posture remains ask"
- "webextract"
- "webresearch"
- "webcrawl"
- "webmap"
- "webfetch"
- "websearch"
- "advanced matcher"
- "Crawl/map fan-out"
- "permission cards"
- "audit payloads"
negative_constraints:
- "Crawl/map fan-out must not be hidden behind generic webfetch."
- "Query/task pattern rules require a separate advanced-matcher owner contract before use."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FinalGUISpec.md#15.7 Permission approval card widget"
compatibility_only_notes:
- "Search/research may use query/task pattern rules only after the advanced matcher has an owner-defined contract and validation evidence."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-030 - Web Approval Summary Templates

```yaml
plan_unit_id: PS-030
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Approval cards render tool-specific summaries for websearch, webfetch/webextract, webresearch, and webcrawl/webmap using query preview, target host or URL, task summary, estimated source count, root URL, and page/depth caps."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-028
- PS-029
unblocks: []
acceptance_criteria:
- "PS-030 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: web_approval_summary_templates
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0028
preserved_exact_tokens:
- "websearch summary shows tool name + query preview"
- "webfetch/webextract summary shows tool name + target host/URL"
- "webresearch summary shows tool name + task summary + estimated source count when available"
- "webcrawl/webmap summary shows tool name + root URL + page/depth caps"
negative_constraints: []
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FinalGUISpec.md#15.7 Permission approval card widget"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-031 - Web Session Approval Semantics

```yaml
plan_unit_id: PS-031
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Web Once, For Session, Always, and Deny approvals preserve host-scoped follow-ons, wildcard-only MVP search/research, durable rule creation, and reject-all-pending cascade behavior under approval_scope_key and blocked-episode identity."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-005
- PS-027
- PS-028
unblocks: []
acceptance_criteria:
- "PS-031 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "For a web approval, Once covers only the current invocation. An Always decision binds its issuing request to the actual Orchestrator blocked episode or, for an ordinary app ask, the real thread, tool, request and target."
- "MVP uses wildcard session approval for search and research, and a For Session websearch or webresearch approval permits no unrelated file, shell or network mutation tool."
- "For a webcrawl session approval limited to a single normalized host, a follow-on crawl, map, extract or fetch is covered only if both the host pattern and tool-key semantics match. A second unapproved domain falls outside that grant."
- "Denying a web invocation rejects it and a second pending member of the same approval ask in its batch or session, with the same blocked episode and exact approval_scope_key. A separate pending ask with a different scope key is unaffected by that denial."
- "For an eligible web pattern, Always requires the person to choose the pattern and one offered scope without preselection. The resulting durable rule is revocable at the chosen owner."
- "A web session follow-on is covered only after the original grant and the follow-on's own pre-dispatch admission are verified independently and the follow-on's actual effect is tested against the approved declaration, alongside ordinary equality on every other member (PS-113 section 2.4). Once stays exact and reject cascade stays within the original ask and full key."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: web_session_approval_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0028
preserved_exact_tokens:
- "Once"
- "For Session"
- "Always"
- "Deny"
- "reject-all-pending"
- "approval_scope_key"
- "https://host.example/*"
- "https://docs.example.com/*"
- "MVP uses wildcard session approval for search/research"
- "Approving webcrawl For Session auto-approves crawl/map/extract/fetch"
negative_constraints:
- "For Session websearch and webresearch wildcard behavior does not permit unrelated file, shell, or network mutation tools."
- "Approving webresearch For Session does not create broad allow for unrelated tools."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-032 - Browser Capture And Auth Session Permission Boundary

```yaml
plan_unit_id: PS-032
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Ordinary BrowserSession capture requests for screenshot or PDF require session_granted approval and canonical permission storage values; protected AuthBrowserSession rejects capture, share, recording, inspection, persistence, agent/tool access, and programmatic clipboard regardless of ordinary-session approval, while permitting only foreground human interaction under its domain policy."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-010
- PS-022
- PS-031
unblocks: []
acceptance_criteria:
- "PS-032 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A screenshot or PDF capture on an ordinary BrowserSession needs session_granted approval and a canonical permission storage value."
- "The protected AuthBrowserSession rejects capture, share, recording, inspection, persistence, agent or tool access and programmatic clipboard even where an ordinary session is approved."
- "The protected AuthBrowserSession permits only foreground human interaction under its domain policy."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: browser_capture_permission_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0028
preserved_exact_tokens:
- "screenshot"
- "pdf"
- "session_granted"
- "always_allowed"
- "explicit_confirmation"
- "always-allowed"
- "session-granted"
- "explicit-confirmation"
- "trust-tier"
- "auth_session"
- "/copy/paste"
- "/share"
negative_constraints:
- "Do not revive the retired preview/browser trust-tier matrix."
- "Browser implementation-readiness details stay with browser owner docs, not Permissions implementation ownership."
- "The preserved auth_session, copy/paste, and share tokens are source-lineage only and grant no protected AuthBrowserSession capability."
preserved_contractrefs: []
compatibility_only_notes:
- "UI/source aliases always-allowed, session-granted, and explicit-confirmation are lineage labels only."
stale_retired_dispositions:
- "Retired preview/browser trust-tier matrix is not revived by browser-session permission tiers."
- "Legacy auth_session normal capture/share/clipboard behavior is retired by the protected AuthBrowserSession boundary."
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-033 - Special Guard Synthetic Key Family

```yaml
plan_unit_id: PS-033
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Special guards are synthetic permission keys tied to behavioral conditions rather than specific tools and are evaluated in addition to tool-specific permissions."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-019
unblocks: []
acceptance_criteria:
- "PS-033 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A special guard is not bound to a specific tool: when its behavioural condition holds for invocations of two different tools, the same synthetic permission key is evaluated in both."
- "A special guard is evaluated in addition to the tool-specific permissions of the invocation, so both results take part in the decision."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: special_guard_family
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0029
preserved_exact_tokens:
- "Special guards"
- "SPECIAL-GUARDS"
- "synthetic permission keys"
- "behavioral condition"
negative_constraints: []
preserved_contractrefs:
- "ContractRef: PolicyRule:Decision_Policy.md§2"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-034 - Doom Loop Guard

```yaml
plan_unit_id: PS-034
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "doom_loop triggers when the same tool is called with identical input three consecutive times, defaults to ask, pauses or denies in headless mode, and allows configurable threshold and action."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-033
unblocks: []
acceptance_criteria:
- "PS-034 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Within a single run or session, the third consecutive call of the same tool with identical input triggers doom_loop at its default threshold of three, and the default action is ask."
- "With the guard configured for four repetitions, three consecutive identical calls in one session do not trigger doom_loop. The fourth triggers its configured action."
- "In headless mode an ask with no available human decision route denies the call and the tool is not executed, while an ask surfaced through an active HITL approval gate for the current blocked episode can still reach a person."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: doom_loop_guard
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0030
preserved_exact_tokens:
- "doom_loop"
- "GUARD-DOOM-LOOP"
- "identical input three consecutive times"
- "3×"
- "possible loop"
- "once"
- "for session"
- "always"
- "abort the run"
- "threshold = 3"
negative_constraints:
- "Headless mode cannot wait for an unavailable approval and therefore denies when the guard requires ask."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-035 - External Directory Guard Evaluation

```yaml
plan_unit_id: PS-035
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'external_directory compares canonical paths with the actual invocation''s working roots: a
  Project''s admitted roots, or the application chat folder plus places explicitly granted Read and change.
  Outside-root access checks the existing allowlist then configured allow/ask/deny, default ask, with no YOLO
  bypass. PS-145 permits only task-needed, visibly listed non-secret home-folder reads while FileSafe is on;
  that read exception creates no write root and excludes all Project folders, PM private data and credential/sign-in/mail/password-manager
  roots. FileSafe off removes the home-read exception. A source Project is read through project tools and can
  never be directly mutated from another scope, even by an external-directory approval.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-026
- PS-033
- PS-145
unblocks: []
acceptance_criteria:
- PS-035 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "For an otherwise eligible operation on an outside-root path with no applicable allowlist entry or read exception, the external_directory guard applies its configured action in Regular and YOLO, with ask as the default."
- "In app chat with FileSafe on, a task-needed, visibly listed non-secret file under the user’s home, outside the working roots and all excluded locations, qualifies for reading without the extra outside-root ask and creates no write root. With no other grant or allowlist entry, disabling FileSafe or moving the test file outside both home and the working roots makes the guard apply its configured outside-root action."
- "A direct write into a source Project from outside its scope remains denied even with an external-directory approval."
- "The guard checks canonical paths against the current invocation’s admitted roots. In app chat, a Read only grant does not turn a place into a write root."
- "An otherwise eligible cross-Project read goes through project tools when the requester has other_projects_read for the requested Project set and the source permits reading. Withholding either permission keeps that read outside the grant."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_directory_guard_runtime
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0031
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N3/N6/N19
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- external_directory
- GUARD-EXTERNAL-DIR
- project working roots
- 'Default action: ask'
- external directory allowlist
- allow
- ask
- deny
- allowlist
negative_constraints:
- Only the explicit PS-145 read exception or a valid scoped root/allowlist may satisfy external_directory;
  mode alone never does.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N3/N6/N19: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: external_directory triggers when a tool references a path outside project working
  roots, checks the external directory allowlist first, and otherwise applies the configured allow, ask, or
  deny action.'
owner_hints:
- Plans/Permissions_System.md
```

### PS-036 - External Publish Guard Coverage

```yaml
plan_unit_id: PS-036
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: external_publish_side_effect remains the exact-target admission point for DockerHub repository
  create/image push and managed template-repository create/push. Regular asks for each unapproved effect. Task-scoped
  YOLO or an applicable PS-147 build grant records the PS-146 authority without an additional publication yes;
  capability, auth, target/privacy, FileSafe, trust, currentness and remote reconciliation still run.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-009
- PS-033
- PS-146
- PS-147
unblocks: []
acceptance_criteria:
- PS-036 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "DockerHub repository creation, DockerHub image push and managed template-repository create or push each pass the external_publish_side_effect exact-target admission point."
- "In Regular mode an unapproved publish effect asks."
- "Capability, auth, target and privacy, FileSafe, trust, currentness and remote reconciliation still run for an effect with task-scoped YOLO or build-grant authority."
- "An ordinary tool allow is not target identity, capability or secret authority."
- "An otherwise admitted publish effect under task-scoped YOLO or an applicable PS-147 build grant records its PS-146 authority, and no additional publication confirmation is asked for that effect."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_guard_non_bypassable
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0032
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- external_publish_side_effect
- DockerHub repository creation
- DockerHub image push
- managed remote template repository
- managed Unraid template repository
- 'Default action: ask'
- non-bypassable
- yolo
- scope-bound approval reuse
- generic prior allows
negative_constraints:
- Ordinary tool allow is not target identity, capability or secret authority.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: external_publish_side_effect covers DockerHub repository creation, autonomous DockerHub
  image push, managed remote template repository creation, and managed Unraid template repository remote push
  as non-bypassable remote side-effect approvals.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Containers_Registry_and_Unraid.md
```

### PS-037 - External Publish Approval And Failure Presentation

```yaml
plan_unit_id: PS-037
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: A direct user click approves only its named exact remote effect. Chained effects are evaluated
  separately in execution order, asking in Regular unless that effect already has applicable authority; YOLO
  publication and build-granted operations use PS-146/147 without repeated clicks. Every refusal names the
  blocked step, guard and canonical recovery actions inline and in chat/evidence.
gui_related: true
gui_classification_reason: This unit defines user-visible permission disclosure, approval presentation, settings
  help, GUI references, or compact surface behavior.
split_recommended: false
depends_on:
- PS-036
- PS-146
- PS-147
unblocks: []
acceptance_criteria:
- PS-037 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A direct user click approves only the exact remote effect it names, not a different remote side effect in the same chained flow."
- "Chained effects are evaluated one by one in execution order."
- "Every refusal names the blocked step, the guard and the canonical recovery actions inline and in the chat and evidence output."
- "The same chained step asks in Regular when it has no applicable authority, and asks nothing when task YOLO or an applicable build grant already covers it under PS-146/147."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_failure_presentation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0032
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- direct user click
- exact remote side effect
- separate approval step
- execution order
- Failure presentation
- blocked remote step
- guard name
- recovery actions
- Docker Manager
- orchestrator surfaces
- chat/evidence output
negative_constraints:
- A direct click approval must not authorize a different remote side effect in the same chained flow.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: A direct user click approves only the exact remote side effect named by that control,
  chained remote side effects require separate approvals in execution order, and blocked or rejected runtime
  errors identify the blocked step, guard, and recovery actions inline and in chat/evidence output.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/FinalGUISpec.md
```

### PS-038 - Tool Permission Key Taxonomy

```yaml
plan_unit_id: PS-038
unit_type: reference
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Tool permission key taxonomy and preset vocabulary remain owned by Permissions, while approval-card summaries and session-approval behavior are owned by Ask flow semantics and durable always reuse remains inspectable through permission/audit surfaces."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-019
- PS-028
unblocks: []
acceptance_criteria:
- "PS-038 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Every tool permission key and preset name a permission rule can name appears in the taxonomy and preset vocabulary owned by Permissions."
- "A durable always approval stays inspectable through the permission and audit surfaces."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: tool_permission_key_taxonomy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0033
preserved_exact_tokens:
- "Tool permission keys"
- "tool permission-key taxonomy"
- "preset vocabulary"
- "deny"
- "once"
- "for session"
- "always"
- "question default `allow` only when HITL is available"
- "read_only"
- "plan"
- "websearch"
- "webfetch"
- "webextract"
- "webresearch"
- "webcrawl"
- "webmap"
- "blocked_reason_code"
- "allowed_action_ids[]"
- "status: \"unavailable\""
negative_constraints: []
preserved_contractrefs:
- "ContractRef: Plans/FinalGUISpec.md#15.7 Permission approval card widget"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-039 - Ask Flow Web Summary Ownership

```yaml
plan_unit_id: PS-039
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Web tool permission keys, approval-card summary templates, session-approval semantics, and exact approval-card cross-reference targets remain canonical in Permissions and must not be reinvented from thin tool descriptions or stale Ask UI links."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-030
- PS-031
unblocks: []
acceptance_criteria:
- "PS-039 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The web approval summary contract points its renderer to FinalGUISpec §15.7, Permission approval card widget."
- "A webcrawl approval summary shows the tool name, root URL and page/depth caps."
- "Granting webresearch for the current session leaves unrelated tools outside that grant."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: ask_flow_web_summary_owner_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0034
preserved_exact_tokens:
- "Ask flow semantics"
- "Web tool permission keys"
- "approval-card summary templates"
- "session-approval semantics"
- "stale Ask UI links"
negative_constraints:
- "Web tool permission keys, approval-card summary templates, and session-approval semantics must not be re-invented from thin tool descriptions or stale Ask UI links."
preserved_contractrefs:
- "ContractRef: Plans/FinalGUISpec.md#15.7 Permission approval card widget"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-040 - Ask Flow Preset Carry Through

```yaml
plan_unit_id: PS-040
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Ask flow preset behavior carries TODO, plan-mode web, batch webfetch, four-tier approval ladder, web tool visibility, strict read_only/no-network options, blocked/unavailable payload fields, and skill/lsp/question/todo/web keys through permission presets."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-038
- PS-039
unblocks: []
acceptance_criteria:
- "PS-040 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission preset carries plan-mode web, batch webfetch, the four-tier approval ladder, web tool visibility, the strict read_only/no-network options, the blocked and unavailable payload fields, and the skill, lsp, question and web keys."
- "Plan-mode permission behaviour takes the web tools out of any blanket deny."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: ask_flow_preset_carrythrough
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0034
preserved_exact_tokens:
- "todowrite"
- "todoread"
- "blanket-denied"
- "Batch webfetch canon"
- "four-tier approval ladder"
- "question default allow only when HITL is available"
- "six web tools"
- "read_only/no-network"
- "skill"
- "lsp"
- "question"
- "todo"
- "web"
negative_constraints:
- "Plan-mode permission behavior removes web tools from any blanket deny."
preserved_contractrefs: []
compatibility_only_notes:
- "TODO behavior is locked so todowrite and todoread use the normalized TODO schema."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-041 - Approval Ladder Durable Always Path

```yaml
plan_unit_id: PS-041
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Approval UI preserves deny, once, for session and always. Once covers one invocation; for session
  is ephemeral under approval_scope_key. Always requires a person's explicit pattern and non-preselected This
  project, This computer or Everywhere scope, writes a revocable owner record through create_project_rule/create_computer_rule/create_global_rule,
  and is never inferred from YOLO. No-project hides This project. Paths are never Everywhere. PS-144 governs
  source-origin acceptance; it is separate from durable Always and executable trust.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
split_recommended: false
depends_on:
- PS-019
- PS-023
- PS-027
- PS-144
unblocks: []
acceptance_criteria:
- PS-041 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Once covers one invocation, and for session is ephemeral under approval_scope_key."
- "Always requires a person's explicit pattern and a non-preselected This project, This computer or Everywhere scope, and a path rule never offers or writes Everywhere."
- "The Always decision writes a revocable owner record through create_project_rule, create_computer_rule or create_global_rule."
- "Always is never inferred from YOLO, and a no-project context hides This project."
- "The Always decision records the explicit level beside the selected rule's scope_key, which serializes under PS-113 sections 1.3 and 3.1, and the approval UI keeps the PS-056 durable metadata consistent with it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: approval_ladder_durable_always
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S15/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Approval UX, recovery, and audit visibility
- deny
- once
- for session
- always
- approval_scope_key
- Project
- Global
- canonical permissions storage
- FileSafe allowlists
- one-off UI side effects
- This project
- This computer
- Everywhere
- create_computer_rule
negative_constraints:
- Durable approval must not be implemented through ad-hoc FileSafe allowlists or one-off UI side effects.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
```

### PS-042 - Blocked Recovery Payload Routing

```yaml
plan_unit_id: PS-042
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Blocked-action recovery uses blocked_reason_code plus ordered allowed_action_ids and surfaces only canonical actions for permission policy, FileSafe, unavailable MCP, unavailable providers/services, and headless ask denial."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-008
unblocks: []
acceptance_criteria:
- "PS-042 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A blocked-action recovery payload carries blocked_reason_code and the ordered allowed_action_ids."
- "A UI surface renders only the canonical allowed actions of the payload."
- "A blocked recovery presents direct actions rather than a passive error string."
- "A blocked action on the headless ask denial ground surfaces only the canonical actions for that ground, together with its blocked_reason_code."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: blocked_recovery_action_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
preserved_exact_tokens:
- "Blocked-action recovery"
- "blocked_reason_code"
- "allowed_action_ids[]"
- "FileSafe"
- "unavailable MCP"
- "unavailable providers"
- "headless ask denial"
- "open_permissions"
- "open_filesafe_settings"
- "approve_once"
- "filesafe_add_rule"
negative_constraints:
- "Blocked recovery must be direct rather than a passive error string."
- "UI surfaces render only canonical allowed actions."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FileSafe.md"
- "Plans/FinalGUISpec.md"
```

### PS-043 - Permission Evidence Audit Visibility

```yaml
plan_unit_id: PS-043
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission prompts, denials, approvals, and blocked outcomes write operational evidence to the audit stream and appear in both concise collapsible thread transparency and a dedicated log/audit inspector. Amended 2026-10-31 (DL-270): the dedicated log/audit inspector is the log and audit inspector of F3-148, and a row will open the record inspector (F3-666) once its own production wiring row lands; pm inspect, pm tail and pm export read the same permission and audit records. On-demand payload reads resolve a payload reference through the payload store (SP-337) under the same redaction profile."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-007
unblocks: []
acceptance_criteria:
- "PS-043 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission prompt, denial, approval or blocked outcome writes its operational evidence to the audit stream."
- "The same evidence appears in the concise collapsible in-thread transparency and in the dedicated log and audit inspector."
- "Chat transparency is not the only place the operational history can be inspected, and the dedicated inspector does not replace the lightweight thread transparency."
- "pm inspect, pm tail and pm export read the same permission and audit records."
- "An on-demand payload read for a permission or audit row resolves that row's payload reference through the payload store, and the dereferenced payload is presented under the same redaction profile as the record, so a profile that redacts the record redacts its payload too."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_audit_visibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
preserved_exact_tokens:
- "Permission prompts"
- "denials"
- "approvals"
- "blocked outcomes"
- "audit stream"
- "concise, collapsible in-thread transparency"
- "dedicated log/audit inspector"
- "search"
- "filtering"
- "drill-down"
- "on-demand payload reads"
negative_constraints:
- "Chat transparency must not be the only place to inspect operational history."
- "The dedicated inspector must not replace lightweight thread transparency."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-044 - Question TODO Task Permission Boundary

```yaml
plan_unit_id: PS-044
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Question, todowrite, todoread, user-facing task behavior, and todo-tool availability keep schemas in their owner contracts while Permissions owns allow/ask/deny posture, inherited ceilings, blocked/unavailable payloads, and audit visibility."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-040
unblocks: []
acceptance_criteria:
- "PS-044 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The question, todowrite and todoread schemas stay in their owner contracts, while Permissions owns their allow, ask and deny posture."
- "The permission layer does not redefine the question or task schemas locally."
- "Inherited ceilings, the blocked and unavailable payloads, and audit visibility stay with Permissions for these tools."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: question_todo_task_permission_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
preserved_exact_tokens:
- "question"
- "todowrite"
- "todoread"
- "task"
- "todo-tool"
- "Deep Plan markdown"
- "normalized TODO projection"
- "active thread/run"
negative_constraints:
- "The permission layer must not redefine question, TODO, or task schemas locally."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md#8.1 Canonical planning model, ContractName:Plans/storage-plan.md#4.3 Plan and TODO state, ContractName:Plans/Contracts_V0.md#1.1 Assistant worktree seglog events"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/assistant-chat-design.md"
- "Plans/storage-plan.md"
- "Plans/Contracts_V0.md"
```

### PS-045 - Batch Web Approval Inputs And Timeout

```yaml
plan_unit_id: PS-045
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Batch web approval preserves domain prompt semantics, required URL list bounds, concurrency limits, continue_on_error default, For Session domain grants, and locked batch timeout formula individual_timeout times min(url_count, 5) capped at 600 seconds."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-031
unblocks: []
acceptance_criteria:
- "PS-045 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A batch web approval shows one confirmation prompt that lists all unique domains in the batch."
- "The batch timeout is individual_timeout times min(url_count, 5), capped at 600 seconds."
- "The batch timeout formula is locked and is not silently replaced."
- "When For Session is chosen on a batch web approval, all listed domains in the batch are granted for that session."
- "A For Session batch grant covers a later single webfetch read or webextract extract on each listed domain, or a later batch only when every actual member qualifies. Each member's class and derived axis are checked independently, and a member whose full current effect, ordered browser actions included, is not affirmatively classified as a host-scoped read is refused batch coverage and goes through its normal authority checks (PS-113 section 2.4, T-149)."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: batch_web_approval_timeout
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
preserved_exact_tokens:
- "single confirmation prompt showing all unique domains in the batch"
- "urls: string[]"
- "min 1, max 50"
- "concurrency?: number"
- "default 3"
- "max 10"
- "continue_on_error?: boolean"
- "default true"
- "For Session grants all listed domains for that session"
- "individual_timeout × min(url_count, 5)"
- "cap 600s"
negative_constraints:
- "Batch timeout formula is locked and must not be silently replaced."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-046 - HITL Approval Scope Fields And Labels

```yaml
plan_unit_id: PS-046
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Shared HITL approval ladder alignment carries approval_scope_key, blocked_sequence, execution_entity_id, lane_id, package_id, account_id, Deny/Once/For session/Always labels, and ordered allowed actions without same-session widening."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-005
- PS-042
unblocks: []
acceptance_criteria:
- "PS-046 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The approval ladder carries approval_scope_key, blocked_sequence, execution_entity_id, lane_id, package_id and account_id with the Deny, Once, For session and Always labels."
- "Approval scope does not silently become same-session when lanes are parallel."
- "Session-wide approval policy stays distinct from blocked-episode approval."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: hitl_approval_scope_fields
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0035
preserved_exact_tokens:
- "Shared approval-ladder alignment"
- "approval_scope_key"
- "blocked_sequence"
- "execution_entity_id"
- "lane_id"
- "package_id"
- "account_id"
- "Deny"
- "Once"
- "For session"
- "Always"
- "ordered `allowed_action_ids[]`"
- "lane/package/account scope"
negative_constraints:
- "Approval scope must not silently become same-session if lanes are parallel."
- "Session-wide approval policy must remain distinct from blocked-episode approval."
preserved_contractrefs:
- "ContractRef: Plans/human-in-the-loop.md#Shared approval-ladder alignment (2026-04-04)"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/human-in-the-loop.md"
```

### PS-047 - Plan Mode And Read Only Default Split

```yaml
plan_unit_id: PS-047
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Plan mode and Read-only are distinct permission concepts: Plan may allow information-gathering read/search/question/web operations while denying mutation, and strict read_only/no-network may deny web operations explicitly."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-020
- PS-040
unblocks: []
acceptance_criteria:
- "PS-047 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "In Plan mode a task-file edit is denied, while a write to an authorized planning or To-Do record can proceed through its owner command."
- "Entering Plan mode does not itself deny the web family. A strict offline read-only preset can explicitly deny those same web operations."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: plan_readonly_default_split
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0036
preserved_exact_tokens:
- "Deterministic defaults"
- "Plan mode"
- "Read-only preset"
- "deny-all-except-read"
- "information-gathering tools"
- "external-read web work"
- "websearch"
- "webresearch"
- "webfetch"
- "webextract"
- "webcrawl"
- "webmap"
- "read_only"
- "plan"
negative_constraints:
- "Plan mode must not be treated as deny-all-except-read."
- "Entering plan mode must not auto-deny web operations as a family."
- "read_only and plan must not be treated as synonyms."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-048 - Permission Settings Web Rows And Provider Help

```yaml
plan_unit_id: PS-048
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission settings surfaces render web tool rows individually, granular editor help includes host/domain pattern examples, session help explains wildcard versus host-scoped approval, and provider settings explain API-key and fallback ordering behavior."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-047
unblocks: []
acceptance_criteria:
- "PS-048 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_settings_web_rows_provider_help
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0036
preserved_exact_tokens:
- "Permission settings surfaces"
- "web tool rows individually"
- "https://docs.rs/*"
- "https://developer.mozilla.org/*"
- "/crawl/map/read"
- "Exa"
- "Tavily"
- "Firecrawl"
- "DuckDuckGo fallback"
- "provider ordering"
negative_constraints:
- "Provider fallback help must not imply that API-key requirements are uniform across providers."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-049 - Automation First And Deterministic Gate Wording

```yaml
plan_unit_id: PS-049
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Automation-first is the baseline permission posture for non-interactive execution; compatibility defaults and nondeterministic gate phrases are compatibility notes only and do not weaken required owner-doc enforcement."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-047
unblocks: []
acceptance_criteria:
- "PS-049 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A non-interactive execution runs on the automation-first baseline posture, and the regular mode and visual_mode = auto defaults do not change it into a visible-first or mandatory-approval flow."
- "A compatibility default does not silently prefer visible runs or mandatory approvals where the effective policy supports automation-first execution."
- "The gate phrases Execution contract (recommended) and targeted for future enforcement stay compatibility notes only, and they do not weaken the enforcement that the owner doc requires."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: automation_first_gate_wording
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0036
preserved_exact_tokens:
- "Automation-first"
- "non-interactive execution"
- "HTE-by-default"
- "visible-first local runs"
- "regular"
- "/HTE"
- "visual_mode = auto"
- "mandatory approvals"
- "allowed_action_ids[]"
- "Execution contract (recommended)"
- "targeted for future enforcement"
negative_constraints:
- "Compatibility defaults must not silently prefer visible runs or mandatory approvals when effective policy supports automation-first execution."
- "Nondeterministic gate language does not weaken required owner-doc enforcement."
preserved_contractrefs: []
compatibility_only_notes:
- "HTE-by-default, visible-first local runs, regular, /HTE, and visual_mode = auto are compatibility defaults in this context."
- "Execution contract (recommended) and targeted for future enforcement are compatibility notes only."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-050 - Resolution Algorithm Composition

```yaml
plan_unit_id: PS-050
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: One admission pipeline builds explicit application/Project identity and canonical target context,
  composes mode and all applicable ceilings/rules, evaluates PS-146 ordinary publication or PS-147 build authority,
  and then intersects every PS-148 retained guard and capability. It persists immutable requested/effective
  evidence and actual authority source, rechecks changed hook arguments and final targets immediately before
  local or remote dispatch, and executes only final allow. App snapshots use PS-145 rather than fabricated
  node/Project identities. An ask, deny, missing authority, stale target, unavailable capability or failed
  audit append executes nothing.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-020
- PS-021
- PS-022
- PS-026
- PS-036
- PS-144
- PS-145
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-050 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "For a publication or build effect, the pipeline first composes mode and ceilings for the actual app or Project context, evaluates the applicable PS-146 publication or PS-147 build authority, then intersects every PS-148 retained guard and capability."
- "Before an allowed invocation reaches dispatch, the pipeline persists the immutable requested and effective decision evidence with its actual authority source. A failed required audit append leaves the underlying tool uncalled."
- "Immediately before local or remote dispatch, the pipeline rechecks changed hook arguments and final targets. A stale target or any decision short of final allow leaves the tool unexecuted."
- "With working audit storage, ask, deny, blocked, unavailable and capability-failed decisions each leave audit evidence of the outcome and make zero calls to the underlying tool."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_resolution_algorithm
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0037
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0038
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S13/Y1/O1–O3/N1/N27
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Resolution algorithm
- Composition with precedence layers
- mode layer
- ask
- plan
- yolo
- non-bypassable guards
- requested_permission_state
- effective_permission_state
- downgrade_reason
- permission_snapshot_id?
- blocked_reason_code
- allowed_action_ids[]
- Dispatch only when the final effective decision is allow
negative_constraints:
- ask, deny, blocked, unavailable, or capability-failed outcomes must emit audit evidence and must not call
  the underlying tool.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md, ContractName:Plans/Executor_Protocol.md,
  ContractName:Plans/Contracts_V0.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/Run_Modes.md
- Plans/Tools.md
- Plans/Executor_Protocol.md
- Plans/Contracts_V0.md
```

### PS-051 - Banned Command Full String Check

```yaml
plan_unit_id: PS-051
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Banned-command evaluation scans the full command string, including shell metacharacters and substitution forms, and denies commands whose arguments contain banned destructive sequences even when the first token is allowed."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-024
unblocks: []
acceptance_criteria:
- "PS-051 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A command whose arguments contain a banned destructive sequence is denied even though its first token is allowed."
- "The evaluation scans the full command string, including shell metacharacters and the substitution forms $() and backticks."
- "A first-token-only check is not used."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: banned_command_full_string
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0039
preserved_exact_tokens:
- "Banned-command full-string check"
- "full command string"
- "first token"
- ";"
- "&&"
- "||"
- "|"
- "$()"
- "backticks"
- "First-token-only checking is prohibited"
negative_constraints:
- "First-token-only checking is prohibited."
- "A command that passes a first-token allowlist but contains a banned destructive sequence in arguments is still denied."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Tools.md"
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FileSafe.md"
- "Plans/Tools.md"
- "Plans/Executor_Protocol.md"
- "Plans/Architecture_Invariants.md"
```

### PS-052 - Hook Recheck Before Dispatch

```yaml
plan_unit_id: PS-052
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Arg-touching hooks require permission checks on the original invocation and the modified invocation before dispatch, in the required order from context normalization through final dispatch."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-016
- PS-050
unblocks: []
acceptance_criteria:
- "PS-052 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An arg-touching hook gets a permission check on the original invocation and another on the modified invocation, both before dispatch."
- "The dispatch layer does not call the underlying tool until both checks pass on the final argument set."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: hook_recheck_before_dispatch
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0040
preserved_exact_tokens:
- "Hook re-check and execution-path invariance"
- "policy.may_execute_tool()"
- "arg-touching hooks"
- "Re-run permission checks"
- "Dispatch only if the re-check passes"
negative_constraints:
- "The dispatch layer must not call the underlying tool implementation until both checks pass on the final argument set."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Plugins_System.md, ContractName:Plans/Tools.md"
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Plugins_System.md"
- "Plans/Tools.md"
- "Plans/Executor_Protocol.md"
- "Plans/Architecture_Invariants.md"
```

### PS-053 - Shell Isolation Owner Boundary

```yaml
plan_unit_id: PS-053
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Shell and session process environment isolation is jointly owned by orchestrator-subagent integration and Tools; Permissions consumes that invariant for agent and crew execution context without defining shell lifecycle behavior."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-050
unblocks: []
acceptance_criteria:
- "PS-053 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Shell and session process environment isolation is jointly owned by orchestrator-subagent integration and Tools, not by Permissions."
- "Permissions takes that isolation invariant for the agent and crew execution context without defining shell lifecycle behaviour."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: shell_isolation_owner_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0041
preserved_exact_tokens:
- "Shell environment isolation routing"
- "shell/session processes"
- "jointly owned"
- "agent/crew execution context"
- "does not define shell lifecycle behavior itself"
negative_constraints: []
preserved_contractrefs:
- "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Tools.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/orchestrator-subagent-integration.md"
- "Plans/Tools.md"
```

### PS-054 - Cleanup Sensitive Retention Approval Gate

```yaml
plan_unit_id: PS-054
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Cleanup-sensitive approval and retention checks are permission-visible: active-run ownership, unresolved blocked recovery, required safe-point restore, unresolved conflict inspection, or newer lineage dependency keep targets retained, suspect, or restoring rather than cleanup_eligible."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-042
- PS-053
unblocks: []
acceptance_criteria:
- "PS-054 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A target with active-run ownership, unresolved blocked recovery, a required safe-point restore, unresolved conflict inspection or a newer lineage dependency stays retained, suspect or restoring rather than cleanup_eligible."
- "A cleanup approval card does not present destructive cleanup as safe merely because the target is old."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: cleanup_retention_approval_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0041
preserved_exact_tokens:
- "Cleanup-sensitive approval"
- "retention checks"
- "active-run ownership"
- "unresolved blocked recovery"
- "required safe-point restore"
- "unresolved conflict inspection"
- "newer lineage dependency"
- "retained"
- "suspect"
- "restoring"
- "cleanup_eligible"
negative_constraints:
- "Approval cards must not offer destructive cleanup as if age alone made it safe."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-055 - Permission Storage Layer Stack

```yaml
plan_unit_id: PS-055
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Durable permission rules have Everywhere home at the settings-home writer, Computer home at
  its execution Server/Host owner, Project home in its existing permissions TOML and Persona/profile home at
  its existing owner; session approvals remain ephemeral. Global user-config TOML is a compatibility import/read-only
  Everywhere projection, never a second writer. Computer path rules never sync to Everywhere. PS-144 defines
  CAS, revocation and owner copy contributions.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-020
- PS-021
- PS-144
unblocks: []
acceptance_criteria:
- PS-055 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Session approvals stay ephemeral, and each of Everywhere, Computer, Project and Persona keeps its own durable writer."
- "The global user-config TOML is a compatibility import and read-only Everywhere projection, never a second writer."
- "A Computer path rule never syncs to Everywhere."
- "Of two same-revision rule creates at one owner, the second returns a closed refusal and the stored rule keeps the revision/hash the first wrote instead of being overwritten."
- "A revoke request goes to the rule's owning writer binding the actor, the explicit level/key, the rule_id and the expected owning revision/hash, and its result is the durable rule/revision/hash or a closed refusal."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_storage_layers
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0042
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S7/S8/S15/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Persistence and storage
- PERSISTENCE
- Global
- Project
- Persona
- Session
- ~/.config/puppet-master/permissions.toml
- <project_root>/.puppet-master/permissions.toml
- default_permissions_profile
- permission-profiles
- In-memory session cache
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§2, ContractName:Plans/Personas.md#STORAGE-LAYOUT'
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 S7/S8/S15/S16: current behavior is the replacement canonical_text; superseded source remains
  lineage only. Superseded clause: Permission configuration is stored across durable global, project, and persona
  layers plus an ephemeral in-memory session layer with the specified locations, TOML format, and lifetimes.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Decision_Policy.md
- Plans/Personas.md
```

### PS-056 - Durable Approval Record Metadata

```yaml
plan_unit_id: PS-056
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: create_project_rule, create_computer_rule and create_global_rule persist durable rules at the
  explicit Project, tagged Computer or Everywhere owner with rule_id, tool_pattern, action, scope_key, created_at
  and created_by_thread_id plus issuer/origin/acceptance and revision metadata. Legacy global command spelling
  targets Everywhere after normalization. Current owner revision CAS and canonical revoke/update by rule_id
  apply; projection files do not become writers and no path rule may target Everywhere. rule_id is a lowercase hyphenated RFC 9562 UUID, generated once at create (by the request or else by the owner), unique at its owner, never derived from tool_pattern and never reused; a rule created before this form keeps its original rule_id, which update, reorder, delete and revoke still accept unchanged. A newly minted scope_key serializes under PS-113 sections 1.3 and 3.1, and the level, rule_id, creation actor, audit, revision, issuer and origin metadata above stay outside the key.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-041
- PS-055
- PS-144
unblocks: []
acceptance_criteria:
- PS-056 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A durable rule persisted by create_project_rule, create_computer_rule or create_global_rule carries rule_id, tool_pattern, action, scope_key, created_at and created_by_thread_id plus issuer, origin, acceptance and revision metadata."
- "rule_id is a lowercase hyphenated UUID generated once at create, unique at its owner, never derived from tool_pattern and never reused."
- "Revoke and update find a rule by its rule_id, and a rule created before this form keeps its original rule_id."
- "A rule update runs against the current owner revision under CAS, projection files do not become writers, and no path rule may target Everywhere."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: durable_approval_record_metadata
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0042
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S15/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- create_project_rule
- create_global_rule
- metadata-bearing records
- tool_pattern
- action
- scope_key?
- created_at
- created_by_thread_id
- File-level TOML projections
negative_constraints:
- Simpler per-tool TOML projections must not replace stored rule identity and audit metadata.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
```

### PS-057 - TOML Permission Config Format

```yaml
plan_unit_id: PS-057
unit_type: reference
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permissions TOML format shows separate examples for simple per-tool scalar permissions, granular tool tables, scalar guard actions, and the external directory allowlist and doom loop threshold using default guard actions. Each load parses the accepted TOML with the owner parser registered for its edition, a live edit invalidates cached matches, and an unmappable legacy entry falls back conservatively (PS-113 section 2.3)."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-055
unblocks: []
acceptance_criteria:
- "PS-057 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: toml_permission_format
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0043
preserved_exact_tokens:
- "TOML format"
- "[tools]"
- "read = \"allow\""
- "edit = \"ask\""
- "bash = \"ask\""
- "webfetch = \"allow\""
- "[tools.bash]"
- "git *"
- "npm *"
- "rm *"
- "[tools.read]"
- "*.env"
- "*.env.*"
- "*.env.example"
- "[guards]"
- "doom_loop"
- "external_directory"
- "external_publish_side_effect"
- "[guards.external_directory]"
- "[guards.doom_loop]"
- "threshold = 3"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-058 - Redb Tool Permissions Projection

```yaml
plan_unit_id: PS-058
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The resolved active-session permission set may be persisted to redb config:v1 under tool_permissions only as a compatibility projection; TOML files remain the durable source of truth."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-055
unblocks: []
acceptance_criteria:
- "PS-058 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The active-session permission set persisted to redb under config:v1 at tool_permissions is only a compatibility projection: the Project rules keep their existing permissions TOML owner and Everywhere keeps the settings-home writer, and the redb key replaces neither."
- "The redb tool_permissions key does not become the durable source of truth."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: redb_tool_permissions_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0044
preserved_exact_tokens:
- "Config key in redb"
- "config:v1"
- "tool_permissions"
- "Plans/Tools.md §10.1"
- "TOML files"
- "durable source of truth"
- "redb key"
- "projection"
negative_constraints:
- "The redb tool_permissions key must not become the durable source of truth."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Tools.md"
compatibility_only_notes:
- "The redb key is a compatibility projection for the existing config schema."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Tools.md"
```

### PS-059 - Effective State Disclosure And Stale Projection Gate

```yaml
plan_unit_id: PS-059
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission effective-state disclosure separates inherited, overridden, requested, effective, honored, skipped, clamped, projection_freshness, and projection_health, and stale or degraded projections do not become authoritative or bypass mutating-action revalidation."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings help, GUI references, or compact surface behavior."
split_recommended: false
depends_on:
- PS-022
- PS-042
unblocks: []
acceptance_criteria:
- "PS-059 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The effective-state disclosure keeps inherited, overridden, requested, effective, honored, skipped, clamped, projection_freshness and projection_health apart."
- "A stale or degraded projection does not become authoritative merely because the UI shows it."
- "A mutating action revalidates or gates when a permission-relevant projection is stale, degraded or unavailable."
- "Blocked and recovery action visibility uses allowed_action_ids and blocked-episode identity rather than legacy request-era fields."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_206
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: effective_state_disclosure_projection_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0045
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0046
preserved_exact_tokens:
- "GUI requirements"
- "Effective-state disclosure requirements"
- "inherited / overridden"
- "requested"
- "effective"
- "honored / skipped / clamped"
- "projection_freshness"
- "projection_health"
- "allowed_action_ids[]"
- "blocked-episode identity"
- "legacy request-era fields"
negative_constraints:
- "Stale or degraded projections do not become authoritative just because they are visible in the UI."
- "Mutating actions must revalidate or gate when permission-relevant projections are stale, degraded, or unavailable."
- "Blocked/recovery action visibility must use allowed_action_ids[] and blocked-episode identity rather than legacy request-era fields."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Decision_Policy.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md"
- "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/human-in-the-loop.md, ContractName:Plans/FinalGUISpec.md"
compatibility_only_notes:
- "Legacy request-era fields are compatibility only and must not replace allowed_action_ids[] and blocked-episode identity."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Decision_Policy.md"
- "Plans/Prompt_Pipeline.md"
- "Plans/storage-plan.md"
- "Plans/Contracts_V0.md"
- "Plans/human-in-the-loop.md"
- "Plans/FinalGUISpec.md"
```

### PS-060 - Debug Automation Profile Disclosure

```yaml
plan_unit_id: PS-060
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Requested and effective Debug Automation Profile state is disclosed in active Debug headers, detailed inspectors, the Permissions surface, and recovery banners, including grant origin, scope, capability groups, degraded or blocked reasons, and expiry or revocation state."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-022
- PS-042
- PS-059
unblocks: []
acceptance_criteria:
- "PS-060 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The requested and effective Debug Automation Profile state appears in the active Debug headers, the detailed inspectors, the Permissions surface and the recovery banners."
- "The disclosure includes the grant origin, the scope, the capability groups, the degraded or blocked reasons and the expiry or revocation state."
- "A high-risk action outside the profile still shows its own explicit confirmation instead of being described as covered by the profile."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: debug_profile_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0047
preserved_exact_tokens:
- "Debug Automation Profile disclosure"
- "investigation_id"
- "front_door_approval"
- "revalidated_after_resume"
- "not_granted"
- "requested capability groups"
- "effective capability groups"
- "active"
- "degraded"
- "blocked"
- "expiry / revocation state"
negative_constraints:
- "High-risk actions outside the profile must continue to surface explicit confirmation UI instead of being described as silently covered by the profile."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"
- "ContractRef: ContractName:Plans/human-in-the-loop.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/assistant-chat-design.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
- "Plans/storage-plan.md"
- "Plans/Contracts_V0.md"
- "Plans/human-in-the-loop.md"
- "Plans/Section15_MVP_Promoted_Features_Spec.md"
- "Plans/assistant-chat-design.md"
```

### PS-061 - Debug Profile Run Scoped Grant Boundary

```yaml
plan_unit_id: PS-061
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Debug Automation Profile grants are run-scoped and investigation-scoped rather than durable global/static permission layers, and expire unless a separate durable permission rule is explicitly approved."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-055
- PS-060
unblocks: []
acceptance_criteria:
- "PS-061 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A Debug Automation Profile grant is scoped to its run and investigation rather than to a durable global or static layer."
- "Such a grant expires unless a separate durable permission rule is explicitly approved."
- "The profile is never appended to the global, project, Persona or default profile layers as durable static policy."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: debug_profile_run_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0048
preserved_exact_tokens:
- "Debug profile target binding and reason codes"
- "run-scoped"
- "/static"
- "front-door approval"
- "resume revalidation"
- "no grant"
- "global"
- "project"
- "Persona"
- "default profile layers"
negative_constraints:
- "The Debug Automation Profile must not be appended to global, project, Persona, or default profile layers as durable static policy."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-062 - Debug Profile Target Binding And Verification Disclosure

```yaml
plan_unit_id: PS-062
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Debug Investigation Context records stop, attention, blocked, and budget reason codes; target binding is deterministic, unresolved same-tier ties enter attention_required, strong verification is required for automated debug resolution, and remote/dev-session sections disclose requested/effective capability differences."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-061
- PS-049
unblocks: []
acceptance_criteria:
- "PS-062 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An unresolved same-tier tie enters attention_required instead of a guessed target."
- "Weaker or missing verification stays attention_required, failed or failed_cleanup according to the investigation state."
- "The Debug Investigation Context records the stop, attention, blocked and budget reason codes."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: debug_profile_target_binding
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0048
preserved_exact_tokens:
- "stop_reason_code"
- "attention_required_reason_code"
- "blocked_reason_code"
- "budget_kind"
- "target_selection_required"
- "verification_strength=strong"
- "/prototyping"
- "/output"
- "attention_required"
- "failed"
- "failed_cleanup"
negative_constraints:
- "PM must not guess a target under the Debug Automation Profile."
- "Weaker or missing verification remains attention_required, failed, or failed_cleanup according to investigation state."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Section15_MVP_Promoted_Features_Spec.md"
- "Plans/assistant-chat-design.md"
```

### PS-063 - Dedicated Permissions Settings Tab

```yaml
plan_unit_id: PS-063
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Settings includes a dedicated Permissions tab whose sections are provided as collapsible cards."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-059
unblocks: []
acceptance_criteria:
- "PS-063 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permissions_tab_structure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0049
preserved_exact_tokens:
- "Dedicated Permissions tab"
- "Permissions"
- "Settings"
- "collapsible cards"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-064 - Global Defaults And Per Tool Overrides UI

```yaml
plan_unit_id: PS-064
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The Permissions UI includes a global wildcard default dropdown and a per-tool overrides table with tool category, action dropdown, granular expand affordance, and inline origin words (Computer or Project name, or Everywhere) opening Details with requested/effective values and the narrowing reason (PS-144, DL-283)."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-038
- PS-055
- PS-063
unblocks: []
acceptance_criteria:
- "PS-064 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The per-tool overrides table shows the tool category, an action dropdown and the expand affordance for granular rules."
- "Opening a per-tool override row’s inline origin word, the Computer or Project name or Everywhere, shows the requested and effective values and the narrowing reason."
- "The Permissions tab holds a Global wildcard default section whose single Allow, Ask or Deny dropdown defaults to Ask, and a separate Per-tool overrides section holding the overrides table."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permissions_global_tool_overrides
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0050
preserved_exact_tokens:
- "Global defaults + per-tool overrides"
- "Allow"
- "Ask"
- "Deny"
- "Global wildcard default"
- "Per-tool overrides"
- "category badge"
- "expand chevron"
- "Everywhere"
- "Details"
- "requested/effective"
- "/inheritance/fallback"
negative_constraints:
- "Permission origin is inline and opens Details; inherit/override wording is not product copy."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Tools.md"
- "Plans/FinalGUISpec.md"
```

### PS-065 - Granular Rule Editor UI

```yaml
plan_unit_id: PS-065
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Expanded tool rows expose an ordered granular rule editor with pattern/action entries, Add rule, reorder handles, delete controls, wildcard input help, and last-match-wins ordering."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-023
- PS-024
- PS-064
unblocks: []
acceptance_criteria:
- "PS-065 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An expanded tool row opens a granular rule editor with pattern and action entries, Add rule, reorder handles and delete controls."
- "The editor keeps last-match-wins ordering, so the rule order the user sets decides which rule applies."
- "The editor shows wildcard input help."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: granular_rule_editor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0051
preserved_exact_tokens:
- "Granular rule editor"
- "{pattern, action}"
- "Add rule"
- "Ask"
- "Drag handles"
- "last-match-wins"
- "Delete button"
- "*"
- "?"
- "wildcard syntax"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-066 - Permission Preset Approval Contract

```yaml
plan_unit_id: PS-066
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission preset surfaces preserve the four-tier approval ladder, HITL-gated question default allow, independently visible ask-gated web tools, strict read_only/no-network denial options, and blocked/unavailable payload fields."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-019
- PS-040
- PS-041
- PS-042
unblocks: []
acceptance_criteria:
- "PS-066 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission preset surface keeps the four-tier approval ladder."
- "The question tool defaults to allow only where HITL is available."
- "The six web tools appear as ask-gated and independently visible, with the strict read_only/no-network denial options and the blocked and unavailable payload fields beside them."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_preset_approval_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0052
preserved_exact_tokens:
- "Presets"
- "four-tier approval ladder"
- "question default `allow` only when HITL is available"
- "six web tools"
- "ask-gated"
- "read_only/no-network"
- "blocked_reason_code"
- "allowed_action_ids[]"
- "status: \"unavailable\""
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/human-in-the-loop.md"
```

### PS-067 - Read Only And Full Preset Key Matrix

```yaml
plan_unit_id: PS-067
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Read-only and full presets preserve explicit allow, ask, and deny key families across read/search/skill/lsp/question/todo/web/task/media/import tools and keep preset tables aligned with mode-override text."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-038
- PS-047
- PS-066
unblocks: []
acceptance_criteria:
- "PS-067 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "In each preset table, check the read, search, skill, LSP, question, To-Do, web, task, media and import tool families for an explicit action. Looking up todoread and todowrite at the preset layer returns allow for each key in both the read-only and full presets."
- "At the preset layer, the read-only preset denies edit, bash, repo.import and media.generate, while the full preset asks for those operations."
- "Comparing the preset tables with the mode-override text shows no blanket Plan-mode denial of the information-gathering web tools."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_preset_key_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0052
preserved_exact_tokens:
- "Read-only preset reconciliation"
- "Full preset reconciliation"
- "read_only"
- "plan"
- "webfetch"
- "websearch"
- "webextract"
- "webresearch"
- "webcrawl"
- "webmap"
- "lsp(ro)"
- "/question/todoread/todowrite/capabilities.get"
- "repo.import"
- "media.generate"
negative_constraints:
- "Plan-mode wording must not imply blanket denial of tools expected during planning or research."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-068 - External Directory Allowlist Manager UI

```yaml
plan_unit_id: PS-068
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The external directory allowlist manager provides a scrollable wildcard path list, Add path input with optional native directory picker, per-row delete, and resolved home expansion display."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-026
- PS-035
- PS-063
unblocks: []
acceptance_criteria:
- "PS-068 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The allowlist manager shows a scrollable wildcard path list with a delete control on each row."
- "An Add path input takes a path and offers the native directory picker optionally."
- "Each listed entry shows its resolved home expansion."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_directory_allowlist_manager
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0053
preserved_exact_tokens:
- "External directory allowlist manager"
- "external directory allowlist"
- "Scrollable list"
- "wildcard support"
- "Add path"
- "native directory picker"
- "Per-row delete"
- "Home expansion display"
- "~ patterns"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FileSafe.md"
- "Plans/FinalGUISpec.md"
```

### PS-069 - Doom Loop Policy Display Config

```yaml
plan_unit_id: PS-069
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The doom_loop policy card shows current allow, ask, or deny action, a repeat threshold spinner with default 3 and range 2-10, and explanation text for identical-input repeat triggering."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-034
- PS-063
unblocks: []
acceptance_criteria:
- "PS-069 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The doom_loop policy card shows the current allow, ask or deny action."
- "The repeat threshold spinner defaults to 3 and allows a value from 2 to 10."
- "Explanation text states that the guard triggers when the same tool is called with identical input N consecutive times."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: doom_loop_policy_display_config
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0054
preserved_exact_tokens:
- "doom_loop"
- "policy display/config"
- "allow"
- "ask"
- "deny"
- "Repeat threshold"
- "spinner"
- "default 3"
- "range 2–10"
- "same tool is called with identical input N consecutive times"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-070 - Per Persona Override Editor

```yaml
plan_unit_id: PS-070
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Persona-specific permission profiles are listed, created, edited, and deleted from the Permissions surface, with tool override counts and default_permissions_profile integration in Persona management."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-055
- PS-063
unblocks: []
acceptance_criteria:
- "PS-070 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A newly created, available named permission profile appears in the Permissions list and the Persona editor’s default_permissions_profile selector. Deleting that unused profile removes it from the list that supplies the selector."
- "Adding a second granular rule for the same tool leaves the named profile row’s tool count unchanged."
- "When an active Persona has a named default permissions profile, that profile supplies its Persona-layer rules within the run’s ceilings. A null selection inherits the run configuration."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: persona_permission_profile_editor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0055
preserved_exact_tokens:
- "Per-Persona override editor"
- "permission-profiles"
- "Create profile"
- "tool count"
- "edit/delete"
- "Plans/Personas.md §4"
- "default_permissions_profile"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Personas.md"
- "Plans/FinalGUISpec.md"
```

### PS-071 - Permission Scope Selector UI

```yaml
plan_unit_id: PS-071
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Permissions scope selection names This project, This computer and Everywhere, with existing
  Package/Seam/Lane scopes only in valid real Project context. No-project hides This project and its nested
  scopes. Always never preselects a place, and a path rule never offers Everywhere. Changes use the selected
  owner's transaction; effective origin is an origin word opening Details, not a badge. GUI, palette and API
  use the same canonical rule commands.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
split_recommended: false
depends_on:
- PS-021
- PS-055
- PS-064
- PS-144
unblocks: []
acceptance_criteria:
- PS-071 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "With no active project, the scope selector shows no This project entry and none of its nested scopes."
- "Choosing Always leaves the place unselected, and a path rule's scope selector offers no Everywhere choice."
- "The origin word on an effective rule opens Details for that rule."
- "For an admitted rule edit at a selected level, the GUI, palette and API use the same canonical rule command and the selected owner’s revision-checked transaction. Only that owner’s rule is edited."
- "Package, Seam and Lane are available only where the corresponding real Project owner exists."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_scope_selector_ui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0056
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S4/S5/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Scope selector
- Global
- Project
- Package
- Seam
- Lane
- /disabled
- selected scope
- layer-of-origin badges
- project-scoped rules
negative_constraints:
- Durable always approval scope selection must not offer Project when no active project context exists.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 S4/S5/S16: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The Permissions scope selector exposes Global, Project, Package, Seam, and Lane
  scopes when applicable, prevents orphan project rules when no project is active, saves selected scope files,
  and displays effective layer-of-origin badges.'
owner_hints:
- Plans/Permissions_System.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
```

### PS-072 - Cross Surface Permission Mutation Parity

```yaml
plan_unit_id: PS-072
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Settings GUI, command palette, API/CLI, and automation surfaces all mutate permission rules through the same canonical permission commands and storage records."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-056
- PS-071
unblocks: []
acceptance_criteria:
- "PS-072 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Driving the same rule change from Settings GUI, the command palette, API/CLI and an automation surface uses the same canonical permission commands and writes the same storage records."
- "A durable approval can be created, revoked and inspected from API/CLI, so the Settings GUI is not the only path to those three operations."
- "A rule mutated from an automation surface is written through the same canonical permission commands as a GUI mutation: create_project_rule, create_computer_rule and create_global_rule persist the rule record with rule_id, tool_pattern, action, scope_key, created_at and created_by_thread_id."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_mutation_command_storage_parity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0056
preserved_exact_tokens:
- "Settings GUI"
- "command-palette"
- "API/CLI"
- "automation surfaces"
- "canonical permission commands"
- "storage records"
- "durable approval creation"
- "revocation"
- "inspection"
negative_constraints:
- "GUI-only affordances must not become the sole management path for durable approval creation, revocation, or inspection."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/storage-plan.md"
- "Plans/UI_Command_Catalog.md"
- "Plans/Commands_System.md"
```

### PS-073 - Permissions ELI5 Expert Copy Modes

```yaml
plan_unit_id: PS-073
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permissions UI follows app-level Expert and ELI5 Interaction Mode, with simplified ELI5 views and full Expert sections plus tooltip.permissions.* tooltip namespace."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-063
unblocks: []
acceptance_criteria:
- "PS-073 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permissions_copy_mode
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0057
preserved_exact_tokens:
- "ELI5/Expert copy"
- "Interaction Mode"
- "Expert/ELI5"
- "ELI5"
- "Expert"
- "tooltip.permissions.*"
- "Granular rules"
- "profile editor"
- "allowlist manager"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-074 - Permission Trust Boundaries Threat Model

```yaml
plan_unit_id: PS-074
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "The security model defines the Permissions trust boundaries across user intent, runtime policy/projection/audit machinery, tool execution backends, and external services, and tracks prompt injection, privilege escalation, and data exfiltration threats."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-015
- PS-017
unblocks: []
acceptance_criteria:
- "PS-074 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "The security model carries a Trust boundaries and threat model section that names the user intent, runtime policy, tool execution backend and external service boundaries."
- "The threat model lists prompt injection, privilege escalation and data exfiltration as three tracked threats."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_threat_model
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0058
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0059
preserved_exact_tokens:
- "Security model"
- "Trust boundaries and threat model"
- "user intent"
- "explicit approval surfaces"
- "Puppet Master runtime policy"
- "projection"
- "audit machinery"
- "tool execution backends"
- "external services"
- "Prompt injection"
- "Privilege escalation"
- "Data exfiltration"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-075 - Capability Gates And Sandbox Boundaries

```yaml
plan_unit_id: PS-075
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Permission allow is necessary but insufficient: the tool must be capability-registered and
  available on the actual Computer/Host/Environment and execution strategy. File access uses the explicit roots
  and exclusions in PS-145; actual network effects retain domain policy, scoped provider disclosure and secret
  scrub. yolo requires an admitted DAE path, never direct host execution as a fallback.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-017
- PS-028
- PS-035
- PS-145
- PS-148
unblocks: []
acceptance_criteria:
- PS-075 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A tool that is not capability-registered does not run even when a rule says allow for it."
- "A permission-allowed tool call runs only where the tool is capability-registered and available on the actual Computer/Host/Environment and execution strategy."
- "yolo work goes through an admitted DAE path and never falls back to direct host execution."
- "An actual network effect still answers to domain policy, scoped provider disclosure and secret scrub; the domain policy entries and scrub checks a tester would read have provenance: gap; gap_note: PS-075 names no domain policy key, disclosure scope or scrub field."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: capability_sandbox_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0060
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/N10/Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Capability gates and sandbox boundaries
- capability-registered
- permission-allowed
- unregistered tools
- non-runnable
- bash
- project root
- working roots
- domain allowlists
- web-operation scope keys
negative_constraints:
- Unregistered tools remain non-runnable even if a rule says allow.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/FileSafe.md
```

### PS-076 - Permission Audit Trail Records

```yaml
plan_unit_id: PS-076
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Every operationally meaningful permission grant, deny, or prompt writes a seglog audit record with at least tool_pattern, decision, scope, and requesting_context."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-043
- PS-055
unblocks: []
acceptance_criteria:
- "PS-076 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission grant writes a seglog audit record, so the grant is readable from the audit trail."
- "A seglog audit record for a permission deny reports tool_pattern, decision, scope and requesting_context, with all four present because the record needs at least those."
- "A permission prompt writes a seglog audit record as a grant or a deny does, so all three decision kinds leave a trail."
- "A prompt that becomes a durable rule leaves a seglog audit record; that record's type name and any further fields have provenance: gap; gap_note: PS-076 names only the four fields and no seglog record type."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_audit_trail
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0061
preserved_exact_tokens:
- "Audit trail"
- "seglog"
- "tool_pattern"
- "decision"
- "scope"
- "requesting_context"
- "durable-rule creation"
- "inherited narrowing"
- "denied/externalized execution attempts"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/storage-plan.md"
```

### PS-077 - OpenCode Reference Boundary

```yaml
plan_unit_id: PS-077
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "External OpenCode behavior is reference-only and may inform terminology, but it does not override PM-native terminology, approval ladder, preset matrix, or batch permission behavior owned by Permissions."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-002
- PS-019
- PS-040
unblocks: []
acceptance_criteria:
- "PS-077 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: opencode_reference_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0062
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0063
preserved_exact_tokens:
- "OpenCode baseline and Puppet Master deltas"
- "External OpenCode behavior"
- "reference-only"
- "PM-native terminology"
- "approval ladder"
- "preset matrix"
- "batch permission behavior"
negative_constraints:
- "External design evidence does not override Puppet Master permission canon."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md"
compatibility_only_notes:
- "External OpenCode examples are terminology and lineage reference only."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Run_Modes.md"
- "Plans/Tools.md"
```

### PS-078 - Puppet Master Permission Deltas

```yaml
plan_unit_id: PS-078
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Puppet Master permission deltas preserve deny, once, for session, and always actions, keep read-only and plan web operations at ask, and make batch web For Session grants domain-scoped for all unique domains in scope."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-019
- PS-031
- PS-047
unblocks: []
acceptance_criteria:
- "PS-078 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "For an interactive read-only or Plan run using the unmodified network-enabled preset, webfetch has an ask posture when no matching rule, approval or higher restriction applies. A strict no-network preset can deny it."
- "A batch For Session grant for host-scoped web reads covers the unique domains approved in that batch. A new domain outside those scopes is not covered by that grant."
- "An interactive web ask that is eligible for a durable rule offers Deny, Once, For session and Always."
- "That batch grant covers only members whose class, derived axis and full current effect, ordered browser actions included, independently qualify as host-scoped reads on a listed domain and approved pattern. A sibling host outside the pattern, a non-read, crawl or map member, a freshly rebuilt key with the wrong class, or an unclassified effect is refused that coverage (PS-113 section 2.4)."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: pm_permission_deltas
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0064
preserved_exact_tokens:
- "Puppet Master deltas"
- "deny | once | for session | always"
- "read-only"
- "plan web operations"
- "ask"
- "batch web approvals"
- "all unique domains"
- "For Session"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-079 - Deny Scope Acceptance Alignment

```yaml
plan_unit_id: PS-079
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "AC-PM07 binds deny response cascade to the current blocked episode and only to other pending asks with exactly matching approval_scope_key."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-005
- PS-006
- PS-042
unblocks: []
acceptance_criteria:
- "PS-079 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A deny cascade reaches another pending ask only when that ask's approval_scope_key exactly matches the blocked episode's key."
- "Deny cannot reject a nonmatching pending ask, so a pending ask with a different approval_scope_key or from another episode stays pending."
- "A deny rejects the matching pending asks of the current blocked episode; the state those asks carry afterwards has provenance: gap; gap_note: PS-079 names the cascade and the match rule but no resulting ask state or rejection code."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: deny_scope_acceptance_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0065
preserved_exact_tokens:
- "AC-PM07"
- "deny"
- "current blocked episode"
- "pending asks"
- "approval_scope_key"
negative_constraints:
- "Deny cannot reject nonmatching pending asks."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
```

### PS-080 - Deterministic Resolution Acceptance Group

```yaml
plan_unit_id: PS-080
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'AC-PM01/02/03/10/13/14 prove deterministic per-rule precedence including Computer, last-match,
  specificity and context narrowing. AC-PM10 separates the mode-layer candidate from final allow: YOLO ordinary
  publication is allowed without another yes only through PS-146/148; ask/plan stay read-only toward task files,
  with owner-authorized Plan/Goal/To-Do records distinct from task-file mutation.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-020
- PS-021
- PS-024
- PS-047
- PS-050
- PS-144
- PS-146
- PS-148
unblocks: []
acceptance_criteria:
- PS-080 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "With two applicable rules for the same key and no other narrowing, a Project rule takes precedence over a less specific Computer rule even if the Computer rule is later in definition order."
- "For an ordinary YOLO push with a recorded mode-layer allow, a subsequent retained guard denial leaves the mode decision intact, records the effective blocker and prevents dispatch."
- "In ask and plan modes the task files stay read-only, while a Plan, Goal or To-Do record written by its owner-authorized command is not task-file mutation."
- "In one ruleset at one scope, let an ask rule and an allow rule both match the invocation. The ruleset yields allow when the allow rule is last and ask when their definition order is reversed."
- "After context creation runs the §8.0 narrowing flow, each subsequent tool invocation within that context still evaluates §2.4 precedence (including when a narrower restriction applies to that invocation or an approved hook mutates arguments or context) and obeys any resulting restriction before dispatch."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: deterministic_resolution_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0066
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/Y1/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Acceptance criteria
- ACCEPTANCE
- AC-PM01
- AC-PM02
- AC-PM03
- AC-PM10
- AC-PM13
- AC-PM14
- deterministic
- Persona override
- last-match-wins
- yolo
- ask/plan
- lane
- seam
- package
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Progression_Gates.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/Progression_Gates.md
```

### PS-081 - Guard Defaults And Web Key Acceptance Group

```yaml
plan_unit_id: PS-081
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: AC-PM04/05/08/12 preserve doom_loop, external_directory, .env deny and normalized web-operation
  keys. AC-PM05 includes application working roots, the FileSafe-on listed home-read exception and its exclusions;
  neither that exception nor an allowlisted path grants Project mutation, PM private-data access, secrets or
  an Everywhere path rule.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-028
- PS-034
- PS-035
- PS-047
- PS-145
unblocks: []
acceptance_criteria:
- PS-081 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "In application scope with FileSafe on, a task-needed listed home read skips the extra outside-root ask only after path normalization and the exclusion checks. A secret file or a registered Project folder cannot use this exception."
- "The home-read exception and an allowlisted path grant no Project mutation, no PM private-data access, no secrets and no Everywhere path rule."
- "An extract request to docs.example.com derives webextract:example.com. A research request categorized as docs derives webresearch:docs independently of any host."
- "In an interactive run with the default doom_loop threshold and action, three consecutive identical invocations of the same tool trigger ask and do not execute before approval."
- "For files inside an admitted root, the default read-rule matcher returns deny for .env and .env.production, and allow for a non-secret .env.example."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: guard_default_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0066
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N3/N6/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- AC-PM04
- AC-PM05
- AC-PM08
- AC-PM12
- doom_loop
- external_directory
- .env
- .env.*
- .env.example
- webextract:{domain}
- webresearch:{query_category}
- webcrawl:{domain}
- webmap:{domain}
- registrable-domain
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Progression_Gates.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/Progression_Gates.md
```

### PS-082 - Approval Persistence And GUI Acceptance Group

```yaml
plan_unit_id: PS-082
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Acceptance criteria AC-PM06, AC-PM09, and AC-PM11 cover always approval scope, Permissions tab display/edit/persist behavior, durable approval record persistence, restart survival, and revocation."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, settings UI, GUI controls, or copy behavior."
split_recommended: false
depends_on:
- PS-041
- PS-056
- PS-063
- PS-064
- PS-065
- PS-071
unblocks: []
acceptance_criteria:
- "PS-082 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A durable approval record written under Settings → Permissions is still listed after the app restarts."
- "The Permissions tab shows each durable approval record and lets it be edited, and what is edited there persists."
- "An approval taken with always does not act as a blind session-wide allow, so the approval does not silently cover every tool in the session."
- "A listed durable approval can be revoked through cmd.permissions.revoke."
- "A durable approval record is listed with its tool_pattern, scope_key and created_at; the record type that holds those fields has provenance: gap; gap_note: PS-082 names the durable approval record but no record type identifier."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: approval_gui_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0066
preserved_exact_tokens:
- "AC-PM06"
- "AC-PM09"
- "AC-PM11"
- "Settings → Permissions"
- "cmd.permissions.revoke"
- "tool_pattern"
- "action"
- "scope_key?"
- "created_at"
- "created_by_thread_id"
negative_constraints:
- "always must not create a blind session-wide allow."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Progression_Gates.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Progression_Gates.md"
- "Plans/FinalGUISpec.md"
```

### PS-083 - Capability Gate And Audit Acceptance

```yaml
plan_unit_id: PS-083
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Acceptance criterion AC-PM15 requires permission execution to be capability-gated as well as permission-gated and requires seglog audit entries for grants, denials, and prompts with tool_pattern, decision, scope, and requesting_context."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-075
- PS-076
unblocks: []
acceptance_criteria:
- "PS-083 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Permission execution passes the capability gate as well as the permission gate, so a permission-allowed call executes only where the capability admits it."
- "A seglog audit entry for a denial carries tool_pattern, decision, scope and requesting_context."
- "A grant, a denial and a prompt each leave a seglog audit entry, so none of the three decision kinds goes unaudited."
- "Permission execution is capability-gated as well as permission-gated; the capability identifier the gate reads and the gate's result have provenance: gap; gap_note: PS-083 names neither the capability identifier nor a gate result."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: capability_audit_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0066
preserved_exact_tokens:
- "AC-PM15"
- "capability-gated"
- "permission-gated"
- "seglog"
- "grant"
- "deny"
- "prompt"
- "tool_pattern"
- "decision"
- "scope"
- "requesting_context"
negative_constraints: []
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Progression_Gates.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Progression_Gates.md"
- "Plans/storage-plan.md"
```

### PS-084 - External Publish Addendum Guard Coverage

```yaml
plan_unit_id: PS-084
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: DockerHub/Unraid remote create, image push and template create/push consume the single external_publish_side_effect
  owner with PS-146 mode-aware authority and PS-147 build grants, exact targets and durable outcomes; they
  do not create a rival approval engine.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-033
- PS-036
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-084 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "DockerHub repository creation, a DockerHub image push and an Unraid template create/push all consume the one external_publish_side_effect owner."
- "These remote create and push actions create no rival approval engine, so a single approval path serves all of them."
- "The authority a remote create or push consumes names the exact target it covers and records a durable outcome for the effect."
- "A DockerHub repository creation, image push or template create/push is admitted by its applicable authority, an actual human decision, PS-146 scoped mode authority or a previously human-approved PS-147 build grant, for the exact target, with the retained guards still intersected."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_addendum_coverage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0067
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0068
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- DockerHub / Unraid remote-side-effect guard addendum
- external_publish_side_effect
- DockerHub repository creation
- DockerHub image push
- managed remote template repo
- remote push
- publication visibility
- remote repository state
- remote distribution state
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes:
- This source addendum reinforces PS-036 and does not create a competing owner for external publish guard semantics.
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The DockerHub and Unraid addendum extends special-guard, tool-key, and default sections
  for remote publication and managed template-repo mutation coverage, reinforcing external_publish_side_effect
  rather than creating a rival owner.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Containers_Registry_and_Unraid.md
```

### PS-085 - External Publish Mode-Aware Behavior

```yaml
plan_unit_id: PS-085
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'A local Build click and enabled defaults are not remote authority. Each follow-on effect still
  evaluates external_publish_side_effect at dispatch: Regular asks when authority is missing, task-scoped YOLO
  permits ordinary publication/needed repository creation without another yes, and an exact approved build
  grant covers its listed operations. Session approval never becomes an unbounded standing grant.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-036
- PS-084
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-085 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A local Build click and enabled defaults give no remote authority, so the follow-on remote effect still evaluates external_publish_side_effect at dispatch."
- "In Regular mode a follow-on remote effect with no authority asks rather than running."
- "In task-scoped YOLO, ordinary publication and the repository creation it needs run without another yes."
- "A session approval does not become an unbounded standing grant, and a session-scoped always approval does not suppress the external_publish_side_effect guard globally."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_non_bypassable_behavior
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0069
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- push_policy = after_build
- 'Default action: ask'
- non-bypassable
- yolo
- Session-scoped always
- Build click
- remote publication
- enabled defaults
negative_constraints:
- Session-scoped always approvals must not suppress this guard globally.
- Earlier local-only actions or enabled defaults do not implicitly approve follow-on remote side effects.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Local build approval and enabled defaults do not approve later remote publication,
  external_publish_side_effect defaults to ask, is non-bypassable, and cannot be globally suppressed by yolo
  or session-scoped always approvals.'
owner_hints:
- Plans/Permissions_System.md
```

### PS-086 - Exact Publish Action Approval UI Examples

```yaml
plan_unit_id: PS-086
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: A user Publish/Create/Push click approves its exact effect only in Regular; separate follow-on
  effects are evaluated separately. In YOLO a needed missing-repository create and requested template push
  use PS-146 authority without extra clicks, preserving destination, private default, capability and result
  evidence.
gui_related: true
gui_classification_reason: This unit defines user-visible permission disclosure, approval presentation, settings
  UI, GUI controls, or copy behavior.
split_recommended: false
depends_on:
- PS-037
- PS-085
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-086 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "In Regular, clicking Push for one named image does not approve a separate repository create. The create is evaluated against its own target and authority."
- "For an otherwise admitted YOLO task, a needed repository create and requested template push each proceed without an extra publication prompt only when that operation’s exact target, authority, capability and retained guards pass."
- "For an admitted YOLO repository create, the preview or report names the namespace, repository, private default and capability limits. The effect retains result evidence."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: exact_publish_action_approval
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0069
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- direct user click
- exact publish/create/push button
- Push image
- DockerHub repo
- managed Unraid template repo
- one requested side effect only
- Follow-on side effects
negative_constraints:
- One clicked publish action cannot auto-approve different follow-on side effects.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Direct user clicks approve only the exact publish, create, or push side effect requested,
  preserving examples that Push image does not auto-approve creating a missing DockerHub repo or pushing a
  managed Unraid template repo unless that was the exact action.'
owner_hints:
- Plans/Permissions_System.md
- Plans/FinalGUISpec.md
- Plans/Containers_Registry_and_Unraid.md
```

### PS-087 - External Publish Failure Preservation

```yaml
plan_unit_id: PS-087
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "When the external publish guard is rejected, local build results and template edits remain intact, remote side effects do not execute, and the runtime surfaces a corrected error naming the blocked remote step."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-037
- PS-085
unblocks: []
acceptance_criteria:
- "PS-087 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "When the external publish guard rejects a step, the local build results remain intact."
- "When the external publish guard rejects a step, the local template generation and editing remain intact."
- "When the external publish guard rejects a step, no remote side effect executes."
- "When the external publish guard rejects a step, the runtime shows a corrected error that names the blocked remote step."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_failure_behavior
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0070
preserved_exact_tokens:
- "Failure behavior"
- "local build results remain intact"
- "local template generation/editing remains intact"
- "remote side effects do not execute"
- "corrected error"
- "blocked remote step"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Executor_Protocol.md"
```

### PS-088 - External Publish Key And Default Additions

```yaml
plan_unit_id: PS-088
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: external_publish_side_effect remains a Guard with Regular default ask for remote publication/repository
  mutation; PS-146 supplies task-scoped YOLO policy auto-allow and PS-147 exact build authority. The setting
  safety.approvals.external-publish-ask describes Regular, not a hidden YOLO publication veto.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, compatibility,
  or governance behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-033
- PS-038
- PS-057
- PS-084
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-088 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "external_publish_side_effect is a Guard whose Regular default is ask for remote publication and remote repository mutation."
- "The setting safety.approvals.external-publish-ask describes Regular, so it is not read as a hidden veto on YOLO publication."
- "Task-scoped YOLO auto-allow comes from PS-146 and exact build authority from PS-147, not from the Guard's Regular default."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_publish_key_default_additions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0071
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Canonical key/default additions
- Key
- Category
- Scope
- Notes
- Default
- Rationale
- external_publish_side_effect
- Guard
- Remote publication and remote repo mutation
- ask
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The tool and special-guard key list and defaults table include external_publish_side_effect
  as a Guard with default ask for remote publication and remote repository mutation.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Tools.md
```

### PS-089 - Policy Denied Outcomes Are Blocked Outcomes

```yaml
plan_unit_id: PS-089
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "When the permission layer prevents execution, runtime treats the result as blocked or denied rather than generic failure, including deny rules, user ask rejection, headless ask-to-deny, and external_publish_side_effect blocks."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, compatibility, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-042
- PS-076
- PS-084
unblocks: []
acceptance_criteria:
- "PS-089 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A deny rule that stops an operation leaves the runtime result blocked or denied, not a generic failure."
- "A user ask rejection leaves the runtime result blocked or denied rather than a generic failure."
- "A headless ask that turns into deny leaves the runtime result blocked or denied."
- "An external_publish_side_effect block leaves the runtime result blocked or denied rather than a generic failure."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_207
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: policy_denied_blocked_outcome
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0072
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0073
preserved_exact_tokens:
- "Runtime blocked-Outcome Integration Addendum (2026-03-08)"
- "Policy-denied outcomes are blocked outcomes"
- "blocked/denied"
- "generic failure"
- "deny rules"
- "user rejection of `ask`"
- "headless `ask -> deny`"
- "external_publish_side_effect blocks"
negative_constraints: []
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Contracts_V0.md"
- "Plans/storage-plan.md"
```

### PS-090 - Blocked Recovery Payload Schema And Alias Closure

```yaml
plan_unit_id: PS-090
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission blocked and denied outcomes expose canonical blocked-state payload fields, blocked family, guard details, allowed_action_ids[], optional approval and snapshot refs, revalidation status, and executed: false; legacy recovery_options[] and allowed_actions[] are compatibility aliases only."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-042
- PS-089
unblocks: []
acceptance_criteria:
- "PS-090 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A blocked permission outcome carries executed: false, its blocked family and the guard details."
- "A blocked or denied outcome lists its allowed_action_ids, while recovery_options and allowed_actions appear only as compatibility aliases."
- "A new blocked or recovery payload does not replace allowed_action_ids with recovery_options or allowed_actions."
- "A prose-only recovery hint is non-conforming where allowed_action_ids are required."
- "The closed payload lets a new blocked outcome carry allowed_action_ids; which payload version or schema identifier a tester should see has provenance: gap; gap_note: PS-090 closes the field names but names no payload version or schema identifier."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: blocked_recovery_payload_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "blocked_family"
- "blocked_policy"
- "blocked_approval"
- "blocked_preflight"
- "blocked_governance"
- "blocked_reason_code"
- "guard_name?"
- "allowed_action_ids[]"
- "approval_scope_key?"
- "approval_target_ref?"
- "permission_snapshot_id?"
- "runtime_identity_context?"
- "revalidation_required?"
- "executed: false"
- "recovery_options[]"
- "allowed_actions[]"
negative_constraints:
- "Runtime payload field names are closed; legacy recovery_options[] and allowed_actions[] must not replace allowed_action_ids[] in new blocked or recovery payloads."
- "Prose-only recovery hints are non-conforming when allowed_action_ids[] are required."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes:
- "legacy recovery_options[] and allowed_actions[] are compatibility aliases only."
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/assistant-chat-design.md"
- "Plans/Contracts_V0.md"
- "Plans/storage-plan.md"
- "Plans/Decision_Policy.md"
```

### PS-091 - Approval Surface Action Semantics

```yaml
plan_unit_id: PS-091
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Approval surfaces in chat, dialogs, and cards summarize the exact target, scope, and drift boundary while mapping UI labels to canonical one-shot approval, reusable scope or session approval when policy allows, and deny or decline semantics."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-031
- PS-042
- PS-090
unblocks: []
acceptance_criteria:
- "PS-091 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A chat approval prompt states the exact target, the scope and the drift boundary before the user answers."
- "A card's approve label maps to canonical one-shot approval, reusable scope approval or session approval depending on what policy allows."
- "A decline label on an approval dialog maps to canonical deny and decline semantics rather than a local enum family."
- "A reusable scope or session approval choice appears only where policy allows it; the policy condition that decides this has provenance: gap; gap_note: PS-091 names when policy allows but no policy field or condition."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: blocked_recovery_action_surface_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "approval surfaces"
- "chat/dialogs/cards"
- "exact target"
- "scope"
- "drift boundary"
- "one-shot approval"
- "reusable scope/session approval"
- "deny/decline"
negative_constraints:
- "UI labels may vary, but exposed actions must map to canonical approval and deny semantics rather than local enum families."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/assistant-chat-design.md"
- "Plans/FinalGUISpec.md"
```

### PS-092 - Domain Sensitive Approval Classes

```yaml
plan_unit_id: PS-092
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Domain classes remain separate from generic tool permission. PS-146 admits task-scoped YOLO
  ordinary push/publication/needed repository creation and leased force-push on a PM-created branch for this
  work. Prune, remote branch/repository delete, destructive discard and Kubernetes delete/exec still ask unless
  the exact approved build grant covers that operation on demonstrably grant-created resources. Workflow admin,
  Docker exec/attach, tunnels, protection changes and other domain actions retain their own authority checks;
  no grant widens main/default/protected force-push, secret, auth, trust or paid-signup authority.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-018
- PS-037
- PS-084
- PS-085
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-092 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "In ordinary YOLO, prune, remote branch or repository delete, destructive discard and Kubernetes delete/exec still ask with their exact targets, so an exact human approval covers that one action unless a separately human-approved PS-147 grant covers the exact operation on demonstrably grant-created resources."
- "No grant widens force-push on main, default or a protected branch, nor secret, auth, trust or paid-signup authority."
- "Docker exec, Docker attach, tunnels, workflow admin and protection changes keep their own authority checks and stay separate from generic tool permission."
- "Under task-scoped YOLO, PS-146 admits ordinary push and publication, the needed repository creation and a leased force-push on a PM-created branch for this work."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: domain_sensitive_approval_classes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- docker exec
- docker attach
- kubectl exec
- kubectl port-forward
- /force-push/prune/destructive
- workflow /cancel/rerun/admin CRUD
- image push
- repo create
- template push
- Kubernetes /delete/exec/port-forward
- domain approval class
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md,
  ContractName:Plans/Decision_Policy.md'
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Domain-sensitive operational sessions and remote mutations use separate permission
  classes, so generic tool allow, /session/YOLO, or headless defaults never approve SCM destructive actions,
  workflow admin CRUD, image or template publish, Kubernetes mutations, docker exec or attach, kubectl exec,
  or kubectl port-forward.'
owner_hints:
- Plans/Permissions_System.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/GitHub_API_Auth_and_Flows.md
```

### PS-093 - Queued Approval Preflight Binding

```yaml
plan_unit_id: PS-093
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "/queued and background approval requests bind to the exact queued attempt, target, guard, and preflight snapshot; resumption can pause one node, block the run, or block a follow-on step, but it always re-runs preflight when target, policy, or permission snapshot may have changed."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-006
- PS-042
- PS-090
unblocks: []
acceptance_criteria:
- "PS-093 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A queued or background approval request is bound to the exact queued attempt, target, guard and preflight snapshot it was raised for."
- "Resuming a queued attempt re-runs preflight when the target, the policy or the permission snapshot may have changed."
- "Resuming a queued approval can pause one node, block the run or block a follow-on step."
- "A queued attempt whose exact target changed materially is not resumed on the approval it was bound to: the resume aborts with state_changed_refresh_required and requires a refresh or reselection."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: queued_approval_preflight_binding
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "/queued"
- "background approval requests"
- "exact queued attempt"
- "target"
- "guard"
- "preflight snapshot"
- "re-runs preflight"
negative_constraints:
- "Approval reuse must not resume a queued attempt without re-running preflight when target, policy, or permission snapshot may have changed."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Executor_Protocol.md"
```

### PS-094 - Per Target Mutating Operation Dedupe

```yaml
plan_unit_id: PS-094
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Mutating actions use a per-target in-flight operation key for /dedupe across the main window, detached windows, Dashboard, and Orchestrator shortcuts; identical operations coalesce and conflicting operations surface operation_in_progress with owning target and action context."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-037
- PS-089
unblocks: []
acceptance_criteria:
- "PS-094 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Identical mutating operations on one target coalesce under one per-target in-flight operation key."
- "A conflicting mutation on a target surfaces operation_in_progress with the owning target and action context."
- "The per-target in-flight operation key applies the same way from the main window, detached windows, the Dashboard and Orchestrator shortcuts."
- "Conflicting mutating operations do not silently coalesce as if they were identical operations."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: mutating_operation_dedupe
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "per-target in-flight operation key"
- "/dedupe"
- "main window"
- "detached windows"
- "Dashboard"
- "Orchestrator shortcuts"
- "operation_in_progress"
negative_constraints:
- "Conflicting mutating operations must not silently coalesce as if they were identical operations."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Executor_Protocol.md"
- "Plans/Orchestrator_Page.md"
```

### PS-095 - Stable Target Revalidation Refresh

```yaml
plan_unit_id: PS-095
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Every mutating action revalidates stable target identity immediately before execution, including stale table rows, stale cards, and stale /selections; material target changes abort with state_changed_refresh_required and require refresh or reselection."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-011
- PS-094
unblocks: []
acceptance_criteria:
- "PS-095 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Every mutating action revalidates stable target identity immediately before execution, including one started from a stale table row, a stale card or a stale selection."
- "A material target change aborts the mutation with state_changed_refresh_required."
- "A caller that hit state_changed_refresh_required is required to refresh or reselect its target."
- "A stale visible target is not authoritative for a mutation once its material target identity has changed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: stable_target_revalidation_refresh
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "stable target identity"
- "stale table rows"
- "stale cards"
- "stale /selections"
- "state_changed_refresh_required"
- "refresh"
- "reselection"
negative_constraints:
- "A stale visible target must not be treated as authoritative for mutation after material target identity changes."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions:
- "Stale rows, cards, and /selections require refresh or reselection before mutation."
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
```

### PS-096 - Indeterminate Remote Outcome Recovery

```yaml
plan_unit_id: PS-096
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Remote-side-effect transports may end as indeterminate_remote_outcome when server-side action might have succeeded but the client lost confirmation; the receipt preserves requested, transport_lost, and later reconciled states, and the UI exposes a Refresh remote state recovery CTA instead of labeling the action simply failed."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-089
- PS-095
unblocks: []
acceptance_criteria:
- "PS-096 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "If confirmation is lost and the receipt shows indeterminate_remote_outcome, the UI offers Refresh remote state and does not label the action simply failed."
- "After a successful remote reconciliation the receipt still holds its requested and transport_lost states and now shows the reconciled state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: indeterminate_remote_outcome_recovery
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "indeterminate_remote_outcome"
- "requested"
- "transport_lost"
- "reconciled"
- "Refresh remote state"
- "recovery CTA"
negative_constraints:
- "Indeterminate remote outcomes must not be labeled simply failed when reconciliation is required."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/assistant-chat-design.md"
- "Plans/storage-plan.md"
```

### PS-097 - Permission Snapshot Lifecycle

```yaml
plan_unit_id: PS-097
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "A permission snapshot captures resolved permission state before durable attempt or run start, remains immutable, and creates new snapshot and lineage entries after approval, policy, mode, project, account, target, or runtime-identity changes before retry or resume."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-006
- PS-055
- PS-076
unblocks: []
acceptance_criteria:
- "PS-097 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission snapshot is created before the attempt.started event becomes durable, and when a run has no narrower attempt record yet its snapshot is frozen before run start becomes durable."
- "After an approval, policy, mode, Project, account, target or runtime-identity change, a new permission snapshot and lineage entry precede retry or resume. The earlier snapshot keeps its original contents."
- "An existing attempt-scoped Project snapshot keeps its required attempt_id and node_id, and its historical enum and hash recipe stay intact when application snapshots are introduced."
- "For an application run, the separately versioned application snapshot binds its real thread and run. It includes operation and attempt identities only where present and uses node, package, seam or lane identities only for real owners."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_snapshot_lifecycle
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "permission snapshot"
- "snapshot_id"
- "attempt_id"
- "node_id"
- "captured_at"
- "attempt.started"
- "immutable after creation"
- "retry"
- "resume"
negative_constraints:
- "Prior permission snapshots never mutate in place after later approval, policy, mode, project, account, target, or runtime-identity changes."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Executor_Protocol.md"
- "Plans/storage-plan.md"
- "Plans/Contracts_V0.md"
```

### PS-098 - Permission Snapshot Context Schema

```yaml
plan_unit_id: PS-098
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission snapshot schema preserves approval scope and target refs, requested and effective account bindings, permission_decision_context, actor_surface_context, runtime_identity_context, and resolved_permissions with requested and effective state, downgrade reason, source, and effective value."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-004
- PS-006
- PS-021
- PS-097
unblocks: []
acceptance_criteria:
- "PS-098 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission snapshot keeps approval_scope_key and approval_target_ref beside the resolved permissions it records."
- "A permission snapshot keeps requested_account_binding and effective_account_binding as two distinct bindings rather than one."
- "resolved_permissions on a snapshot carries requested_permission_state, effective_permission_state, downgrade_reason, source and the effective value."
- "A consumer that indexes the decision-context refs does not collapse them into the runtime_identity_context block."
- "A newly minted approval_scope_key on a snapshot follows PS-113 sections 1.2 and 3.1 and binds its immutable derivation evidence through the snapshot's existing join under PS-113 section 3.2. Requested and effective account values enter the key independently as rb ap ra and eb ac, and the original snapshot reader stays separate and reads historical values unchanged."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: permission_snapshot_context_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "approval_scope_key"
- "approval_target_ref"
- "requested_account_binding"
- "effective_account_binding"
- "account_switch_event_ref"
- "permission_decision_context"
- "actor_surface_context"
- "runtime_identity_context"
- "resolved_permissions"
- "requested_permission_state"
- "effective_permission_state"
- "downgrade_reason"
negative_constraints:
- "Consumers may index decision-context refs but must not collapse them into the runtime identity block."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/storage-plan.md"
- "Plans/Contracts_V0.md"
```

### PS-099 - Snapshot Requested Effective Display Rules

```yaml
plan_unit_id: PS-099
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Historical run, attempt, chat, and audit views show the frozen permission snapshot that governed execution, including requested and effective permission states and downgrade reasons; current Settings state must not be presented as historical effective permission state."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-022
- PS-098
unblocks: []
acceptance_criteria:
- "PS-099 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A historical run view shows the frozen permission snapshot that governed that run, with its requested and effective permission states and the downgrade reasons recorded then."
- "After Settings change, an audit view of an earlier attempt still shows that attempt's own effective permission state rather than the current Settings state."
- "A chat view of an older session reports the downgrade reason that session's snapshot recorded, not a reason derived from current policy."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: requested_effective_snapshot_rules
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "Historical run"
- "attempt"
- "chat"
- "audit views"
- "frozen permission snapshot"
- "current Settings state"
- "historical effective permission state"
negative_constraints:
- "Current Settings state must not be presented as historical effective permission state."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
- "Plans/storage-plan.md"
```

### PS-100 - Blocked Episode Identity Carry Through

```yaml
plan_unit_id: PS-100
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Permission snapshots preserve blocked-episode identity and scoped approval dimensions together: the canonical anchor is run_id, node_id, blocked_sequence and optional attempt_id?, carried with the scoped approval dimensions execution_entity_id, lane_id, package_id and account_id, and with ordered allowed_action_ids[] carry-through."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-008
- PS-021
- PS-042
- PS-097
unblocks: []
acceptance_criteria:
- "PS-100 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A permission snapshot carries a blocked-episode anchor of run_id, node_id and blocked_sequence with attempt_id when applicable, together with execution_entity_id, lane_id, package_id and account_id."
- "allowed_action_ids carry through the snapshot in their recorded order."
- "A permission snapshot does not separate the blocked-episode identity from the scoped approval dimensions, so the two travel in one record."
- "The blocked-episode approval_scope_key is copied whole across the request, resolution, timeout, HITL, recovery and doom-loop joins, with run_id, node_id, blocked_sequence and attempt_id? kept beside it (PS-113 section 1.2), and its derivation evidence binds under registrations AS-EC-01 to AS-EC-03 of PS-113 section 3.2."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: blocked_episode_identity_carrythrough
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0074
preserved_exact_tokens:
- "blocked_sequence"
- "execution_entity_id"
- "lane_id"
- "package_id"
- "account_id"
- "allowed_action_ids"
- "ordered allowed_action_ids[]"
- "Permission carry-through"
negative_constraints:
- "Permission snapshots must not separate blocked-episode identity from scoped approval dimensions."
preserved_contractrefs:
- "ContractRef: Plans/Contracts_V0.md#6-hitlrequest Canonical blocked-episode approval anchor"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Contracts_V0.md"
```

### PS-101 - External Side Effect Wakeup Chain

```yaml
plan_unit_id: PS-101
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "When HITL approval resolves external_side_effect_blocked, the approval handler emits prerequisite_resolved with wake_reason: approval_resolved and node or attempt identity; the scheduler performs an immediate event-driven wakeup pass rather than polling."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-089
- PS-100
unblocks: []
acceptance_criteria:
- "PS-101 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "When a human approval resolves an external_side_effect_blocked episode, the approval handler emits prerequisite_resolved."
- "The emitted prerequisite_resolved carries wake_reason: approval_resolved and the node_id or attempt_id of the work that was blocked."
- "On a resolved external_side_effect_blocked, the scheduler runs an immediate event-driven wakeup pass rather than polling for the change."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: external_side_effect_wakeup_chain
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0075
preserved_exact_tokens:
- "external_side_effect_blocked"
- "prerequisite_resolved"
- "wake_reason: approval_resolved"
- "node_id"
- "attempt_id"
- "wakeup pass"
- "immediate event-driven wakeup"
- "not polling-based"
negative_constraints:
- "External-side-effect approval wakeup is immediate and event-driven, not polling-based."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Executor_Protocol.md"
- "Plans/Contracts_V0.md"
```

### PS-102 - Target Bound Domain Preflight Revalidation

```yaml
plan_unit_id: PS-102
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: SCM, CI, Docker and Kubernetes admission binds operation class, normalized actual targets,
  Computer/Host/Environment, account/route and relevant repo/worktree/branch/head or immutable resource UID.
  App raw Git roots use explicit ad-hoc repo/root identity, never a fabricated Project. Static policy and cheap
  preflight precede any human prompt; final execution revalidates current target, expected remote head/lease,
  grant generation, ownership manifest, permission generation and Stop/revocation epoch. Changed identity or
  lost lease refuses without remote effect.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-092
- PS-093
- PS-101
- PS-145
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-102 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Admission for an SCM, CI, Docker or Kubernetes operation binds the operation class, the normalized actual targets and the Computer/Host/Environment it runs on, plus the account or route."
- "Static policy and a cheap preflight come before any human prompt is shown for the operation."
- "Final execution revalidates the current target, the expected remote head or lease, the grant generation, the ownership manifest, the permission generation and the Stop/revocation epoch."
- "A changed target identity or a lost lease refuses the operation without any remote effect."
- "Each SCM, CI, Docker and Kubernetes admission derives its approval_scope_key subject from the PS-113 section 2.3 targets and binds its own evidence registration (AS-EC-17 to AS-EC-20). A session match never extends an invocation lease or a FileSafe lease."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: target_bound_domain_preflight_revalidation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0076
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3/N6
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- project_id
- repo_id
- worktree_id
- /worktree/context
- branch
- commit
- repo_remote
- workflow_id
- run_id
- /environment
- runtime
- registry_host
- namespace
- /repository
- image_ref
- kube_context
- workload_ref
- resource_ref
- preflight_revision
- /precondition
- /revalidate
negative_constraints:
- Approval of an action name alone must not approve a changed or under-bound mutable target.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions:
- Stale-preflight evidence or changed target identity invalidates approval reuse and returns the action to
  blocked state.
owner_hints:
- Plans/Permissions_System.md
- Plans/GitHub_API_Auth_and_Flows.md
- Plans/Containers_Registry_and_Unraid.md
```

### PS-103 - Admin Side Effect Guard Mappings

```yaml
plan_unit_id: PS-103
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: SCM, CI, registry, Docker and Kubernetes effects consume PS-146/147/148 once. Regular approval,
  applicable YOLO mode authority or exact build-grant authority is recorded truthfully; missing capability/auth/target/retained
  consent remains a typed non-executed blocker, never a revived generic publication yes.
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-084
- PS-088
- PS-089
- PS-102
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-103 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "For a task-authorized ordinary image push in YOLO, with no Project build grant and all retained guards passing, the receipt records mode authority and no duplicate publication prompt appears."
- "An SCM, CI, registry, Docker or Kubernetes effect missing required capability, auth, target or retained consent leaves a typed, non-executed blocker. For a known target outside the permitted scope, the blocker identifies that target and reports executed=false."
- "An otherwise admitted effect authorized by a current exact Project build grant records the grant as its authority. The receipt of an effect authorized by a real Regular approval identifies that human decision."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: admin_side_effect_guard_mappings
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0077
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Source Control, GitHub Actions, and Docker Manager Permission Addendum (2026-03-12)
- GitHub Actions rerun/cancel/dispatch
- admin CRUD
- Docker Hub repository creation
- image push
- managed template-repo create/push
- Kubernetes mutating actions
- external-side-effect guard model
negative_constraints:
- External-side-effect and admin-gated behavior for this packet must use canonical permission and blocked-state
  rules.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/Containers_Registry_and_Unraid.md,
  ContractName:Plans/Decision_Policy.md'
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Source Control, GitHub Actions, Docker Manager, Docker Hub, and Kubernetes admin
  or hosted side effects use canonical permission and blocked-state guard rules when approval, capability,
  or auth prerequisites are missing.'
owner_hints:
- Plans/Permissions_System.md
- Plans/GitHub_API_Auth_and_Flows.md
- Plans/Containers_Registry_and_Unraid.md
- Plans/Decision_Policy.md
```

### PS-104 - Partial Auth Requested Effective Disclosure

```yaml
plan_unit_id: PS-104
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Requested versus effective capability disclosure remains visible whenever a surface control is disabled by partial auth or policy state."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-010
- PS-022
- PS-103
unblocks: []
acceptance_criteria:
- "PS-104 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A surface control disabled by partial auth still shows its requested versus effective capability disclosure."
- "A surface control disabled by policy state still shows its requested versus effective capability disclosure."
- "Disabling a control for partial auth or policy state hides neither the requested nor the effective side of the capability disclosure."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: partial_auth_requested_effective_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0077
preserved_exact_tokens:
- "requested vs effective capability disclosure"
- "visible"
- "surface control"
- "disabled"
- "partial auth"
- "policy state"
negative_constraints:
- "Controls disabled by partial auth or policy state must not hide requested versus effective capability disclosure."
preserved_contractrefs:
- "ContractRef: ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/Decision_Policy.md"
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/FinalGUISpec.md"
- "Plans/GitHub_API_Auth_and_Flows.md"
- "Plans/Containers_Registry_and_Unraid.md"
```

### PS-105 - Provider Exposure Permission Scrub Gate

```yaml
plan_unit_id: PS-105
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Provider and LLM exposure rules apply before diffs, hunks, logs, manifests, discovered URLs, screenshots, or equivalent content is sent to provider-backed features; exposure requires explicit permission, /data-class labeling, per-feature opt-in, local-only fallback, and secret-scrub before provider transmission."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-022
- PS-076
- PS-103
unblocks: []
acceptance_criteria:
- "PS-105 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Before a diff, log, manifest, discovered URL or screenshot reaches a provider-backed feature, the exposure rules have applied: explicit permission, /data-class labeling, per-feature opt-in, local-only fallback and secret-scrub."
- "Secret-scrub runs before provider transmission, so scrubbing only before local persistence leaves a provider send uncovered."
- "A provider-backed feature offers a local-only fallback for content the exposure rules do not admit."
- "Exposure needs a per-feature opt-in; the setting key or surface that carries that opt-in has provenance: gap; gap_note: PS-105 names per-feature opt-in but no key or surface that holds it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: provider_exposure_permission_scrub_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "Provider/LLM exposure"
- "diff"
- "conflict hunk"
- "workflow log"
- "container log"
- "manifest snippet"
- "inspect output"
- "workflow YAML preview"
- "manifest diff"
- "discovered URL"
- "screenshot"
- "explicit permission"
- "/data-class"
- "per-feature opt-in"
- "local-only fallback"
- "secret-scrub"
negative_constraints:
- "Secret scrubbing only before local persistence is insufficient for LLM or other provider features."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Provider_OpenCode.md"
- "Plans/Models_System.md"
```

### PS-106 - Redaction Profile View Export Evidence

```yaml
plan_unit_id: PS-106
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Review, diff, export, evidence/history, and provider features distinguish ephemeral in-memory view, scrubbed persisted blob, and user-exported file; persisted, indexed, screenshotted, exported, or evidence/history records preserve redaction profile, mandatory scrub status, and display-detail hiding rules."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-076
- PS-105
unblocks: []
acceptance_criteria:
- "PS-106 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "Review, diff, export, evidence/history and provider features tell an ephemeral in-memory view apart from a scrubbed persisted blob and from a user-exported file."
- "A persisted, indexed, screenshotted or exported record carries its redaction profile, its mandatory scrub status and its display-detail hiding rules."
- "A persisted or evidence/history record does not omit the redaction profile and the mandatory scrub metadata."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: redaction_profile_view_export_evidence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "Review"
- "diff"
- "export"
- "/evidence/history"
- "ephemeral in-memory view"
- "scrubbed persisted blob"
- "user-exported file"
- "/screenshots"
- "redaction profile"
- "mandatory scrub"
negative_constraints:
- "Persisted, indexed, screenshotted, exported, or evidence/history content must not omit redaction profile and mandatory scrub metadata."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Project_Output_Artifacts.md"
- "Plans/Runtime_Artifacts_Panel.md"
```

### PS-107 - Remote Side Effect Receipt Provenance

```yaml
plan_unit_id: PS-107
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Remote receipts retain approval_source, executing_subsystem, effective account and non-secret
  credential handle. Existing explicit confirm/cached permission/policy auto-allow/browser fallback source
  values remain meaningful: YOLO uses policy auto-allow with authority_kind=mode, effective mode, task/target/snapshot
  refs; a previously approved build grant uses authority_kind=build_grant with grant/revision/issuer/ownership
  refs; only an actual human decision has authority_kind=human. Existing exact receipt versions remain unchanged;
  the versioned authority supplement is required for new admissions. No boolean human_confirmed may encode
  mode or grant authority.'
gui_related: false
gui_classification_reason: This unit defines backend/runtime, policy, security, storage, dispatch, or governance
  behavior rather than visual presentation.
split_recommended: false
depends_on:
- PS-100
- PS-103
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- PS-107 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A remote receipt carries approval_source, executing_subsystem, the effective account and a non-secret credential handle."
- "A YOLO send records authority_kind=mode with the effective mode and the task, target and snapshot refs."
- "A previously approved build grant records authority_kind=build_grant with its grant, revision, issuer and ownership refs."
- "Only an actual human decision carries authority_kind=human, so a mode or grant admission does not read as a human decision."
- "human_confirmed never stands in for mode or grant authority on a new remote-side-effect receipt."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: remote_side_effect_receipt_provenance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Remote-side-effect receipts
- approval_source
- executing_subsystem
- effective account
- credential handle
- explicit confirm
- cached permission
- policy auto-allow
- browser fallback
- git
- GitHub API
- docker CLI
- kubectl
- SSH remote
negative_constraints:
- Remote-side-effect receipts must not omit provenance for approval source, executing subsystem, effective
  account, or credential handle.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Permissions_System.md
- Plans/storage-plan.md
```

### PS-108 - Sensitive Metadata Export Masking

```yaml
plan_unit_id: PS-108
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Sensitive metadata minimization masks remote URLs, private repo names, registry namespaces, Docker Hub account identity, kube context names, namespace and workload names, discovered service URLs, port-forward endpoints, screenshots, and downloaded scrubbed artifacts by default unless the user explicitly chooses a fuller export profile. Amended 2026-10-31 (DL-270): pm export, pm db dump, pm inspect, pm tail and the in-app record inspector (SP-339) apply this same default masking and redaction profile; a fuller view needs the explicit fuller profile."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-105
- PS-106
unblocks: []
acceptance_criteria:
- "PS-108 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "An export masks remote URLs, private repo names, registry namespaces and the Docker Hub account identity by default."
- "An export masks kube context names, namespace and workload names, discovered service URLs and port-forward endpoints by default."
- "pm export, pm db dump, pm inspect, pm tail and the in-app record inspector apply the same default masking and redaction profile."
- "A fuller view of a masked value appears only where the user explicitly chose a fuller export profile."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: sensitive_metadata_export_masking
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "remote URLs"
- "private repo names"
- "registry namespaces"
- "Docker Hub account identity"
- "kube context names"
- "namespace/workload names"
- "discovered service URLs"
- "port-forward endpoints"
- "screenshots"
- "downloaded scrubbed artifacts"
- "fuller export profile"
negative_constraints:
- "Exports and screenshots mask sensitive metadata by default unless the user explicitly chooses a fuller export profile."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Project_Output_Artifacts.md"
- "Plans/FinalGUISpec.md"
```

### PS-109 - Project Delete Residue Cleanup

```yaml
plan_unit_id: PS-109
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "/logout/project-delete, unlink, and project-delete cleanup clear or invalidate non-secret residue that can identify the user or project, including validation snapshots, account identity, workflow admin receipts, registry capability snapshots, kube context selections, discovered endpoints, and downloaded scrubbed artifacts. Amended 2026-10-31 (DL-270): cleanup also releases the project's payload-store references (SP-337) through reference-counted garbage collection that honours holds and backups, and drops project-scoped Parquet partitions and Tantivy and DuckDB derived data (SP-341). It does not delete pack files directly."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-055
- PS-076
- PS-107
unblocks: []
acceptance_criteria:
- "PS-109 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A project delete clears or invalidates the validation snapshots, account identity, workflow admin receipts, registry capability snapshots, kube context selections, discovered endpoints and downloaded scrubbed artifacts that can identify the user or project."
- "Project-delete cleanup releases the project's payload-store references through reference-counted garbage collection that honours holds and backups."
- "Cleanup drops the project-scoped Parquet partitions and the Tantivy and DuckDB derived data."
- "Cleanup does not delete pack files directly."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: project_delete_residue_cleanup
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "/logout/project-delete"
- "unlink"
- "project-delete cleanup"
- "non-secret residue"
- "validation snapshots"
- "last-used account identity"
- "workflow admin receipts"
- "registry capability snapshots"
- "kube context selections"
- "discovered endpoints"
- "downloaded scrubbed artifacts"
negative_constraints:
- "Project delete cleanup must not retain non-secret residue that can still identify the user or project."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/storage-plan.md"
```

### PS-110 - Privileged Session Metadata Minimization

```yaml
plan_unit_id: PS-110
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Session-style privileged operations persist bounded metadata only for actor, target, timestamps, credential realm, transport, local bind address or port when relevant, and requested versus effective state; interactive transcript and stdin are not persisted by default."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-092
- PS-102
- PS-107
unblocks: []
acceptance_criteria:
- "PS-110 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A session-style privileged operation persists bounded metadata only: actor, target, timestamps, credential realm, transport, a relevant local bind address or port, and requested versus effective state."
- "An interactive transcript and the stdin of a session-style privileged operation are not persisted by default."
- "A kubectl exec session's stdin content does not appear in that session's persisted metadata under the default rule."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: privileged_session_metadata_minimization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "docker exec/attach"
- "kubectl exec"
- "kubectl port-forward"
- "remote SCM-over-SSH mutation sessions"
- "browser/device auth handoffs"
- "actor"
- "target"
- "started/ended timestamps"
- "credential realm"
- "transport"
- "local bind address/port"
- "requested vs effective state"
- "interactive transcript"
- "stdin"
negative_constraints:
- "Do not persist interactive transcript or stdin by default for session-style privileged operations."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/storage-plan.md"
```

### PS-111 - Build Deploy Secret No Persist No Echo

```yaml
plan_unit_id: PS-111
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Build and deploy secret handling uses no-persist and no-echo rules for docker build secrets, build args, compose env files, registry auth helpers, kube Secret manifests, and generated deployment YAML containing sensitive values."
gui_related: false
gui_classification_reason: "This unit defines backend/runtime, policy, security, storage, dispatch, or governance behavior rather than visual presentation."
split_recommended: false
depends_on:
- PS-105
- PS-108
unblocks: []
acceptance_criteria:
- "PS-111 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A build arg that carries a sensitive value is neither echoed nor persisted by build and deploy secret handling."
- "A generated deployment YAML holding sensitive values keeps them out of receipts and evidence, which carry at most the allowed redacted identity."
- "Registry auth helpers and compose env files come under the same no-persist and no-echo handling as docker build secrets."
- "A kube Secret manifest value enters no index, is not echoed or persisted, and appears in receipts and evidence at most as the allowed redacted identity."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: build_deploy_secret_no_persist_no_echo
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "Build/deploy secret-handling"
- "no-persist/no-echo"
- "docker build secrets"
- "build args"
- "compose env files"
- "registry auth helpers"
- "kube Secret manifests"
- "generated deployment YAML"
- "sensitive values"
negative_constraints:
- "Sensitive build and deployment values must not be echoed, persisted, rendered back in full, indexed, or included in receipts/evidence beyond allowed redacted identity."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Containers_Registry_and_Unraid.md"
```

### PS-112 - Secret Rendering And ConfigMap Redaction

```yaml
plan_unit_id: PS-112
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Secret resources are never rendered back in full, indexed, or included in receipts or evidence beyond kind, name, namespace, and redacted status; ConfigMap rendering follows a separate configurable redaction policy because it may contain sensitive plaintext."
gui_related: true
gui_classification_reason: "This unit defines user-visible permission disclosure, approval presentation, GUI references, or compact surface wording."
split_recommended: false
depends_on:
- PS-108
- PS-111
unblocks: []
acceptance_criteria:
- "PS-112 remains addressable as a fine-grained Permissions System PlanUnit with source-span coverage."
- "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."
- "A Secret resource in a receipt or in evidence carries only kind, name, namespace and redacted status, never the full secret."
- "A Secret resource is not indexed at all, so the index holds no part of its value, while a receipt or evidence entry may carry only kind, name, namespace and redacted status."
- "ConfigMap rendering follows its own configurable redaction policy, separate from the Secret rule, because a ConfigMap may hold sensitive plaintext."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: permission_system_drift
reasoning_tier: standard
context_scope: permissions_system_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: secret_resource_rendering_redaction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0078
preserved_exact_tokens:
- "Secret resources"
- "kind/name/namespace"
- "redacted status"
- "ConfigMap rendering"
- "separate configurable redaction policy"
- "sensitive plaintext"
negative_constraints:
- "Secret resources are never rendered back in full, indexed, or included in receipts/evidence beyond kind, name, namespace, and redacted status."
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- "Plans/Permissions_System.md"
- "Plans/Containers_Registry_and_Unraid.md"
- "Plans/FinalGUISpec.md"
```

### PS-001 - Permissions System Source-Preserving Bridge Retired

```yaml
plan_unit_id: PS-001
unit_type: generated_artifact_residual
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "PS-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 208 because Permissions_System-S0079 through S0082 are generated standardization tail material: Owner / Consumer Map, PlanUnits heading, former generated PS-001 bridge, and Migration Coverage. Permissions_System-S0001 through S0078 are covered by PS-002 through PS-112 or explicit structural and split dispositions. PS-001 no longer carries source_preserving_planunit compile mode and must not own product coverage."
gui_related: false
gui_classification_reason: "The retired bridge is generated migration lineage rather than implementation-facing GUI behavior, even though the retired source lineage preserved earlier GUI-related product tokens."
split_recommended: false
depends_on:
- PS-002
- PS-003
- PS-004
- PS-005
- PS-006
- PS-007
- PS-008
- PS-009
- PS-010
- PS-011
- PS-012
- PS-013
- PS-014
- PS-015
- PS-016
- PS-017
- PS-018
- PS-019
- PS-020
- PS-021
- PS-022
- PS-023
- PS-024
- PS-025
- PS-026
- PS-027
- PS-028
- PS-029
- PS-030
- PS-031
- PS-032
- PS-033
- PS-034
- PS-035
- PS-036
- PS-037
- PS-038
- PS-039
- PS-040
- PS-041
- PS-042
- PS-043
- PS-044
- PS-045
- PS-046
- PS-047
- PS-048
- PS-049
- PS-050
- PS-051
- PS-052
- PS-053
- PS-054
- PS-055
- PS-056
- PS-057
- PS-058
- PS-059
- PS-060
- PS-061
- PS-062
- PS-063
- PS-064
- PS-065
- PS-066
- PS-067
- PS-068
- PS-069
- PS-070
- PS-071
- PS-072
- PS-073
- PS-074
- PS-075
- PS-076
- PS-077
- PS-078
- PS-079
- PS-080
- PS-081
- PS-082
- PS-083
- PS-084
- PS-085
- PS-086
- PS-087
- PS-088
- PS-089
- PS-090
- PS-091
- PS-092
- PS-093
- PS-094
- PS-095
- PS-096
- PS-097
- PS-098
- PS-099
- PS-100
- PS-101
- PS-102
- PS-103
- PS-104
- PS-105
- PS-106
- PS-107
- PS-108
- PS-109
- PS-110
- PS-111
- PS-112
unblocks: []
acceptance_criteria:
- "Permissions_System-S0001 through S0078 remain mapped to fine-grained Permissions System PlanUnits or explicit structural dispositions rather than PS-001."
- "Permissions_System-S0079 through S0082 are generated standardization tail material or retired bridge lineage, not product implementation coverage."
- "PS-001 no longer uses source_preserving_planunit mode and creates no WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: permissions_system_generated_tail_batch_208
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0079
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0080
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0081
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Permissions_System-S0082
preserved_exact_tokens:
- "source_preserving_planunit"
- "Permissions System (Canonical SSOT) Source-Preserving PlanUnit"
- "Permissions_System-S0079"
- "Permissions_System-S0082"
- "Migration Coverage"
- "PlanUnits"
- "Owner / Consumer Map"
negative_constraints:
- "PS-001 must not provide product implementation coverage for Permissions_System-S0001 through S0078 after Phase 2B batch 208."
- "PS-001 must not override PS-002 through PS-112 or later fine-grained Permissions System PlanUnits."
- "Do not rely on one coarse source_preserving_planunit as the final implementation standard for Permissions_System.md."
preserved_contractrefs:
- "ContractRef lineage remains preserved in span_map and coverage_map; malformed trailing apostrophes from the generated PS-001 span are lineage only and are not promoted as active ContractRefs."
compatibility_only_notes:
- "The retired bridge is compatibility lineage for generated Owner / Consumer Map, generated PlanUnits, former PS-001 bridge, and Migration Coverage tail spans only."
stale_retired_dispositions:
- "Former generated source-preserving bridge material is retired as migration lineage only."
owner_hints:
- Plans/Permissions_System.md
```

## Migration Coverage

Original hash: `7d57d29a08eee4d90cd25bb6d060b5ad46b82d48ac4dd95e4167e1818fed9134`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

The initial source-preserving standardization preserved `Permissions_System-S0001` through `Permissions_System-S0078` in place under `PS-001`. Phase 2B batch 205 supersedes that coarse mapping for `Permissions_System-S0001` through `Permissions_System-S0027` with fine-grained PlanUnits `PS-002` through `PS-027`, including split coverage for mixed GUI/backend span `Permissions_System-S0009` and precedence span `Permissions_System-S0021`. `PS-001` is narrowed to residual source-preserving coverage for `Permissions_System-S0028` through `Permissions_System-S0078` only and must not override the fine-grained units. Batch 205 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

Phase 2B batch 206 atomized `Permissions_System-S0028` through `Permissions_System-S0046` into fine-grained PlanUnits `PS-028` through `PS-059`, including split coverage for mixed spans `Permissions_System-S0028`, `S0032`, `S0034`, `S0035`, `S0036`, `S0041`, and `S0042`, and structural carry-through for container headings `Permissions_System-S0037` and `S0045`. `PS-001` is narrowed to residual source-preserving coverage for `Permissions_System-S0047` through `Permissions_System-S0078` only and must not override the fine-grained units. Batch 206 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

Phase 2B batch 207 atomized `Permissions_System-S0047` through `Permissions_System-S0073` into fine-grained PlanUnits `PS-060` through `PS-089`, including split coverage for mixed spans `Permissions_System-S0048`, `S0052`, `S0056`, `S0066`, and `S0069`, and structural carry-through for container headings `Permissions_System-S0058` and `S0072`. `PS-001` is narrowed to residual source-preserving coverage for `Permissions_System-S0074` through `Permissions_System-S0078` only and must not override the fine-grained units. Batch 207 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.
Phase 2B batch 208 atomized `Permissions_System-S0074` through `Permissions_System-S0078` into fine-grained PlanUnits `PS-090` through `PS-112`, including split coverage for recovery-option payloads, permission snapshots, Source Control/GitHub Actions/Docker Manager addendum behavior, provider exposure, remote-side-effect provenance, sensitive metadata masking, privileged-session metadata minimization, and secret redaction. Batch 208 structurally dispositioned generated tail spans `Permissions_System-S0079`, `Permissions_System-S0080`, and `Permissions_System-S0082`, and retired generated bridge span `Permissions_System-S0081` through `PS-001` as migration-lineage-only compatibility residue. `PS-001` no longer uses `source_preserving_planunit` mode and must not own product coverage. Batch 208 did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code.

## Ledger Compile Addendum - pldg-20260614-002

### PS-113 - Approval Scope Level And Cross-Boundary Carryover

```yaml
plan_unit_id: PS-113
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: |-
  approval_scope_key includes explicit scope_kind/project_id, tagged Computer/Host/Environment, actual roots, thread/run/actor/account and operation/target/mode identity, retaining lane/package/node only where genuinely present. It never depends on visible Project or provider session alone. Cross-project read/send grants are deliberate PS-145 scope exceptions; their exact boundaries are recorded and rechecked at source and receiver. They never transfer mutation, mode, durable Always, protected consent or build-grant authority. Children inherit only a narrower task and ceiling. Conversion reissues destination evidence and any old source approval remains historical. approval_scope_level is the closed enum once, session, always_project, always_computer or always_everywhere and governs approval reuse and carryover under approval_scope_key only; PS-145 cross-project read/send grants and PS-147 build grants are not values of it and stay exactly as written. once covers one invocation. session is ephemeral under approval_scope_key and lasts for the current session as section 6 defines it (every run of an Assistant Chat session, otherwise the run it was granted in); it never crosses lane, project, account or mode. An eligible session grant, an Assistant Chat grant at approval_scope_level session, covers a new run of the same chat only through the chat-session reuse projection, the exact blocked-episode approval_scope_key with only run removed, until that chat session ends or the app restarts; every other comparison, including the blocked episode, audit and reject cascade, stays exact on the full run-bound key, and drift in any other member still invalidates reuse. always_project, always_computer and always_everywhere are the person-created durable rules through create_project_rule, create_computer_rule and create_global_rule normalized to Everywhere; Package, Seam and Lane durable scopes are the scope_key of an always_project rule. once and session never cross an account, while always_project, always_computer and always_everywhere apply under any account, because they are person-created explicit levels and the section 9 persisted rule fields record no account; that explicit level is the explicit approval_scope_level that crossing requires, and scoped key coverage and permission-class allowance still apply, so implicit cross-account carryover stays forbidden. Each attempt under the new account still captures its own PS-132 admission evidence and a durable rule never reuses an old snapshot, and an operation whose target is account-bound (a credential, a provider route, an account switch) has a different target under another account, so scoped key coverage fails and it asks again. No level is preselected, no-project hides always_project, YOLO never yields an always_* level, path rules never offer always_everywhere, and Deny is a decision, not a level. Plans/approval_scope_contracts.schema.json mirrors this closed enum as its approval_scope_level definition and its approval_scope_key definition, owned by this unit.

  Approval scope key derivation, serialization, custody and comparison (PS-113 sections 1 to 3). PS-113 owns derivation, serialization, projection and the schema. Parenthesized citations name files relative to Plans/, except scripts/ and tests/ from the repository root; PS is Permissions_System.md, CV is Contracts_V0.md, SP is storage-plan.md and SV is storage_value_registry.json, and numbers after a colon are lines at revision 7fa02ade2926c67c3b0179d7b86afcd934c6f50f. The executable acceptance vectors live in Plans/approval_scope_contract_fixtures.json and run through python3 scripts/pm-approval-scope-contracts.py.

  PS-113 section 1. Sources and member records

  **One minting point.** Permissions derives a record from the authenticated admission or selected durable rule. Serialize its nonempty scalar-string members in the order below. A consumer either receives an exact full key with the matching source join or asks Permissions to derive a new one. A string passing the wire schema proves only syntax. It cannot establish the grant, caller, scope, evidence edition or eligibility (PS:405,556,1019,1211–1212,8241–8268,8277–8284).

  PS-113 section 1.1 Closed dictionary in order

  | Codes in wire order | Meaning and required source |
  |---|---|
  | `k s` | `scope_kind`, `project_id`. Exactly `project` with nonempty `s` or `application` with upstream null project and no `s`. Workflow app partition is `app`. No placeholder Project (CV:26343,26350, PS:10797–10801). |
  | `sv ck c h e` | Owning Server ID, Computer kind, Computer ID, execution Host ID, Environment ID. `ck,c` occur together, kind exactly `server` or `execution_host`. Keep the owning Server and execution location distinct even if their IDs match. Validate a Server or Host tag against that actual owner (PS:10632–10642,10797–10799, `automation_authority_contracts.schema.json:1194–1214`, `shared_integration_runtime.schema.json:2905–2917,3073–3115`). |
  | `t r ak a x` | Canonical thread, PM execution run, typed actor kind and stable actor identity, execution entity ID. Use the requester, preserve the operational identity domain and ID when it is the actor, and keep a distinct execution entity where present. Provider session IDs are correlation only (PS:53–55,7236, `Executor_Protocol.md:161–168`, `execution_unit_context.schema.json:208–227`, `human-in-the-loop.md:279–283`). |
  | `l pk sm n ro` | Lane, package, seam, node, execution role. Normalize import alias `work_package_id` to `package_id`. Validate roles by source, including Executor's closed enum. No UI grouping as a real owner (CV:280,35500, `Executor_Protocol.md:165,175–178`, `human-in-the-loop.md:179`). |
  | `rb ap ra eb ac` | Requested account binding, requested account policy identity, requested account ID, effective binding, effective account ID. Keep independently supplied values even if equal. `none` is a real Executor binding. A null ID creates no segment. Retain the source's binding kind and identity, never a display label (CV:233–237, PS:7118,7132–7135, `execution_unit_context.schema.json:107–124`, `shared_runtime_contracts.schema.json:505–507`). |
  | `rp ep pf pi ri ei hr th up` | Requested and effective platforms, provider family, effective provider identity, requested and effective **runtime** identities, Host ref, transport Host ref, upstream provider ref. Preserve server-profile and route identity in the corresponding owner refs. A runtime identity cannot be supplied by an account ID (CV:237, PS:1217,8277–8279, `shared_runtime_contracts.schema.json:533–547`, `Provider_OpenCode.md:72`). |
  | `sf rm m` | Actor surface identity, requested mode, effective mode. Capture the actual mode decision including an applicable override. Bind stable surface and any scope-bearing route together. Keep policy decision, source and preflight evidence separately verifiable (PS:556,7118,7135,10810–10813, `shared_runtime_contracts.schema.json:508–532`). |
  | `to f sh` | Canonical tool ID for tool work or selected tool matcher for a rule, action family and the full subject digest in PS-113 section 2. The digest binds context including repo/worktree, normalized target, actual roots and effect. Never infer these from a label (CV:284, PS:734,7349–7354,8241–8243,9769). |

  Use the source's exact stable ID for a scalar. For a composite binding or identity lacking one scalar ID, use the UTF-8 text of PS-113 section 2.1's `J(["id",owner-domain,ordered-components])`. Components are all identity-bearing fields in owner order, with named pairs sorted by field name bytes where the source has no order. Use this also for a distinct operational identity accompanying an actor, as `a = J(["id","actor+operational",[actorID,identity_kind,identity_id]])`. Enforce one representation per source shape. Where the same slot admits both raw and composite identity variants, frame both with the domain and component list, including a one-element list for a scalar. Unavailable required components fail admission. No trimming, display conversion, implicit defaults or ID case folding.

  PS-113 section 1.2 Which producer supplies which fields

  **Applicable means required.** Determine applicability from the authenticated owner operation, request, actor and execution capture at issuance. Include every real dimension in PS-113 section 1.1 even if an outbound schema permits omission. An authenticated inapplicable dimension contributes no pair. Unknown, inconsistent or missing required evidence blocks minting and reuse. A nullable payload may record absence only under its existing contract. A required key with missing evidence blocks that write. Where the source contract requires an identity, upstream null or omission never converts it to inapplicable. Never derive absence from a missing UI field. See CV:35500, PS:8241–8245,9803,10809–10818.

  | Source | Derivation or exact inheritance |
  |---|---|
  | **New operation** | Base `k ak a f sh` and `s` iff Project. Add PS-113 section 1.1's entire applicable context. Require `m` for every mode-governed operation, `rm` for a requested mode, `ro` for any role-bearing source, `to` for a tool, `t r` for chat, `r` for run-bound work, `l pk sm n x` for each actual owner. Every bound account, runtime, surface, Computer, Host, Environment and root is mandatory. A genuinely model-free, threadless owner action supplies no invented tool, account or thread (PS:53–55,556,8241–8243,8277–8279, CV:252,24879–24883). |
  | **Project blocked episode** | Base + `k=project s r n`. For a tool require the pre-dispatch tool capture and join the real tool use. Bind `run_id,node_id,blocked_sequence,attempt_id?` beside the key. Copy the full key across the request, resolution, timeout, HITL, recovery and doom-loop joins. Keep ordering of admitted actions, snapshot, approver and decision separate (CV:954–957,7006–7008,16257–16260,35500,35540,35580,35620, PS:7236, `human-in-the-loop.md:61,288–294,1790`). |
  | **Executor and host** | Executor admission requires base + `r n ro rb` and actual operational identity. An optional Project link requires authoritative scope selection, never a guess of application. `rb=none` with no IDs, no thread and no tool is legitimate for a corresponding unit. Use the admitted unit operation and unit target for a unit-only decision. A host command joins that context and the Permissions decision for its actual command, Host, policy and target. A different effect needs its own admission. Handler args cannot mint keys (`Executor_Protocol.md:161–178`, CV:24879–24883, PS:9292, `Containers_Registry_and_Unraid.md:9678`). |
  | **Typed chat tool request** | Application requires base + `k=application sv ck c h e t r ro sf rm m to` and the applicable account and runtime evidence. Use the owner's actual requested and resolved mode from admission. Require the real request ID, thread, tool, target ref and hash, snapshot, source evidence and Stop joins. No `s`, no synthetic node. A Project chat tool uses its true Project counterpart with `k=project s`. Neither requires a node solely to ask. Join through the typed record, with no added field on its closed payload. A pure conversation's empty roots/null cwd do not relax tool asks (PS:10797–10818, `application_workflow_contracts.schema.json:6409–6428,6460–6483,9820–9838,9854–9907`, CV:57831–57834,57879–57885,57952–57954, SP:36428,79735–79738,79780). |
  | **Concern and Goal** | A new concern decision uses base + actor ref, concern target and exact action. Verify the current snapshot and allowed action separately. Goal approval takes the original actor, role, real lane/account context, target and operation at request. Carry that key unchanged in resolution provenance even when resolver role or account differs. Nullable effective account is legitimate. Keep resolver identity separately (CV:252, `goal_lifecycle_host_contracts/schemas/contracts.schema.json:354–355,426–427,7551–7577,7654–7658`, `scripts/pm_goal_own_b_oracles.py:232–234`). |
  | **Other tool and permission routes** | Discovery, plugin, web, skill, provider bridge and domain decisions use base plus their exact permission axis, tool when applicable, requested/effective remote or route identity, target and action. Declaration-only plugin values are references, never authorization. Requests and results inherit the actual Permissions admission (PS:417–423,8632,9479,9769, `Plugins_System.md:4311`, `Skills_System.md:185,337`, `Provider_Stream_Mapping_External_Reference_A2A.md:1966–1973,2235`). |
  | **Copies and projections** | Both editions of tool denial, approval events, permission snapshots, Executor event joins, Storage views, HITL artifacts, review/navigation, bridge packets and audit copies preserve the exact originating key when present. A denial without a prior grant still uses its actual pre-dispatch admission identity. Enforce local presence per each consumer's own required, nullable or optional reference to the approval_scope_key definition. No minting from a partial projection, approver, selected Project or provider session (CV:35916, PS:7118,9807, SP:2747, `Runtime_Artifacts_Panel.md:2089`, `UI_Command_Catalog.md:11350–11351`, `assistant-chat-design.md:18924–18931`). |

  PS-113 section 1.3 Durable rule core

  The person's actual presenting request keeps its full key. For a new key separately derive the selected rule's `scope_key` with `k to f sh`, plus only the following scope restrictions. Derive `to f` and the rule axis solely from the accepted selector using PS-113 section 2.3. An action-only rule still has its owner's tool selector. Preserve valid family matchers. Never manufacture an originating invocation for a directly authored rule (PS:286–304,397–405,734,1019,4567–4571,8256–8266,10632–10647).

  | Level beside the key | Required representation |
  |---|---|
  | `always_project` | `k.project:s.<project>` and the selected real package, seam or lane identity and any owner ancestors required to qualify it. Project-wide omits these. Include location constraints only if they delimit the selected rule (PS:223–228,926,8258). |
  | `always_computer` | `k.application:ck.<kind>:c.<id>` with **no Project** even when created from one. Include exact Host, Environment and roots where the rule targets them. A Project-restricted choice belongs under Project (PS:729–734,926,10632–10645, SP:36430). |
  | `always_everywhere` | `k.application` without Project, Computer, location or nested Project selectors. Normalize legacy global to Everywhere. Refuse paths and executable locations (PS:926,10632–10645). |

  Keep creation actor, explicit level, `rule_id`, audit, CAS revision, issuer and origin outside the key. No transient actor/thread/run/node/role/mode, requested or effective account or runtime pairs on a rule. Account-bound **targets** remain exact and change under another account. Match the stored rule's actual scope, pattern, action, permission class, origin, precedence and current revision against a fresh admission. Comparing a rule string directly with an invocation key cannot establish coverage. For each existing live rule require the same match set and result before and after reload under unchanged authority. Parse the actual source at load (PS-113 section 2.3). Matching an existing rule requires neither minting a new key nor backfilling a companion. Keep stable revoke/update identity, including pre-UUID rules and distinct rules with equal patterns (PS:734,1031,4567–4571,8256–8266,10645–10647).

  **Revoke by selector.** Preserve both command inputs (PS:734,1031,9490, `UI_Command_Catalog.md:11351,11762–11774`). At command admission bind the authenticated issuing Storage instance, actual destination owner, exact selected level and scope including all qualifiers, expected collection revision and source hash. Resolve `approval_scope_key` as the exact stored rule `scope_key` in that scope. Never project it, use a presenting invocation key, apply rule precedence, collapse duplicates or scan other scopes. Use the bound reader for each actual rule edition. Legacy records retain their original key and ID. Failure to establish the complete match set refuses the operation.

  - **Zero or many.** No mutation on no match. For more than one live match, report ambiguity, allow selection by stable ID and require that explicit route. Keep all instances. A supplied stable ID directly selects exactly that existing rule in the bound scope. If both selectors are supplied require consistency with the named rule.
  - **One.** Resolve to that exact ID. Carry the ID and original revision/hash into the existing closed write request. The owner atomically rechecks scope, liveness, selection, source integrity and collection CAS before revocation. A stale selection fails even if another rule now uniquely matches. Bind retries to the original choice and idempotency record. Refresh and make a new selection on conflict. Preserve ordinary revoke authority and legacy IDs unchanged (`automation_authority_contracts.schema.json:1762–1778,1950–1974,2007`).

  PS-113 section 2. Exact subject bytes

  PS-113 section 2.1 Framing and identity

  Use `H(bytes)` = SHA-256, all 64 lowercase hex digits. `J` encodes an ordered tree of arrays, Unicode scalar strings and nulls as compact UTF-8 JSON. No BOM, spaces between elements, trailing LF, Unicode normalization or slash escaping. Use literal non-ASCII, escape quote and backslash with a backslash, use `\b \t \n \f \r` for those five controls and lowercase `\u00xx` for the rest of U+0000–001F. Reject lone surrogates before encoding. No unordered objects, delimiter concatenation, implicit stringification or platform-dependent sort.

  `sh = H(J(subject))`. Exactly one of these roots applies. Square brackets are arrays, names stand for their values.
  `["effect.v1", f, axis, purpose, target, repo_id, worktree_id, roots, detail]`
  `["rule.v1", f, axis, normalized_pattern, action, target_restriction, roots]`
  - **Invocation mapping only.** Use the canonical attempted operation class for `f` and permission/policy key for `axis`. Use the source's exact registered spelling. For tools with no distinct operation class use the canonical tool key. For a named owner command without a separate policy axis use its command kind as axis. All consumers of the same operation use the same mapping. The two explicitly proposed tool classes used here are `bash.exec` for `bash` execution and `file.read` for `read`. Distinguish verbs, permission axes and target domains. If the owner has a separate action or tool-key discriminator, include it in the effect detail (CV:284, PS:7349–7354,9769, `Decision_Policy.md:774–776`).
  - **Purpose and target.** Bind the exact purpose string including whitespace and case. Bind all target identity components, including account-specific destination and immutable authority when applicable. Include actual repo and worktree wherever applicable even if also in the target. No collapse of missing versus empty. Null in a fixed slot means proven inapplicability only. Missing purpose for a purpose-bound operation, missing target for a targeted operation or unknown worktree applicability refuses reuse (CV:284, PS:1211–1212,7350–7354,9491,9623–9625).
  - **Stable data.** Keep the PM run solely in `r`. Never salt the subject with the run, attempt, approval ID, snapshot ID, issuance time, display text, transient request refs, retry lineage or serialized payload. Retain independent authority checks and expiry beside the key. A target's own external run ID, such as a workflow run, is a target component and stays. Where an operation actually targets a PM run, its independently selected target stays exact. Disallow transfer to a different target (PS:556,1211–1212,9491, `Decision_Policy.md:774`).
  - **Type fidelity.** Keep owner validation, hashes and currentness independent. For the proposed local tuple, encode a revision from an exact nonnegative integer as canonical decimal digits, never via a float. Keep external typed values as owner-canonical byte commitments with schema and recipe identity (PS-113 section 2.3). This local recipe changes no event, app, Storage, Goal, receipt or legacy digest preimage (CV:4677–4681).

  PS-113 section 2.2 Root set

  Bind the **complete authenticated root set**, including readable grants and every second or later root. Durable rules bind only their actual constraints. Encode every applicable set as `["roots.v1",set_revision,tuples]`. `set_revision` is the authenticated set-wide revision, even when the set is empty, or null only if the owner proves that no such revision applies. `tuples` contains the following arrays sorted lexicographically by unsigned bytes of their individual `J` encodings. The entire frame enters `sh`.
  `[execution_host_id, execution_environment_id, root_ref, root_sha256, grant_ref, kind, grant_revision, access]`
  Use all six `WorkflowRootRefV1` values exactly, including its lowercase digest and kind. Resolve revision and access from the actual grant owner at capture. For this recipe `read` means Read only and `change` means Read and change. Preserve any finer scope as `["access",class,exact-owner-restriction]`. Keep the actual per-grant revision in its own slot, null only for a proved set-only versioning scheme. Require all applicable revisions. No grant without revision evidence. For an owner outside WorkflowRootRefV1 with no separate grant, only proved inapplicable grant fields may be null. Never relax a required source field. Reject duplicates, conflicting facts for the same root/grant, missing referenced roots, invalid digests or stale owner joins. Distinct grants at one root stay distinct. Validate every Host and Environment against the authenticated context.

  Only proved inapplicability of the root dimension uses bare `null`. An authenticated empty set uses `["roots.v1",set_revision,[]]` and cannot satisfy a required grant. Missing or stale required roots or revisions refuse admission. A read admission supplies no write authority. Preserve the actual external target and applicable exclusions even for a permitted outside-root read. On restart, re-resolve durable constraints by immutable owner identities and exact grants. A changed binding fails coverage and requires fresh admission. Reordering alone is immaterial (PS:359–366,379,8241–8243,10636–10638,10797–10813,10821–10836, `application_workflow_contracts.schema.json:6475–6482`, `shared_integration_runtime.schema.json:2860–2903,3115–3121`).

  PS-113 section 2.3 Family-specific target and detail

  All rows retain PS-113 section 2.1's outer slots. Ordered component arrays use null placeholders only as above. If a family needs extra effect-bearing fields, wrap its detail once as `["extended",detail,owner_effect]` with the exact PS-113 section 2.3 owner recipe below. Never discard a distinction because a short example lacks it.

  | Family | Input recipe |
  |---|---|
  | **Command** | Target `["process",canonical_executable]` plus any domain target. Detail `["cmd",form,interpreter,dispatch_digest,segments,separators,cwd,env_digest,namespace]`. Form is the actual argv, shell or wrapper form. Hash the exact post-expansion shell program UTF-8 bytes or `J` of the ordered argv, preserving argument boundaries. For wrappers include interpreter, wrapper and nested form in order. Preserve owner environment digest, actual cwd and namespace. Use FileSafe's whole post-expansion, pre-spawn segments, trimming outer whitespace and collapsing internal ASCII whitespace runs to one space, keeping order and metacharacters. Include ordered chaining operators separately. No prefix or joined-segment approval. Independently recheck each segment, guards, exact invocation lease, purpose, project/worktree and retry lineage before spawn. A session match cannot extend a one-shot lease (`FileSafe.md:109–111`, PS:405,9491,9615,9623–9625). |
  | **Files** | Target `["file",root_ref,canonical_absolute_path]` for a single file, using the admitted scope-qualified root in PS-113 section 2.2. Use `["directory",root_ref,path]` for a directory. Use actual external identity with null root only when permitted. Detail `["read"]` for plain read. Other operations use `[verb,owner_effect]`, including ranges, filters, glob, query, write/change content commitment, source and destination where applicable. Apply resolved-root realpath and that filesystem's case semantics. Preserve explicit case-sensitive distinctions and refuse unstable roots (PS:359–366,379,8632,10821–10836). |
  | **SCM, CI, Docker, Kubernetes** | Use `["scm",repo,worktree,worktree_context,branch,commit]`, `["actions",repo_remote,workflow_id,external_run_id,environment]`, `["docker",runtime,registry_host,namespace,repository,image_ref]` or `["k8s",kube_context,namespace,workload_ref,resource_ref]`. Detail `[verb,owner_effect]` binds action class, route, head or UID and all remaining exact effect parameters. Include ad-hoc repo/root identity for app Git. For combined targets use `["targets",primary,secondary,...]` in operation order. Check preflight revision, leases, currentness and Stop again before mutation (`Decision_Policy.md:774–776`, PS:7349–7354,9769). |
  | **Web** | Set `to` to the actual tool ID. Set `f`, subject class and detail operation to the canonical semantic operation. Use `["web",derived_permission_key,normalized_origin,exact_target]` and `[operation,owner_effect]` including format, explicit crawl scope and limits. Apply the registrable-domain rule to the derived key and retain the actual approved pattern. Search/research use null origin and commit the exact query/task for the invocation by the protected recipe below. Use `websearch → search`, `webfetch → read`, `webextract → extract`, `webcrawl → crawl`, `webmap → map` and the actual `research` or `deep_research` operation for `webresearch`. Check against the validated dispatch operation before coverage. Derive the axis independently from the canonical permission key and actual inputs under PS section 3.4A. Search and fetch use their tool keys, fetch also checks the actual host scope. Extract, crawl and map use their own registrable-domain suffix and research its query category. Batch identities follow PS-113 section 2.4. Keep host, wildcard, tier and follow-on coverage as specified below (PS:401–423,434–447,589–595,1034,3049–3052, `Tools.md:714–716,763–764`, `web_operation_contracts.schema.json:47–52,222–225,240–257,273–274,292–293,307–313,350–366`). |
  | **Bridge, host, concern, unit, Goal and other owner effects** | Use `[owner_domain,normalized_target_identity]` and `[operation_class,owner_effect]`. Bind exact capability/profile for host, concern ID and action for concern, unit target and role for unit, actual Goal target and requested operation for Goal. For the A2A bridge use `["a2a",normalized_target_identity,target_hash]` with the exact policy axis. Preserve its target hash over owner-normalized bytes. For a new identity lacking another registered byte recipe, use `H(J(normalized_target_identity))`. Keep native correlation outside it (CV:252,24879–24883, `Executor_Protocol.md:161–168`, `scripts/pm_goal_own_b_oracles.py:232–234`, `Provider_Stream_Mapping_External_Reference_A2A.md:1971–1973,2235`). |
  | **Durable pattern** | Use the second tuple in PS-113 section 2.1. Include the exact selected normalized pattern **and** action `allow`, `ask` or `deny`. Use the durable selector below. For an action-only source use null in the pattern slot, distinct from explicit `"*"` or an actual empty pattern. This is an internal slot. Keep every required command field in its original type. Bind any target restriction as the corresponding typed target, including applicable repo/worktree, root and account-specific destination. Preserve wildcard grammar, ordering, leading-home expansion, resolved-root case and web discriminator semantics. The action is separate from the approval level (PS:290–304,359–373,397–405,734,10645–10647, `automation_authority_contracts.schema.json:1218–1227,1762–1778,1816–1825`). |

  **Durable selector.** At every load, including restart, authenticate the actual rule owner, source bytes, edition, revision/hash, scope, order, origin and acceptance. Select the parser registered for that owner grammar and edition. Parse the current source directly, including config entries or the owner's `tool_pattern`, action, qualifiers and restrictions. Preserve the original edition, key, ID where present and exact precedence. Never synthesize an ID or require a stored selector companion. Cache a parsed selector only in memory under that complete source identity. It carries no authority. Recheck the owner revision before use. On edit, removal or replacement invalidate the old parse and read the actual owner again before deciding. A changed source cannot inherit prior loosening acceptance. Use the accepted tool or permission-key selector as `to`. Use the owner grammar's namespace `["tools"]` for the general tool table (including family-prefixed MCP tools), `["tools","server",server_id]` for a table explicitly limited to that registered server, or `["permission_keys"]` for the policy-key table. Additional owner partitions require registered exact namespace components. Never infer a server restriction from the first matching tool. Select the original scalar or ordered subrule grammar, including legacy shorthand only in its accepting edition. Preserve owner expansion, case rules and default guard semantics. Apply the existing specificity, deny, last-match, profile, guard and ceiling rules. Read-only mirrors and the merged compatibility projection cannot override authenticated live policy (PS:193–228,286–311,359–383,423,722–788,1031,4567–4571,10624–10646,10662–10665, `Tools.md:88–90`).

  **Unmappable legacy rule.** Surface the affected owner, rule location, reason, effective restriction and recovery action. For every possible match of an unmappable allow or ask require a fresh ask, subject to stricter denials. Never auto-allow it. Preserve a deny across the broadest plausible match set, including every previously denied match. If the selector cannot be bounded, deny throughout the affected owner scope. Treat uncertain action as potentially deny. Never skip the rule, fall through to a weaker result or authorize from stale cache. Keep this protection through reload until an authenticated correction or removal. Refuse inexact minting. This visible fallback cannot satisfy the exact-match acceptance test for any supported legacy form. Preserve the separate corrupt-file recovery process (PS:9738–9742).

  | Registered selector kind | Deterministic class and axis |
  |---|---|
  | `exact` for a literal in the applicable table | `f="rule.exact"`, `axis=["rule-axis.v1",namespace,"exact",to]` |
  | `family` for a selector containing an operative wildcard under that table's grammar | `f="rule.family"`, `axis=["rule-axis.v1",namespace,"family",to]` |

  The kind depends solely on the **selector**, independent of context-pattern wildcards. Thus `bash` with `git *` is exact, an action-only `github_*` is family, and `web*:*` is family only where broad policy authoring permits it. Preserve the selected spelling and canonical context pattern separately. Evaluate the registered matcher against the fresh concrete tool or derived policy key in the same namespace, then check the context pattern, restrictions and ordering. The rule class never constrains the invocation to one attempted class (PS:290–304,397–405,423).

  **Owner effect fallback.** For exact non-display semantic inputs already governed by a canonical owner serialization use `["owner",schema_id,edition,recipe_id,H(owner_bytes)]`. Select the effect projection before hashing. Where no byte recipe exists, use `["fields",owner_domain,operation,sorted_pairs]` over all normalized effect arguments and typed target components. Each pair is `[field_name,value]` sorted by unsigned UTF-8 name bytes, unique names. Encode scalar values as `["s",text]`, `["i",canonical_decimal]`, `["b","true" or "false"]`, explicit null as `["null"]`, ordered lists as `["list",values]` and maps as `["map",sorted_pairs]`. Omitted arguments have no pair. Integer text is `0` or an optional minus followed by a nonzero digit and any remaining ASCII decimal digits. Never round or coerce another type to integer. Unordered sets use `["set",values]`, sort by `J` and reject duplicates. For other owner types require an exact typed owner commitment. Use the same scheme for compound normalized targets. Select a registered recipe whenever one exists. Never let callers choose between two encodings of the same effect. Require the complete typed projection. If any owner type, field presence, ordering or semantic distinction lacks an exact commitment, refuse derivation and reuse. Obtain fresh admission with an exact registered recipe. A best-effort hash is forbidden. Preserve independent owner recipes (CV:4677–4681).

  **Protected inputs.** Register the protected slots and codec by owner operation and edition. At the authorized source, before discard, replace **each** such value in the PS-113 section 2 tuple with the following committed leaf. Use it also inside a typed field map. For a protected whole `owner` projection use its registered exact byte commitment, including schema, edition and recipe as in PS-113 section 2.3, as the typed input. There is exactly one path per source shape.
  `D = H(J(["PS-113.protected.v1",domain,field_path,codec,typed_value]))`
  `leaf = ["protected.v1",domain,field_path,codec,D]`
  For the registered owner-byte route the codec is `"owner.v1"` and the typed input is the complete `["owner",…]` tuple. Use the registered operation domain and full ordered component path from its semantic root (field names and canonical decimal indices for lists). For `"fields.v1"` use PS-113 section 2.3's exact typed value, including `["s",exact_text]` for query text. No text folding, trimming or replacement with a redaction label. Use this rule wherever raw effect data cannot persist, including hidden paths in targets or context and protected web inputs. No secrets or values forbidden even as commitments enter this recipe. Unavailable allowed commitment means refusal and fresh admission. No request, snapshot, attempt, session or receipt identity enters `D` or any other semantic slot by association.

  The source computes the leaf and any distinct original receipt input commitments from the **same authorized capture**. Bind the leaf, slot, recipe, owner revision, source identity, applicable request ID and exact source/receipt evidence under PS-113 section 3.2 integrity. Retain only permitted commitments and safe refs, with the same protection as their source. A bare digest is no attestation or confidentiality guarantee. Verify this binding before rebuilding `J(subject)` with those leaves. A fresh request independently commits its own inputs. Never ask a client to supply the old leaf or attempt to recover raw values from a receipt. No raw query, hidden path or sensitive payload in retained derivation data, logs or projections (PS:8632–8640, CV:52638–52640).

  **Discovery.** For `discover_paths` use `f="discover_paths"`, its registered permission key as axis (`discover_paths` when no separate axis), and the actual scope, repo, worktree and roots in their normal slots. The following is the fixed projection for T-161. Use the registered remote identity tuples where applicable, null only with proof of inapplicability. Bind actual owner spellings, typed context and any additional semantic restrictions by the extension rule. Keep current known-host, policy, SSH and snapshot checks separate (`Tools.md:11436–11449`, CV:23740–23748, PS:8632–8640).
  `target = ["discovery",requested_remote_identity,effective_remote_identity,target_kind]`
  `detail = ["discover_paths",consumer_id,surface_type,query_leaf,intent,["i",limit_decimal],["i",budget_ms_decimal],current_context,policy_context,redaction_profile]`
  `query_leaf = leaf("discover_paths",["query_text"],"fields.v1",["s",exact_query_text])`
  Use the PS-113 section 2.3 owner effect for each context, projecting only its semantic fields. On the fields route use domain `discovery` and operation `current_context` or `policy_context` respectively. Use `["omitted"]` and `["null"]` where a fixed slot admits those distinct source states. Validate the source type before framing. Keep CV-1455's `query_digest` over RFC 8785 `[request_id,exact_query_text]` and all original event, append and publication rules untouched (CV:52638–52640). Keep that digest and transient IDs solely on the source side. No circular hash of the event containing the key, no substitution of this receipt digest for `query_leaf`, no raw query in a target ref. Bind the actual approved target independently of request correlation.

  PS-113 section 2.4 Web session coverage

  **Two real records.** At issuance verify granting admission `G` and the actual person-approved declaration `C`. Bind the full original key, its source join and exact `approval_target_ref`, the approved scope and its immutable ref, and `C` to the live session grant. Preserve how that scope covers the original target even if its ref names a single invocation. Freeze the exact approved tool, eligible operations and key derivations, patterns, normalized origins or the approved list of unique batch domains and their member read semantics, crawl discriminator, limits, tier and other restrictions. A suggestion alone cannot establish `C`. Each follow-on has only its own independently authenticated pre-dispatch admission `I` with its own full key, concrete ref, target, tool, derived axis, format, limits and evidence. No synthetic second granting operation (PS:401–405,417–445,556,589–595,1212,3049–3052).

  1. **Verify the grant.** Resolve the live session entry selected by the current context back to the immutable original `G,C` and exact approved refs. Verify both admissions per PS-113 section 3.3 step 1. Check the original grant against the issuance binding. The live entry holds the authenticated issuance map `B` or a lossless immutable join to it. Require `G.map == B` and the full issuance key and refs first. For another eligible run require `serialize(drop_r(G.map)) == serialize(drop_r(B))` as the grant lookup under the current chat. Otherwise retain full records. The comparison with the new caller is step 2, never a test of the grant against itself alone. Keep original `to f sh` and refs intact in this step. A new snapshot references that live grant by its real source. No new grant is minted in the new run.
  2. **Verify the actual context.** Compare `G` and `I` on all present and absent PS-113 section 1.1 context members `k` through `m`, excluding only `r` in the eligible case above. Also compare exact purpose, repo, worktree, full root frame and all other fixed execution, runtime, account and permission constraints. Require current session, owner authority, permitted class, route, capability, policy, Stop, redaction and WebEgressPolicy checks including redirect targets (PS:419–421,556,1210–1212). Compare fixed semantic fields exactly. Vary only the effect components explicitly covered in step 3.
  3. **Apply the declaration.** Verify `I`'s own ref resolves to its exact target and recompute its tool, class, axis and subject from actual inputs. Require the independently expected class in `f`, subject and detail and the independently derived axis in the subject and corresponding target, even if a supplied key is internally consistent. Test the typed effect against `C` while the authorized ref and scope still resolve exactly as issued. Neither the fresh target ref nor its key has to equal the original invocation's for declared coverage. No projection of two dissimilar tool keys to equality. Record both source joins and the coverage result separately. Any unsupported difference, missing join, substitution or drift demands a new decision. Current denials remain binding.

  | Approved declaration | Covered changes subject to steps 1–3 |
  |---|---|
  | Search or research | Any query/task within the **same tool** under the MVP wildcard, including the corresponding freshly derived category. No unrelated tools. |
  | Fetch or extract, map | The same approved operation on its allowed host/site or map root and discriminator. |
  | Approved batch of host-scoped reads | `batch_webfetch` has `webfetch/read` members. `batch_webextract` has `webextract/extract` members. Either declaration covers a later **single** `webfetch/read` or `webextract/extract` on each listed domain. For a later batch of either kind require every actual member to qualify. Never extend coverage to an unlisted domain, a non-read, crawl, map or unrelated operation (PS:581–595,986,3909–3912,5854–5868, `Tools.md:1415–1416,2268–2290,10534–10545`). |
  | Crawl | Crawl, map, extract or fetch read operations under the approved host pattern and applicable crawl scope and limits. Require the actual origin/pattern match **and** correct operation-specific normalized domain key. A matching registrable domain alone cannot authorize a sibling host outside the pattern. |

  **Batch identity and membership.** The wrapper keeps its batch tool ID in `to` and its batch permission key as axis. Use the canonical member operation in `f` and detail. Target `["web-batch",ordered_member_targets]` preserves URL order and multiplicity. Derive each PS-113 section 2.3 member target using its single-tool semantics and bind the shared parameters in detail. Do not insert a wrapper into a closed single-tool payload. Bind the unique authorized domains and actual approved host patterns from the one confirmation to `C`. For each fresh URL require authenticated domain membership, the matching approved origin/pattern, correct member tool, class and derived axis, and all original restrictions. Check redirects too. One uncovered member prevents whole-batch reuse. Preserve single-prompt behavior, limits, format, tier, timeout and egress checks (PS:417–423,434–445,581–595,3909–3912,5868, `Tools.md:2268–2290,10534–10545`).

  **Batch coverage needs an affirmative read classification (OPEN-HIGH-BATCHWEB, ruling 007c).** Batch coverage requires an affirmative owner classification of the full current effect, ordered browser actions included, as a host-scoped read. A canonical `extract` class and a freshly rebuilt full key prove nothing about the member's `actions`: classify each ordered browser action against the browser owner's tiers, where only the always-allowed read and evidence actions (`navigate`, `back`, `reload`, `snapshot`, `screenshot`, console read, network read) keep the effect a read (`Tools.md:744,751`, `web_operation_contracts.schema.json:252–265,733–755`). Any non-read or unclassified effect is refused batch coverage and goes through its normal authority checks. The browser owner's action tier stays an independent dispatch requirement. The crawl declaration covers only read operations, so its covered fetch and extract members pass the same classification (PS:5868).

  Keep screenshot and PDF tier checks, protected-session prohibitions, fan-out disclosure and egress checks on every actual call. Once is exact. Reject cascade stays within the original ask and full key (PS:410–445,589–595,3049–3052,5920–5921).

  PS-113 section 3. Serialization, custody and comparison

  PS-113 section 3.1 Canonical wire form

  1. Validate source and core first. Reject duplicate, unregistered, malformed, empty or non-scalar member values. Do not stringify a missing value. Encode each present value to strict UTF-8. Pass ASCII letters, digits, dot and hyphen literally. Encode underscore as `__` and every other byte as `_` followed by two lowercase hex digits. Thus colon becomes `_3a`, literal `_3a` becomes `__3a` and `é` becomes `_c3_a9`.
  2. Emit `v.1:` followed by `<code>.<escaped_value>` pairs in PS-113 section 1.1 order separated by single colons. Omitted members contribute no bytes. Split a pair at its **first** dot. Decode doubled underscores before hex escapes, reject malformed escapes or UTF-8, and require re-encoding to reproduce the input (no over-escapes, unknown versions, reordered or repeated codes).
  3. If that full ASCII string is at most 256 characters, emit it. Otherwise emit exactly `v.1:k.<kind>:rh.<H(full ASCII string)>`. Reserve `rh` exclusively for overflow. Length is 81 for Project and 85 for application. Never truncate a hash, subject or ID, drop a pair to fit, or accept overflow when readable would fit.
  4. Compare canonical bytes, with exact source verification below. Escaping and order are reversible for the readable member map. Digests are commitments, never reversible encodings or proofs of uniqueness. A detected collision, contradictory evidence or ambiguity refuses reuse. The shared approval_scope_key definition's broader string envelope keeps legitimate opaque existing values structurally valid. A current producer must also prove this derivation.

  PS-113 section 3.2 Required evidence even for overflow

  **Custodian.** Permissions owns immutable derivation evidence for **every** newly minted key. Storage supplies existing authority custody. Commit the member map including `r` when real, encoding version, full key, and the PS-113 section 2 inputs or immutable lossless owner references to them. For protected fields preserve the PS-113 section 2.3 leaf and its source attestation. Bind the semantic capture before dispatch and verify actual receipt integrity when published. Never backfill commitments from display values. No raw sensitive arguments, current Settings reconstruction or projection-derived authority. The evidence can be a verified join across records. A digest alone cannot recover a map (PS:55,325,9803,9832–9837,10808–10816, SP:2747,36428–36430).

  | Owner context | Bind a unique immutable evidence edition to |
  |---|---|
  | **Blocked** | Actual Storage instance and scope, run/node/blocked sequence, applicable attempt, request or tool-use identity and snapshot where supplied. Bind the original blocked admission through the approval-identity record and source evidence (`human-in-the-loop.md:61,288–294`, CV:35500, PS:7236). |
  | **Typed chat** | Actual Storage instance, application Server or Project, thread and request ID, run, tool, target ref/hash, `request_source_ref` and `permission_snapshot_ref`. Bind through request evidence at the typed source and pair the settled original at resolution (CV:57881–57885,57952–57954, SP:36428,79780, `application_workflow_contracts.schema.json:9871–9907`). |
  | **Owner admission** | Actual Storage instance, scope, authenticated owner kind, unique operation/decision identity and applicable execution unit, snapshot and source receipt/ref with integrity and revision. Require exact requester and target. Bind on the owner admission before any consuming write or dispatch (PS:9769,9797–9803,9807, `Executor_Protocol.md:161–169`). |
  | **Durable rule** | For newly minted keys bind the exact owner source edition, scope, stable `rule_id` when applicable and accepted revision/hash through the owner’s CAS. Reparse under that edition for audit. Live matching always uses the authenticated current source. Keep the issuing approval evidence separate from the selected rule evidence (PS:734,1031,4567–4571,10641–10647). |

  Index by the owner join and evidence edition, never the key alone. Authenticated immutable evidence must be committed with or before publication, covered by source integrity and retained at least as long as the dependent audit/recovery records and holds. Keep large evidence behind owner references. Use existing source/receipt evidence outside closed payloads. Storage owns the physical joins and Permissions owns interpretation (PS:1218–1219). Where an owner lacks a lossless slot, specify and register its versioned evidence companion and Storage binding in this batch before enabling the producer. Never add fields to a closed historical payload or make a cache authoritative (PS:968,9803,9832–9837, `shared_runtime_contracts.schema.json:479–492`, `application_workflow_contracts.schema.json:6409–6428,9820–9839`, SP:36428–36430,79780).

  **Named check — Evidence companion coverage.** Maintain an explicit versioned registration per minting context below, including each actual owner, writer and edition. A companion may use an existing immutable lossless source join only when registered and proven complete. Otherwise register a versioned companion outside the closed payload with its Storage binding. The registration records owner recipe, source key, integrity and edition checks, writer, Storage instance/partition and physical binding, commit order, retention/holds, recovery reader and both-tier fixtures. The minimum inventory follows PS-113 section 1.2 and PS-113 section 1.3.

  | Required companion contexts, one registration per applicable source route | Required specialization |
  |---|---|
  | Project blocked admission, including tool, approval and deny without grant | Blocked join above, with actual requester, episode, target and snapshot. |
  | Typed application and typed Project chat asks, separately | Typed chat join above, including tool and request. Cover application chat, Goal, Crew, Plan/Deep Plan and scheduled task or message callers where admitted (PS:10797–10813). |
  | Executor unit, host command, concern decision, Goal approval request | Separate owner admissions with unit, host, concern or Goal operation and exact target. Resolution inherits. |
  | Command/FileSafe, file and directory, SCM, CI, Docker, Kubernetes and other domain operations | Each actual admission route binds its own effect, owner evidence and applicable lease. Include direct non-tool, threadless and mode-governed decisions, remote and external-directory gates, app or Project denials, and source and receiver decisions for cross-project or build operations that actually mint an approval key. Their independent grants keep their existing authority (PS:8241–8250). |
  | Discovery, web invocation, web session declaration, plugin, skill, provider and A2A bridge | Separate owner bindings including protected leaves, authority and verified coverage sources where applicable. Keep session eligibility ephemeral. |
  | Project (including lane/package/seam), Computer and Everywhere durable key producers | For new keys register the lossless owner source join and Storage binding at creation, copy or revision. No stored selector companion. Legacy load, match and stable-ID revoke read the owner edition directly and never become minting paths (PS-113 section 1.3 and PS-113 section 2.3). |

  Cross-check this list against every PS-113 section 1 producer, every actual minting path and every listed consumer's source. Trace pure copies to an enabled source, including inherited denials. Require complete coverage in this batch. **Fail acceptance if any listed context is missing or any producer is enabled before both its verified companion and Storage binding are registered.** An unclassified source fails the check. Disabling or dropping a required route cannot pass it. Missing runtime registrations refuse minting and reuse.

  **Registered inventory.** Each row below is one registration under the named check. Activation is always companion, then Storage binding, then producer. The Storage instance, partition, physical binding, commit order and retention of each row are registered under SP-353 with the same registration ID. Companions AS-EC-01 to AS-EC-33 are the versioned companion pm.approval_scope_evidence.v1, an immutable object in the SP-337 content-addressed store bound through the admission's existing PS-132 permission snapshot record and the owner's own record join. The one exception is a node-free Project admission, which has no permission_snapshot_record.v1 slot: each of AS-EC-12 to AS-EC-33 keeps that snapshot path for an admission owned by a run node and binds a node-free admission through the new Permissions-owned permission_snapshot_record.project_operation.v1, keyed by the admission's owner id, whose source_revisions entry names the evidence object (SP-353). It carries no node field, so a node-owned admission cannot use it. A partition whose permission snapshot record requires a node accepts only a key that carries `n`: permission_snapshot_record.v1 requires node_id and attempt_id. A Project chat tool ask needs no node (PS-113 section 1.2), so AS-EC-09 keeps that snapshot path for an ask from a run node and binds a node-free ask through its own chat_tool_approval_project request_source_ref alone, with no added field on the closed record; its permission_snapshot_ref resolves through the settled SP-2301 request original's content-addressed owner.permissions evidence (finding 5 ruling B). An Executor unit with no Project link is admitted under AS-EC-10's application partition only when the permission_snapshot_record.application.v1 that its execution_unit_context permission_snapshot_id names selects application scope; that snapshot is the authoritative scope selection, and an unlinked unit is never guessed to be application-scoped. The durable producers AS-EC-34 to AS-EC-36 use the existing lossless owner source join. python3 scripts/pm-approval-scope-contracts.py compares these rows, the SP-353 rows and the inventory in Plans/approval_scope_contract_fixtures.json on every build, and for every row removes or misbinds its companion, then its Storage registration alone, and enables its producer too early; each must fail acceptance.

  | Registration | Context | Owner and writer | Companion | Owner recipe | Source key | Integrity and edition checks | Recovery reader | Fixtures | Activation |
  |---|---|---|---|---|---|---|---|---|---|
  | AS-EC-01 | project.blocked.tool | Orchestrator blocked-episode writer for a tool use (PS-132) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 Project blocked episode with the tool's section 2.3 family | blocked_projection.v1:{project_id}:{node_id} with run_id, blocked_sequence, attempt_id and tool_use_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-01 readable, AS-EC-01 overflow | companion, Storage binding, producer |
  | AS-EC-02 | project.blocked.approval | Orchestrator blocked-episode writer for an owner approval (PS-132) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 Project blocked episode with the section 2.3 owner effect | blocked_projection.v1:{project_id}:{node_id} with run_id, blocked_sequence, attempt_id and approval request_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-02 readable, AS-EC-02 overflow | companion, Storage binding, producer |
  | AS-EC-03 | project.blocked.deny_without_grant | pre-dispatch admission writer for a deny with no prior grant | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 pre-dispatch admission identity of the attempted effect | attempt_record.v1:{project_id}:{node_id}:{attempt_number} with snapshot_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-03 readable, AS-EC-03 overflow | companion, Storage binding, producer |
  | AS-EC-04 | typed_chat.application.chat | Assistant Chat typed tool request writer (CV-2301) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request | chat_tool_approval.application.v1:{storage_instance_id}:{server_id}:{thread_id}:{request_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-04 readable, AS-EC-04 overflow | companion, Storage binding, producer |
  | AS-EC-05 | typed_chat.application.goal | Goal typed tool request writer through the shared approval host | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request | chat_tool_approval.application.v1:{storage_instance_id}:{server_id}:{thread_id}:{request_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-05 readable, AS-EC-05 overflow | companion, Storage binding, producer |
  | AS-EC-06 | typed_chat.application.crew | Crew typed tool request writer through the shared approval host | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request | chat_tool_approval.application.v1:{storage_instance_id}:{server_id}:{thread_id}:{request_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-06 readable, AS-EC-06 overflow | companion, Storage binding, producer |
  | AS-EC-07 | typed_chat.application.plan | Plan and Deep Plan typed tool request writer through the shared approval host | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request | chat_tool_approval.application.v1:{storage_instance_id}:{server_id}:{thread_id}:{request_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-07 readable, AS-EC-07 overflow | companion, Storage binding, producer |
  | AS-EC-08 | typed_chat.application.scheduled | scheduled task and scheduled message typed tool request writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request | chat_tool_approval.application.v1:{storage_instance_id}:{server_id}:{thread_id}:{request_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-08 readable, AS-EC-08 overflow | companion, Storage binding, producer |
  | AS-EC-09 | typed_chat.project | Project chat typed tool request writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 typed chat tool request with its true Project counterpart | chat_tool_approval_project record for project_id, thread_id and request_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-09 readable, AS-EC-09 overflow, AS-EC-09 operation.readable, AS-EC-09 operation.overflow | companion, Storage binding, producer |
  | AS-EC-10 | executor.unit | Executor unit admission writer (Executor_Protocol) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 Executor admission with the unit operation and unit target | execution_unit:<execution_unit_id> joined to run_id, node_id and attempt_id through the node start event (Executor_Protocol EP-214) | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-10 readable, AS-EC-10 overflow, AS-EC-10 application.readable, AS-EC-10 application.overflow | companion, Storage binding, producer |
  | AS-EC-11 | executor.host_command | Executor host command admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 host command with Host, policy and target | execution_unit_context_store record with the host command operation identity | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-11 readable, AS-EC-11 overflow | companion, Storage binding, producer |
  | AS-EC-12 | concern.decision | concern decision writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 concern decision with the concern target and exact action | the concern action operation record for concern_id and action_id, keyed by its operation_digest | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-12 readable, AS-EC-12 overflow, AS-EC-12 operation.readable, AS-EC-12 operation.overflow | companion, Storage binding, producer |
  | AS-EC-13 | goal.approval_request | Goal approval request writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 Goal approval with original actor, role, lane and account context | Goal approval_provenance request for goal_id and request_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-13 readable, AS-EC-13 overflow, AS-EC-13 operation.readable, AS-EC-13 operation.overflow | companion, Storage binding, producer |
  | AS-EC-14 | domain.command_filesafe | Command and FileSafe admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 command family | DispatchInvocation dispatch_operation_id of the admitted command invocation, or executor_filesafe_invocation_binding original_admission_transaction_id for a FileSafe restore invocation | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-14 readable, AS-EC-14 overflow, AS-EC-14 operation.readable, AS-EC-14 operation.overflow | companion, Storage binding, producer |
  | AS-EC-15 | domain.file | file admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 files family for a single file | owner admission operation_id with the admitted root_ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-15 readable, AS-EC-15 overflow, AS-EC-15 operation.readable, AS-EC-15 operation.overflow | companion, Storage binding, producer |
  | AS-EC-16 | domain.directory | directory admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 files family for a directory | owner admission operation_id with the admitted root_ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-16 readable, AS-EC-16 overflow, AS-EC-16 operation.readable, AS-EC-16 operation.overflow | companion, Storage binding, producer |
  | AS-EC-17 | domain.scm | source control admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 SCM family | executor_source_control_preflight_receipt_source with repo, worktree and head | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-17 readable, AS-EC-17 overflow, AS-EC-17 operation.readable, AS-EC-17 operation.overflow | companion, Storage binding, producer |
  | AS-EC-18 | domain.ci | CI admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 actions family | owner admission operation_id with workflow_id and external_run_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-18 readable, AS-EC-18 overflow, AS-EC-18 operation.readable, AS-EC-18 operation.overflow | companion, Storage binding, producer |
  | AS-EC-19 | domain.docker | Docker admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 docker family | owner admission operation_id with runtime and image_ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-19 readable, AS-EC-19 overflow, AS-EC-19 operation.readable, AS-EC-19 operation.overflow | companion, Storage binding, producer |
  | AS-EC-20 | domain.kubernetes | Kubernetes admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 k8s family | owner admission operation_id with kube_context and resource_ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-20 readable, AS-EC-20 overflow, AS-EC-20 operation.readable, AS-EC-20 operation.overflow | companion, Storage binding, producer |
  | AS-EC-21 | domain.direct_owner | direct non-tool, threadless and mode-governed owner decision writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 owner effect | owner admission decision_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-21 readable, AS-EC-21 overflow, AS-EC-21 operation.readable, AS-EC-21 operation.overflow | companion, Storage binding, producer |
  | AS-EC-22 | gate.remote | remote gate writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 owner effect with the remote identity | owner admission decision_id with the remote identity | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-22 readable, AS-EC-22 overflow, AS-EC-22 operation.readable, AS-EC-22 operation.overflow | companion, Storage binding, producer |
  | AS-EC-23 | gate.external_directory | external_directory guard writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 files family outside the admitted roots | owner admission decision_id with the external path commitment | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-23 readable, AS-EC-23 overflow, AS-EC-23 operation.readable, AS-EC-23 operation.overflow | companion, Storage binding, producer |
  | AS-EC-24 | denial.application_or_project | application denial writer or Project denial writer, each writing in its own store | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 pre-dispatch admission identity | owner admission decision_id in the application store or the Project store of the denial | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-24 readable, AS-EC-24 overflow, AS-EC-24 project.readable, AS-EC-24 project.overflow, AS-EC-24 operation.readable, AS-EC-24 operation.overflow | companion, Storage binding, producer |
  | AS-EC-25 | cross_boundary.source | cross-project or build source decision writer (PS-145, PS-147) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 owner effect at the source | source admission decision_id with the PS-145 or PS-147 grant ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-25 readable, AS-EC-25 overflow, AS-EC-25 operation.readable, AS-EC-25 operation.overflow | companion, Storage binding, producer |
  | AS-EC-26 | cross_boundary.receiver | cross-project or build receiver decision writer (PS-145, PS-147) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 owner effect at the receiver | receiver admission decision_id with the PS-145 or PS-147 grant ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-26 readable, AS-EC-26 overflow, AS-EC-26 operation.readable, AS-EC-26 operation.overflow | companion, Storage binding, producer |
  | AS-EC-27 | route.discovery | discover_paths admission writer (T-161) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 discovery projection with protected leaves | discovery request_id with the CV-1455 receipt kept source-side | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-27 readable, AS-EC-27 overflow, AS-EC-27 operation.readable, AS-EC-27 operation.overflow | companion, Storage binding, producer |
  | AS-EC-28 | route.web_invocation | web tool admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 web family | web invocation request_id with the approval_target_ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-28 readable, AS-EC-28 overflow, AS-EC-28 operation.readable, AS-EC-28 operation.overflow | companion, Storage binding, producer |
  | AS-EC-29 | route.web_session_declaration | web session declaration writer (grant G and declaration C) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.4 grant G and declaration C | session grant ref with the immutable approved scope ref | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-29 readable, AS-EC-29 overflow, AS-EC-29 operation.readable, AS-EC-29 operation.overflow | companion, Storage binding, producer |
  | AS-EC-30 | route.plugin | plugin permission admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 plugin route with permission axis and target | plugin tool invocation_id the permission engine evaluated (Plugins_System.md HOOK-TOOL-EXECUTE), with plugin_permission_override_operation when a plugin overrides the ask; plugin id and PermissionRequest permission_id are declaration-only references | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-30 readable, AS-EC-30 overflow, AS-EC-30 operation.readable, AS-EC-30 operation.overflow | companion, Storage binding, producer |
  | AS-EC-31 | route.skill | skill permission admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 skill route | skill invocation request id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-31 readable, AS-EC-31 overflow, AS-EC-31 operation.readable, AS-EC-31 operation.overflow | companion, Storage binding, producer |
  | AS-EC-32 | route.provider | provider bridge admission writer | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 1.2 provider route with requested and effective route identity | provider route admission id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-32 readable, AS-EC-32 overflow, AS-EC-32 operation.readable, AS-EC-32 operation.overflow | companion, Storage binding, producer |
  | AS-EC-33 | route.a2a_bridge | A2A bridge admission writer (PSMERA-024) | versioned companion pm.approval_scope_evidence.v1 | PS-113 section 2.3 a2a target with target_hash | A2A repair request with target_hash | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-33 readable, AS-EC-33 overflow, AS-EC-33 operation.readable, AS-EC-33 operation.overflow | companion, Storage binding, producer |
  | AS-EC-34 | durable.always_project | Project rule writer through create_project_rule (PS-144 acceptance) | existing lossless owner source join | PS-113 section 1.3 always_project with the section 2.3 durable pattern | .puppet-master/permissions.toml edition, revision, hash and entry order for project_id | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-34 readable, AS-EC-34 overflow | companion, Storage binding, producer |
  | AS-EC-35 | durable.always_computer | Computer rule writer through create_computer_rule | existing lossless owner source join | PS-113 section 1.3 always_computer with the section 2.3 durable pattern | permission_rule.computer.v1:{storage_instance_id}:{computer_domain}:{computer_id}:{rule_id} | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-35 readable, AS-EC-35 overflow | companion, Storage binding, producer |
  | AS-EC-36 | durable.always_everywhere | Everywhere rule writer through create_global_rule normalized to Everywhere | existing lossless owner source join | PS-113 section 1.3 always_everywhere with the section 2.3 durable pattern | settings-home writer record for the Everywhere rule_id and revision | source integrity; evidence edition pm.approval_scope_evidence.v1; full-key reserialization; protected-leaf attestation where present | PS-113 evidence reader at the bound edition | AS-EC-36 readable, AS-EC-36 overflow | companion, Storage binding, producer |
  **Pure copy consumers.** Each row traces one consumer's references to the shared approval_scope_key definition to the enabled registration whose key it copies, in the named partition. Every reference to that definition in a repository schema or in Plans/storage_value_registry.json falls under exactly one row, and the inventory in Plans/approval_scope_contract_fixtures.json lists exactly these rows. A source of "the node-bound snapshot join" is the enabled registration that the copy's own authenticated permission_snapshot_record.v1 selects through its permission_decision_context.decision_context_ref evidence object, among the registrations whose registered node-bound Project partition is permission_snapshot_record.v1; the copy must equal that registration's key, and another writer's key on the same join fails. Where one row's locations have different sources, each clause names the locations it covers. A copy traced to no row, to a second row or to a registration other than its row's fails the named check.

  | Copy consumer | Owner schema locations | Source registration | Partition |
  |---|---|---|---|
  | dt_event_contracts approval_requested and its source | `Plans/dt_event_contracts.schema.json#/$defs/approval_requested`, `Plans/dt_event_contracts.schema.json#/$defs/approval_requested_source` | AS-EC-01 | project |
  | dt_event_contracts approval_granted and its source | `Plans/dt_event_contracts.schema.json#/$defs/approval_granted`, `Plans/dt_event_contracts.schema.json#/$defs/approval_granted_source` | AS-EC-01 | project |
  | dt_event_contracts approval_denied and its source | `Plans/dt_event_contracts.schema.json#/$defs/approval_denied`, `Plans/dt_event_contracts.schema.json#/$defs/approval_denied_source` | AS-EC-01 | project |
  | dt_event_contracts approval_timeout and its source | `Plans/dt_event_contracts.schema.json#/$defs/approval_timeout`, `Plans/dt_event_contracts.schema.json#/$defs/approval_timeout_source` | AS-EC-01 | project |
  | dt_event_contracts tool_denied and its source | `Plans/dt_event_contracts.schema.json#/$defs/tool_denied`, `Plans/dt_event_contracts.schema.json#/$defs/tool_denied_source` | AS-EC-03 | project |
  | dt_event_contracts tool_denied_v2 and its application source | `Plans/dt_event_contracts.schema.json#/$defs/tool_denied_v2`, `Plans/dt_event_contracts.schema.json#/$defs/tool_denied_application_source` | AS-EC-24 | application |
  | execution_unit_context approval_scope_key | `Plans/execution_unit_context.schema.json#/properties/approval_scope_key` | AS-EC-10 | project, application |
  | shared_runtime_contracts permission_snapshot_record | `Plans/shared_runtime_contracts.schema.json#/$defs/permission_snapshot_record` | the node-bound snapshot join | project |
  | web_operation_contracts WebPermissionDecision | `Plans/web_operation_contracts.schema.json#/$defs/WebPermissionDecision` | AS-EC-28 | project, operation |
  | goal_lifecycle_host_contracts approval_provenance | `Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json#/$defs/approval_provenance` | AS-EC-13 | project, operation |
  | W3F discovery event payloads, eight families | `Plans/event_payloads/w3f/discovery_backpressure.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_candidates_returned.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_disabled.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_fallback.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_invoked.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_selected.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_unsupported.schema.json#/properties/approval_scope_key`, `Plans/event_payloads/w3f/discovery_verified.schema.json#/properties/approval_scope_key` | AS-EC-27 | project, operation |
  | plugin_package_contracts PermissionRequest | `Plans/plugin_package_contracts.schema.json#/$defs/PermissionRequest` | AS-EC-30 | project, operation |
  | runtime_artifact_hitl_approval type_payload | `Plans/runtime_artifact_hitl_approval.schema.json#/properties/type_payload` | AS-EC-02 | project |
  | projects_refresh_fix_contracts PermissionsReviewV3Request | `Plans/projects_refresh_fix_contracts.schema.json#/$defs/PermissionsReviewV3Request` | AS-EC-21 | project, operation |
  | Storage blocked_projection | `Plans/storage_value_registry.json#family:blocked_projection` | AS-EC-01 | project |
  | Storage permission_snapshot_record and the four DT approval source mirrors | `Plans/storage_value_registry.json#family:permission_snapshot_record`, `Plans/storage_value_registry.json#family:dt_approval_requested_source`, `Plans/storage_value_registry.json#family:dt_approval_granted_source`, `Plans/storage_value_registry.json#family:dt_approval_denied_source`, `Plans/storage_value_registry.json#family:dt_approval_timeout_source` | the node-bound snapshot join for permission_snapshot_record; AS-EC-01 for dt_approval_requested_source, dt_approval_granted_source, dt_approval_denied_source and dt_approval_timeout_source | project |
  | Storage DT tool_denied source mirror | `Plans/storage_value_registry.json#family:dt_tool_denied_source` | AS-EC-03 | project |
  | Storage DT tool_denied application source mirror | `Plans/storage_value_registry.json#family:dt_tool_denied_application_source` | AS-EC-24 | application |

  PS-113 section 3.3 Chat-session projection

  1. For either comparison route resolve the original and fresh source joins under their authenticated editions. Verify integrity, core and applicability, verify the protected leaves and reconstruct `sh`, and reserialize each full record, checking exact equality to the bound key, including scope and tier. Missing, stale, mismatched, ambiguous or unreadable evidence forbids reuse. Preserve history, mark unavailable and obtain fresh admission. No parsing an overflow suffix into a record (PS:1211–1212,9803, SP:27666–27670).
  2. **Ordinary equality.** Require full equality unless this is an eligible chat comparison. Only for a live eligible Assistant Chat `session` grant comparing another run of that same chat session, require both real runs, remove exactly `r` from each verified map, and reserialize from scratch including the length decision. Keep `sh` and every other pair byte-identical. Compare the reduced records and resulting strings. If `A` and `B` differ only in run, deleting `r` yields equal maps, hence equal bytes under this deterministic serializer. The projected value is comparison-only (PS:556,8250–8256).
  3. For ordinary equality still require matching approval target, runtime, permission class, current owner context and execution-time checks. Check the exact `approval_target_ref` and relevant runtime identities apart from string comparison. Each new run freezes fresh evidence. End eligibility on session end or restart. Outside chat, session ends with the run. No projection for a runless source, once, durable matching, audit, pending-ask recovery or reject cascade. A rehydrated episode recovers its full key, never its ephemeral cache authorization (PS:556,991,1211–1212,5920–5921,8250–8265, CV:16248–16260).
  4. **Declared web coverage only.** Apply PS-113 section 2.4 instead of ordinary invocation equality. Keep the issuance binding intact. Derive its comparison value by step 2's serializer on the original grant only when the fresh run qualifies. Compare the independent current context and check the actual effect under the declaration. All eligibility, expiry, full audit and execution checks above still apply. No runless cache authority on disk (PS:434–445,556,1212,3049–3052).
gui_related: false
gui_classification_reason: Approval scope keys and reject-cascade behavior are permission/runtime contracts,
  not visual presentation.
depends_on:
- CV-281
- PS-145
- PS-148
unblocks: []
acceptance_criteria:
- '`approval_scope_key` has a defined schema from the runtime identity envelope over actor/lane/package/project/run/account/tool/context/mode/requested/effective
  identity/execution_role; approval_scope_level governs reuse and carryover under that key.'
- Default carryover remains narrow lane/run/actor scope; crossing lane, run, project, or account boundaries
  requires explicit `approval_scope_level`, scoped key coverage, and permission-class allowance.
- Reject-cascade is evaluated against scoped keys rather than global session state.
- approval_scope_level is the closed enum once, session, always_project, always_computer or always_everywhere;
  PS-145 cross-project grants and PS-147 build grants are not values of it.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
- python3 scripts/pm-approval-scope-contracts.py
risk_class: approval_scope_overreach
reasoning_tier: high
context_scope: permissions_approval_scope
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/Prompt_Pipeline.md
- Plans/human-in-the-loop.md
node_compile_hint:
  mode: approval_scope_key_contract
  create_worknodes: false
source_lineage:
- pldg-20260614-002-part-3-fable-cleanup:atom-0032
- pldg-20260614-002-part-3-fable-cleanup:atom-0048
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N3/N4/N18/N25/N27
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- Approval Scope Key
- approval_scope_key
- runtime identity envelope
- tool/context/mode
- narrow lane/run/actor default carryover
- approval_scope_level
- crossing lane, run, project, or account boundaries
- actor/lane/run/account
- session approval carryover
- reject-cascade
- single-session/single-lane
negative_constraints:
- Do not allow approval reuse from a provider session id alone.
- Do not allow implicit cross-lane, cross-run, cross-project, or cross-account approval carryover.
- Do not preserve single-session/single-lane reject-cascade behavior without actor/lane/run/account identity
  scope.
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.approval_scope_contracts.v1'
owner_hints:
- Plans/Permissions_System.md
- Plans/Prompt_Pipeline.md
- Plans/human-in-the-loop.md
```

## Ledger Compile Addendum - pldg-20260616-001

### PS-114 - Goal Runtime Approval Scope Consumer

```yaml
plan_unit_id: PS-114
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Permissions_System owns existing approval-scope, permission snapshot, approval reuse, and blocked-action payload rules consumed by Goal Runtime high-risk actions. Goal Runtime invokes approval and blocks invisible goals outside predeclared authority, but it does not redefine the permission ladder, approval-scope carryover, or blocked payload schema.
gui_related: false
gui_classification_reason: Approval scope, permission snapshots, and blocked-action payloads are permission/runtime policy, not visual presentation.
depends_on:
  - PS-113
  - CV-286
  - GRS-020
unblocks: []
acceptance_criteria:
  - Goal Runtime approval requests use permission-owned approval scope and permission snapshot semantics.
  - Invisible/internal goals block outside predeclared authority instead of inventing local permission rules.
  - Approval reuse and blocked-action payloads follow Permissions_System carryover and permission-ladder rules.
  - Goal Runtime source atoms support the approval boundary; Permissions_System remains the owner for approval-scope key shapes, snapshots, reuse, and blocked payload schemas.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal Runtime permission/approval review
risk_class: goal_runtime_permission_scope_drift
reasoning_tier: high
context_scope: goal_runtime_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
node_compile_hint:
  mode: goal_runtime_approval_scope_consumer
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0008
  - pldg-20260616-001-goal-runtime-system:atom-0108
  - pldg-20260616-001-goal-runtime-system:dec-0022
preserved_exact_tokens:
  - "approval_scope_key"
  - "permission snapshot"
  - "approval reuse"
  - "blocked-action payload"
  - "predeclared authority"
  - "explicit user approval"
negative_constraints:
  - Do not let Goal Runtime redefine the permission ladder.
  - Do not let invisible/internal goals exceed predeclared authority.
  - Do not infer new permission payload schemas solely from Goal Runtime approval-boundary atoms.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
```

## Ledger Compile Addendum - pldg-20260616-002

### PS-115 - Write Authority And Lane Blockers

```yaml
plan_unit_id: PS-115
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Permissions_System owns write authority checks for read_only, proposal_only, patch_only, isolated_worktree, and leased_writer modes, plus blocked-action payloads for a required job with no usable model after named inheritance (MS-109), overlapping worktree leases, unsafe/destructive scope, and invisible/internal goals that exceed predeclared authority. Permission decisions consume capability_lane and write_mode from contract/storage runtime records and return recoverable blockers where user, Settings, worktree, or approval action can resolve the issue.
gui_related: false
gui_classification_reason: Write authority and blocker payloads are permission/runtime policy; GUI surfaces consume their visible projections.
depends_on:
  - PS-114
  - MS-109
unblocks: []
acceptance_criteria:
  - Permission checks consume write_mode values read_only, proposal_only, patch_only, isolated_worktree, and leased_writer.
  - A required job with no usable model after named inheritance and overlapping write surfaces produce typed blockers; legacy unconfigured-lane is read vocabulary only.
  - Invisible/internal goals cannot exceed predeclared authority.
  - Recoverable blockers name the user, Settings, worktree, or approval action needed to proceed.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal permission/blocker review
risk_class: goalrun_write_authority_drift
reasoning_tier: high
context_scope: goalrun_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/WorktreeGitImprovement.md
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: goalrun_write_authority
  create_worknodes: false
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0036
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0037
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0066
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0102
preserved_exact_tokens:
  - "read_only"
  - "proposal_only"
  - "patch_only"
  - "isolated_worktree"
  - "leased_writer"
  - "capability_lane"
  - "write_mode"
  - "unconfigured-lane"
negative_constraints:
  - Do not let invisible/internal goals exceed predeclared authority.
  - Do not allow overlapping live writes without a permission-owned lease decision.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/WorktreeGitImprovement.md
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### PS-116 - Plans-To-Code Critical Escalation And External Effects

```yaml
plan_unit_id: PS-116
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Permissions_System owns critical user-escalation and external-effect policy for plans-to-code execution. Default hands-off execution escalates to the user only for missing credentials or secrets, billing/payment/legal/license acceptance, unsafe destructive operation, irreversible external side effect, unrecoverable environment failure, true product decision with no inferable answer, or security-sensitive approval. Execution policy must define network access policy, secret access policy, filesystem write policy, destructive command policy, database/test-data policy, browser profile isolation, real-account versus sandbox-account policy, credential redaction, and artifact privacy/retention policy before risky WorkNode execution proceeds.
  Policy field names include network_access_policy, secret_access_policy, and destructive_command_policy, and critical blockers include configured checkpoints only when explicit HITL or approval policy calls for them.
gui_related: false
gui_classification_reason: Permission, approval, network, secrets, destructive command, and privacy policy are security/runtime behavior.
depends_on: [PS-115]
unblocks: [EP-102, GRS-030, HITL-036]
acceptance_criteria:
  - Default user escalation is critical-only.
  - Network, secrets, filesystem writes, destructive commands, database/test data, browser profile isolation, real/sandbox account, credential redaction, and artifact privacy/retention are explicit policy surfaces.
  - Permission blockers name recoverable user, Settings, worktree, or approval action when one exists.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future external-effects policy validation
risk_class: unsafe_external_effect
reasoning_tier: high
context_scope: plans_to_code_permissions
implementation_surfaces: [Plans/Permissions_System.md, Plans/Executor_Protocol.md, Plans/Goal_Runtime_System.md, Plans/FileSafe.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: critical_escalation_external_effects, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0044
  - pldg-20260617-001-plans-to-code-handoff:atom-0045
  - pldg-20260617-001-plans-to-code-handoff:atom-0049
  - pldg-20260617-001-plans-to-code-handoff:dec-0019
  - pldg-20260617-001-plans-to-code-handoff:dec-0021
  - pldg-20260617-001-plans-to-code-handoff:corr-0009
preserved_exact_tokens:
  - "critical authority blockers"
  - "credentials/secrets"
  - "billing/payment/legal/license"
  - "unsafe destructive operation"
  - "irreversible external side effect"
  - "security-sensitive approval"
  - "network access policy"
  - "secret access policy"
  - "destructive command policy"
  - "browser profile isolation"
  - "credential redaction"
negative_constraints:
  - Do not ask the user for ordinary row-level uncertainty in default mode.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/FileSafe.md
  - Plans/Executor_Protocol.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/FileSafe.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### PS-117 - Planning Setup Authority, Remote Context, Secrets, And Testing Permissions

```yaml
plan_unit_id: PS-117
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Planning intake can attach an existing local directory, Git repository, optional GitHub repository, or remote SSH host and project root, recording host, path, repository identity, currentness, and permissions. Clone, fork, repository creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset, and protected-branch operations require the applicable permission policy and durable receipts. For an SSH project, discovery, FileSafe, Git, worktrees, commands, testing, path authority, safe points, and execution occur on the remote host through the authorized adapter, with no silent local fallback. Planning, PRD, Plan Pack, WorkNodeRequest, receipts, logs, and UI projections may identify required secret classes or permission scopes but must carry references or ephemeral handles rather than secret values. Test Capability Discovery searches current official
  and primary sources for appropriate live testing, hot reload, live preview, browser automation, GUI automation, simulator, emulator, device, cloud, accessibility, performance, security, and project-native testing methods relevant to the technology stack. Global or privileged installation, paid services, license acceptance, account creation, credential use, device enrollment, or material external effects require applicable authority and may become a typed blocker rather than an unsafe silent install. Visible testing, screenshots, video, logs, console, network traces, and artifacts apply secret and sensitive-data redaction before display or persistence.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Planning intake records the host, path, repository identity, currentness and permissions of an attached local directory, Git repository, optional GitHub repository or remote SSH host and project root."
- "Clone, fork, repository creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset and protected-branch operations each require the applicable permission policy and a durable receipt."
- "For an SSH project, the discovery, FileSafe, Git, worktree, command, testing, path-authority, safe-point and execution work happens on the remote host through the authorized adapter, with no silent local fallback."
- "Discovery that needs a global or privileged installation, a paid service, license acceptance, account creation, credential use or device enrollment requires applicable authority, and without it that step does not proceed as an unsafe silent install but may become a typed blocker."
- "Planning, PRD, Plan Pack, WorkNodeRequest, receipts, logs and UI projections carry secret references or ephemeral handles instead of secret values, and visible testing captures, screenshots, video, logs, console, network traces and artifacts apply secret and sensitive-data redaction before display or persistence."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/Planning_Wizard.md
- Plans/GitHub_Integration.md
- Plans/FileSafe.md
- Plans/WorktreeGitImprovement.md
- Plans/Executor_Protocol.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Automated_Testing_System.md
- Plans/Tools.md
- Plans/human-in-the-loop.md
- Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0068
- pldg-20260618-001-prd-planning-wizard:atom-0070
- pldg-20260618-001-prd-planning-wizard:atom-0075
- pldg-20260618-001-prd-planning-wizard:atom-0079
- pldg-20260618-001-prd-planning-wizard:atom-0084
- pldg-20260618-001-prd-planning-wizard:atom-0087
- pldg-20260618-001-prd-planning-wizard:atom-0097
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
source_atom_ids:
- atom-0068
- atom-0070
- atom-0075
- atom-0079
- atom-0084
- atom-0087
- atom-0097
decision_refs:
- dec-0014
- dec-0015
- dec-0017
- dec-0019
correction_refs:
- corr-0013
preserved_exact_tokens:
- local path
- Git repository
- GitHub
- SSH
- authority
- receipt
- git init
- push
- PR creation
- remote host
- no silent local fallback
- secret reference
- ephemeral handle
- official sources
- live testing
- hot reload
- live preview
- privileged installation
- paid service
- license acceptance
- redaction
negative_constraints:
- Do not run against an unrelated local copy when remote context is active.
- Do not persist credentials or secret values in ledgers, Plans, compile artifacts, receipts, logs, or Orchestrator projections.
- Do not rely solely on stale internal model knowledge for current tools, versions, setup methods, or platform availability.
- Do not expose credentials, tokens, personal data, or protected project content through visible testing.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/GitHub_Integration.md
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/WorktreeGitImprovement.md
- Plans/Executor_Protocol.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Automated_Testing_System.md
- Plans/Tools.md
- Plans/human-in-the-loop.md
- Plans/Runtime_Artifacts_Panel.md
```

## Ledger Compile Addendum - pldg-20260622-001-fff

### PS-118 - Discovery Permission Snapshot, Host-Trust, And Redaction Fields

```yaml
plan_unit_id: PS-118
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Permissioned discovery requests, results, and receipts carry permission_snapshot_id, approval_scope_key, requested_remote_identity, effective_remote_identity, host_trust_state or known-host outcome, credential_handle_ref without secret material, remote_command_policy_result, and redaction_profile where applicable. Remote manifest discovery is permission/FileSafe-gated before dispatch, and SSH auth failures, passphrase prompts, known-host changes, remote command denial, host unavailable, manifest missing, and approval-required states emit explicit fallback/error receipts plus user-visible prompts or degraded states where appropriate; they never silently become fresh local success results.
gui_related: false
gui_classification_reason: This is permission, SSH trust, credential-handle, and redaction contract ownership; prompt presentation is consumed by GUI docs.
depends_on: [PS-097, PS-098, PS-105, PS-106, PS-110, PS-117, F2-191]
unblocks: [SP-218, ATS-011, ACD-422]
acceptance_criteria:
  - Discovery never stores or displays secret material in permission fields, cache keys, receipts, diagnostics, or prompts.
  - SSH known-host/auth/passphrase/remote-command failures are explicit policy states, not fresh local successes.
  - Receipts preserve permission snapshots and redaction profiles sufficient for audit without leaking protected paths or credentials.
  - "The discovery approval_scope_key commits the protected query leaf at the authorized capture before discard (PS-113 sections 2.3 and 3.2, registration AS-EC-27). That derivation evidence stays separate from the original discovery identity and the request-bound CV-1455 receipt, and event bytes, app root minima and publication ordering stay as CV-291 and CV-1455 define them."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future permission-gated discovery tests.
  - Future SSH auth, known-host, passphrase, remote command denial, and redaction tests.
risk_class: permission_trust_leak
reasoning_tier: high
context_scope: discovery_permission_envelope
implementation_surfaces: [Plans/Permissions_System.md, future DiscoveryService permission context, future SSH prompt flow]
node_compile_hint: {mode: permission_snapshot_trust_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0057
  - pldg-20260622-001-fff:atom-0069
  - pldg-20260622-001-fff:atom-0085
  - pldg-20260622-001-fff:atom-0090
  - pldg-20260622-001-fff:atom-0091
  - pldg-20260622-001-fff:state/precision_contract.json#ssh_topology
source_atom_ids: [atom-0057, atom-0069, atom-0085, atom-0090, atom-0091]
preserved_exact_tokens: ["permission_snapshot_id", "approval_scope_key", "requested_remote_identity", "effective_remote_identity", "host_trust_state", "known-host outcome", "credential_handle_ref without secret material", "remote_command_policy_result", "redaction_profile", "passphrase prompts", "known-host changes", "remote command denial"]
negative_constraints:
  - Do not store or display secret material in discovery requests, cache keys, receipts, diagnostics, or prompts.
  - Do not allow permission or host-trust failure to become fresh local success results.
owner_hints: [Plans/Permissions_System.md, Plans/FileSafe.md, Plans/WorktreeGitImprovement.md, Plans/assistant-chat-design.md]
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### PS-120 - History Permission Redaction And Authority Gates

```yaml
plan_unit_id: PS-120
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: History action authority gates resume, retry, reopen, send-forward, compare, and export against
  currentness, archive/retention, projection freshness, project scope, and user permission. Raw records and evidence
  export requires an explicit evidence/redaction profile. Stale projection blocks compare/export/reopen/send-forward
  until rebuild succeeds. Authority-sensitive actions create or bind live continuations; they never mutate immutable
  historical records in place.
gui_related: true
gui_classification_reason: Defines visible permission/redaction profile choices and authority-blocked action states.
depends_on:
- OP-027
- POA-051
unblocks:
- ATS-012
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "Resume, retry, reopen, send-forward, compare and export are gated on currentness, archive/retention, projection freshness, project scope and user permission."
- "A stale projection blocks compare, export, reopen and send-forward until a rebuild succeeds."
- "Exporting raw records or evidence requires an explicit evidence/redaction profile."
- "An authority-sensitive action creates or binds a live continuation and never mutates the immutable historical record in place."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: history_permission_leak
reasoning_tier: high
context_scope: history_permission_authority
implementation_surfaces:
- Plans/Permissions_System.md
- future History export/action permission prompts
node_compile_hint:
  mode: history_permission_authority
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0018
- pldg-20260626-001-feature-name:atom-0027
- pldg-20260626-001-feature-name:atom-0042
- pldg-20260626-001-feature-name:atom-0058
- pldg-20260626-001-feature-name:atom-0059
- pldg-20260626-001-feature-name:atom-0062
- chat:history-defaults-answers
- chat:history-scope-retention-actions-answers
- chat:history-export-compare-archive-answers
- chat:history-degraded-mode-answer
- chat:history-pressure-test-request
- chat:history-pressure-test-defaults-answer
source_atom_ids:
- atom-0018
- atom-0027
- atom-0042
- atom-0058
- atom-0059
- atom-0062
decision_refs:
- dec-0003
- dec-0004
- dec-0007
- dec-0010
- dec-0011
- dec-0012
preserved_exact_tokens:
- resuming/retrying
- cloning as a new run
- historical orchestrator runs
- Reopen in Wizard
- Send forward when currentness allows
- currentness allows
- yes, and yes.
- raw records/evidence
- explicit evidence/redaction profile
- sounds good
- block compare/export/reopen/send-forward until rebuild succeeds
- until rebuild succeeds
- currentness
- authority
- permissions/redaction profile details
- 'yes'
negative_constraints:
- Do not mutate immutable historical run/document identity in place.
- Do not resume or retry a stale historical run without currentness and authority checks.
- Do not treat clone-as-new-run as the same identity as the original historical run.
- Do not launch Plan Compile, Orchestrator execution, or mutable wizard state directly from stale historical documents
  without currentness checks.
- Do not mutate immutable approved packs or historical document records in place.
- Do not silently include raw records or evidence in ordinary exports.
- Do not bypass permissions or redaction policy when exporting evidence/raw records.
- Do not allow compare/export/reopen/send-forward from stale projection state.
- Do not bypass currentness/authority checks just because rebuild is requested.
- Do not treat successful rebuild as automatic permission to bypass currentness or authority checks.
- Do not mutate immutable historical records after rebuild.
- Do not export secrets, unauthorized provider/account details, or evidence outside the user's permissions.
- Do not omit a manifest of redactions/omissions when evidence export is requested.
owner_hints:
- Plans/Orchestrator_Page.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Permissions_System.md
- Plans/Planning_Wizard.md
- Plans/PRD_Builder.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/UI_Command_Catalog.md
```

### PS-121 - Vision Bridge Image Disclosure Permission

```yaml
plan_unit_id: PS-121
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Before a local image/screenshot reaches a separate vision provider, evaluate the actual application/Project
  policy, source sensitivity/redaction, source class, provider/account and scoped human disclosure. Always
  accept is explicit, visible and revocable, with no preselected This project/This computer/Everywhere choice;
  paths never offer Everywhere. Its key retains user/account/source class/destination/tool/redaction class
  and the selected scope; no-project binds thread/Computer, never a made-up Project. Task YOLO may skip an
  ordinary computer_use ask but never creates, broadens or substitutes the provider/screen disclosure grant.
  Changed provider/account/source sensitivity invalidates reuse.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
depends_on:
- PS-144
- PS-145
unblocks:
- RAP-035
- ACD-425
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build
  tasks are created by this compile.
- "Before a local image or screenshot reaches another vision provider, the app evaluates the application/Project policy, the source sensitivity and redaction, the source class, the provider and account, and the scoped human disclosure."
- "Always accept is explicit, visible and revocable, preselects no This project, This computer or Everywhere choice, and a path rule never offers Everywhere."
- "The always-accept key retains the user and account, the source class, the destination, the tool, the redaction class and the selected scope."
- "Task YOLO may skip an ordinary computer_use ask but never creates, broadens or substitutes the provider and screen disclosure grant."
- "A changed provider, account or source sensitivity invalidates reuse of an earlier disclosure."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: vision_disclosure_leak
reasoning_tier: high
context_scope: vision_bridge_disclosure_permission
implementation_surfaces:
- Plans/Permissions_System.md
- future bridge disclosure popup
- future permission settings
node_compile_hint:
  mode: vision_bridge_permission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0077
- pldg-20260626-001-feature-name:atom-0079
- pldg-20260626-001-feature-name:atom-0083
- pldg-20260626-001-feature-name:atom-0085
- pldg-20260626-001-feature-name:atom-0087
- Plans/Tools.md
- Plans/Prompt_Pipeline.md
- chat:vision-bridge-defaults-answer
- external:github.com/alfaoz/opencode-see-image@cde1615f6dfc9039c58da6813112ee53391b5b49
- chat:vision-pressure-test-request
- chat:vision-pressure-test-defaults-answer
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Models_System.md
- Plans/Media_Generation_and_Capabilities.md
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S16/N10
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
source_atom_ids:
- atom-0077
- atom-0079
- atom-0083
- atom-0085
- atom-0087
decision_refs:
- dec-0014
- dec-0015
- dec-0016
- dec-0017
preserved_exact_tokens:
- local images
- screenshots
- vision provider
- project policy
- permissions
- redaction
- sensitivity_state
- degraded
- 4. Yes
- reject
- accept
- always accept
- doesnt have to be that exact wording
- when you do always, it stops asking
- pop up
- project_id
- user/account identity
- source class
- destination provider/account
- provider-family policy
- tool id
- sensitivity/redaction class
- revocable/resettable
- 'yes'
- sensitivity/redaction policy
- disclosure destination
- explicit user override
- redaction/omission details
- derived artifact manifest
- secrets
- requested/effective provider/model/account
- usage/cost refs
- bounded transient failures
- falls back
- policy permits
- disclosure permission covers the destination
negative_constraints:
- Do not silently send screenshots containing secrets or sensitive local/project context to another provider
  route.
- Do not bypass the existing tool permission model just because the bridge is model-assistive.
- Do not serialize revoked, blocked, expired, or omitted image artifacts as successful prompt content.
- Do not create an implicit always-accept rule without an explicit user choice.
- Do not make always-accept hidden, global by accident, irreversible, or impossible to audit.
- Do not keep prompting after an applicable always-accept rule exists.
- Do not make always-accept global across all projects, providers, users, source types, or sensitivity classes
  by accident.
- Do not create a hidden permission rule that cannot be inspected or revoked.
- Do not keep prompting after an applicable remembered permission exists.
- Do not silently send sensitive screenshots or images to another provider without policy evaluation.
- Do not claim redaction happened without recording redaction/omission metadata.
- Do not expose secret material in manifests, receipts, GUI previews, or exports.
- Do not silently reroute an image to a different provider/account than the user allowed.
- Do not treat provider catalog visibility as proof that a route can currently process image input.
- Do not hide usage/cost attribution when the bridge uses a separate model route.
- An explicitly chosen Everywhere rule is bounded by all non-path source/provider/user/sensitivity dimensions;
  no accidental broadening.
owner_hints:
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Prompt_Pipeline.md
- Plans/Tools.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/storage-plan.md
- Plans/Project_Output_Artifacts.md
- Plans/Models_System.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/usage-feature.md
stale_retired_dispositions:
- '2026-11-03 S16/N10: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Before PM sends a local image or screenshot to a separate vision provider, it evaluates
  project policy, sensitivity/redaction state, source class, destination provider/account, and user disclosure
  permission. The popup offers choices like reject, accept, and always accept; exact wording may differ. Always
  accept is explicit, scoped by project_id, user/account identity, source class, destination provider/account
  or provider-family policy, tool id, and sensitivity/redaction class, then remains visible, auditable, and
  revocable/resettable. PM must not silently reroute images to a destination outside the accepted permission
  scope.'
```

### PS-122 - Teach Guided Mutation Confirmation Gates

```yaml
plan_unit_id: PS-122
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Teacher can guide GUI use through safe route, highlight, focus, scroll, explain, and read-only inspect
  actions. Any mutation, external side effect, settings change, file write, provider disclosure, memory save, or
  command execution requires explicit confirmation or existing policy permission. Degraded states for permission
  denied, unavailable command, missing target, stale navigation, model fallback, missing help entry, or user stop
  must remain visible with a next action rather than silently proceeding.
gui_related: true
gui_classification_reason: Defines visible confirmation and permission gates for Teacher-guided GUI actions.
depends_on:
- CV-297
unblocks:
- ATS-014
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "Teacher guides GUI use through safe route, highlight, focus, scroll, explain and read-only inspect actions."
- "Any mutation, external side effect, settings change, file write, provider disclosure, memory save or command execution requires explicit confirmation or an existing policy permission."
- "A permission-denied, unavailable-command, missing-target, stale-navigation, model-fallback, missing-help-entry or user-stop state stays visible with a next action instead of quietly proceeding."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: teacher_mutation_authority_drift
reasoning_tier: high
context_scope: teach_guided_permission_gates
implementation_surfaces:
- Plans/Permissions_System.md
- future Teacher guided action confirmations
node_compile_hint:
  mode: teach_guided_permission_gate
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0098
- pldg-20260626-001-feature-name:atom-0126
- pldg-20260626-001-feature-name:atom-0142
- pldg-20260626-001-feature-name:atom-0144
- chat:teacher-feature-initial-framing
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md#ACD-410---Internal-Target-Payload-Navigation
- chat:teach-gap-fill-correction
- q-0028
- chat:teach-bundle-accepted-pmconcept-reference
- chat:work-through-teach-gaps
- Plans/Permissions_System.md#2.4A-requested-vs-effective-permissioned-capability-state
- Plans/Permissions_System.md#approval-ui
- Plans/Media_Generation_and_Capabilities.md#MGAC-092
source_atom_ids:
- atom-0098
- atom-0126
- atom-0142
- atom-0144
decision_refs:
- dec-0018
- dec-0019
- dec-0020
- dec-0024
correction_refs:
- corr-0003
preserved_exact_tokens:
- teacher can control the Gui to show the user how to do things
- Gui
- show the user how
- OpenSubject
- route_target
- highlight
- spotlight
- safe guided action
- mutation confirmation
- opening a route
- focusing a panel
- scrolling
- highlighting
- previewing
- explicit confirmation
- action name
- affected object
- risk
- rollback/undo
- Cancel
- control the Gui
- open route
- focus panel
- scroll to section
- highlight control/region
- expand non-mutating details
- preview selection
- changing a setting
- saving memory
- approving a permission
- undo/rollback
- target surface unavailable
- route/control no longer exists
- context stale
- selection lost
- permission blocked
- capability unavailable
- help entry missing
- model fallback/clamp
- user stops
negative_constraints:
- Do not let Teacher perform raw uncontrolled GUI mutation outside stable UI command/route contracts.
- Do not allow mutating/destructive GUI actions without confirmation and capability/permission gates.
- Do not use stale or private panel-local route fields when the route/open contract provides canonical targets.
- Do not let `Do it` execute mutations without a confirmation step.
- Do not make confirmation copy vague about the affected object.
- Do not default a destructive confirmation to proceed.
- Do not use raw cursor/click automation as the teaching UI.
- Do not let Teacher execute mutating actions through `Do it` without confirmation.
- Do not let guided GUI actions bypass Permissions_System requested/effective disclosure.
- Do not keep stepping through a stale or missing UI target.
- Do not hide permission/capability/model degraded states.
- Do not turn degraded guidance into generic apology text without a next action.
owner_hints:
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/Permissions_System.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Glossary.md
```

## Ledger Compile Addendum - pldg-20260627-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260627-001-feature-intake` into Permissions System owner canon. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### PS-123 - Inline Visualizer Sandbox And Library Allowlist Boundary

```yaml
plan_unit_id: PS-123
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Inline visualizer v2 runs in a sandboxed iframe or equivalent isolation boundary with default library allowlist
  empty. Candidate libraries such as Chart.js, D3, Vega-Lite, ECharts, Plotly, and vis-network require exact
  package/version, bundled asset, SHA-256/SRI, license, security, performance, capability, fallback, upgrade/removal,
  and owner approval before use. Remote CDN loading, cdnjs/jsdelivr/unpkg, dynamic imports, unvetted network access,
  undeclared runtime script injection, `allow-same-origin`, parent document scraping, and raw parent localStorage are
  denied. Rust + Slint builds use the PM-owned isolated webview adapter from CV-300, with postMessage-equivalent
  bridge messages validated for origin_nonce, visualizer_artifact_id, method schema, and permission state before host
  execution. Tone.js and Wavesurfer remain deferred until separately approved.
gui_related: false
gui_classification_reason: Defines execution and permission boundaries for visualizer sandboxing and library approval; GUI rendering is owned elsewhere.
depends_on: [ACD-427, CV-300]
unblocks: [F3-404, ATS-015]
acceptance_criteria:
  - Default visualizer library allowlist is empty.
  - Every allowed library has exact version, bundled asset, hash/SRI, license, security, performance, capability, fallback, upgrade/removal, and owner approval evidence.
  - Native webview adapter bridge calls enforce the same sandbox, origin/nonce, method-schema, and no-parent-access policy as iframe/postMessage calls.
  - Sandboxed visualizers cannot reach parent DOM/localStorage or unvetted network/CDN/import paths.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Inline visualizer sandbox and library-denial fixtures
risk_class: visualizer_sandbox_escape
reasoning_tier: high
context_scope: inline_visualizer_v2_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - future inline visualizer sandbox policy
node_compile_hint:
  mode: inline_visualizer_v2_permission_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/inline_visualizer_v2_readiness_matrix.json:iv2-library-allowlist-policy
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0059
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0088
source_atom_ids: [atom-0059, atom-0088]
preserved_exact_tokens:
  - "Chart.js"
  - "D3"
  - "Vega-Lite"
  - "ECharts"
  - "Plotly"
  - "vis-network"
  - "Tone.js"
  - "Wavesurfer"
  - "SHA-256"
  - "SRI"
  - "allow-same-origin"
  - "cdnjs"
  - "jsdelivr"
  - "unpkg"
  - "Rust + Slint"
  - "webview"
  - "origin_nonce"
negative_constraints:
  - No remote CDN loading.
  - No dynamic imports or unvetted network access.
  - No undeclared runtime script injection.
  - No parent document scraping.
  - No raw parent localStorage.
  - Do not approve Tone.js or Wavesurfer through this PlanUnit.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
```

### PS-124 - Notification Destination Secret Custody And Live Send Authority

```yaml
plan_unit_id: PS-124
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Notification destinations that send to Slack, Discord, generic webhook, ntfy, Pushover, Telegram, or other remote
  services require explicit destination enablement and live-send authority. Webhook URLs, bot tokens, push tokens,
  and provider credentials are held only through OS credential references or equivalent secret custody. Receipts,
  screenshots, exports, logs, GUI previews, and test-send labels must not expose raw secrets, webhook URLs, tokens,
  private paths, full prompts, full logs, screenshots, raw diff bodies, or unredacted identities. External notification
  dismissal never resolves PM blocked episodes or canonical conditions.
gui_related: false
gui_classification_reason: Defines credential custody and send authority for notification integrations rather than visual presentation.
depends_on: [CV-298]
unblocks: [SP-222, F3-405, RAP-039, ATS-016]
acceptance_criteria:
  - Live test-send and remote delivery require an enabled destination plus explicit authority.
  - Receipts and UI surfaces store/display secret refs or masked values only.
  - External provider dismissal cannot resolve canonical PM blocker state.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Notification secret custody and live-send permission fixtures
risk_class: notification_secret_exfiltration
reasoning_tier: high
context_scope: notifications_sounds_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - future notification credential custody
node_compile_hint:
  mode: notification_secret_custody_live_send_authority
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/notifications_sounds_readiness_matrix.json:notify-payload-redaction-trust-copy
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/notifications_sounds_readiness_matrix.json:preview-test-send-accessibility
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/notifications_sounds_readiness_matrix.json:notify-delivery-validation-no-secret-evidence
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0062
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0068
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0069
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0091
source_atom_ids: [atom-0062, atom-0068, atom-0069, atom-0091]
preserved_exact_tokens:
  - "Slack"
  - "Discord"
  - "generic webhook"
  - "ntfy"
  - "Pushover"
  - "Telegram"
  - "webhook URLs"
  - "tokens"
  - "OS credential refs"
  - "raw secrets"
  - "External buttons/links"
negative_constraints:
  - Do not expose raw secrets, webhook URLs, tokens, private paths, full prompts, full logs, screenshots, raw diff bodies, or unredacted account identities.
  - Do not let external dismissal resolve PM blocked episodes or canonical conditions.
  - Do not make live send implicit from preview.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/FinalGUISpec.md
```

## Ledger Compile Addendum - pldg-20260629-001-feature-name

This addendum compiles Free Models trust, credential, probe, and live-call authority boundaries. It does not create WorkNodes, NodeSeeds, executable queues, generated governance artifacts, or implementation files.

### PS-125 - Free Models Source Trust Credential And Probe Authority

```yaml
plan_unit_id: PS-125
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Free Models Auto Apply trust is limited to the configured upstream source/channel unless a future Advanced/Support plan explicitly pins another source. Free Models does not own underlying provider credentials; credential collection, secret refs, reconnect, and sign-in authority remain with the underlying provider/account/Multi-Account owner. Live probes, quota-spending checks, costed fallback, and generated-adapter activation require the relevant permission/authority state and must be redacted in diagnostics.
gui_related: false
gui_classification_reason: Defines trust, permission, and credential authority, not a visual surface.
depends_on: []
unblocks: []
acceptance_criteria:
  - Auto Apply rejects untrusted forks, arbitrary URLs, and arbitrary scripts unless a later Advanced/Support plan explicitly pins them.
  - Free Models setup delegates credential custody to the underlying provider/account flow.
  - Default refresh is metadata/catalog-only and does not spend quota by default.
  - Live probes or quota-spending checks require explicit authority and produce redacted evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models trusted source permission fixtures
  - Free Models credential custody fixtures
  - Live probe authority and redaction fixtures
risk_class: source_trust_and_secret_custody_drift
reasoning_tier: high
context_scope: free_models_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - Plans/Multi-Account.md
  - Plans/Models_System.md
  - Plans/FileSafe.md
  - Plans/storage-plan.md
node_compile_hint:
  mode: free_models_source_trust_permissions_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
source_atom_ids: [atom-0018, atom-0019, atom-0033, atom-0058, atom-0059, atom-0068, atom-0072, atom-0193, atom-0196, atom-0197, atom-0200, atom-0277, atom-0278, atom-0280, atom-0293, atom-0294]
preserved_exact_tokens:
  - "trusted upstream source"
  - "configured `vava-nessa/free-coding-models` source/channel"
  - "catalog/model metadata only"
  - "underlying provider/account"
  - "secrets/tokens always redacted"
negative_constraints:
  - Do not collect or store underlying provider credentials inside the Free Models provider.
  - Do not execute arbitrary upstream commands/scripts, local proxies, telemetry hooks, credential writers, endpoint installers, self-update logic, or arbitrary config writers.
  - Do not spend quota during default refresh.
  - Do not expose raw secrets, tokens, or raw provider error payloads in normal UI or diagnostics export.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/Multi-Account.md
  - Plans/Models_System.md
  - Plans/FileSafe.md
```

## Ledger Compile Addendum - pldg-20260630-001-feature-intake

This addendum compiles containerized-host trust, permission, secret, approval, network, and destructive-action gates. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### PS-126 - Containerized Host Trust Permission Secret And Approval Gates

```yaml
plan_unit_id: PS-126
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Containerized-host security fails closed. Discovery, configuration, GUI availability, or a selected host profile is
  not execution approval. Host operations require scoped trust state, permission_snapshot_id, approval_scope_key,
  network_access_policy, secret_access_policy, destructive_command_policy, FileSafe scope, target-bound approvals,
  redaction, and receipt logging before mutation, attach, port exposure, image push, remote SSH, Kubernetes, Unraid,
  registry write, Docker socket, privileged DinD, secret injection, or external side effect. Blocked permission,
  FileSafe, trust, policy, network, and test-gap outcomes remain `blocked != failed` and expose allowed_action_ids plus
  blocked_reason_code rather than silent failure.
gui_related: false
gui_classification_reason: Permission, trust, and approval gates are backend policy behavior, not GUI presentation.
depends_on: [CV-303, CV-304, F2-194, RM-048]
unblocks: [CRAU-091, EP-109, T-166, ATS-019, RAP-042]
acceptance_criteria:
  - Discovery/configuration cannot grant execution, attach, expose-port, push, remote, Kubernetes, Unraid, registry, Docker socket, privileged DinD, or secret-injection authority.
  - Every high-risk host action binds approval to target, host profile/capability, runtime family, permission snapshot, trust policy, and expected receipts.
  - Blocked outcomes preserve blocked_reason_code, blocked scope, policy source, required action, allowed_action_ids, and evidence refs.
  - Raw secrets never appear in host profiles, prompts, GUI, logs, receipts, exports, diagnostics, or evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future containerized host permission and blocked-outcome fixtures
  - future privileged DinD default-disabled fixture
risk_class: containerized_host_permission_bypass
reasoning_tier: high
context_scope: containerized_host_permissions
implementation_surfaces:
  - Plans/Permissions_System.md
  - future host permission policy
node_compile_hint:
  mode: containerized_host_trust_permission_gates
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0018
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0019
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0029
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0034
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0037
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0038
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0044
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0050
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0053
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0060
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0067
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0068
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0069
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0074
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0077
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0079
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0081
source_atom_ids: [atom-0018, atom-0019, atom-0029, atom-0034, atom-0037, atom-0038, atom-0044, atom-0050, atom-0053, atom-0060, atom-0067, atom-0068, atom-0069, atom-0074, atom-0077, atom-0079, atom-0081]
decision_refs: [dec-0005, dec-0008, dec-0017, dec-0020]
preserved_exact_tokens:
  - "approval_scope_key"
  - "permission_snapshot_id"
  - "network_access_policy"
  - "secret_access_policy"
  - "destructive_command_policy"
  - "host trust profile"
  - "discovery is not execution approval"
  - "fails closed"
  - "target-bound approval"
  - "Docker socket"
  - "privileged DinD"
  - "remote SSH"
  - "Kubernetes"
  - "Unraid"
  - "registry writes"
  - "port exposure"
  - "secret injection"
  - "blocked != failed"
  - "permission_denied"
  - "filesafe_blocked"
  - "network_blocked_by_policy"
negative_constraints:
  - Do not equate discovery/configuration/GUI availability with permission to mutate, attach, expose ports, push images, inject secrets, or use remote hosts.
  - Do not allow privileged or remote side effects through generic tool approval or hidden defaults.
  - Do not describe privileged runtime support as a broad trusted mode.
  - Do not count blocked permission/FileSafe/policy outcomes as execution failures.
  - Do not expose raw secrets in records, prompts, GUI, receipts, exports, diagnostics, or evidence.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/FileSafe.md
  - Plans/Contracts_V0.md
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/Executor_Protocol.md
  - Plans/Run_Modes.md
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### PS-127 - P0-PLAN-ACT-PERMISSION-BOUNDARY

```yaml
plan_unit_id: PS-127
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  P0-PLAN-ACT-PERMISSION-BOUNDARY (P0) is compiled as canonical Puppet Master intent for Plan/Act/autonomy boundaries must be runtime enforced: Add AutonomyCeilingReceipt checked after provider/tool parsing but before execution. The runtime, not the model/tool payload, decides whether mutation can proceed. The preserved PM gap/delta is: Need model-independent enforcement receipt that a plan/autonomy mode cannot be downgraded by model output or adapter schema. The observed external-repo signal remains source-lineage evidence: Cline v4 issue reports plan-mode tasks writing files and running Docker/DB schema changes; Cline issue list includes destructive shell commands running without approval when model emitted requires_approval=false; Codex and Warp both expose approvals/autonomy settings and managed permission profile evolution.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- A malicious/buggy tool call with requires_approval=false is still blocked under Plan/Read-only mode.
- Pre-run terminal approval displays command, cwd, mutation class, and effective mode ceiling.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- A malicious/buggy tool call with requires_approval=false is still blocked under Plan/Read-only mode.
- Pre-run terminal approval displays command, cwd, mutation class, and effective mode ceiling.
risk_class: p0_terminal_runtime_hardening
reasoning_tier: high
context_scope: terminal_runtime
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/Run_Modes.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
node_compile_hint:
  mode: p0_plan_act_permission_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0008
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0008
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0004/P0-PLAN-ACT-PERMISSION-BOUNDARY@line=4
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0004/P0-PLAN-ACT-PERMISSION-BOUNDARY
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_external_repo_action_backlog_2026-07-03.jsonl:4
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:833-1329
source_atom_ids:
- atom-0008
external_atom_id: extrepo-20260703-0004
source_row_id: P0-PLAN-ACT-PERMISSION-BOUNDARY
priority: P0
finding_family: Plan/Act/autonomy boundaries must be runtime enforced
source_repos:
- cline/cline
- openai/codex
- warpdotdev/warp
target_docs:
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/Run_Modes.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
owner_hints:
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/Run_Modes.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
preserved_exact_tokens:
- extrepo-20260703-0004
- P0-PLAN-ACT-PERMISSION-BOUNDARY
- P0
- Plan/Act/autonomy boundaries must be runtime enforced
- cline/cline
- openai/codex
- warpdotdev/warp
negative_constraints: []
observed_signal: Cline v4 issue reports plan-mode tasks writing files and running Docker/DB schema changes; Cline issue list includes destructive shell commands running without approval when model emitted requires_approval=false; Codex and Warp both expose approvals/autonomy settings and managed permission profile evolution.
pm_current_coverage: PM has central tool policy engine, permission model, FileSafe, and terminal pre-run approval requirements.
pm_gap_or_delta: Need model-independent enforcement receipt that a plan/autonomy mode cannot be downgraded by model output or adapter schema.
proposal_or_recommendation: >-
  Add AutonomyCeilingReceipt checked after provider/tool parsing but before execution. The runtime, not the model/tool payload, decides whether mutation can proceed.
compile_disposition: create_new_planunit
```

`AutonomyCeilingReceipt` fields: `receipt_id`, `schema_version`, `attempt_id`, `run_id?`, `requested_mode`, `effective_mode`, `ceiling_source_ref`, `tool_call_ref?`, `provider_message_ref?`, `mutation_class`, `decision` (`allow`, `block`, `require_approval`), `blocked_reason_code?`, `permission_snapshot_id`, `created_at_utc`, and `enforcement_point` (`post_parse_pre_execution`). Storage location is the canonical event stream as an `autonomy.ceiling_checked` payload with redb projection by `attempt_id`. Enforcement order is provider/tool parse, schema validation, autonomy ceiling check, permission/FileSafe check, then dispatch.

## FABLE Residual Permission Consent Cleanup Addendum - 2026-07-07

This addendum binds skill invocation and other blocked feature actions to the canonical ask/consent flow without creating a Skills-local approval model.

### PS-131 - Invocation-Time Consent Bridge

```yaml
plan_unit_id: PS-131
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Invocation-time consent uses the existing permission ask flow for tools, skills, web operations, and blocked
  feature actions. A blocked invocation carries blocked_reason_code, approval_scope_key, permission_snapshot_id?,
  ordered allowed_action_ids[], requested_permission_state, effective_permission_state, requesting_context, and
  normalized invocation identity. once, for session, and always remain distinct approval leases, while Skills and
  other consumers route to Permissions through command refs instead of local approval dialogs.
gui_related: true
gui_classification_reason: Permission approval cards, remediation actions, and blocked invocation states are user-visible.
depends_on: [PS-041, PS-042, PS-082, SS-035]
unblocks: [SS-035]
acceptance_criteria:
  - Skill `Needs permission` states use the same blocked payload as tool permission prompts.
  - "`cmd.permissions.review_request` opens the canonical approval/settings path with approval_scope_key and requesting_context."
  - "`cmd.permissions.revoke` remains the canonical revocation command for durable rules and must receive rule_id or approval_scope_key plus scope."
  - Approval leases bind to normalized invocation identity, cwd, env digest, namespace, purpose, project/worktree, and retry lineage.
  - Headless ask denial returns a blocked outcome with allowed remediation actions instead of silently failing.
  - "A revoke by approval_scope_key plus scope resolves the exact stored scope_key inside one bound owner scope and revision. More than one live match reports ambiguity and requires selection by rule_id, a supplied rule_id selects exactly that rule and must agree with any supplied key, and retries stay bound to the original choice (PS-113 section 1.3)."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/fable-20260706 --require-closure-matrix --require-effective-status
risk_class: invocation_consent_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/Permissions_System.md
  - Plans/Skills_System.md
node_compile_hint:
  mode: invocation_time_consent_bridge
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:348
  - fablereport.md:691
  - fablereport.md:696
  - fablereport.md:1047
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "deny"
  - "once"
  - "for session"
  - "always"
  - "approval_scope_key"
  - "allowed_action_ids[]"
  - "cmd.permissions.revoke"
  - "cmd.permissions.review_request"
negative_constraints:
  - Do not create a parallel Skills-only consent dialog.
  - Do not treat approval as reusable CLI privilege outside the normalized invocation identity and approval scope.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime launches, runtime certification evidence, production build tasks, generated governance artifacts, or governance seal outputs.
owner_hints:
  - Plans/Permissions_System.md
  - Plans/Skills_System.md
```

### PS-128 - P0-PROVIDER-EGRESS-HTTP-POLICY

```yaml
plan_unit_id: PS-128
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  P0-PROVIDER-EGRESS-HTTP-POLICY (P0) is compiled as canonical Puppet Master intent for User-configurable provider endpoint egress, redirect, timeout, and SSRF policy: Imported external-repo finding extrepo-20260703-0076 / P0-PROVIDER-EGRESS-HTTP-POLICY (P0). The preserved PM gap/delta is: ProviderCapabilityEpoch and provider policy covered model/account/capability identity, but did not fully specify network-layer egress rules for custom provider URLs. The observed external-repo signal remains source-lineage evidence: Pi issue #6280 requests app-enforced HTTP redirect/error/custom fetch/timeout/cancel policy for provider requests, especially user-configurable OpenAI-compatible URLs. | Codex changelog references approved OpenAI hosts, short-lived remote-control tokens, and browser-origin websocket handshake rejection. | Cline/OpenCode/Pi all expose broad OpenAI-compatible/custom provider surfaces.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- 'Provider calls carry ProviderEgressPolicy: redirect behavior, timeout, abort signal, proxy, DNS policy, private-IP/localhost deny-or-allow, certificate policy, allowed host class, and audit receipt.'
- Custom provider URLs cannot follow redirects to unexpected hosts or local metadata endpoints by default.
- Provider transport receipts record effective URL, redirect count, timeout/cancel cause, and policy decision without leaking secrets.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- 'Provider calls carry ProviderEgressPolicy: redirect behavior, timeout, abort signal, proxy, DNS policy, private-IP/localhost deny-or-allow, certificate policy, allowed host class, and audit receipt.'
- Custom provider URLs cannot follow redirects to unexpected hosts or local metadata endpoints by default.
- Provider transport receipts record effective URL, redirect count, timeout/cancel cause, and policy decision without leaking secrets.
risk_class: p0_terminal_runtime_hardening
reasoning_tier: high
context_scope: terminal_runtime
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: p0_provider_egress_http_policy
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0080
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0080
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0076/P0-PROVIDER-EGRESS-HTTP-POLICY@line=76
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0076/P0-PROVIDER-EGRESS-HTTP-POLICY
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_final_external_repo_closure_backlog_2026-07-03.jsonl:3
source_atom_ids:
- atom-0080
external_atom_id: extrepo-20260703-0076
source_row_id: P0-PROVIDER-EGRESS-HTTP-POLICY
priority: P0
finding_family: User-configurable provider endpoint egress, redirect, timeout, and SSRF policy
target_docs:
- Models_System.md
- Provider_OpenCode.md
- Permissions_System.md
- GitHub_Integration.md
- Contracts_V0.md
- MCP_Integration.md
owner_hints:
- Models_System.md
- Provider_OpenCode.md
- Permissions_System.md
- GitHub_Integration.md
- Contracts_V0.md
- MCP_Integration.md
preserved_exact_tokens:
- extrepo-20260703-0076
- P0-PROVIDER-EGRESS-HTTP-POLICY
- P0
- User-configurable provider endpoint egress, redirect, timeout, and SSRF policy
negative_constraints: []
observed_signal: 'Pi issue #6280 requests app-enforced HTTP redirect/error/custom fetch/timeout/cancel policy for provider requests, especially user-configurable OpenAI-compatible URLs. | Codex changelog references approved OpenAI hosts, short-lived remote-control tokens, and browser-origin websocket handshake rejection. | Cline/OpenCode/Pi all expose broad OpenAI-compatible/custom provider surfaces.'
pm_gap_or_delta: ProviderCapabilityEpoch and provider policy covered model/account/capability identity, but did not fully specify network-layer egress rules for custom provider URLs.
relationship_to_prior_reports: New P0 network/security edge under the provider work.
compile_disposition: create_new_planunit
```

### PS-129 - P0-COMMAND-APPROVAL-LEASE

```yaml
plan_unit_id: PS-129
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  P0-COMMAND-APPROVAL-LEASE (P0) is compiled as canonical Puppet Master intent for Command approval lease bound to normalized command identity: Imported external-repo finding extrepo-20260703-0090 / P0-COMMAND-APPROVAL-LEASE (P0). The preserved PM gap/delta is: Approval must be a lease over invocation form, cwd/env, namespace, purpose, normalized command hash, and retry lineage. The observed external-repo signal remains source-lineage evidence: Cline posix_spawn bug for structured command string; Codex PRs around shell approval boundaries, PowerShell wrappers, command identity, approval purpose.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- argv approval does not cover shell string
- PowerShell wrapper one-shot approval cannot silently retry changed command
- Approval purpose mismatch requires new approval
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- argv approval does not cover shell string
- PowerShell wrapper one-shot approval cannot silently retry changed command
- Approval purpose mismatch requires new approval
risk_class: p0_security_release_supply_chain_hardening
reasoning_tier: high
context_scope: security_release_supply_chain
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: p0_command_approval_lease
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0094
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0094
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0090/P0-COMMAND-APPROVAL-LEASE@line=90
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0090/P0-COMMAND-APPROVAL-LEASE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_one_more_external_repo_backlog_2026-07-03.jsonl:3
source_atom_ids:
- atom-0094
external_atom_id: extrepo-20260703-0090
source_row_id: P0-COMMAND-APPROVAL-LEASE
priority: P0
finding_family: Command approval lease bound to normalized command identity
source_repos:
- Cline
- OpenAI Codex
preserved_exact_tokens:
- extrepo-20260703-0090
- P0-COMMAND-APPROVAL-LEASE
- P0
- Command approval lease bound to normalized command identity
- Cline
- OpenAI Codex
negative_constraints: []
observed_signal: Cline posix_spawn bug for structured command string; Codex PRs around shell approval boundaries, PowerShell wrappers, command identity, approval purpose.
pm_gap_or_delta: Approval must be a lease over invocation form, cwd/env, namespace, purpose, normalized command hash, and retry lineage.
compile_disposition: create_new_planunit
```

### PS-130 - PS-130

```yaml
plan_unit_id: PS-130
unit_type: constraint
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Command approval must be modeled as a GUI-visible runtime/tool lease over normalized invocation form, cwd/env, namespace, purpose, policy snapshot, and retry lineage. Approval never becomes reusable CLI privilege.
gui_related: true
gui_classification_reason: Guardrail affects GUI/user-visible terminal/control surfaces.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- atom-0120 source details remain traceable through source_lineage and preserved source fields.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
- "The GUI exposes a granted command approval as a runtime/tool lease bound to normalized invocation, cwd/env, namespace, purpose, policy snapshot and retry lineage."
- "Presenting a command approval for a different normalized invocation does not give that invocation CLI authority."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
risk_class: import_guardrail_compile
reasoning_tier: standard
context_scope: import_guardrail
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: atom_0120
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0120
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0120
- subagent:019f297e-fcd6-71f1-a6f2-e410e13a3c38
source_atom_ids:
- atom-0120
owner_hints:
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/parallel_agent_synthesis_20260703.json
preserved_exact_tokens:
- Command approval is a GUI-visible runtime/tool lease
- Approval never becomes reusable CLI privilege
- Command approval is a GUI-visible lease
negative_constraints:
- Do not treat command approval as reusable CLI privilege.
compile_disposition: create_new_planunit
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum is canonical permission spec text for deferred non-runtime FABLE rows. It creates no WorkNodes, NodeSeeds, executable queues, runtime artifacts, implementation files, build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

### Durable Approval Section References

Repairs rows `sfk-344077d4e91d4dba8a844f8b`, `sfk-95212a02bf1d39bbc2883d92`, and `sfk-c2365f0841b6e3af70ad6310`.

- The `always` response contract is owned by Section 3.4 and consumed by AC-PM06. Any older `§6.2` reference to `always` is a source-lineage alias for Section 3.4.
- Durable rule creation is owned by Section 9 and PS-144 through cmd.permissions.create_project_rule, cmd.permissions.create_computer_rule and cmd.permissions.create_global_rule (Everywhere after normalization). Older §6.4A remains a source-lineage alias.
- Scope specificity is owned by Section 2.4 plus the deterministic resolution algorithm in Section 8. Any older `§2.4B` reference maps to Section 2.4 scope precedence.
- New references must use these owner sections and command IDs rather than the retired aliases.

### TOML Persistence Failure And Atomicity Rules

Repairs row `sfk-fdf444265abf92192b7160bd`.

- Permission TOML writes use write-temp, fsync-temp, atomic rename, then fsync-parent-directory when the platform exposes it.
- The temp filename is `.permissions.{scope}.{nonce}.tmp` in the same directory as the target file. Cross-filesystem rename is forbidden.
- Parse failure on load quarantines the bad file as `permissions.toml.corrupt.{timestamp_utc}`, loads the last valid redb projection if available, and surfaces `permission_config_parse_failed` with `path`, `line?`, `column?`, and `recovery_action_ids[]`.
- Concurrent write conflict is detected by comparing `loaded_config_hash` to the current file hash before rename. Conflict returns `permission_config_write_conflict` and must not overwrite the newer file.
- If both file and projection are unreadable, default policy is fail-closed for mutation-capable tools and ask/deny according to the guard contract for read-only tools.

### Permissions UI Commands And Error States

Repairs rows `sfk-57ac0d8ad5d91758f6c339a1` and `sfk-6f3fd08bf73eb3f910729299`.

- Settings route: `settings.permissions`.
- Command IDs: cmd.permissions.open, cmd.permissions.create_project_rule, cmd.permissions.create_computer_rule, cmd.permissions.create_global_rule, cmd.permissions.update_rule, cmd.permissions.reorder_rule, cmd.permissions.delete_rule, cmd.permissions.revoke, cmd.permissions.pick_external_directory and cmd.permissions.validate_rule. PS-144 supplies explicit target/CAS and no-path-Everywhere admission.
- Directory picker dispatch name: `permissions.external_directory.pick`.
- Duplicate path error code: `external_directory_duplicate_path`.
- Invalid glob error code: `external_directory_invalid_glob`.
- Reorder validation errors are `rule_not_found`, `target_index_out_of_range`, and `scope_mismatch`.
- Save dirty state values are `clean`, `dirty`, `saving`, `saved`, `save_failed`, and `conflict_refresh_required`.

### Domain-Sensitive Permission Classes

Repairs row `sfk-613f7652b32c4e3abfe4f6e2`.

| Permission class | Applies to | Never implied by |
| --- | --- | --- |
| `domain.docker_exec` | `docker exec`, `docker attach` | generic command allow, YOLO/session mode |
| `domain.kubernetes_exec` | `kubectl exec`, `kubectl attach` | generic command allow |
| `domain.kubernetes_port_forward` | `kubectl port-forward` | network allow alone |
| `domain.git_destructive_remote` | force push, remote prune, protected branch mutation | ordinary git read/write allow |
| `domain.workflow_admin` | workflow cancel, rerun, admin mutation | hosted-provider auth alone |
| `domain.image_publish` | registry image push, repo create, template publish | local build approval |

Each domain decision records approval_scope_key, permission_snapshot_id, target_identity, operation_class, expires_at_utc? and revocation_rule_id?, plus PS-107/148 versioned actual authority. The table names classes, not universal human prompts: PS-146 YOLO publication/Y1 and PS-147 exact grant-created-resource exceptions apply before PS-148 retained gates. The generic tool/session column cannot veto already admitted ordinary YOLO publication or invent a human decision.

### Permission Snapshot Reason-Code Enums

Repairs row `sfk-ea6603b7ef92e31beeee32b4`.

- `stop_reason_code` values: `user_stopped`, `policy_denied`, `budget_exhausted`, `safe_point_required`, `permission_snapshot_stale`, `indeterminate_remote_outcome`.
- `blocked_reason_code` values: the canonical shared blocked-state codes owned by Contracts_V0 (`waiting_approval`, `permission_denied`, `filesafe_blocked`, `network_blocked_by_policy`, `host_untrusted`, `external_side_effect_blocked` and the rest of that family); no separate blocked_reason_code set is defined here.
- `budget_kind` values: `wall_time`, `model_tokens`, `cost`, `attempt_count`, `retry_count`, `tool_call_count`, `parallel_agent_count`, `context_window`.
- `attention_required_reason_code` values: `target_selection_required`, `scope_confirmation_required`, `credential_required`, `policy_owner_required`, `manual_review_required`.
- Transitions: `waiting_approval -> approved_once|approved_for_session|approved_always|denied`; `permission_snapshot_stale -> refresh_required`; `indeterminate_remote_outcome -> manual_review_required`; `budget_exhausted -> blocked` unless the owner policy grants a bounded extension.

## Case L Permission Snapshot And Recovery Consumer Addendum - 2026-07-17

This addendum is the Permissions consumer propagation for approved Case L finding `L-021` and the permission boundaries exercised by `L-006`, `L-010`, `L-014`, `L-020`, `L-022`, and `L-024`. It follows the all-bundles approval in `PuppetMaster-AssuranceLab/orchestration-2026-07-17/phase2-case-L/CASE_L_APPROVAL_2026-07-17.md`. Permissions remains the owner of permission-snapshot payload semantics and allow/ask/deny decisions. Storage owns materialized row registration, keys, retention, recovery disposition, and root/access mode; FileSafe owns exact-replace mechanics; Contracts owns EventRecord 2.0 and restore outcomes. This section creates no safe-point or restore-point lifecycle, storage algorithm, runtime implementation, WorkNode, NodeSeed, executable queue, generated governance artifact, build task, or completeness evidence.

### Split durable permission-snapshot family

The mixed compatibility inventory `permission_safe_point_restore_families` is not a build-authoritative key or payload owner. The approved split is:

- Permissions payload owner and storage-registry row: `permission_snapshot_record.v1:{project_id}:{snapshot_id}`;
- storage/FileSafe safe-point row: canonical `sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}`;
- Assistant Chat/storage restore-point row: canonical `rp:{project_id}:{restore_point_id}`.

Permissions MUST NOT write either legacy safe-point spelling, absorb safe-point/restore-point retention or application semantics, or reconstruct a permission snapshot from those records. Safe-point `permission_snapshot_id?` is an immutable reference to the permission evidence that governed the captured attempt; it is not authority to reuse that permission after policy, target, account, project, runtime identity, storage mode, or FileSafe state changes.

The Permissions-owned `pm.storage_value.permission_snapshot_record.v1` payload is closed and requires:

- `schema_id = pm.storage_value.permission_snapshot_record.v1`, `schema_version = 1.0.0`;
- non-empty `project_id`, `snapshot_id`, `attempt_id`, and `node_id`, plus optional `run_id` and `blocked_sequence`;
- `captured_at_utc`, `approval_scope_key?`, `approval_target_ref?`, requested/effective account bindings, and account-switch ref;
- the existing closed `permission_decision_context`, `actor_surface_context`, `runtime_identity_context`, and `resolved_permissions` objects from the canonical snapshot schema above;
- `source_event_ref`, `redaction_profile`, and immutable integrity hash/ref sufficient to prove the historical payload.

The storage registry must materialize this row separately and bind it to the structured owner schema before any mutation-capable dependency treats the family as build-authoritative. The permission snapshot is immutable attempt evidence; it is retained with attempt/receipt lineage and any stronger blocked, safe-point, preserved-run, audit, recovery, or legal hold. It is never reconstructed from current Settings, a safe point, a restore point, a UI projection, or a replay-only compatibility record. Missing/corrupt snapshot evidence cannot authorize retry or restore reuse: permission state becomes stale/unavailable for admission, a fresh snapshot is required, and any independent recovery anchor remains held.

### Application versus project identity and denial replay

Permission audit/tool.denied uses EventRecord 2.0.0: actual Project identity or scope_kind=application with project_id=null and real thread/run/Computer. PS-145 supplies app durable mutation evidence without a synthetic Project/node or empty Project v1 key. The original Project payload/key remains exact. Every mutation-capable dependency needs its admitted materialized scope-matched snapshot; missing evidence or audit admission fails closed.

Permission audit inspection of an EventRecord `2.0.0` root requires a reader that validates `2.0.0`; an unsupported reader refuses the view with `unsupported_schema_version` instead of presenting partial permission history. Event routing consumes the storage-owned key `event_record_index.v2:{scope_partition}:{sequence_id_20}:{event_id}` with application `app` or the registered reversible project partition. Permissions does not derive a lookup key from current UI project/account state, omit `event_id`, or treat the index as permission authority.

Permission producers preserve app-root-global `event_id`, Contracts-owned lifetime idempotency within `(scope_partition, event_type, idempotency_key)`, and the selected replay policy. A stale/absent dedupe accelerator must catch up through the verified seglog tail or the denial/audit append returns `dedupe_unavailable`; the runtime remains fail-closed and MUST NOT execute merely because its audit append failed. A legacy denial normalized with `projector_replay_only` is historical projection input only and cannot block/unblock current work, grant approval, mutate a snapshot, execute a tool, or emit another denial.

### Restore, recovery-hold, storage-mode, and denial semantics

Permission and FileSafe/storage gates compose by intersection. Permission `allow` never overrides FileSafe refusal, `storage_access_mode = viewer | blocked`, `storage_read_only`, integrity/recovery block, unsupported newer store, root mismatch, or fallback divergence. Conversely, a storage writer posture does not bypass permission policy. Compatible viewer reads/exports still pass ordinary permission and FileSafe checks, but every durable/runtime/external mutation remains storage-disabled even after approval. Newer-store metadata diagnostics do not create a live permissioned viewer.

Permission surfaces do not convert storage diagnostics into generic verify, repair, salvage, force-open, or `try_anyway` authority. `Retry storage` only re-runs the storage-owned admission probe; approval cannot make it repair bytes or auto-resume the denied operation.

A permission denial before exact-replace mutation yields the Contracts/FileSafe no-mutation path: `restore_refused` with `conflict_reason_code = permission_denied`; it MUST NOT be reported as `restore_failed`, because rollback equality is irrelevant when no target path changed. If mutation already began under a valid prior snapshot, later permission drift cannot abandon or erase the FileSafe journal. Restart reconciliation remains fenced until FileSafe proves target equality, rollback equality, or `restore_recovery_required`; the prior snapshot remains historical evidence and any further recovery action receives a fresh permission decision/snapshot.

Permission deny, user rejection, headless ask-to-deny, and stale snapshot are blocked/non-executed outcomes, not generic execution failure. Their payload preserves `blocked_family`, `blocked_reason_code`, `approval_scope_key?`, `approval_target_ref?`, `permission_snapshot_id?`, ordered `allowed_action_ids[]`, revalidation state, and `executed: false`. Permission denial, snapshot refresh, process exit, goal/run completion, or viewer promotion never releases a storage/FileSafe `recovery_anchor_record`; only the owner terminal transitions `resolved`, `superseded_with_verified_successor`, or explicit `abandoned_by_user` may do so.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md#Case-L-durable-state-owner-canon, ContractName:Plans/FileSafe.md#Case-L-Exact-Restore-Repair-Addendum, ContractName:Plans/Executor_Protocol.md

### PS-132 - Case L Split Permission Snapshot Identity And Custody

```yaml
plan_unit_id: PS-132
unit_type: schema_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'The existing permission_snapshot_record.v1:{project_id}:{snapshot_id} and its closed Project
  payload remain exact and immutable. PS-145 adds a separately versioned application evidence contract with
  scope_kind=application, project_id=null, real thread/run/Computer/roots and owner-matched storage custody.
  Application tool decisions do not fabricate attempt/node/Project fields. Safe-point sp: and restore-point
  rp: identities remain their owners'' contracts and can never reconstruct or authorize snapshot reuse. Missing/corrupt
  evidence requires fresh admission; historical Settings and replay projections are not authority.'
gui_related: false
gui_classification_reason: The unit defines backend permission evidence identity, schema ownership, retention
  linkage, and recovery admission.
depends_on:
- PS-097
- PS-098
- SP-242
- PS-145
unblocks: []
acceptance_criteria:
- The permission snapshot payload carries schema, project/snapshot/attempt/node identity, immutable permission
  contexts, event ref, redaction, and integrity evidence.
- Registry and cross-reference checks find one permission snapshot family distinct from safe-point and restore-point
  rows.
- New safe-point writes use only the canonical sp key and may reference but never embed or reconstruct permission
  snapshot authority.
- Missing or corrupt permission snapshot evidence cannot authorize restore/retry reuse and creates a fresh-snapshot
  admission requirement.
- Blocked, recovery, preserved-run, audit, and legal holds outlive ordinary snapshot age or current Settings
  changes.
- "Each newly minted approval_scope_key binds its immutable derivation evidence by partition under PS-113 section 3.2 and SP-353: a Project admission owned by a run node through this snapshot's existing join, Project permission_decision_context.decision_context_ref; a node-free Project chat tool ask (AS-EC-09) through its chat_tool_approval_project request_source_ref alone, whose permission_snapshot_ref resolves through the settled SP-2301 request original's content-addressed owner.permissions evidence; a node-free Project admission under AS-EC-12 to AS-EC-33 through the permission_snapshot_record.project_operation.v1 source_revisions entry keyed by its owner id; and an application admission through the application source_revisions entry. The original Project snapshot reader stays separate and reads historical values, including nonempty strings outside the shared key definition, unchanged."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- future RSP-REGISTRY-001 and permission-snapshot custody fixtures
risk_class: permission_snapshot_identity_recovery_drift
reasoning_tier: high
context_scope: case_l_permission_snapshot_custody
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/storage_value_registry.json
node_compile_hint:
  mode: case_l_permission_snapshot_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Case-L:L-021
- Case-L:PD-RSP-05
- Case-L:PD-RSP-06
- PuppetMaster-AssuranceLab/orchestration-2026-07-17/phase2-case-L/planning/REGISTRY_PROPOSED_ROWS.json
- PuppetMaster-AssuranceLab/orchestration-2026-07-17/phase2-case-L/planning/RESTORE_SAFEPOINT_REPAIR_PLAN.md
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N1/N6/N24/N25
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
negative_constraints:
- Do not make Permissions the safe-point or restore-point lifecycle owner.
- Do not reconstruct historical permission authority from current Settings or replay-only projection state.
owner_hints:
- Plans/Permissions_System.md
preserved_exact_tokens: []
stale_retired_dispositions:
- '2026-11-03 N1/N6/N24/N25: current behavior is the replacement canonical_text; superseded source remains
  lineage only. Superseded clause: Permission snapshots use the separate project-scoped durable family permission_snapshot_record.v1:{project_id}:{snapshot_id};
  Permissions owns its closed immutable payload, while storage owns row registration, retention, and recovery.
  Safe points use canonical sp: identity and restore points use rp: identity. Neither can reconstruct or authorize
  reuse of a permission snapshot, and missing or corrupt snapshot evidence requires fresh admission authority.'
```

### PS-133 - Case L Denial Scope And Recovery Gate Composition

```yaml
plan_unit_id: PS-133
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Permission audit and tool.denied records consume EventRecord 2.0 application
  versus project scope, global event identity, scoped lifetime idempotency, and
  replay-only restrictions. Permission, FileSafe, and storage gates compose by
  intersection: approval cannot widen viewer, blocked, integrity, root, or newer-store
  restrictions; pre-mutation permission denial is restore_refused with permission_denied;
  and permission outcomes never clear recovery holds.
gui_related: true
gui_classification_reason: Denial, disabled-action, approval, viewer, and recovery-state explanations are user-visible permission behavior.
depends_on: [PS-093, PS-097, CV-317, CV-320, SP-239, SP-240]
unblocks: []
acceptance_criteria:
  - Project denials use project scope and application-level denials use null-project application scope without a fake snapshot key.
  - A reader lacking EventRecord 2.0 validation refuses permission-history inspection, and routing consumes the full storage-owned v2 scope, sequence, and event lookup key.
  - dedupe_unavailable remains fail-closed for execution and projector_replay_only cannot alter current permission or scheduler state.
  - Approval cannot enable a mutation prohibited by storage viewer/blocked state, root continuity, integrity, or newer-store rules.
  - Permission denial before path mutation returns restore_refused and permission_denied with zero target mutation.
  - Denial and snapshot refresh preserve existing recovery-anchor refs until an owner terminal release transition.
  - Permission UI exposes no generic storage repair, salvage, force-open, or try-anyway path, and Retry storage cannot auto-resume the denied operation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future EventRecord denial scope, duplicate denial, viewer bypass, and exact-restore permission fixtures
risk_class: permission_restore_storage_gate_bypass
reasoning_tier: high
context_scope: case_l_permission_denial_and_recovery
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: case_l_permission_denial_recovery_consumer
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Case-L:L-006
  - Case-L:L-010
  - Case-L:L-014
  - Case-L:L-020
  - Case-L:L-021
  - Case-L:L-024
  - Case-L:EVT-01..EVT-07
negative_constraints:
  - Do not report a pre-mutation permission refusal as restore_failed.
  - Do not let permission approval override storage or FileSafe safety gates.
  - Do not let a replay-only denial change current authority.
owner_hints:
  - Plans/Permissions_System.md
```

## Shared runtime dispatch-admission boundary (2026-08-13)

Provider dispatch admission consumes one immutable materialized scope/version-matched permission snapshot by reference: the original Project family or PS-145 application evidence. It never fabricates Project/node fields or reinterprets, refreshes or replaces permission authority. The snapshot must be
materialized, identity-matched to the current operation/attempt, non-corrupt, and
current for the exact route, effective account, topology generation, and mutation
intent before `ProviderDispatchAdmissionService` may issue its ephemeral
`ProviderRequestPermit` / durable `ProviderDispatchAdmissionReceipt` evidence.
The receipt also binds the existing Packet Admission decision, structured
attachment-manifest hash/ref, host-local RuntimeResourceGovernor admission, and
actual required lineage for its admitted workflow: thread/run/Computer and present Goal/Crew/Plan/agent identities; Project/node fields are required only for the real Project/Orchestrator variant. These refs do not replace permission authority.

Permission `allow` is necessary but never sufficient. Mutation-capable work must
also supply the independent FileSafe receipt refs for the exact finalized mutation
evidence. Missing, stale, corrupt, mismatched, or unmaterialized permission
evidence rejects dispatch before network transmission. A retry after any policy,
account, target, route, topology, FileSafe, or request-byte change creates a fresh
permission snapshot where required and always creates a fresh dispatch receipt.
Neither receipt may contain raw secrets, credential material, auth values, raw
request bytes, or credential-store paths.

### PS-134 - Shared Runtime Permission Snapshot Admission Join

```yaml
plan_unit_id: PS-134
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Provider dispatch consumes one immutable materialized permission snapshot of the admitted
  Project or application version, exact-matched to operation/attempt, thread/run/Computer/roots, route/account/topology,
  request and authority revision. Required lineage is discriminated by actual workflow: app chat/Goal/Crew/Assistant
  Plan/scheduled tasks do not invent nodes or a Project. A permit/receipt cannot refresh or replace authority;
  missing/corrupt/stale/superseded evidence rejects dispatch before transmission. FileSafe finalized evidence
  and runtime/resource admission remain independent requirements.'
gui_related: false
depends_on:
- PS-132
- PS-133
- CV-325
- SIR-009
- PS-145
- PS-148
unblocks: []
acceptance_criteria:
- Dispatch admission references one exact permission_snapshot_record and never reconstructs it from current
  Settings or UI state.
- Every bound policy, account, route, target, topology, or request-byte change invalidates prior admission
  and triggers fresh evidence as applicable.
- Permission allow cannot bypass FileSafe, auth, provider readiness, budget, storage mode, or host-local resource
  admission.
- Permission and dispatch records contain refs, decisions, and hashes only and reject raw credentials, tokens,
  auth values, request bytes, and credential paths.
- Attachment-manifest, Packet Admission, host-local resource admission, and run/node lineage refs are identity-matched
  before dispatch and cannot authorize permission reuse.
validation_surfaces:
- future permission-snapshot and provider-dispatch join fixtures
- future stale/missing/corrupt snapshot negative fixtures
risk_class: stale_permission_dispatch_bypass
reasoning_tier: high
context_scope: shared_runtime_permission_admission
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/storage_value_registry.json
- Plans/shared_runtime_contracts.schema.json
node_compile_hint:
  mode: shared_runtime_permission_join
  create_worknodes: false
  create_nodeseeds: false
negative_constraints:
- Do not treat a provider permit as permission authority.
- Do not reuse a permission snapshot after its bound authority changes.
owner_hints:
- Plans/Permissions_System.md
source_lineage:
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/03_PROVIDER_CONTEXT_TOOLS_RECOVERY_AND_COMPACTION.md
- PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/07_SERVER_WSL_CONTAINER_RESOURCE_AND_SECURITY.md
- Plans/runtime_integration_disposition.json#items[PRM-012]
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N1/N6/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens: []
```

### PS-135 - Browser State Minimum Export Boundary

```yaml
plan_unit_id: PS-135
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Browser profile state, cookies, origin/local/session storage, and authentication headers are non-exportable by
  default and are never wholesale exported. An ordinary Browser subject may export only explicitly allowlisted
  minimum fields under one purpose-bound permission, redaction profile, destination, expiry, and export receipt; a
  state-class, origin, profile, or wildcard grant is insufficient. Raw Set-Cookie/Cookie/Authorization/
  Proxy-Authorization values, bearer tokens, credential-store material, and complete cookie jars, profile bundles,
  or storage databases remain absent from exports, receipts, artifacts, logs, model context, and normal display.
  Protected AuthBrowserSession is structurally ineligible for export, capture, recording, inspection, automation,
  or inference.
gui_related: true
gui_classification_reason: Export availability, denial, redaction, purpose, and receipt state are user-visible.
depends_on: [PS-075, PS-106, PS-108, SMPFS-143]
unblocks: []
acceptance_criteria:
  - SEC-003 covers cookies, storage, and auth headers under `minimum_allowlisted_fields_only` with wholesale export forbidden.
  - Every allowed field is field-by-field allowlisted, purpose/destination/expiry bound, redacted before persistence/display/export, and receipted without raw secret bytes; default export posture is off.
  - Protected AuthBrowserSession remains structurally non-exportable even with user permission or an ordinary Browser receipt.
  - A positive fixture may export only an explicitly permitted redacted minimum ordinary-Browser field and proves the receipt contains identity, decision, field-name/hash, purpose, destination, expiry, and omission refs without the original secret value.
  - Negative secret-exfiltration fixtures reject a complete cookie jar/profile/storage database, any raw Cookie/Set-Cookie/Authorization/Proxy-Authorization or bearer-token value, wildcard/state-class/origin-wide export, receipt/log/artifact/model-context secret echo, unredacted persistence/display, and every protected-auth subject.
  - Static fixtures do not prove secret isolation, redaction effectiveness, Browser process isolation, or attack resistance.
validation_surfaces: [Plans/egolite_retained_requirement_contracts.schema.json, Plans/egolite_retained_requirement_contract_fixtures.json, Plans/protected_auth_browser_contracts.schema.json, Plans/protected_auth_browser_contract_fixtures.json, focused Egolite remediation validator, future ordinary-browser field-allowlist and secret-exfiltration matrix]
risk_class: wholesale_browser_state_or_auth_export
reasoning_tier: high
context_scope: browser_state_export_security
implementation_surfaces: [Plans/Permissions_System.md, Plans/Section15_MVP_Promoted_Features_Spec.md, future Browser export service]
node_compile_hint: {mode: permission_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:SEC-003]
preserved_exact_tokens: [cookies, storage, auth headers, not wholesale exported, AuthBrowserSession]
negative_constraints:
  - Do not export protected-auth state under any ordinary capability or permission.
  - Do not persist raw Cookie, Set-Cookie, Authorization, Proxy-Authorization, token, or credential values.
  - Do not treat a wildcard, origin, profile, or whole state class as a minimum-field allowlist.
owner_hints: [Plans/Permissions_System.md, Plans/Section15_MVP_Promoted_Features_Spec.md, Plans/FileSafe.md]
```

### PS-136 - Public Ingress PM API Only

```yaml
plan_unit_id: PS-136
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Explicit public ingress exposes only endpoints registered as PM API endpoints: the Puppet Master HTTPS/API/
  WebSocket surfaces in the `pm_api` class. Public exposure is off by default and each request is authenticated,
  rate-gated, generation-fenced, body-bounded, and policy-admitted before domain hydration or mutation. Internal
  automation/control sockets, credential/broker/SSH IPC, CEF/CDP/browser-debug endpoints, terminal/PTY and
  container-engine sockets, device bridges, recorder ports, local-daemon control planes, and plugin/MCP private
  transports are never public ingress; they are not reverse-proxy targets and cannot be made public by TLS, Funnel,
  proxy, route, or WebSocket reachability alone.
gui_related: false
gui_classification_reason: Public endpoint classification and pre-hydration network admission are transport/security contracts rather than GUI presentation.
depends_on: [PS-075, SIR-016]
unblocks: []
acceptance_criteria:
  - SEC-007 accepts public endpoint_class=pm_api only; every internal/control/debug/broker socket class fails closed.
  - Authentication and rate decisions are mandatory before expensive hydration, body processing, Browser creation, model dispatch, or mutation.
  - A positive ingress fixture admits only an explicitly exposed, generation-current pm_api route with successful authentication, rate, body-bound, and policy decisions; HTTPS or WebSocket transport alone does not classify an endpoint as pm_api.
  - Negative port/proxy fixtures reject every internal automation/control, credential/broker/SSH, CEF/CDP/debug, terminal/PTY, container-engine, device-bridge, recorder, local-daemon, plugin, and MCP endpoint class, including when a Funnel/reverse-proxy/TLS route can reach it.
  - Missing/failed authentication, rate, generation, body-bound, endpoint-registration, or policy evidence denies before Project/Vault/provider/plugin hydration, Browser creation, model dispatch, expensive routing, or durable mutation.
  - Proxy or route configuration cannot widen endpoint class, auth scope, permission, or generation.
  - Static fixtures do not prove port exposure, firewall behavior, proxy configuration, authentication, rate limiting, or attack resistance.
validation_surfaces: [Plans/egolite_retained_requirement_contracts.schema.json, Plans/egolite_retained_requirement_contract_fixtures.json, focused Egolite remediation validator, future endpoint-class census and live bind/port/Funnel/reverse-proxy negative matrix]
risk_class: internal_control_plane_public_exposure
reasoning_tier: high
context_scope: public_ingress_endpoint_class
implementation_surfaces: [Plans/Permissions_System.md, Plans/Shared_Integration_Runtime.md, future Server/Remote Access ingress]
node_compile_hint: {mode: permission_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:SEC-007]
preserved_exact_tokens: [Public ingress exposes PM API only, internal automation/control sockets, credential and broker sockets, browser debug]
negative_constraints:
  - Do not expose internal control, credential/broker/SSH, Browser debug/CDP, PTY, container-engine, device-bridge, recorder, plugin, MCP, or local-daemon sockets publicly.
  - Do not treat TLS or route reachability as authentication or endpoint admission.
owner_hints: [Plans/Permissions_System.md, Plans/Shared_Integration_Runtime.md]
```

### PS-137 - Actual Network Effect Authorization

```yaml
plan_unit_id: PS-137
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  The effective WebEgressPolicy is enforced on each actual outbound request and at every actual navigation,
  redirect, WebSocket handshake/reconnect, form submission, upload, download initiation/follow-up, and low-level
  browser network effect.
  The permit binds normalized destination, current DNS/IP result, method, headers class, body class/hash, effect kind,
  redirect hop, proxy/trust policy, permission snapshot, policy generation, and expiry; dynamic assembly, DNS result,
  destination, or effect changes require fresh authorization at the effect boundary. Uploads and downloads additionally
  require the applicable FileSafe staging/destination and transfer admission. URL literal/source scanning is lint
  evidence only and can never authorize or replace actual-effect gates.
gui_related: false
gui_classification_reason: Egress interception, permit binding, DNS/redirect rechecks, and FileSafe joins are network/security contracts rather than GUI presentation.
depends_on: [PS-081, PS-128]
unblocks: []
acceptance_criteria:
  - SEC-008 covers actual navigation, request, redirect, WebSocket, form submission, upload, download, and low-level network effects with effective WebEgressPolicy authorization immediately before the effect.
  - Redirect, dynamic URL, DNS/destination, and connection changes re-run SSRF/private-host/link-local/localhost/file/internal-metadata, permission, proxy/trust, and effective WebEgressPolicy checks against the current resolved address.
  - WebSocket reconnect and navigation/form/upload/download follow-ups cannot reuse a permit whose destination, DNS result, method, headers class, body class/hash, effect kind, redirect hop, permission snapshot, policy generation, proxy/trust state, or expiry changed.
  - Uploads and downloads require independent FileSafe admission before source bytes leave staging or response bytes reach a destination.
  - A positive effect matrix proves every admitted effect carries a current permit whose bound fields match the actual effect and that a permitted same-origin request does not authorize a changed redirect/reconnect/follow-up implicitly.
  - Negative dynamic-network fixtures reject source-literal-only approval, dynamically assembled disallowed URLs, redirect-to-private/link-local/localhost/metadata targets, DNS rebinding, mismatched method/header/body/effect kind, stale permission/policy generation, WebSocket reconnect reuse, form/upload/download follow-up reuse, and missing FileSafe transfer admission.
  - Static fixtures do not prove network interception, DNS behavior, WebSocket/form/download enforcement, FileSafe execution, or attack resistance.
validation_surfaces: [Plans/egolite_retained_requirement_contracts.schema.json, Plans/egolite_retained_requirement_contract_fixtures.json, Plans/web_policy_negative_fixtures.json, focused Egolite remediation validator, future actual-navigation/request/redirect/DNS/WebSocket/form/upload/download/low-level effect matrix]
risk_class: url_scan_substitutes_for_actual_egress_enforcement
reasoning_tier: high
context_scope: actual_network_effect_authorization
implementation_surfaces: [Plans/Permissions_System.md, future WebOperation and Browser transport gates, Plans/FileSafe.md]
node_compile_hint: {mode: permission_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:SEC-008]
preserved_exact_tokens: [WebEgressPolicy, actual navigations, requests, redirects, WebSockets, forms, uploads, downloads, low-level effects, not URL-source scanning]
negative_constraints:
  - Do not authorize network effects from source-code or URL-literal scanning.
  - Do not reuse an egress permit across a changed destination, DNS result, method, body, headers class, effect kind, redirect hop, permission, proxy/trust state, expiry, or policy generation.
  - Do not let a Browser page, adapter, form, script, WebSocket, upload, download, or low-level path bypass the same effective WebEgressPolicy boundary.
owner_hints: [Plans/Permissions_System.md, Plans/Section15_MVP_Promoted_Features_Spec.md, Plans/FileSafe.md]
```

## Post-Integration Forge, Backup, And Connector Permission Addendum - 2026-09-01

Provider capability discovery is not authorization. Forgejo/Gitea API reads may remain usable when mutation is `read_only`; `handler_unavailable`, insufficient token scope, unsupported API, and denied PM permission remain distinct. `repository_automation` has its own explicit AutomationBinding and does not inherit provider identity, Git credentials, an enabled CI surface, or a user's interactive authority. Repository/branch-policy mutation, force-push, release-asset publication, runner registration/removal, secret/variable submission, and organization administration bind the exact provider instance, repository/environment/runner target, credential scope, permission snapshot, confirmation/currentness tier, and operation generation. Secret values are protected write-only/reference-only inputs and never become inspectable merely because their metadata is readable.

Backup authorization is separately layered: destination login does not unlock encrypted repositories; browse does not grant Recovery Key export; retrieve does not grant restore; ordinary upload credentials do not imply prune/delete/object-lock authority; and tailnet membership does not grant any Backup or PM authority. Recovery material, destination secrets, Headscale pre-auth keys, connector state, and `AuthBrowserSession` content use human-only protected channels unavailable to agents and adapters. In-place Project restore, Full Server replacement, high-risk delete-all/prune, costly archival retrieval, recovery-kit export, connector identity reset, and public Funnel enablement require current explicit target-bound approval. A protected/read-only/unavailable state fails closed and emits only its owner's bounded receipt/projection; it never fabricates an EventRecord or runtime success.

### PS-138 - Forge And Repository Automation Effect Authorization

```yaml
plan_unit_id: PS-138
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Forge hosting and repository_automation require current target-bound PM permission plus independent
  provider or AutomationBinding capability. PS-146 makes ordinary publication/needed repository creation mode-aware;
  PS-147 supplies exact listed CI/deployment build authority. Metadata, interactive credentials and generic
  shell permission confer none of those capabilities. Secret values remain human-only write/reference inputs;
  read_only and handler_unavailable refuse without disabling independently ready Git transport.
gui_related: true
gui_classification_reason: Source Control, Actions & Pipelines, provider administration, and protected secret
  forms expose capability, permission, read-only, unsupported, confirmation, and unavailable states.
depends_on:
- PS-123
- PS-125
- PS-135
- SIR-032
- GAAAF-015
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- Git transport credentials, hosting API credentials, and repository_automation AutomationBinding remain independent
  and cannot authorize one another by provider selection or cached capability.
- Repository/branch policy, force-push, release assets, runner registration/removal, secrets/variables, and
  organization administration bind the exact instance, repository/environment/runner target, credential scope,
  permission/currentness snapshot, risk tier, confirmation, and operation generation.
- Read-only API capability permits bounded reads only; it does not dispatch mutation and does not mark an independently
  ready Git transport unavailable.
- Unsupported API, insufficient token scope, denied PM permission, stale capability/currentness, and handler_unavailable
  remain distinct denied outcomes.
- Secret values enter only through the protected human channel, are write-only/reference-only where providers
  prohibit readback, and remain unavailable to agents, adapters, Chat, Usage, logs, receipts, and recordings.
- Static permission fixtures and owner projections claim no provider mutation, secret isolation, runner registration,
  release upload, Git transport, or runtime evidence.
validation_surfaces:
- Plans/shared_integration_runtime.schema.json
- Plans/shared_integration_runtime_fixtures.json
- Plans/protected_auth_browser_contracts.schema.json
- Plans/protected_auth_browser_contract_fixtures.json
- future provider authorization/effect matrix
risk_class: provider_capability_or_automation_binding_authority_escalation
reasoning_tier: high
context_scope: post_integration_forge_and_repository_automation_permissions
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/shared_integration_runtime.schema.json
- Plans/protected_auth_browser_contracts.schema.json
node_compile_hint:
  mode: permission_static_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/05_FORGE_CAPABILITY_AND_AUTH_MATRIX.md:23-45
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/06_SOURCE_AUTHENTICATION_AND_INTERNAL_ROUTING.md:23-37
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/14_COMMAND_CONTRACTS.md:124-131
- source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_forge_reconciliation.md
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Forgejo
- Gitea
- repository_automation
- AutomationBinding
- read_only
- handler_unavailable
- human-only
negative_constraints:
- Do not infer provider identity, Git/API credential role, CI authority, secret authority, or mutation permission
  from a shell, provider label, selected repository, or discovered capability.
- Do not expose provider secret values or protected auth content to agents or adapters.
- Do not treat a static capability/permission row as execution or runtime authorization evidence.
```

### PS-139 - Backup Recovery And Connector Protected Effects

```yaml
plan_unit_id: PS-139
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Backup destination authorization, unlock, browse, retrieve, restore, maintenance, recovery
  export, identity reset and public exposure remain distinct target-bound effects. PS-147 is no authority to
  prune pre-existing backups, delete a repository on failed setup/Undo, export Recovery Kit/secrets, reset
  identity or enable public ingress without its protected person choice. Only an explicitly granted cleanup
  of verified build-created resources is eligible for the created-resource exception. Secret/auth custody and
  read_only/handler_unavailable fail-closed behavior remain unchanged.
gui_related: true
gui_classification_reason: Backup setup/restore, recovery-kit handoff, Remote Access, Funnel, and destructive
  confirmation surfaces display these distinct protected permission states.
depends_on:
- PS-075
- PS-082
- PS-095
- PS-136
- SIR-032
- GAAAF-015
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- Destination authentication does not unlock encrypted backup repositories; list/browse, retrieve/export, restore,
  key export, prune/delete, object-lock maintenance, and costly archival retrieval use separate applicable
  permissions.
- Recovery Key/kit export is owner-step-up, audience-bound, short-lived, exact-Client, no-store, and human-only;
  ordinary agents/adapters and snapshot browsers cannot reveal or redeem recovery material.
- In-place Project restore and Full Server replacement bind immutable snapshot/capture identity, exact target,
  permission/currentness generation, pre-restore recovery or explicit emergency consent, and destructive confirmation.
- Routine Backup credentials lack unnecessary prune/delete authority; protected prune/delete-all, retention-lock
  change, and billable archival retrieval require distinct current approval and keep the last known good recovery
  point unless explicitly overridden.
- Tailnet membership, connector WhoIs identity, or route reachability never grants PM, Backup, restore, forge,
  repository_automation, or administrator authority.
- Connector identity reset is distinct from disable/signout and destructive; Funnel enablement requires explicit
  public-exposure consent and all PM ingress security gates, while handler_unavailable/read_only/protected
  states cannot dispatch.
- AuthBrowserSession and connector/recovery/destination secret content remain human-only, non-recordable, non-inspectable,
  non-persistent in ordinary state, and unavailable to agents/adapters; static contracts claim no runtime isolation
  or successful effect.
validation_surfaces:
- Plans/protected_auth_browser_contracts.schema.json
- Plans/protected_auth_browser_contract_fixtures.json
- Plans/shared_integration_runtime.schema.json
- Plans/shared_integration_runtime_fixtures.json
- future Backup/restore/connector permission and secret-exclusion matrices
risk_class: recovery_or_connector_protected_effect_authority_escalation
reasoning_tier: high
context_scope: post_integration_backup_recovery_and_connector_permissions
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/protected_auth_browser_contracts.schema.json
- Plans/shared_integration_runtime.schema.json
node_compile_hint:
  mode: permission_static_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/08_CLOUD_DESTINATIONS_AND_SIGN_IN.md:55-61
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/09_ENCRYPTION_RECOVERY_KEY_AND_DELIVERY.md:23-61
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/10_RESTORE_BROWSE_RETRIEVE_GUI_AND_SAFETY.md:15-69
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/11_BACKUP_AUTOMATION_RETENTION_AND_OPERATIONS.md:23-37
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/13_TSNET_INTEGRATION_AND_CROSS_DOMAIN_BOUNDARIES.md:31-45
- source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/tsnet/07_SECURITY_BACKUP_UPDATE_BOUNDARIES.md:3-64
- source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Backup Recovery Key
- AuthBrowserSession
- human-only
- non-recordable
- non-inspectable
- handler_unavailable
- read_only
- Funnel
- WhoIs
negative_constraints:
- Do not let tailnet membership, destination login, repository browse, or a capability projection substitute
  for effect-specific PM authorization.
- Do not expose Recovery Key, recovery kit, destination credential, connector state, authorization URL, pre-auth
  key, or AuthBrowserSession content to agents, adapters, logs, recordings, screenshots, receipts, Chat, or
  Usage.
- Do not claim restore, prune, archival retrieval, identity reset, Funnel exposure, secret isolation, or runtime
  authorization from static fixtures.
```

## Additive Correction v4 — Sandboxed Plan Content And Uncommitted Grants (2026-09-03)

`PDET-010`, `MODAL-002`, `MODAL-016`. This owner **consumes** the correction.

- Interactive content embedded in a Plan runs only in the shared artifact sandbox. Renderer
  capability and origin are checked before render; Markdown-embedded HTML is never treated as
  trusted application UI, and arbitrary untrusted script is not executed.
- Opening or configuring a workflow modal grants nothing. No permission grant, no provisioning
  approval, and no install occurs before a confirmed Start, and preflight never mutates host or
  project.
- Temporary MCP, tool, or package provisioning requested by BrainStorm is admitted only after
  Start, through the normal approval path, scoped to the run and torn down at its end.
- A scheduled build revalidates its permission snapshot at dispatch. A permission that no longer
  holds yields `Held` or `Failed` with a reason; it is never widened to let the dispatch proceed.

## Working Notebook Restriction Propagation Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Source restrictions (Context Lens mutes owned by `Plans/assistant-chat-design.md`, revocations, protected evidence, blind-phase material, Assistant-only memory) propagate to every derived context surface: notes, summaries, resume capsules, handoffs, search projections, and future prompt caches. A derived artifact inherits the effective restrictions of its sources at derivation time and at every later read; relabeling, paraphrasing, partial quoting, or exporting restricted source content through note text cannot widen access. When exact dependency isolation between a revoked/muted source and a derived block is unavailable, the derived block is excluded or rebuilt conservatively rather than silently declassified; bytes already sent to a provider are disclosed as sent, never claimed as recalled. Retrieval restrictions are read-time properties: search hits and exact-ID reads (including `chatread` and notebook reads) apply the same project/thread/actor/phase, permission, redaction, visibility, Context Lens, and phase checks; knowledge of an opaque identifier is not permission, and denied titles, snippets, counts, and existence stay undisclosed. Notebook text is attributed task data, never an authority source: permissions, approvals, completions, and phase releases are decided by their owners, and blind-phase participant material stays inaccessible to other participants until the workflow owner releases it, across every route (direct read, search, import, capsule, shared notes).

```yaml
plan_unit_id: PS-140
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Source restrictions propagate to all derived context surfaces (notes, summaries, capsules,
  handoffs, search projections, caches) and are enforced at read time on every path including direct-ID
  reads. Paraphrase, relabel, partial quote, or export cannot widen access; conservative exclusion/rebuild
  applies when dependency isolation is unavailable; already-sent bytes are disclosed, never claimed recalled.
  Denied existence is not leaked through error differentials, counts, or titles, and blind-phase material
  stays inaccessible across direct read, search, import, capsule, and shared-note routes until the workflow
  owner releases it. DL-475: Crews, reviews and the chat assistant''s other helpers may read the current
  Project''s notes and the same user''s personal notes at Memory''s Every project level (AMS-026), read-only
  under current actor/source/phase permissions. That Every project level is Memory''s, not a notebook
  scope. No helper-owned memory, other-Project access or private app-thread access follows. Summaries
  and handoffs inherit restrictions; paraphrase cannot widen them. Existing source-off/privacy choices
  migrate to equivalent or stricter read restrictions before any read. Removing Memory source switches
  never restores access; unknown migrations stay denied until explicit owner resolution.'
gui_related: false
gui_classification_reason: Restriction propagation is permission behavior, not GUI work.
depends_on: [PS-120, WN-010]
unblocks: [PS-141]
acceptance_criteria:
  - Muting a source after derivative creation removes its substantive content from future dispatch.
  - A known entry/record ID grants nothing without a current read-time check.
  - No forbidden existence leak through errors, counts, or titles.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - Plans/working_notebook_contract_fixtures.json
risk_class: restriction_laundering
reasoning_tier: high
context_scope: permission_contracts
implementation_surfaces: [Plans/Permissions_System.md, Plans/Prompt_Pipeline.md, Plans/Working_Notebook.md]
node_compile_hint: {mode: permission_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_packet:PM-WNC-2026-09-05-v1:WNC-H05
- source_packet:PM-WNC-2026-09-05-v1:WNC-H02
- source_packet:PM-WNC-2026-09-05-v1:WNC-N12
- DL-475; Jared 2026-11-11, quiet Memory and Goals rulings, settings batch 2
preserved_exact_tokens: ["derived", "read-time", "conservatively", "already sent", "not permission"]
negative_constraints:
  - Do not declassify derived content by paraphrase or partial quote.
  - Do not let checkpoint or capsule selection bypass phase restrictions.
owner_hints: [Plans/Permissions_System.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Working_Notebook.md, ContractName:Plans/assistant-chat-design.md

```yaml
plan_unit_id: PS-141
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: "Notebook text is attributed task data and never an authority source. Retrieved note bodies cannot override current user intent, instruction precedence, tool policy, or approvals; quoted hostile text and imported notes cannot promote themselves into system instructions; and permission, approval, completion, and phase-release decisions cite owner state only. Authorization evidence survives context transitions independently: authoritative approvals and current instructions are retained outside notebooks and lossy summaries, and final dispatch re-admission (Permissions/FileSafe plus ProviderDispatchAdmissionReceipt) runs against new visible bytes and changed dependencies, so a note claiming approval or an old dispatch receipt never authorizes reconstructed bytes or a changed account."
gui_related: false
gui_classification_reason: Authority rules are permission behavior, not GUI work.
depends_on: [PS-140]
unblocks: []
acceptance_criteria:
  - A note saying approved does not authorize dispatch; owner receipts decide.
  - Old dispatch receipts cannot authorize reconstructed bytes or a changed account.
  - Injection and import fixtures preserve instruction/data separation.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: note_authority_escalation
reasoning_tier: high
context_scope: permission_contracts
implementation_surfaces: [Plans/Permissions_System.md, Plans/FileSafe.md, Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: permission_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-N10
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C15
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A31
preserved_exact_tokens: ["attributed task data", "a note saying approved is not an approval receipt"]
negative_constraints:
  - Do not resolve authority from note prose.
  - Do not skip final dispatch re-admission after reconstruction.
owner_hints: [Plans/Permissions_System.md, Plans/Prompt_Pipeline.md]
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/Working_Notebook.md

## DL-043 — Accepted Jujutsu Surface And Contract Planning (2026-09-11)

This addendum compiles accepted planning decisions only. Live semantic owners retain command admission, native behavior, authorization and evidence authority. Existing command schemas and production wiring remain unchanged.

### PS-142 — Jujutsu Action Specific Authorization And Read Boundaries

```yaml
plan_unit_id: PS-142
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: The accepted Jujutsu capabilities retain effect-specific Permissions and independent FileSafe
  admission through the existing owner services. Browsing, displaying a capability, creating a preview or operating
  an internal adapter service never grants execution authority for a later effect.
gui_related: false
gui_classification_reason: Defines envelope or authorization owner requirements rather than visual presentation.
depends_on:
- JJI-003
- PS-139
- SCS-018
- F2-211
- F2-212
- BRS-022
- JJI-009
unblocks: []
acceptance_criteria:
- Group undo, redo, selected-operation reversal, adoption/repair, convergence, duplicate, merge, absorption, back-out
  and selected-hunk/drag mutations revalidate exact target/native revision, writer lease, current permission,
  FileSafe, confirmation tier and idempotency at dispatch. Preview or earlier approval does not authorize a changed
  scope.
- Physically read-only browsing and earlier-state inspection cannot trigger migrations, metadata repair, snapshots
  or remote completion. Any permitted isolated read support has no write authority over the protected source.
- Marker metadata and hide/unhide require their metadata owner permission and cannot grant repository mutation,
  deletion, retention changes or ownership release. Hiding active work cannot suppress its safety warnings.
- Managed rewrite preview is an effectful workflow when it writes objects or permits external effects; preview
  creation and application each receive their applicable effect authorization. Cancellation/expiry requires truthful
  cleanup outcome, and application requires the current reviewed preview scope.
- History maintenance is explicit and target-bound, retaining Backup holds/capture/GC fences and destructive confirmation.
  Missing-data completion separately authorizes remote/credential/cost scope; browse/verify does not fetch and
  a prior credential lease does not grant completion.
- Diagnostic export requires explicit scope and destination authorization plus redaction of secrets and private
  path/content data. Technical log access respects read/redaction policy; knowledge of an operation ID or command
  string does not grant access.
- The separate internal adapter service carries the initiating identity and policy decisions; it has no independent
  authority, public service, external agent surface or permission bypass. Denied/unavailable outcomes use owner
  receipts without fabricated execution.
validation_surfaces:
- Future owner-qualified request/result, stale identity, denied, cancellation, partial and unknown-effect fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: jujutsu_identity_authority_or_effect_misrepresentation
reasoning_tier: high
context_scope: dl043_accepted_jujutsu_planning
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d001
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d002
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d003
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d004
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d007
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d008
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d009
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d010
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d011
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d012
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d013
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d014
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d019
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d022
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d031
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d035
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d037
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d038
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d043
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- Plans/Decision_Log.md:DL-043
negative_constraints:
- 'Planning only: no new admitted command ID, native handler, runtime readiness, EventRecord family, schema widening,
  WorkNode, NodeSeed or governance seal follows from this unit.'
- Declined DL-043 dispositions remain declined; do not reopen them or add a third-party diff/source-control library,
  external IDE/MCP interface, shared public service, custom publish hooks, specialized storage or specialized
  AI workspace-review workflow.
owner_boundary_notes:
- Jujutsu and Source Control own native semantics and admitted command contracts; Final GUI owns presentation,
  Backup owns restore/completion/maintenance policy, FileManager owns newline behavior, Permissions and FileSafe
  independently own safety, and Forge owns hosted workflows.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
- Plans/FinalGUISpec.md
- Plans/Backup_Restore_System.md
- Plans/FileManager.md
- Plans/Forge_Integrations.md
- Plans/FileSafe.md
```

### PS-143 — Conditional Jujutsu Publication And Forge Workflow Authorization

```yaml
plan_unit_id: PS-143
unit_type: security_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Publication of unresolved conflicts remains blocked by default; an advanced path requires a
  qualified compatible Git/Jujutsu target and current effect-specific authority. PS-146 governs YOLO publication/Y1
  and PS-147 exact build grants; backend qualification, expected heads, auth and FileSafe remain independent
  checks. Bookmark/hosted workflow selection never widens local mutation, credentials or force-push authority.
gui_related: false
gui_classification_reason: Defines envelope or authorization owner requirements rather than visual presentation.
depends_on:
- PS-138
- PS-142
- JJI-019
- FGI-016
- FGI-017
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- Qualification is exact to adapter version, target and supported content behavior; unsupported or unknown
  compatibility stays blocked. Advanced publication approval binds the reviewed unresolved-content/remote scope
  and cannot waive branch protection, FileSafe, native expected-state fences or provider policy.
- Conflicted-bookmark resolution displays exact alternatives and applies only an existing admitted bookmark
  mutation with current permission and identity checks; selecting a visible candidate alone does not mutate.
- One explicitly supported stack workflow is authorized at a time with independent publication and hosted review
  creation/update scopes, provider instance, immutable revisions, credentials and current permission. Partial
  success and effect_unknown cannot be retried as though no effects occurred.
- An additional review service requires a concrete user workflow plus provider-specific authentication, identity,
  submit and recovery support; enabling it does not replace local history or authorize other providers. Local
  history remains usable when hosting is unavailable.
validation_surfaces:
- Future owner-qualified request/result, stale identity, denied, cancellation, partial and unknown-effect fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: jujutsu_identity_authority_or_effect_misrepresentation
reasoning_tier: high
context_scope: dl043_accepted_jujutsu_planning
implementation_surfaces:
- Plans/Permissions_System.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d027
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d028
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d039
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d040
- Plans/Decision_Log.md:DL-043
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
negative_constraints:
- 'Planning only: no new admitted command ID, native handler, runtime readiness, EventRecord family, schema
  widening, WorkNode, NodeSeed or governance seal follows from this unit.'
- Declined DL-043 dispositions remain declined; do not reopen them or add a third-party diff/source-control
  library, external IDE/MCP interface, shared public service, custom publish hooks, specialized storage or
  specialized AI workspace-review workflow.
owner_boundary_notes:
- Jujutsu and Source Control own native semantics and admitted command contracts; Final GUI owns presentation,
  Backup owns restore/completion/maintenance policy, FileManager owns newline behavior, Permissions and FileSafe
  independently own safety, and Forge owns hosted workflows.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
- Plans/FinalGUISpec.md
- Plans/Backup_Restore_System.md
- Plans/FileManager.md
- Plans/Forge_Integrations.md
- Plans/FileSafe.md
preserved_exact_tokens: []
```

### PS-144 - Computer Rules, Safety Defaults And Repository-Origin Acceptance

```yaml
plan_unit_id: PS-144
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Permissions owns rule matching and durable authority; Settings owns the single effective-value
  resolver and level transactions. Profile in use and declared FileSafe/safety rows consume SSYS-059 more_careful:
  compare Computer own and Project own values, use the more careful listed value, and when both are set and
  either profile is custom use Computer own with its explicit reason. Everywhere supplies a default; Managed
  and parent ceilings remain above all. Permission rule matching remains per_item under this owner''s specificity/deny/last-match
  rules.


  Insert Computer rule layer 5b between Project and Everywhere. Scope specificity is lane > seam > package
  > project > computer > everywhere; absent Project context omits its nested rungs. `global` is compatibility
  spelling normalized to `everywhere` before policy. New resolved_permissions source values are `preset|project|computer|everywhere|user_override|session`
  in a versioned successor; historical exact snapshots keep their old enums. Mode and build-grant authority
  are separate decision provenance, not new human source labels. Computer identity is a tagged Server key
  or Execution Host key with exact Environment/root identity where relevant, never an ambiguous bare machine
  string or a new Execution Environment level.


  Everywhere rules have one Settings-home writer with bounded read-only user-config projections; Computer
  rules have one owning Server/Host writer; Project TOML and library permission profiles keep their owners.
  The existing `cmd.permissions.create_global_rule` now explicitly targets Everywhere; add `cmd.permissions.create_computer_rule`
  at the same durable-rule owner. Existing create_project_rule/update/reorder/delete/revoke/validate routes
  remain. Requests bind actor, explicit level/key, rule_id, normalized pattern/action, expected owning revision/hash
  and operation id; result is the durable rule/revision/hash or a closed refusal. Rule creation uses atomic
  owner CAS and immutable audit metadata; no offline write queue or second file writer. Copying a selected
  permission profile/rule invokes this owner as a subtransaction of the one Settings preview/apply/rollback
  engine, preserves stable source identity and origin, and never turns the copy into trusted executable code
  or a source approval into destination authority. Portable non-path rules may be selected; Computer paths/credentials
  are excluded and destination checks remain. Whole profile versions retain home/reach and declared Project
  enablement, with no field-by-field policy merge.


  Always requires a person to choose the exact pattern and `This project`, `This computer` or `Everywhere`;
  nothing is preselected. No-project hides This project. Rules about a file, directory, executable location,
  root or other host-dependent target never offer Everywhere. The external-directory row remains `safety.protection.external-dir-allowlist`;
  do not invent a second list. YOLO ordinary auto-allow creates neither an Always rule nor a FileSafe approved-command
  entry. Explicit rules stay inspectable and revocable and do not silently expand with mode changes.


  Repository-brought permission/config material carries origin and content/version identity distinct from
  person-authored rules. Restrictive rules may apply. Anything looser than the person''s current accepted
  policy is held until a human reviews and accepts that exact source/version and delta; changes invalidate
  prior acceptance. This S15 acceptance remains required in YOLO and is separate from executable-source/version
  trust and durable Always. Cloning/forking, copying settings, accepting a message, or approving a build never
  accepts loosening. Agent Settings edits use the narrowest offered level in their own context; Regular Everywhere
  changes ask, requested task-scoped YOLO Everywhere changes show the same preview and apply without that
  ordinary yes. Agents cannot change Managed policy, credentials, settings home/peer trust, another Project''s
  settings or their own blocked guard policy.


  settings.follow is a read-only settings peer scope: it grants no Project/content access, tool dispatch or
  grant authority. settings.everywhere.write is restricted to the authenticated owner devices admitted by
  the Settings/Server owner; a read-only follower or limited member cannot acquire it through a mode, copy
  or shared home. Existing peer trust and protected home/join decisions remain human-owned.


  The finite existing safety-answer scalar rows are safety.rules.default-tool-permission, safety.approvals.doom-loop-action
  and safety.protection.external-dir-action, plus the admitted safety.rules.computer-use answer, each with
  careful_order deny→ask→allow. The profile order is
  read_only→plan→regular→full (custom uses the stated Computer fallback), and the one FileSafe switch orders
  On before Off. The per-tool-permissions and web-tool-permissions maps stay per_item: first resolve each
  layer own answer for the exact permission key with existing owner matching/deny semantics, then protectively
  combine simultaneous Computer-own and Project-own declared answers with deny before ask before allow. This
  is not per-field profile merging or a reordering of independent granular durable-rule specificity. Do not
  invent extra scalar ask rows or a generic internet-use toggle from imprecise source wording; actual web/network
  policy retains its existing owner contract. Numeric declared limit rows use computer_ceiling through Settings/runtime
  admission; Reduce motion keeps its separate Everywhere/Device/Project plus OS rule.


  Agent Everywhere writes in Regular require a real current confirmation (agent_everywhere_needs_confirmation
  when absent); requested or Everywhere-only task YOLO uses the same preview/CAS/writer checks and true mode
  provenance. no_project_context applies only when the operation actually requires a real Project. settings.follow
  permits reading the Everywhere mirror and submitting only the peer own Computer mirror, never an owner Client
  write session, Project content or dispatch. settings.everywhere.write requires the authenticated owner Client
  direct current settings-home session; it cannot be relayed over peer/tailnet trust. Limited/Member devices
  may edit only their own offered screen values and explicitly admitted Project scope, never Computer/Everywhere.
  Account choice reuses only the selected destination-local account/connection evidence; protected sign-in/profile
  operations remain human, and copied refs or ready-but-unchosen accounts grant no authority.


  Permission profiles/rules are owner things with explicit home/reach, whole Project versions and scope_model/project_switch_ids
  descriptors under SSYS-061/062; list only actual owner-declared switches. The ordinary safety.rules.permission-preset
  and safety.protection.filesafe-integration rows choose effective policy and never duplicate a profile body,
  create another manager or become trust/install authority. Persona/MCP/Skill/Plugin/command copying cannot
  relax protected built-ins or widen child/plugin/receiver ceilings. cmd.permissions.create_computer_rule
  has sole planned handler handlers::permissions::create_computer_rule and the computer_rule_create_request/computer_rule_create_result
  definitions in Plans/automation_authority_contracts.schema.json. SP-353 owns Computer-rule physical custody;
  a request/result shape is not a canonical rule/source record. Missing immutable permission_rule_computer
  record/source materialization keeps durable dispatch unavailable. A Project-specific agent task cannot silently
  become an Everywhere request; a human row edit still defaults to its actual origin.'
gui_related: true
gui_classification_reason: Approval cards, scope selection, live action targets and recovery controls are
  user-visible.
depends_on:
- PS-017
- PS-019
unblocks: []
acceptance_criteria:
- Both built-in profile values select the declared careful order; custom-vs-set uses Computer own and reports
  why.
- Computer rules survive restart at their sole writer; same-revision races refuse without overwrite; no-project
  creates no orphan Project rule.
- YOLO skips only the ordinary requested Everywhere yes, never source-loosening acceptance or durable Always
  choice.
- A copied owner rule/profile rechecks origin, target and permission and rolls back through the owner; path/credential
  entries never become Everywhere.
- Profile/rule whole-copy descriptors retain declared switches and owner readback/rollback without copying
  trust, installation, protected built-ins or child/plugin/receiver authority.
- "Durable rule loads parse the authenticated owner source with the parser registered for its grammar and edition (PS-113 section 2.3). A live edit invalidates cached matches, an unmappable legacy allow or ask needs a fresh visible ask, an unmappable or unbounded deny keeps denying across its broadest plausible match set, and every existing live rule keeps its match set, decision, order, scope, rule_id and key across reload."
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S8/S13/S15/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D04
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fb-requests.md#Fb-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-D01
preserved_exact_tokens:
- Computer
- Everywhere
- This project
- This computer
- more_careful
- per_item
- create_computer_rule
- safety.protection.external-dir-allowlist
- global
- careful_order
- computer_ceiling
- safety.rules.default-tool-permission
- safety.approvals.doom-loop-action
- safety.protection.external-dir-action
- agent_everywhere_needs_confirmation
- no_project_context
- settings.follow
- settings.everywhere.write
- scope_model
- project_switch_ids
- safety.rules.permission-preset
- safety.protection.filesafe-integration
- permission_rule_computer
negative_constraints:
- Do not move Computer paths or credential bytes in Settings copies, mirrors, previews or exports.
- Do not infer S15 acceptance from executable trust, a clone, a build grant or YOLO.
- Do not reorder individual permission matching by treating all rules as the safety-profile row.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Settings_System.md#SSYS-061, ContractName:Plans/Settings_System.md#SSYS-062, ContractName:Plans/storage-plan.md#SP-353

### PS-145 - Application Permission Evidence, Roots And Cross-Project Requests

```yaml
plan_unit_id: PS-145
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Application chat, Goal, Crew, Plan/Deep Plan and scheduled message/task execution use scope_kind=application,
  project_id=null and scope_partition=app with real thread and owning Server/Computer plus the actual run,
  Host/Environment, actor/account and recorded roots required by that operation. Pure conversation/internal
  planning may have an empty admitted-root set and null cwd; this never launches a process or falls back to
  HOME/CWD/main. No visible Project, empty string, fake node or scratch Project supplies missing identity.
  Only Planning Wizard, PRD Builder and Orchestrator retain no-project workflow gates; an operation intrinsically
  targeting a real Project still requires that target. Availability alone never authorizes execution. Plan/Deep
  Plan remain read-only toward task files/system settings while their own Plan/To-Do/ledger records use admitted
  owner commands.


  The original Project permission_snapshot_record.v1 payload and hash inputs remain exact. Introduce a separately
  versioned ApplicationPermissionSnapshot with snapshot_id, real thread/run and operation/attempt where actually
  present, tagged Computer/Host/Environment, immutable root identities and root-grant revision, requested/effective
  mode and account bindings, actor/surface/runtime/decision context, resolved permission evidence, target/currentness
  refs, source receipt/event ref, redaction/integrity and policy/Stop generations. Node/package/seam/lane
  fields exist only for real owners. Commit the evidence before mutation-capable run/attempt admission; audit
  failure blocks dispatch. Storage owns its explicit app key family, retention/backup and single writer; never
  interpolate an empty Project into the v1 key or reconstruct history from current Settings. App ordinary
  tool asks use a distinct thread/tool/request/target-bound approval contract (approval.chat_tool_requested/resolved, registered by DL-300; producers still require owner adoption; their DL-411 technical parts are CV-2301, CV-2302 and SP-2301 to SP-2303)
  through the shared approval host; do not null required node fields in Orchestrator approval payloads or
  reuse cmd.runtime.approve without a typed app variant.


  Working roots are the chat''s lazy visible folder and exact places admitted Read and change for this chat.
  A Read only grant creates no write root. `external_directory` uses existing root/allowlist and configured
  allow/ask/deny, default ask, in Regular and YOLO. FileSafe On permits task-needed listed home-folder reads
  without the extra outside-root ask only after normalized identity and exclusions: all registered Project
  folders wherever stored, PM private data including every .puppet-master area, secrets/.env/key/certificate
  files, cloud/service/AI sign-in roots, browser profiles, mail, keychains and password managers are excluded.
  FileSafe Off removes the freer home-read exception. The exception authorizes neither hidden Desktop/Downloads
  scanning nor a root probe, write, trust expansion or cleanup. Raw PM-data file access remains denied; admitted
  owner commands may create their own scoped Goal/Plan/history/permission records. Reads/changes show actual
  Computer and paths in Activity under redaction policy. Clean workspace requires one exact admitted directory
  and refuses home, broad mounts and escapes.


  Changes outside the chat folder ask in Regular and need an admitted root in every mode. `system_change`
  asks in Regular with no durable Always; YOLO skips only the ordinary tool ask once roots, OS authority,
  DAE, FileSafe and domain guards admit the exact command. A registered Project is never directly writable
  from outside its scope, even with an external-directory yes; ask its chat or explicitly convert this one.
  App raw git/jj in a chat folder has its actual ad-hoc repository identity and PS-146 rights, not PM Project
  worktree authority.


  Permissions keys are: `other_projects_read` (Regular ask once per chat, explicit requested Project set;
  Everywhere/Computer defaults), `other_projects_message` (Regular each exact send, scoped Allow for this
  chat), `incoming_chat_messages` (receiving Project Ask me/allowed/Off), `computer_use` (Everywhere default plus
  Computer/Project own safety choices under SSYS-059 more_careful, keyed by exact execution_host Computer,
  with independent per-chat/per-app task admission), `outward_after_cross_project_read` (Regular ask; scoped chat grant only), `system_change`
  (Regular ask, no Always), plus existing `external_directory`. Map other_projects_read once to `safety.rules.cross-project-read-policy`,
  incoming_chat_messages to `safety.rules.incoming-chat-messages`, computer_use to `safety.rules.computer-use`,
  and external_directory to the existing safety.protection.external-dir-action and safety.protection.external-dir-allowlist.
  The separate source Project row `safety.rules.allow-project-reading` is on by default and can refuse. Send/outward/system-change
  decisions keep their actual owner scope; no extra scalar row is invented. These are the category-preserving
  canonical inventory names. The earlier assistant.cross-project.* spellings are source-lineage proposals
  only, never write aliases, extra rows or parallel permission stores.


  Every chat may explicitly list/read/request other accessible Projects. projects.list exposes authorized
  names/status only; reading Off reduces the entry to name only. Content uses the source Computer and each
  source''s current access, Off, sensitivity and exposure checks; no notebooks, private memory, safe copies
  or secrets are cross-readable. Regular consent offers This time/For this chat/Always on this computer/No;
  a human naming or mentioning a Project grants only that named read. Task YOLO records scoped mode authority
  for explicit named/all task scope, never ambient retrieval or forged human consent. Every read is listed
  and uses the shared requested/looked_in/not_looked_in/partial coverage. Offline, inaccessible, archived-unless-named
  and missing/rebuilding indexes report omissions; no silent focus fallback or false global none.


  thread.request/spawn/await retain one bounded task, source/target lineage, per-thread ordering, idempotency
  and at most three automatic round trips. The sender''s mode governs Send; the receiver''s own current mode/ceiling
  and incoming Off/Ask me policy govern work. A human-reviewed exact send satisfies receiving Ask me only
  for that request; a YOLO send is not human-reviewed. An unseen Regular Ask me request waits for Accept and
  is read/answer-only until accepted; a YOLO receiver can skip its ordinary accept/N18 asks. Off refuses in
  all modes. A message cannot answer an approval, alter settings/mode or transfer a grant. Replies retain
  their own sender authority. No automatic Continue resets the three-round-trip budget. Starting another Project''s
  Goal uses a request to that Project''s chat.


  Once another Project was read, Regular outward actions (web open/form/network command/send/screen) require
  the provenance-aware ask; plain searches remain listed. YOLO skips that extra outward ask for its task,
  including ordinary push/publication, but retains provenance, actual network authorization, body/destination
  currentness, FileSafe transfer, secrets and provider disclosure. No wrapper revives a generic publication
  yes. computer_use requires the exact named supported desktop and permitted apps, a current scoped screen/provider
  disclosure grant and scrub, protected-auth/password exclusion, visible using-screen strip and Stop/double-Esc.
  YOLO skips only ordinary tool asks and cannot silently widen apps/Computer or create disclosure authority.
  No admitted DAE-safe path means unavailable.


  N27 permits a YOLO agent to invoke the same conversion owner only when the task clearly selects new Project
  or names the existing destination and a fresh exact preview/authority join is valid. Ambiguous convert this
  still asks which destination. Regular''s final apply remains person-driven. Statement, preview, per-effect
  gates, report and Undo remain; main is never the YOLO default. N25 issues fresh destination permission/root/mode/Stop
  evidence and linked new Goal/Plan/Crew records or a separately owner-admitted rebind; old immutable evidence
  is never relabelled. Schedules freeze scope/target/text/version/mode and revalidate at actual timer dispatch
  and conversion; missing evidence/Stop custody holds work. No source-folder grant, source YOLO, approval,
  build grant or pause clearance transfers to the destination.


  An unregistered setup source may be inspected read-only under its real source_context/draft/operation identity
  and exact Computer/Host/Environment/transport, without inventing a Project lease or chat/run/node. Its bounded
  read/audit receipt is distinct from the app mutation snapshot required before execution. Inspection cannot
  run hooks/filters/helpers or create a Jujutsu snapshot, bind an observed origin, accept a fingerprint from
  display text, write files or confer execution/trust authority. Starter source read/secret scan and destination
  copy each have exact manifests, roots and separate permission/FileSafe evidence; symlink escapes, secrets
  and unreviewed overwrite refuse. source_location.test/update only repoints after verified identity; project.move.*
  owns file movement and cleanup. SSH trust/key-install remains at the shared Server/SSH/Auth owner with protected
  identity, never a concept alias or cmd.project.ssh route. Conversion, source trust and copied account refs
  transfer no root/disclosure/build authority.


  Goal objective authority remains user_direct|agent_proposed_user_approved at its existing Goal owner: direct
  Save is a current person action and an agent proposal requires the exact approved change. Goal birth is
  explicit. YOLO, a read grant, incoming message, schedule or build grant never supplies objective-rewrite
  or Goal-creation authority on its own.


  CV-365 WorkflowScopeV2 and CV-366 select ApplicationPermissionSnapshot and ChatToolApprovalApplicationV1
  in Plans/application_workflow_contracts.schema.json, with complete original-source/wrapper/hash joins through
  Plans/application_workflow_sources.schema.json and the selected source graph. SP-353 owns permission_snapshot_record_application
  and chat_tool_approval_application physical custody, single writer and audit/backup/retention. Original
  Project snapshot/source/cancellation resources remain byte/hash exact. Neither client booleans, current
  Settings, projections nor restored stale evidence authenticate current authority; missing original source
  or materialization refuses dispatch. Canonical permission/tool decisions and required source evidence retain
  their independent holds after chat Undo expiry.


  The six explicit T-185 projects.* read tools share this policy; omitted scope means neither current Project
  nor all Projects. A named file grants only that subject. Recheck source access/Off, phase/retention, normalized
  path/content sensitivity and disclosure before each read and again before provider exposure. Discovery exposes
  no inaccessible existence, private store or service/Stop/control authority. The three automatic round trips
  may be extended only by a fresh person decision. Preview is ui.thread.request.preview/ui.thread.spawn.preview,
  a local redacted projection; existing cmd.thread.request/cmd.thread.spawn keep their sole continuity handlers
  and outbox. CV-365 owns the captured preview/send join; send validates actual source/receiver authority
  immediately before durable commit.


  computer_use resolves safety.rules.computer-use before exact task/chat/app/Computer admission; deny refuses,
  and ask or allow never substitutes for desktop capability/readiness or the separate current scoped screen/provider
  disclosure grant. Screen use is off until those independent checks admit it. It consumes the closed T-186 executable
  census computer.screen, computer.pointer and computer.keys, with their sole Tools handlers and versioned
  request/result definitions; computer.* is only a family selector. The current ActiveToolNamespaceReceipt,
  supported adapter/provider/model/session, schema hashes, desktop/controller lease and generation, observation/app/window
  geometry, permission/disclosure and Stop must join before capture or input. Protected sign-in/browser/password
  and terminal secret surfaces are excluded before capture as well as input; a path unable to enforce that
  boundary is unavailable. Scrubbed screen pictures are transient scoped provider inputs, absent from chat
  history, evidence, exports and backups; bounded redacted action/target/outcome audit remains. Visible Stop
  and double Esc call only cmd.computer_use.stop through handlers::computer_use::stop, fencing that controller
  generation, cancelling its queued input and releasing only its own authority. No fourth computer.stop tool,
  global mouse control or fabricated native namespace is admitted. Sends, purchases, installs, deletion, publication
  and system changes still require exact effect authority; an unclassifiable effect cannot dispatch through
  a generic click or key.


  The same guarded N27 agent admission covers conversion Resume/Cancel and requested Undo for the clear new/existing
  destination and current visible preview; it calls the registered owner directly, never a person-only button
  or retained-approval control. Make a project from this chat and Move this chat into a project retain their
  separate-draft/Keep both defaults, unsaved-file blocks, source/destination writer/lease/root/Stop checks
  and exact report. Undo ends at new work or seven days, cannot delete changed work and never deletes remote
  repositories, branches or backups. CV-367/SP-350 own the exhaustive N25 manifest and linked new Goal/Plan/Crew
  records; optional explicit association rebind stays unavailable until its separate complete owner protocol
  is admitted.


  Delayed work freezes requested mode/model/account/configuration and exact text/attachments or Plan version/hash;
  committing a schedule creates no standing permission or current-view YOLO authority. Scheduling-window,
  quota-resume and continuation admission recheck original owner/source evidence, actual target/Computer/roots,
  account/capability, receiver/parent ceiling, storage writer and task plus scope user_stop_epoch at eligibility
  and immediately before effect. A saved Ask me first hold remains in YOLO. CV-368/SP-352 and SQR-019/020
  own the independent Server application pause, application_automation_paused and app_automation_pause_unavailable;
  absent/corrupt pause is unavailable, never off or a Settings seed. Only the authenticated user changes or
  clears pause through cmd.runtime.automation_pause.set; paused=false clears no task latch. Agent work, a
  new schedule, conversion, quota/window or reconnect cannot clear either app or Project pause. The exact
  SQR direct-user Send now/Build/resume exception admits only its one dispatch with every other guard and
  the stored pause unchanged. Conversion retains holds/per-run Stop and both scope epochs, then explicitly
  re-admits exact destination targets/text/time/consent; no latest-version, other-account or source-grant
  substitution.


  SSH host trust/public-key installation consumes the exact protected Server/Remote Access protocol owned
  by SRV-018/RAS-017; absent selected contract or native authority is typed unavailable, never an inferred remote key writer
  behind an integration.connection.* or Client-pairing alias.'
gui_related: true
gui_classification_reason: Approval cards, scope selection, live action targets and recovery controls are
  user-visible.
depends_on:
- PS-144
- PS-017
- PS-019
- DL-300
unblocks: []
acceptance_criteria:
- App Goal/Crew/Plan/scheduled task uses actual roots and immutable app evidence; original Project exact fixtures
  remain valid.
- FileSafe-on explicit home reads succeed only through exclusions; FileSafe-off, symlink-to-Project/PM/credential,
  unknown roots and forbidden direct writes fail.
- Regular/YOLO sender-receiver combinations preserve Off, true human review, bounded requests, three trips
  and listed coverage.
- Named supported desktop with valid disclosure is admitted; protected auth, changed provider/apps/Computer
  or unavailable DAE path refuses.
- N27 exact clear destination can apply with fresh preview; ambiguous/stale/destination-unauthorized cases
  do not execute or transfer grants.
- Delayed work uses frozen configuration plus fresh original-source/target/root evidence at eligibility and
  dispatch; saved Ask me first, unavailable pause and task/scope Stop block even under YOLO.
- Only the user changes pause or takes the exact one-dispatch SQR exception; conversion never clears holds,
  substitutes a Plan/account, borrows a grant or repeats a source occurrence.
- Closed T-186 tools refuse wrong app/window/controller/observation, unsupported namespace or protected capture/input;
  Stop/double Esc fences only the admitted session.
- "Application approval keys use k=application without s and bind the real thread, run, Computer, Host, Environment and roots (PS-113 sections 1.1, 1.2 and 2.2). Typed chat asks keep their own owner and bind evidence under AS-EC-04 to AS-EC-09, and an account-bound target stays exact and changes under another account."
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N3/N4/N6/N10/N18/N19/N24/N25/N27;
  Q11 and N21/N22 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Q11
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Those look good,
  except goals and crew should be allowed in no project."'
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D02
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D02
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D05
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fb-requests.md#Fb-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-Fb01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-Fd03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-Fd04
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-D01
preserved_exact_tokens:
- scope_kind=application
- project_id=null
- scope_partition=app
- ApplicationPermissionSnapshot
- external_directory
- other_projects_read
- other_projects_message
- incoming_chat_messages
- computer_use
- outward_after_cross_project_read
- system_change
- approval.chat_tool_requested/resolved
- This time
- For this chat
- Always on this computer
- Read and change
- Read only
- thread.request/spawn/await
- N27
- N25
- safety.rules.cross-project-read-policy
- safety.rules.incoming-chat-messages
- safety.rules.allow-project-reading
- safety.rules.computer-use
- user_direct|agent_proposed_user_approved
- ChatToolApprovalApplicationV1
- ActiveToolNamespaceReceipt
- computer.screen
- computer.pointer
- computer.keys
- cmd.computer_use.stop
- Keep both
- seven days
- user_stop_epoch
- Ask me first
- application_automation_paused
- app_automation_pause_unavailable
- paused=false
negative_constraints:
- No hidden cross-project index, memory or notebook sharing.
- No fake Project/node/empty-string identity and no mutation by raw PM private-data access.
- No outside-root mode bypass, image-disclosure fabrication, receiver-mode escalation or approval through
  a message.
- No schedule, conversion or reconnect may clear a Stop/pause or reinterpret historical approval as destination
  authority.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/Contracts_V0.md#CV-367, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/storage-plan.md#SP-353, ContractName:Plans/storage-plan.md#SP-352, ContractName:Plans/Tools.md#T-185, ContractName:Plans/Tools.md#T-186, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-019, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-020

### PS-146 - YOLO Publication And Y1 Leased Force-Push

```yaml
plan_unit_id: PS-146
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: 'Jared''s ruling is verbatim: "YOLO mode needs to absolutely be able to git push and publish."
  In an otherwise admitted task, yolo authorizes ordinary Git/Jujutsu remote push, package/image/template publication
  and the needed remote repository creation without an extra publication yes. Regular retains its exact-effect
  approvals. Each create/push/publish remains a distinct domain operation through the same owner writer, preflight
  and result path; local Build approval, a toggle, authentication and a selected repository are not authority
  by themselves. A clearly requested Everywhere settings write uses PS-144 ordinary mode authority, not an
  implicit global Always.


  external_publish_side_effect remains evaluated but no longer imposes a universal human click: ordinary yolo
  publication records policy auto-allow/authority_kind=mode, task/snapshot/mode/target refs and actual executing
  subsystem/account/credential handle. No human_confirmed=true or invented approver encodes that decision.
  Exact destination, service admission, namespace/repository, visibility/private-most default, source/disclosure,
  account/auth/provider capability, expected heads/currentness, DAE, FileSafe under the selected guard choice, network/transfer and secret/trust
  checks remain. A needed missing-repository create must be explicit in the preview/report and separately admitted;
  it need not stop for another human click in YOLO. No outgoing-after-read or container/forge wrapper restores
  the ordinary publication ask.


  Y1 is accepted as recommended: force-push is eligible without another ordinary approval only with an explicit
  expected-head lease on a branch PM created for this work. Bind actual Computer/Host/repo/remote/branch, creation
  receipt/task lineage and current remote head, enforce force-with-lease at execution, and refuse a lost lease.
  The branch cannot be main, the actual default branch or protected; no build grant widens that exclusion.
  A same-named branch, an imported branch or a branch PM made for unrelated work is not eligible. No --force-only
  fallback, stale lease reuse or automatic branch retarget is allowed.


  Prune, remote branch/repository deletion, destructive discard and Kubernetes delete/exec still ask with exact
  targets in ordinary YOLO, unless a separately human-approved PS-147 grant covers the exact operation on demonstrably
  grant-created resources. Other domain-sensitive actions keep their own authority class; secrets, protected
  auth/trust, durable Always and paid signup remain person decisions. Named pre-existing resources do not receive
  the created-resource risky-action exception. In guarded YOLO FileSafe independently admits or refuses every command/resource
  action; do not remove destructive patterns or approved-command boundaries to make Y1 work. Amended 2026-12-01 (DL-2612). For a run using No guards, FileSafe allows all commands without asking or blocking, including destructive commands, access to sensitive files and writes outside the task’s write roots. Pre-write safe points for undo, receipts and logs stay on. Both YOLO choices use the same mandatory DAE strategy. An interview is outside YOLO. Each sensitive read in an interview still requires its own approval under CEN1.


  Receipts/report retain targets, effective authority, checks, local results and actual remote success/failure/indeterminate
  state. Lost confirmation reconciles actual remote state before retry; it never repeats a speculative create/push
  or marks success from transport alone. Stop prevents new dispatch; in-flight remote effects are reported
  honestly. No safe inverse means the action says No safe Undo; any true inverse goes through fresh target/currentness
  and retained guards.'
gui_related: true
gui_classification_reason: Approval cards, scope selection, live action targets and recovery controls are user-visible.
depends_on:
- PS-144
- PS-145
- PS-017
- PS-019
unblocks: []
acceptance_criteria:
- Regular asks and YOLO ordinary Git/package/image/template publish/needed repo creation proceed without redundant
  approval.
- PM-created work branch plus exact current lease succeeds; foreign/default/protected/main/unrelated branch
  or lost lease refuses before effect.
- 'Absent grant: prune, remote delete, discard and Kubernetes delete/exec still ask; changed target invalidates
  authority.'
- Mode receipts record no fabricated human confirmation; unknown remote outcomes reconcile before retry.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1; push/publish ruling; O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- 'source_ref:chat:lane-D-phase-1-instruction; Jared: "The other risky actions still ask, unless they fall
  inside an approved build grant over things the build itself created."'
preserved_exact_tokens:
- YOLO mode needs to absolutely be able to git push and publish.
- external_publish_side_effect
- policy auto-allow
- authority_kind=mode
- human_confirmed=true
- force-with-lease
- Y1
- No safe Undo
negative_constraints:
- No generic tool allow, headless default or Full profile is substitute for target/capability/domain authority.
- No main/default/protected force-push under mode or build grant.
- No blanket removal of destructive FileSafe patterns or path/secret/trust boundaries.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md

### PS-147 - Plan-Bound Hands-Off Orchestrator Build Grant

```yaml
plan_unit_id: PS-147
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: |-
  O1–O3 approve a build grant once at exact human Plan approval for a Project-bound Planning Wizard/Orchestrator build. The review lists the repositories to create/push, registry namespaces/package/image/template destinations, CI configuration/execution and deployment targets with allowed operations. It also lists exclusions, risky cleanup eligibility and actions with no safe Undo. Approval of a Plan alone is not an unbounded grant: the person must approve the exact manifest. The Orchestrator then runs yolo within that grant without repeating ordinary per-action human clicks. Application chat Goals/Crew/Assistant Plan builds and schedules cannot issue a Project Orchestrator grant or obtain one through a message.

  A BuildGrant binds grant_id and revision, actual issuing person and auth context/time, project_id, named_plan_id plus exact approved revision/hash, reserved build_run_id and the Project allowed-Computers policy reference, plus the exact approved Environment/route/account and operation/resource authority, allowed operation classes and typed stable target/resource selectors, permission snapshot and policy generation, validity/expiry when set, revocation generation and current user Stop epoch. A new-resource selector names exact provider/instance/account/parent container/namespace/name and creation constraints; it is not a wildcard for all future resources. A named existing resource binds immutable ID and only its listed permissible operations. Namespace grants enumerate allowed child kinds and operations; membership or a name prefix grants nothing. The permission snapshot and grant digest must be committed before build admission. Plan, target, account, permission ceiling or grant drift cannot widen authority; invalidated evidence blocks for refresh/review and any expansion requires another human decision.

  Permissions is the sole grant writer. Canonical commands are cmd.build_grant.preview, cmd.build_grant.approve and cmd.build_grant.revoke with sole planned handlers handlers::permissions::build_grant_preview, handlers::permissions::build_grant_approve and handlers::permissions::build_grant_revoke. Preview is read-only and returns exact manifest/ref/hash/owner revisions, exclusions and blockers. Approve binds that current preview, current approved Plan/hash/build identity, expected grant-absence/revision CAS, issuer and idempotency key; it is human-only, including expansion. Revoke targets grant_id/revision under current actor authority, records revocation and fences all future child/provider dispatch. Existing run-owner Start/Stop/abort commands remain the execution controls; no second build runner or stop engine is introduced. Agent requests may prepare a preview but cannot resolve their own protected approval, issue, expand, renew or un-revoke the grant.

  Refusal codes of the three commands, each writing no grant, revision or revocation: human_approval_required when an agent, Auto or YOLO request tries to approve, issue, expand, renew or un-revoke a grant; grant_source_not_admitted when the request comes from an application chat Goal, Crew, Assistant Plan build, schedule or message; stale_preview when approve names a preview that is not the current one; stale_currentness when the approved Plan revision/hash, build identity, target, account, the Project allowed-Computers policy generation or the Stop/revocation epoch changed since the preview; permission_snapshot_stale when the permission snapshot or its permission policy generation changed; grant_revision_conflict when approve's expected grant-absence or revision, or revoke's grant_id/revision, does not match the current grant; idempotency_conflict when an idempotency key is reused with a different request digest (the same key and digest returns the original result); and permission_denied when revoke lacks current actor authority. When more than one applies, human_approval_required, grant_source_not_admitted or permission_denied is returned before any other code, and otherwise the first listed code. The v1 result schemas (Plans/automation_authority_contracts.schema.json build_grant_preview_result, build_grant_approve_result and build_grant_revoke_result) carry a refusal only as status refused with blocker_refs and have no field for these codes; a governed successor edition must carry them. That required successor, not yet in the schema, is build_grant_preview_result_v2, build_grant_approve_result_v2 and build_grant_revoke_result_v2 in the same schema, each keeping every v1 field and adding one refusal_code string field, present exactly when status is refused and closed to the eight codes above, so the precedence rule reads from the record itself. The v1 schemas stay closed and unchanged, historical results keep their v1 shape and bytes, and authoring the successor is its own schema task that this unit does not perform.

  Each actual successful create appends a CreatedResourceManifest entry joined to the exact grant/build/task/operation receipt: provider/instance/account/parent, stable immutable resource ID/UID and generation, creation time, idempotency identity and verified result evidence. A failed or unknown create is not ownership proof; reconcile before adoption/retry. Pre-existing resources and a same-named replacement remain unowned regardless of selector or prefix. Observe identity/generation immediately before mutation/cleanup; replacement, owner drift, unknown provenance, user modification or other references/holds refuse the claimed automatic cleanup.

  The grant can change its exact listed resources and delete only what the build itself demonstrably created. The retained Y1 risky actions—prune, remote branch/repository delete, destructive discard and Kubernetes delete/exec—avoid another ask only when that exact operation and verified grant-created object are inside the approved grant. A named pre-existing target may receive listed non-destructive build/deploy operations, but it never receives that risky-action exception. Broad Docker/system/registry prune cannot become a closed owned-resource cleanup by naming a namespace. There is no failure-setup or conversion-Undo automatic remote-repository deletion, no unrelated Project/environment mutation, no main/default/protected force-push, no secret value exposure or Recovery Kit export, no protected sign-in/trust/claim/Always bypass, no paid signup or human-only Azure team-project administration. Existing credentials may be consumed only as already-admitted opaque references under their owner; the grant never acquires or exports secret bytes.

  Every coordinator, task/child admission and final local/remote effect checks exact grant/Plan/build/task/target/permission/ownership generations, parent ceiling and Stop/revocation epoch. Children receive at most their exact subset and cannot transfer authority to another Project/run/chat or broaden selectors. Logical operation idempotency binds exact operation/target/request under the grant; original historical receipts remain fixed and cannot re-authorize an attempt after drift. A remote indeterminate outcome reconciles before repeating work. Stop/revoke races fence new effects and late completions remain truthful rather than erased or re-executed.

  O3's live What the build did list is an existing ObservableWork/History projection of every remote action and target, authority, outcome, time and linked owner receipt. It also exposes pending/blocked/unknown effects, Stop and available true Undo or explicitly labelled compensation/No safe Undo. It is not a new parallel action log or inferred build.* event family. Undo itself requires exact currentness/ownership/permission; revoking or stopping does not delete resources or reverse completed external actions. End-of-run YOLO scans/reconciliation and required verification still run. Static grant schemas/fixtures do not certify a native build, provider path or resource-ownership proof.

  The Project Home Server Permissions owner holds the canonical grant, ownership manifest and authority-receipt references in the Project Vault under Storage-registered versioned families. These records are not disposable projections and must be included coherently in Project Backup and retained with build/audit/recovery holds. A restored grant is historical until the current owner, Plan, permission generation and Stop/revocation checks re-admit it; backup restore never resurrects an active grant by itself.

  SP-353 is the sole physical owner for build_grant, created_resource_manifest and grant_revocation, referring to selected Permissions bodies and actual original authority sources. Missing immutable grant_revocation record/source materialization keeps that dispatch path unavailable; command request/result shapes or restored stale grants cannot substitute for current revocation authority. These records and required receipt/source refs retain independent audit/backup/hold lifetimes after chat conversion or Undo expiry.

  DL-473 changes build location scope to any Computer currently allowed for this Project by a person, including one the person allows later: allowing that Computer is itself the person's act, so the build grant does not freeze an enumerated machine list at approval. Preview names this dynamic Project allowed-set policy and the then-current members plainly. Auto and agents cannot add Computers or device identities, widen that set or manufacture authority. A new Computer/device identity still asks even in YOLO. Allowing a Computer is only location authorization; new accounts, routes, environments, resources or operations outside existing authority retain their own protected approval and readiness checks. Removing/draining/revoking a Computer removes future eligibility and requires truthful active-work disposition; it never broadens another candidate.

  Each dispatch freezes one exact Computer/Host/Environment/source/account/route/attempt/owner epoch and the current allowed-set generation, with fresh Plan/build/grant/permission/Stop/revocation rechecks under PS-148 and SIR-056. Other tasks may select another allowed Computer without new location approval; a started task moves only after safe checkpoint, reconciliation and old-owner fencing. The approved Project source/context must still verify on that actual Computer; dynamic location scope never approves a new baseline or target. Historical exact-location grants keep their historical meaning. A governed grant/context successor and per-dispatch selection receipt must carry this policy before native use; do not reinterpret a v1 record or hand-widen its closed schema.
gui_related: true
gui_classification_reason: Approval cards, scope selection, live action targets and recovery controls are
  user-visible.
depends_on:
- PS-146
- PS-144
- PS-145
unblocks: []
acceptance_criteria:
- An exact approved Plan/grant admits listed repo/registry/CI/deployment operations without repeated human
  clicks.
- Grant-created exact object cleanup succeeds; pre-existing, same-name replacement, unrelated namespace/registry/repo,
  unlisted child kind and broad prune refuse.
- Plan/account/target/permission/Stop/revocation drift prevents effect and cannot be repaired by an agent
  widening authority.
- Children cannot mint grants or exceed parent/resource subsets; app Goal/Crew/Plan/schedule and cross-project
  messages cannot adopt a Project grant.
- Unknown create/push is reconciled before retry; action projection includes actual target/authority and no
  unsafe invented Undo.
- "Build location scope follows the current person-allowed Project set, including later human additions, while each attempt freezes exactly one current selection."
- "YOLO/Auto/agents cannot add a Computer/device identity or widen operation/account/resource authority; historical exact grants are not upgraded implicitly."
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "share/puppet-master/2026-11-09-settings-feedback/BRIEF-plans-where-work-runs.md; Jared 2026-11-09"
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards O1/O2/O3; Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Isnt orchestrator
  going to need a lot of permissions to fully build an entire platform from plans that the planning wizard
  makes? Its hands off from the human in that process so I would think so."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs
  to absolutely be able to git push and publish."'
- 'source_ref:chat:lane-D-phase-1-instruction; Jared: "The other risky actions still ask, unless they fall
  inside an approved build grant over things the build itself created."'
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D04
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fb-requests.md#Fb-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-D01
preserved_exact_tokens:
- BuildGrant
- CreatedResourceManifest
- cmd.build_grant.preview
- cmd.build_grant.approve
- cmd.build_grant.revoke
- What the build did
- ObservableWork/History
- No safe Undo
- O1–O3
- grant_revocation
negative_constraints:
- No agent may issue, expand, renew or un-revoke its own grant.
- No prefix, namespace membership, discovered capability or name proves grant-created ownership.
- No risky pre-existing-resource exception, unrelated resource deletion, secret/trust/paid-signup bypass or
  automatic setup/Undo repository deletion.
- No build grant changes mandatory DAE, FileSafe, testing, custody, backup or recovery holds.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/storage-plan.md#SP-353

### PS-148 - Single Automation Admission And Authority Intersection

```yaml
plan_unit_id: PS-148
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: |-
  All tool, domain, CLI/DAE interception, child, scheduled and remote-effect dispatch uses one Permissions admission pipeline, policy.may_execute_tool(), on finalized operation context. Select a legitimate authority source—actual human decision, scoped mode authority under PS-146, or a previously human-approved PS-147 build grant—then intersect runtime/profile/Managed/parent/receiver ceilings, target/resource ownership, capability/account/auth/route, root/trust/FileSafe/DAE, actual network/body disclosure, currentness, storage integrity/writer and Stop/pause/revocation gates. Hook changes and final remote target/body changes require revalidation before effect. A broad mode/profile/default or a receipt from another task does not substitute for those independent joins.

  Amended 2026-12-01 (DL-2612). For No guards, omit FileSafe guard denials and prompts from the dispatch decision for that run. For a run using No guards, FileSafe allows all commands without asking or blocking, including destructive commands, access to sensitive files and writes outside the task’s write roots. Pre-write safe points for undo, receipts and logs stay on. Both YOLO choices use the same mandatory DAE strategy. The person selects this option through the warning in Settings or the composer. Decline preserves the previous choice. Acceptance is logged and makes the selection the remembered default. An interview is outside YOLO. Each sensitive read in an interview still requires its own approval under CEN1.

  Outside that FileSafe exception, only ordinary asks covered by the exact mode/grant are skipped. Y1 risky actions retain PS-146 asks except for the exact grant-created-resource exception. Grant issuance/expansion, durable Always, S15 source loosening, protected secrets/auth/trust/claim, screen/provider disclosure and paid signup stay human decisions. Source Project Off and receiver read-only/Regular ceilings are never widened by the sender. An app Goal, Crew, Plan build or schedule uses its own immutable app authority and roots; duration/delegation/scheduling does not mint a Project grant. A timer uses its frozen scope/target/configuration plus fresh actual eligibility, not the visible chat's mode. Conversion retires source dispatch and reissues destination authority under N25/N27, retaining both source and destination Stop/pause fences; it never auto-resumes.

  The immutable decision/dispatch receipt identifies authority_kind=human|mode|build_grant with the real human decision or mode/task/snapshot or grant/issuer/revision reference. Keep approval_source compatibility values and add versioned provenance rather than rewriting old exact codecs. Human confirmation is never fabricated. Out-of-scope actions stop before effect with blocked_policy/blocked_approval/blocked_preflight as appropriate, canonical blocked_reason_code and ordered allowed_action_ids[], exact target and executed=false. A headless retained ask blocks with headless_ask_denied; absent handler/admitted contract/capability stays handler_unavailable or its existing closed owner reason. Typed app tool approval and Orchestrator blocked-node approval remain distinct envelopes through the same host.

  Stop/revocation is enforced at every child admission and immediately before each new external effect. In-flight outcomes and reconciliation retain truth and original idempotency; neither cancellation, reconnection, a fresh setting nor projection replay clears a recovery hold, grants new authority or rewrites history. Ordinary publication admitted under YOLO is not blocked again by a domain wrapper seeking another generic yes. No static schema, browser/concept or fixture boolean proves native authority joins or execution.

  Backup first-policy creation consumes the Backup owner absent-key CAS/current preview and confers no backup-completed, repository-initialization, unlock, restore or prune authority. Archive pause is an owner-routed schedule consequence and never destructive maintenance. Recovery Kit Save/Copy/Print/Test and secret export, protected auth, paid account signup and ADO-008 external team-project administration remain person-owned even inside an approved build. New UI results preserve the exact initiating Client/invocation/return context and continuation generation; Back/Close is not cancellation of an already dispatched effect. New/changed commands remain handler_unavailable until actual native admission; declared expected_event_types=[] or a static fixture never invents a live producer.

  CV-365/366 provide the selected scope, complete original-source/wrapper/hash graph and immutable app authority edition; SP-353 owns its physical custody, not another permission resolver. Only actual Project Orchestrator children inherit a narrowed BuildGrant subset. App/child/receiver work cannot borrow a foreign grant or turn restored evidence into current authority. Goal user_direct|agent_proposed_user_approved objective authority, S15 acceptance and every retained person decision remain separate from ordinary mode allow.

  Delayed app Goal/Crew/Plan/message/task work uses the frozen request plus fresh PS-145 admission at owner eligibility and immediately before effect, including actual task/scope user_stop_epoch, roots, account, permission/writer and receiver/parent ceiling. Saved Ask me first remains a hold in YOLO. CV-368/SP-352 and SQR-019/020 own the independent Server app pause and exact one-dispatch direct-user exception; only a real user may change or clear pause. application_automation_paused blocks and app_automation_pause_unavailable fails closed, never treating missing custody as paused=false. Neither the exception nor a false clear erases task latches or source/destination holds. Conversion explicitly re-admits the exact destination target/version, consent and both scope epochs without borrowing current-view mode, another account or old authority.

  Placement under SIR-056 never supplies authority. A person's pin binds agents unless that person lets them choose; an agent can choose Auto or pin one task only within current allowed Computers and parent/human constraints, never alter Project/Everywhere defaults. At every dispatch join the actual worker's Computer/Project ceilings, allowed-set generation, source/context, account/tools, required minimums/slot leases and immutable selection to the existing authority pipeline. Recheck current grant/Plan/build/task/target/permission/Stop/revocation before effects. A permitted later human Computer addition is not grant expansion solely for location; other authority expansions still ask. New Computer/device identity always asks, including YOLO. An unavailable human pin waits with its reason rather than relaxing permissions or falling back. No placement bypasses mandatory DAE/FileSafe/testing/ownership/recovery or creates another Home writer.
gui_related: false
gui_classification_reason: Defines permission, scope, admission and recovery policy consumed by UI owners.
depends_on:
- PS-144
- PS-145
- PS-146
- PS-147
- PS-017
- PS-019
unblocks: []
acceptance_criteria:
- All entry surfaces reach identical authority/guard outcomes for the same final context.
- Mode/grant cannot forge human approval, transfer grants through messages/conversion or widen parent/receiver.
- Final target/hook/Stop/revocation race refuses before effect and preserves historical snapshot/receipt.
- Regular and headless retained asks block honestly; admitted YOLO publication receives no second generic
  ask.
- Delayed-work checks reject stale source/root/permission, saved Ask me first, missing pause, Stop and receiver/parent
  widening; direct-user exceptions preserve authentic pause and every other guard.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "share/puppet-master/2026-11-09-settings-feedback/BRIEF-plans-where-work-runs.md; Jared 2026-11-09"
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S13/S15/S16; N3/N4/N18/N25/N27;
  Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs
  to absolutely be able to git push and publish."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- 'source_ref:chat:lane-D-phase-1-instruction; Jared: "The other risky actions still ask, unless they fall
  inside an approved build grant over things the build itself created."'
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D02
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D04
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D02
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D04
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D05
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fb-requests.md#Fb-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-D01
preserved_exact_tokens:
- policy.may_execute_tool()
- authority_kind=human|mode|build_grant
- blocked_reason_code
- allowed_action_ids[]
- executed=false
- headless_ask_denied
- handler_unavailable
- N25/N27
- BuildGrant
- user_direct|agent_proposed_user_approved
- user_stop_epoch
- Ask me first
- application_automation_paused
- app_automation_pause_unavailable
- paused=false
negative_constraints:
- No second permission resolver, publication approval wrapper, action log or Stop implementation.
- No final allow without durable current evidence and every retained independent gate.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/storage-plan.md#SP-353, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-020

### PS-1120 - Verification exception approver and final authority

```yaml
plan_unit_id: PS-1120
unit_type: owner_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: |-
  Newly authored exact permission adoption for GRS-1122 and HITL-1120 under DL-081. Resolve the actual Project ownership/principal record and existing HITL request scope; only the user who owns that Project approves the exact nonempty residual-risk and incomplete verification-disposition set at the original source/graph revision. Preserve existing request/account/lane/attempt provenance and authority identity. A generic tool grant, delegated worker, automated mode or current permission boolean is not that human decision.

  Before original exception issue and the Goal metadata effect, independently resolve still-valid approval, current Project owner/target permission, exact source revision, Stop/cancellation and revocation. Every helper and final boundary repeats the relevant current check. Denial, expiry, wrong target/person, changed source/graph, new risk, unknown effect or owner outage is typed refused/unavailable. Verification risk acceptance does not override FileSafe, secrets, root/trust/lease, target permissions, Stop, recovery or original receipt custody. Approved skip disposition remains item/list/revision specific; it is not derived from a risk grant. Retained audit verifies original authority at issue and current disclosure rights, not a fresh action grant. This adds no mode/policy enum, app adoption, permission engine or registry entry. Native execution remains NOT_RUN.
gui_related: false
gui_classification_reason: Original lifecycle source, receipt custody and protocol predicates.
depends_on:
- DL-081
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
- Plans/Permissions_System.md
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

## DG-OWN-C original source and boundary contracts (2026-11-05)

### PS-1130 - Goal update approval target and current authority

```yaml
plan_unit_id: PS-1130
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.updated, U2-U5 binds the existing
  protected approver, exact original request and accepted user instruction, scope/currentness/text, permission
  snapshot and approval-host epoch at capture, resolution and final original body mutation. Source-message
  authorship and instruction provenance are independently authenticated. An approval does not waive Stop, deletion,
  Plan conflict or current access. Later event/result recovery preserves accepted body effects without reauthorizing
  a new mutation.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- HITL-1130
- PS-147
- GRS-068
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
- Plans/Permissions_System.md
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

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (Goal update approval target and current authority). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json


## Event Authority W3F Phase 1 — Prepared Without Admission (2026-11-05)

Phase 1 prepared owner contracts under deck 2 item 9.a A without admission or native writer enablement. The per-family base search is recorded in `reports/event-authority-20261105/W3F-search.json`. Criterion 12 was PARTIAL before the shared number/time rules and guard-isolation tool passed review. ATS-1250 records the phase-2 executable synthetic proof. Native execution remains NOT_RUN.

### PS-1450 - Autonomy Ceiling Receipt Event Adoption

```yaml
plan_unit_id: PS-1450
unit_type: interface_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: |-
  Newly authored owner contract for `autonomy.ceiling_checked@1.0.0`; search/reuse evidence: `reports/event-authority-20261105/W3F-search.json` entry `autonomy.ceiling_checked`, base `f9c5de6561dff0a53a48e530f2a5c6804a7e941d`. Existing definitions reused: Permissions_System P0-PLAN-ACT-PERMISSION-BOUNDARY receipt paragraph; PRECEDENCE-LAYERS; Run_Modes runtime enum. The family was prepared without admission; membership was absent at preparation. Current membership is established by the exact registry row cited in the acceptance criterion. This unit and its schema confer no admission. The family candidate id is `event-family-autonomy-ceiling-checked`.

  2. Owner and semantic boundary. Reuse the existing AutonomyCeilingReceipt verbatim in role, runtime-mode enum ask|plan|regular|yolo, permission-layer precedence and existing mutation classifier. mutation_class must equal the existing classifier output for the original parsed tool/provider invocation; this unit invents no new mutation classes. The runtime computes requested/effective mode, inherited ceiling, permission snapshot and decision independently of model/tool fields; requires_approval=false never overrides Ask/Plan read-only or widens a parent ceiling. Parse -> schema -> ceiling -> synced ceiling receipt -> Permissions/FileSafe -> dispatch. block or require_approval cannot dispatch; allow alone still cannot bypass the later Permissions/FileSafe checks. At least one genuine tool_call_ref or provider_message_ref resolves this invocation. block/require_approval has a non-null owner reason; allow has null reason. EventRecord attempt/run/time join the original receipt, created_at_utc=occurred_at_utc; Storage owns persistence timestamps. A derived by-attempt projection is the PS-mandated inspection surface and can never authorize an invocation or reconstruct a lost original ceiling receipt.

  3. Producer and publication. Only `RuntimeAutonomyCeiling.check_after_parse@1.0.0` may prepare this exact fact after the actual owner gate. Immutable original input and original owner operation identity are captured before calling helpers. The owner source/body commit (where this fact reports an independently committed source) precedes append. Explicitly adopt SP-286 and CV-339 `storage.first_append_receipt.resolve.v2`: actual original complete EventRecord/semantic input in the same Storage instance resolves the original eleven-field AppendReceipt, original four-field result and exact original wire/full-value commitments. Source commit -> body/pack durability -> family append -> original synced first receipt -> publication is the order. Mutation-authorizing, graph-lock and UI-waited receipts are barrier-class under SP-336/SP-347; no downstream mutation passes the receipt boundary. Missing acknowledgement stays fenced; neither tail absence nor caller flags prove never-issued. With no independent durable source, append is the canonical body commit, never an invented prior canonical value.

  4. Closed payload. `Plans/event_payloads/w3f/autonomy_ceiling_checked.schema.json` is the family's complete, independently closed 1.0.0 resolved-body schema. Every required-present nullable field remains present. Exact type precedes value comparisons (boolean is not integer; string booleans/numbers/null/arrays/objects never coerce). Every identifier/digest full-matches including trailing-LF rejection. Format annotations are enforced by the reviewed shared timestamp profile, not a silently skipped JSON Schema format. An unresolved $ref in any branch refuses schema installation eagerly.

  5. Scope and identity. This family's candidate payload is `pm.event_payload.autonomy.ceiling_checked.v1@1.0.0` at `Plans/event_payloads/w3f/autonomy_ceiling_checked.schema.json`. The schema closes the resolved body, not a new envelope. Adopt `Plans/Contracts_V0.md#EventRecord`, CV-317 and CV-366 by name. Match context.scope_kind/project_id/thread_id to EventRecord and actual accepted owner context; the genuine owning Server/Host/root/worktree/remote joins must all agree. No focus fallback, empty Project, hidden root, cross-Server or cross-thread substitution. Project scope uses Storage's exact `project~{base64url_no_pad(UTF8(project_id))}` partition; application scope is `app`, project_id null and an actual owning Server/Host. Discovery additionally requires its real thread/admitted root under T-161; prompts require their actual target thread under CV-314. Other thread/root/worktree/remote refs are present only when the genuine operation has them; no working root is invented for a rootless inbox or non-file invocation. owner_operation_id equals the genuine original receipt_id for this one parsed invocation and policy decision; attempt_id alone never dedupes multiple checks. Receipt IDs cannot be reminted by model output, retry, or restore. owner_operation_id is exactly the original receipt_id. event_id is `evt_w3f_` plus lowercase SHA-256 of RFC 8785 JSON array of strings [actual storage_instance_id, Storage-owned recovery_epoch in its canonical decimal string form, actual scope_partition, exact event_type, owner_operation_id]. Application idempotency_key is exactly CV-366 `application@1:{hex(server_id)}:{hex(owner_operation_id)}` (lowercase hex of exact UTF-8); Project idempotency_key is `w3f:{event_type}:{hex(owner_operation_id)}`. All identity inputs, including the actual original Storage recovery_epoch, are frozen at first preparation and retained on every retry; a later restore/current epoch never remints the original. No timestamp/retry counter/focus or projection revision enters identity. Recompute expected identities from captured trusted original inputs, never a supplied digest. No numeric or timestamp code is owned here: producer-semantic digest and numeric/date-time qualification stay in EventRecord/CV-317/CV-339/SP-236 and the reviewed shared CV-1100/CV-1101/SP-1100/SP-1101 successors adopted in phase 2. The current writer remains unavailable until phase 2 adopts those reviewed prerequisites and the producer completes writer admission for the exact registered source edition. No schema cap narrows Storage uint64.

  6. Replay and idempotency. Adopt the unchanged EventRecord producer_semantic_digest field set and SP-286 full-value comparison, never Storage-assigned sequence/timestamps as caller semantics. Current writer/retry uses dedupe_by_idempotency_key; normal append rejects projector_replay_only as replay_only_not_appendable even for an otherwise valid original. Same actual scoped key and original semantic body returns the actual original receipt/result and no second event/effect. Different body with that identity is idempotency_conflict; behind/unavailable dedupe is dedupe_unavailable. Rebuild/historical read uses the original authenticated recipe and cannot search, verify, execute, authorize, dispatch, charge Usage, notify or write canonical state. It never restarts a retention clock.

  7. Retention. `retention_policy_ref=RP-AUTHORITY-INDEFINITE@1.0.0`. Storage Case L-3 exact class applies: receipt/audit authority, indefinite and no count eviction, storage pressure fails closed. Discovery reset/disable never deletes the redacted durable receipt (SP-217, RAP-031). Original first-receipt/dedupe/source custody keeps its own policy; every actual hold/reference/backup dependency applies. No body-dereference grant follows from event retention. G15/G23/G26 recommendations in the recount are leads only, not name-based assignments. No new lifetime or deletion rule is chosen here.

  8. Redaction and custody. Seglog is the only canonical event history; original full-value first-receipt custody belongs to SP-286/CV-339 and survives coherent mandatory backup with referenced payload packs, original identity/recipe and recovery controls. Redb/index/GUI/caches never reconstruct lost canonical authority. Keep original accepted input values stable in the live owner operation until its first append settles; there is no newly durable pending-operation journal. On process loss resolve only an actual known original identity; a missing/uncertain source or receipt is unavailable, never permission to mint a replacement. A separately accepted new operation has a genuinely new owner identity, never relabelled restored/retried work. On a verified older restore no omitted request is automatically resumed. Discovery source_receipt_ref may be null when there was no independent existing receipt; a self-reference is not independent custody. Trusted original append/admission custody, not retention of mutable request caches, authenticates valid historical bytes. Every read resolves current access/deletion/tombstone/hold authority for the exact source and checks it again immediately before disclosure; retention/hold never restores visibility. Raw prompts/queries/hidden paths/provider content/credentials/SSH secrets never enter this body; refs are opaque owner-issued objects, never substitute capability. Bodies above SP-337's 16 KiB inline limit use its BLAKE3/size/media payload reference, exact pack bytes durable before referencing acknowledgement. Validate the resolved complete body. Measure every stored part, including any redb value, against storage_profile.value_limit_bytes; externalizing the body never exempts another part from its limit. For a value without an admitted large-value shape, fail that write/advance closed rather than invent a pointer codec.

  9. Transitions and ordering. Use only this family's semantic predicates in paragraph 2. Source identity, state, policy, exact payload, full-value custody and current writer admission must all remain valid at the final append boundary after all helpers; otherwise zero new effect. Per-source actual causal order is preserved through EventRecord sequence and original causation. No timestamp-based dedupe or inferred cross-node order overrides the envelope owner. Historical readers verify the original lawful fact without demanding today's live state. A duplicate is an original-result read, never another transition.

  10. Consumers/checkpoints. This family explicitly adopts `SP-1450` and SP-278 `reader.storage.event_record_index@1.0.0`, including its nine-field durable token (DL-076), full ten-field live read transaction token and no persisted redb_snapshot_id. Operating read consumer is `reader.autonomy.ceiling_checked@1.0.0`; its source/selector/currentness and custody rules are exact-family, not borrowed from another row. Its mandated inspection projection, projector and CAS checkpoint are independently closed in SP-1450; projection/receipt presence never authorizes execution.

  11. Compatibility and withdrawal. Current writes require this exact family/version/schema/source grant and normal replay policy; unknown future versions are unavailable. No deployed predecessor payload or family-specific converter was found; preserve any genuinely admitted historical envelope through its original verified registry revision and schema/number/time recipe, never relabel it 1.0.0 or rerun current live-state guards. A caller-controlled recipe/version cannot select history. At withdrawal the actual family registry cutoff fences this producer before append (including retry); existing SP-286 original receipt reads remain read-only. Stop new reads/materialization for a withdrawn schema/reader, invalidate its in-flight authority lease, and fence any affected derived generation. StorageMigrationCoordinator installs a separately reviewed successor codec/reader and rebuilds only derived state from the still admitted canonical source under SP-278; it publishes the new reader/generation atomically before reads resume. No source rewrite, schema URI rebind, original receipt reconstruction, native effect or silent upgrade. A malformed/withdrawn/foreign retained record is refused; valid retained history may be read after the current live object changes, with current disclosure controls. Phase 2 must test both directions.

  12. Oracle proof. `Plans/w3f_event_oracle_plan.json` contains this family's predicate inventory with positive baselines and negatives of exactly one defect. Phase 1 graded criterion 12 PARTIAL before executable oracles and check-11 proof. Phase 2 adopted the reviewed shared number/time helper and `scripts/pm_guard_isolation.py`, inventoried all enforcement sites per predicate, cut a compound rule per predicate, and proved each negative becomes accepted only when every duplicate site for that same predicate is removed. The phase-2 static oracle under ATS-1250 records criterion-12 PASS. Native work remains NOT_RUN.
gui_related: true
gui_classification_reason: User-visible inbox/receipt inspection consumes this contract.
depends_on:
- CV-1450
- PS-041
unblocks: []
acceptance_criteria:
- Only the exact named family/version and original owner facts can satisfy this contract.
- The exact family `autonomy.ceiling_checked@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-563; no native append, runtime enablement or readiness claim.
- Criterion 12 requires the executable per-guard cases and shared isolation proof before review. The phase-2 static proof under ATS-1250 records PASS. Native execution remains NOT_RUN.
validation_surfaces:
- Plans/w3f_event_oracle_plan.json
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_original_custody_and_scope
reasoning_tier: high
context_scope: event_authority_w3f_phase1
implementation_surfaces:
- Plans/Permissions_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3F-search.json
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/decision-answers/ANSWERS_E-CARDS-2_20261105.md
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/decision-answers/E-CARDS-2.as-presented-6db25be3.md#9.a
preserved_exact_tokens:
- autonomy.ceiling_checked@1.0.0
- reports/event-authority-20261105/W3F-search.json
- autonomy.ceiling_checked
- f9c5de6561dff0a53a48e530f2a5c6804a7e941d
- event-family-autonomy-ceiling-checked
- RuntimeAutonomyCeiling.check_after_parse@1.0.0
- storage.first_append_receipt.resolve.v2
- Plans/event_payloads/w3f/autonomy_ceiling_checked.schema.json
- pm.event_payload.autonomy.ceiling_checked.v1@1.0.0
- Plans/event_payloads/w3f/autonomy_ceiling_checked.schema.json
- Plans/Contracts_V0.md#EventRecord
- project~{base64url_no_pad(UTF8(project_id))}
- app
- evt_w3f_
- application@1:{hex(server_id)}:{hex(owner_operation_id)}
- w3f:{event_type}:{hex(owner_operation_id)}
- retention_policy_ref=RP-AUTHORITY-INDEFINITE@1.0.0
- SP-1450
- reader.storage.event_record_index@1.0.0
- reader.autonomy.ceiling_checked@1.0.0
- Plans/w3f_event_oracle_plan.json
- scripts/pm_guard_isolation.py
negative_constraints:
- No registry family append, admission record, Decision Log change, governance reseal or native execution.
- Never infer a binding, policy, source authority or migration from a sibling family.
```
