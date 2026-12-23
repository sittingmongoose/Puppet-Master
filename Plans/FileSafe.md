# FileSafe -- Implementation Plan


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


**Date:** 2026-02-19  
**Priority:** CRITICAL  
**Status:** Plan Document Only

## DRY Method Compliance

**CRITICAL:** All code in this plan MUST follow DRY principles.

- ✅ **ALWAYS** tag reusable functions: `// DRY:FN:<name> -- Description`
- ✅ **ALWAYS** tag reusable data structures: `// DRY:DATA:<name> -- Description`
- ✅ **ALWAYS** tag reusable helpers: `// DRY:HELPER:<name> -- Description`
- ✅ **ALWAYS** use `platform_specs::` functions for platform data (never hardcode)
- ✅ **ALWAYS** check `docs/gui-widget-catalog.md` before creating new UI widgets

---

## Rewrite alignment (2026-02-21)

This plan remains authoritative for **FileSafe safety policy only**. As the rewrite lands, FileSafe is implemented primarily through:
- the **central tool registry + policy engine** for permissions, validation, and normalized tool outcomes
- the **patch/apply/verify/rollback pipeline** rather than ad-hoc guardrails in UI code
- emitting guard decisions, violations, and remediation into the canonical seglog event stream

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

Context compilation, delta-context selection, cache heuristics, marker files, skill bundling, and compaction strategy are owned by `Plans/Prompt_Pipeline.md`. FileSafe may reference those flows only to define where safety checks run against compiled output.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Architecture_Invariants.md

Any UI or storage examples in this plan are illustrative unless they describe guard behavior, fail-closed execution, canonical logging, or explicit FileSafe-owned payload contracts.

Plans review synthesis informs FileSafe applicability without creating a new process artifact owner: `plans_review_findings` and `plans_review_summaries` recorded highest-confidence strengths in FileManager shared-buffer `/file-tree` behavior, preview `/file-type` behavior, source-canonical editors, and local LSP/editor coverage, while the FileSafe-owned reconciliation `/gaps` are the incomplete mutation contract across user edits, agent edits, preview edits, and FileSafe, plus under-specified remote `/cache/offline/LSP/degraded-state`, `/watchers/degraded-state`, stale `/snapshot` wording, and preview `/trust/fallback` rules. FileSafe consumes `/FinalGUISpec/storage-plan` and FileManager open/reveal ownership as adjacent contracts; it only owns whether mutations, restore-before-rerun, and guard outcomes fail closed against those contracts.

File rename, delete, duplicate, bulk file-manager operations, refresh-after-operation, and `/transaction/conflict` handling are FileSafe-relevant when they mutate workspace files or claim rollback. Session view-state prompts such as `Don't ask again` remain shell/UI state, but FileSafe must treat any saved preference that changes mutation or restore prompting as auditable guard input rather than invisible view-state.

FileSafe implementation guidance keeps a hard boundary between portable product ideas and implementation patterns tied to Electron/DOM-heavy stacks. Guard logic, canonicalization, mutation-safety, /durability, atomic write, optimistic concurrency, and event logging must remain safe for a Rust + Slint, macOS/Linux/Windows product instead of depending on DOM process, browser storage, or Electron-only lifecycle behavior.

External implementation-reference findings refine this boundary without creating FileSafe ownership over FileManager, FinalGUI, preview/browser, terminal, platform-adapter, diff/review, SSH/remote, preview/media, drag/drop, or file explorer correctness. FileSafe consumes those adjacent contracts only when they provide guard-visible inputs for mutation authorization, rollback, reveal/open routing, runtime dispatch, recovery, or event logging; durable workspace identity, generated-vs-workspace state, and gitignore-aware traversal must be supplied by their owner docs before FileSafe treats an action as safe.

Guard-visible inputs include typed resource identity, `/open/reveal/save`, `/dirty/recovery/on-disk`, external-change detection, grouped `/undo` / `/redo`, `/symlink/case-sensitivity`, `/IME/accessibility`, `/browser/session`, `/webview`, search-in-diff, heat-map, `/change-marker`, and requested-vs-effective/degraded-state evidence from remote, preview/runtime, terminal, and LSP/indexing seams. FileSafe must fail closed when those inputs are absent or stale, but packet-level elaboration stays non-authoritative until the owner docs expose guard-ready contracts.

Cross-surface commands such as `cmd.orchestrator.open_in_source_control` are meaningful UX actions only when their arguments derive from the shared route schema; FileSafe treats custom arg shapes as guard-visible inputs, not a separate command contract.

Projection trust and hostability are guard-visible when FileSafe-relevant actions launch from `FinalGUISpec`, `Widget_System.md`, or `Orchestrator_Page.md`: the reusable `trust-state` UI contract must cover projection-backed tabs, `/widgets/panels`, terminal widget identity, `/Dashboard`/Progress hostability, page/tab/global and `/tab/global` filters, `focused-run` scope, and widget-local display config before FileSafe treats the action context as safe.

Orchestrator `live-status` dependencies must bind FileSafe-relevant actions through canonical runtime blocked identity: request-centric `HITL` bindings and blocked-projection bindings cannot compete or decide recovery authority independently.

Routing/open seams stay owner-doc inputs but become FileSafe verification inputs when they gate mutation or reveal behavior: `route_target` must not carry `source-buffer` realization details, `/file/evidence` and `/attempt/generated` surfaces must expose first-class project/attempt/generated identity, and `/open-by-identity` plus `/wiring` normalization must come from owner-doc contracts rather than addendum-only concepts.

FileSafe treats the routing/open-by-identity tranche as ordered reconciliation rather than broad invention: first close the one owner-doc structural gap, then the one command/wiring normalization gap, and only then accept the bounded set of stale consumer reconciliations as guard-ready inputs.

`runtime-era` concepts in adjacent docs are not sufficient until registration/verification/routing owners expose them as guard-ready contracts; if owner docs lag, FileSafe records the seam as a `/verification/routing` or `spec-integrity` failure instead of accepting broad claims from `Orchestrator_Page.md`, runtime-artifact schemas, or command catalog references.

An advertised missing section in `Orchestrator_Page.md` is a `spec-integrity` failure, not merely a content gap, when FileSafe must rely on that owner claim for guard-visible routing or verification.

`Decision_Policy.md` (`Decision_Policy`) remains the authority for who can acknowledge concerns, revoke promotions, confirm corroboration outcomes, or own blocked states under the overseer model; FileSafe consumes that authority before allowing guard recovery or promotion-related actions.

Shell/view restore fields such as `active_subview`, compare target, widget configuration, panel docking state, split ratios, and per-project restore state are shell-state inputs layered under canonical routing; FileSafe may audit them only when they change mutation prompting, recovery, or guard-visible destination state.

Execution/runtime transport remains a separate seam with explicit request/response/error ownership before spawn. FileSafe may block terminal-first, Unix-native, single-snippet, and `/browser-runner` flows that depend on direct `/bin/sh`, Unix signals, VTE/TTY, `/input/cursor/selection`, IME, platform-specific `/reveal`, `/compile`, runtime `/auth` or `/polling`, asset serving, persistence, remote `/bootstrap`, packaging/startup, or macOS/Linux/Windows portability assumptions when those paths would bypass canonical scope, recovery, or event logging.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Decision_Policy.md

## Executive Summary

FileSafe is the canonical guardrail layer that blocks destructive commands before execution, constrains write scope, filters sensitive file access, validates compiled prompt content, and records guard outcomes in the canonical event stream.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

Prompt/context compilation is adjacent but separately owned. `Plans/Prompt_Pipeline.md` owns run/work-package/node/attempt-scoped context selection, delta compilation, cache heuristics, skill bundling, and compaction behavior. FileSafe consumes the compiled prompt, structured attachments, and run/node/attempt identity as safety inputs; it does not own those rewrite-era algorithms or classify guard policy by legacy execution hierarchy.

Doc-change mutation surfaces are narrowed to the shared `Plans/Contracts_V0.md` payload contract plus FileSafe guard outcomes; other docs may consume those records but must not mint a competing doc-change authority.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Architecture_Invariants.md

### Part A -- FileSafe


1. **FileSafe: Command blocklist** -- Blocks destructive CLI commands before they run.
2. **FileSafe: Write scope** -- Restricts writes to the canonical allowed-file scope for the execution.
3. **FileSafe: Security filter** -- Blocks access to sensitive files and secrets.
4. **Compiled prompt checking** -- Scans the fully assembled prompt before provider dispatch.
5. **Verification and override integration** -- Allows only explicitly authorized override paths and records them canonically.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Tools.md, ContractName:Plans/Run_Modes.md

### Part B -- Compiled-context safety boundary

- FileSafe checks the fully compiled prompt **after** Prompt Pipeline assembly and **before** provider dispatch.
- FileSafe validates structured attachments, forwarded document selections, and file references against security and write-scope policy.
- FileSafe emits structured allow/block outcomes for these checks into seglog.
- Prompt/free-text command and path extraction is advisory defense-in-depth only; free-text extraction is advisory, not authoritative. Layer-1 enforcement is the structured tool/command invocation, normalized command identity, resolved path scope, and security-filter decision. A free-text extraction hit may block, warn, or ask for clarification, but a free-text extraction miss never authorizes command execution or file mutation.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md

### P0 fail-closed security resolution (2026-07-07)

This section is the active FileSafe security decision for FABLE `fable-20260706-p0-filesafe-fail-open-and-allowlist-security`. Earlier examples that appear to disable guards, match approved commands by prefix, treat empty allowlists as warn-only, or make `PUPPET_MASTER_ALLOW_DESTRUCTIVE=1` sufficient authority are retired source-lineage only unless this section explicitly restates them as live behavior.

Canonical requirements:
- FileSafe, BashGuard, FileGuard, and SecurityFilter initialization failures fail closed. The affected startup/runtime path blocks guarded command execution, file mutation, and sensitive-file access until the diagnostic is resolved.
- Outside a YOLO run using accepted No guards (§10a), disabled guard states require explicit, authenticated, auditable operator configuration that narrows or intentionally suspends one named guard for a scoped run/project/worktree duration. Initialization failure must never create a disabled guard.
- Approved command matching is exact after normalization. Normalization trims leading/trailing whitespace, collapses internal ASCII whitespace runs to one space, preserves token order and shell metacharacters, and does not split or concatenate authorization across command segments.
- With guards active, classify destructive matches before using saved approvals. Each destructive match needs its own current scoped grant or exact F2-213 evidence. Command identity is the whole normalized segment that would be dispatched after policy expansion and before spawn. For multi-line or chained invocations using newline, `&&`, `;`, `||`, or `|`, each dispatch segment is normalized and checked independently; the invocation is allowed only if every segment is independently allowed and none is blocked. An approval for `git status` does not approve `git status && rm -rf /`.
- Prefix, substring, `starts_with`, shell-fragment, fuzzy, prompt-expanded, and concatenated-command approval are forbidden. Mismatches emit `filesafe.command_denied` with `denial_code = approved_command_identity_mismatch`.
- Missing or empty command/path allowlists fail closed whenever the corresponding guard is enabled. `strict_mode=false` can soften non-authoritative advisory reporting only after a safe enforcement baseline is present; it cannot permit writes, reads, or commands when the authoritative allowlist, baseline, root, or guard input is absent.
- PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 remains request-only. F2-207/F2-213 require authenticated operator realm/identity/reason/scope/expiry, real Project/run/worktree or explicit app thread/run/Computer/Host/Environment/recorded-root binding. Project overrides retain their historical security event/receipt contract and exact payloads; application overrides require a durable scope-bound owner receipt. App filesafe.* EventRecords have no registered edition and stay missing_event_registration/non-emitting pending separate Event Authority admission. Missing durable receipt custody fails closed. Exact PS-146 Y1 and PS-147 grant-created-resource actions use structured authenticated exception evidence, never a bare environment variable or broad command allow.
- Prompt/free-text command or path extraction is never the sole enforcement boundary. Structured tool arguments, final command segments, and resolved path scopes remain mandatory checks.
- Source-lineage snippets that preserve old fail-open, prefix-match, or disabled-fallback examples must be explicitly fenced as retired/noncanonical and must include a copy-prevention note saying they are not implementation guidance.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Tools.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Architecture_Invariants.md

---

## Table of Contents

**Part A -- FileSafe**  
1. Architecture Overview - 2. Implementation Details (guards) - 3. Integration with Platform Runner - 4. Pattern File - 5. Configuration - 6. Event Logging - 7. Error Messages - 8. Testing - 9. Implementation Checklist - 10. Relationship to Other Plans - 10a. FileSafe and Assistant YOLO mode - 11. Additional FileSafe Features (Write scope, Security filter, Prompt checking, Verification gates) - 12. Gaps and Potential Issues - 13. Enhancements

**Part B -- Historical note on moved context-compilation canon**  
14. Historical note on moved context-compilation canon

**Integration & References**  
15. System Integration Analysis - 16. References - **17. Implementation Order and Dependencies**

---

## 1. Architecture Overview

### 1.1 Three-Layer Defense

| Layer | Type | When It Fires | Reliability |
|-------|------|---------------|-------------|
| **Pre-execution guard** | Rust module | Before every Bash/command call | Deterministic (regex match) |
| **Agent prompt rules** | Behavioral guidance | When agent reads instructions | Probabilistic (model compliance) |
| **Post-execution audit** | Event log check | After command execution | Deterministic but reactive |

**Layer 1 is the fix.** It blocks destructive commands before they execute, regardless of what the model decides to do.

### 1.1A Runtime and GUI configuration boundary

FileSafe GUI configuration recomputes predicted requested/effective state for effective-runtime interactions when the user changes provider/account/model/threshold/effort settings, preserving the `/account/model/threshold/effort` context instead of showing stale state.

Configuration rendering keeps `inherit/override`, `requested/effective`, and provider `honored/skipped/clamped` states visually distinct; `/override`, `/effective`, and `/skipped/clamped` labels must not be collapsed into one toggle state.

Runtime snapshots may include `/model/auth/account` credentials, but FileSafe also records non-provider operational identities when write-scope, prompt-safety, or recovery behavior depends on the account, instruction bundle, runtime binding, lane, or policy layer that sits beside those credentials.

Model and provider enforcement is lane-aware: e.g., a Security Lane may require a specific model from `Plans/Models_System.md` (`/Models_System.md`) before FileSafe allows execution.

Identity normalization for `provider_account_id` is cross-doc; FileSafe consumes the shared identity contract instead of minting local provider/account IDs for guard logs or runtime snapshots.

Execution correlation must not drift back to tier-era labels: `tier_id` is human-readable grouping metadata only, and treating it as a canonical execution key is surface-drift.

Worktree strategy is resolved by `Plans/WorktreeGitImprovement.md`: source labels such as `chain-wizard-flexibility` / `chain-wizard-flexibility.md`, explicit `no-worktrees`, and per-subtask worktrees cannot override FileSafe's guard-visible isolation contract.

FileSafe write scope is multi-node and role-specific: sharded node scopes under `puppet-master/project/plan_graph/` and `/project/plan_graph/` map by `/Task/Subtask/Iteration`, active node/work package, and allowed-file metadata rather than one monolithic `puppet-master` plan file.

Agent-Config shell ownership remains in `Plans/FinalGUISpec.md`, but FileSafe configuration must carry the fuller `/account/instruction/runtime` contract when write-scope or prompt-safety decisions depend on account, instruction bundle, or runtime binding.

provider-specific divergence requires an explicit `Manual Override` toggle before FileSafe allows behavior that departs from the shared state model. provider-specific GUI wording/flows are reconciliation cleanup against the now-frozen account/runtime model, not a reason to fork FileSafe policy.

### 1.2 Integration Point


The guarded path checks each final normalized dispatch segment in `BaseRunner::execute_command()` in `puppet-master-rs/src/platforms/runner.rs`:

ContractRef: CodePath:puppet-master-rs/src/platforms/runner.rs#BaseRunner::execute_command

```rust
// Before spawning the process (line ~266)
// full_command_string is one actual normalized segment from the expanded invocation.
if let Err(e) = self.bash_guard.check_command(&full_command_string, Some(request)) {
    return Err(anyhow!("Destructive command blocked: {}", e));
}
```

---

## 2. Implementation Details


### 2.0 Initialization Flow

**Complete initialization sequence:**

1. **At application startup:**
   - load `GuiConfig` (or defaults)
   - extract `FileSafeConfig`
   - validate fail-closed guard prerequisites and store the validated config in app state

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Architecture_Invariants.md

2. **When orchestrator starts:**
   - build runtime config from the validated GUI config
   - resolve FileSafe guard inputs and canonical roots
   - pass the resulting FileSafe config into runner construction

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/storage-plan.md

3. **When `BaseRunner` is created:**
   - initialize `BashGuard` with canonical destructive-pattern sources
   - initialize `FileGuard` with an empty allowed-file set until request scope is known
   - initialize `SecurityFilter` with canonical sensitive-path rules
   - store guards as shared runtime objects only after initialization succeeds

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md

4. **Per `ExecutionRequest`:**
   - bind the request's canonical allowed-file scope
   - resolve the canonical root and path mode needed for scope/security checks
   - run FileSafe checks before provider process spawn or tool dispatch
   - emit structured allow/block outcomes to the canonical event stream

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Tools.md, ContractName:Plans/Runtime_Artifacts_Panel.md

**Fail-closed error handling:**
- if a guard cannot initialize, PM surfaces a structured startup/runtime error and blocks the affected execution path rather than creating a disabled guard
- if a configured external pattern source is unreadable, PM may continue only with a bundled canonical baseline or, when the bundled file cannot be loaded, the approved embedded fallback baseline (§4.1); if no trustworthy baseline exists, destructive-command execution remains blocked
- if canonical-root or scope resolution fails for a request, that request fails closed rather than guessing a case mode or write scope
- invalid config may normalize only to a stricter safe default; it MUST NOT silently widen authority

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Decision_Policy.md, ContractName:Plans/Permissions_System.md

### 2.1 Module Structure

Create the FileSafe module under `crates/puppet-master-core/src/filesafe/`.

```
crates/puppet-master-core/src/filesafe/
├── mod.rs        # Module declaration + re-exports
├── types.rs      # Shared FileSafe data types
├── scope.rs      # Scope and canonical-path enforcement
├── bash_guard.rs # Command-pattern guard logic
├── snapshot.rs   # Snapshot and optimistic-concurrency helpers
└── validator.rs  # Shared validation helpers
```

**Pattern File Location:**
- **Bundled:** packaged FileSafe baseline patterns (source-controlled)
- **Runtime:** Bundled with binary or located relative to executable
- **Project-specific:** `.puppet-master/destructive-commands.local.txt` (optional additive extension; never replaces the mandatory baseline)
- **Pattern admission:** Bundled/embedded protection remains mandatory. Resolve selected pattern-source configuration through Settings; additive Computer patterns and Project local additions retain their distinct origins. A custom source never removes required sensitive/mandatory protection. F2-213 supersedes two-source loader examples that omit Computer; no trustworthy baseline means fail closed.

**Module Declaration (`crates/puppet-master-core/src/filesafe/mod.rs`):**
```rust
//! FileSafe — guards for preventing destructive operations
//!
//! This module provides guards that block destructive commands, file writes,
//! and sensitive file access before execution.

pub mod bash_guard;
pub mod scope;
pub mod snapshot;
pub mod types;
pub mod validator;

pub use bash_guard::{BashGuard, GuardError};
```

### 2.2 Core Types

```rust
// crates/puppet-master-core/src/filesafe/bash_guard.rs

use regex::Regex;
use std::path::PathBuf;
use anyhow::{Result, Context};

// DRY:DATA:BashGuard — FileSafe command blocklist: blocks destructive CLI commands
/// FileSafe command blocklist: blocks destructive CLI commands
pub struct BashGuard {
    patterns: Vec<Regex>,
    enabled: bool,
    approved_commands: Vec<String>,  // Whitelist from settings (Assistant chat approvals)
    destructive_override: Option<DestructiveOverrideGrant>,
}

pub struct DestructiveOverrideGrant {
    auth_realm: String,
    operator_identity: String,
    reason: String,
    scope: DestructiveOverrideScope,
    expires_at: DateTime<Utc>,
    receipt_id: String,
}

// Contract illustration only; versioned wire schemas are owned through F2-213 / Permissions.
pub enum DestructiveOverrideScope {
    Project {
        project_id: String,
        run_id: Option<String>,
        worktree_id: Option<String>,
    },
    Application {
        thread_id: String,
        run_id: String,
        server_id: String,
        execution_host_id: String,
        execution_environment_id: String,
        recorded_roots: Vec<PathBuf>,
    },
}
// Application serializes an explicit application discriminator and project_id=null.
// Both variants still require operator/reason/expiry/security event and receipt.

#[derive(Debug, Clone)]
pub enum GuardError {
    GuardInitFailed {
        guard_type: String,
        diagnostic_code: String,
        reason: String,
    },
    DestructiveCommand {
        command: String,
        pattern: String,
    },
    CommandDenied {
        command_preview: String,
        // The whole scrubbed rejected segment; logs derive the bounded preview and the
        // normalized command identity from it, never from the preview.
        rejected_segment: String,
        denial_code: String,
    },
    FileNotInPlan {
        file: PathBuf,
    },
    PathDenied {
        file: PathBuf,
        denial_code: String,
    },
    SensitiveFileAccess {
        file: PathBuf,
        pattern: String,
    },
    ParseError {
        message: String,
    },
}

impl GuardError {
    // The whole rejected segment a command denial carries (F2-041/F2-107); empty for other errors.
    pub fn rejected_segment(&self) -> &str {
        match self {
            GuardError::DestructiveCommand { command, .. } => command,
            GuardError::CommandDenied { rejected_segment, .. } => rejected_segment,
            _ => "",
        }
    }
    pub fn rejected_segment_or<'a>(&'a self, fallback: &'a str) -> &'a str {
        let segment = self.rejected_segment();
        if segment.is_empty() { fallback } else { segment }
    }
}

impl BashGuard {
    // DRY:FN:new — Create a new guard instance
    /// Create a new guard instance
    ///
    /// # Arguments
    ///
    /// * `config_path` - Optional path to additive custom/project patterns file. Always merged on top of the mandatory baseline; never replaces it.
    ///
    /// # Pattern File Resolution (additive over mandatory baseline)
    ///
    /// 1. Load mandatory bundled baseline: `puppet-master-rs/config/destructive-commands.txt` (relative to binary/exe),
    ///    or the approved embedded fallback baseline (§4.1, emitting `filesafe.policy_degraded`) if the bundled file is unavailable
    /// 2. If no trustworthy baseline exists: return initialization error (fail closed)
    /// 3. Append additive custom/project patterns to the admitted baseline vector (`config_path` if provided, else
    ///    `.puppet-master/destructive-commands.local.txt` when present); a project or custom file never replaces the baseline
    pub fn new(config_path: Option<PathBuf>) -> Result<Self> {
        // 1. Resolve destructive override request into an authenticated, scoped grant.
        // PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is a request signal only; it is never sufficient authority.
        let destructive_override = resolve_authenticated_destructive_override()?;
        
        // 2. Resolve mandatory bundled baseline and optional additive project/custom file
        let bundled_path = Self::find_bundled_patterns_file()?;
        let additive_path = config_path.or_else(|| {
            let local_path = PathBuf::from(".puppet-master/destructive-commands.local.txt");
            if local_path.exists() {
                Some(local_path)
            } else {
                None
            }
        });
        
        // 3. Admit a trusted, non-empty baseline first (the bundled file, else the approved embedded
        //    fallback, else fail closed), then append optional local additions to it
        let bundled = if bundled_path.exists() {
            match load_patterns(&bundled_path) {
                Ok(loaded) if !loaded.is_empty() => Some(loaded),
                Ok(_) => {
                    warn!("Bundled pattern file {} holds no patterns; it is not a usable baseline", bundled_path.display());
                    None
                }
                Err(e) => {
                    warn!("Bundled pattern file {} cannot be loaded: {}", bundled_path.display(), e);
                    None
                }
            }
        } else {
            None
        };
        let mut patterns = match bundled {
            Some(baseline) => baseline,
            None => match Self::load_embedded_fallback_baseline()? {
                // §4.1: emit filesafe.policy_degraded (authoritative_enforcement_intact = true)
                Some(fallback) if !fallback.is_empty() => fallback,
                _ => {
                    return Err(anyhow!(
                        "No trustworthy destructive-command baseline (bundled file {}). Fail closed until one is available.",
                        bundled_path.display()
                    ));
                }
            },
        };
        // Optional project/custom additions only extend the admitted baseline; a missing or unreadable
        // optional file never disables or replaces it (§2.4/§12.6)
        if let Some(ref extra) = additive_path {
            if extra.exists() {
                match load_patterns(extra) {
                    Ok(local_patterns) => patterns.extend(local_patterns),
                    Err(e) => warn!("Ignoring unreadable optional custom patterns; keeping the baseline: {}", e),
                }
            }
        }
        
        // 4. Check config file for bash_guard setting (if config available)
        // This will be wired when config system is integrated
        let enabled = true; // Default: enabled
        
        Ok(Self {
            patterns,
            enabled,
            approved_commands: Vec::new(),  // Populated from FileSafeConfig
            destructive_override,
        })
    }
    
    // DRY:FN:find_bundled_patterns_file — Locate bundled pattern file
    /// Find the bundled destructive-commands.txt file
    ///
    /// Searches in order:
    /// 1. `puppet-master-rs/config/destructive-commands.txt` (dev/build)
    /// 2. `../config/destructive-commands.txt` (relative to binary)
    /// 3. `config/destructive-commands.txt` (relative to binary)
    fn find_bundled_patterns_file() -> Result<PathBuf> {
        // Try multiple locations
        let candidates = vec![
            PathBuf::from("puppet-master-rs/config/destructive-commands.txt"),
            PathBuf::from("../config/destructive-commands.txt"),
            PathBuf::from("config/destructive-commands.txt"),
            // For installed binary, try relative to executable
            std::env::current_exe()
                .ok()
                .and_then(|exe| exe.parent().map(|p| p.join("config/destructive-commands.txt"))),
        ];
        
        for candidate in candidates.into_iter().flatten() {
            if candidate.exists() {
                return Ok(candidate);
            }
        }
        
        // Return a path even if not found (caller will handle missing file)
        Ok(PathBuf::from("config/destructive-commands.txt"))
    }
    
    // DRY:FN:explicit_config_off — Create an explicitly configured-off guard instance
    /// Create an explicitly configured-off guard instance only from an authenticated operator grant.
    /// This is never used for initialization failure.
    pub fn explicit_config_off(grant: DestructiveOverrideGrant) -> Self {
        Self {
            patterns: Vec::new(),
            enabled: false,
            approved_commands: Vec::new(),
            destructive_override: Some(grant),
        }
    }
    
    // The caller applies this guard only when it is active for the run.
    // Each call has one actual normalized segment and the authority bound to
    // that segment, target and request. A saved command or gate tag carries none.
    pub fn check_command(&self, command: &str, request: Option<&ExecutionRequest>) -> Result<(), GuardError> {
        if !self.enabled {
            return self.require_current_override_receipt(command, request);
        }
        for pattern in &self.patterns {
            if pattern.is_match(command) {
                // Verify the current scoped operator grant or exact F2-213 action.
                // A saved approval cannot satisfy this check. Verify the current lease or build-created resource when applicable.
                // Missing or mismatched evidence yields the destructive-command denial.
                return self.require_current_override_receipt(command, request);
            }
        }
        // After destructive classification, consult saved approvals using exact commands_match only (F2-116).
        // A mismatch returns CommandDenied with denial_code "approved_command_identity_mismatch"; only the dispatch-time
        // caller records filesafe.command_denied (F2-041, CV-550). A prompt-stage caller logs a diagnostic only.
        if request.is_some_and(|r| r.consults_saved_approval()) {
            if self.approved_commands.iter().any(|approved| commands_match(approved, command)) {
                return Ok(());
            }
            let scrubbed = scrub_secrets(command);
            return Err(GuardError::CommandDenied {
                command_preview: scrubbed.chars().take(100).collect(),
                rejected_segment: scrubbed,
                denial_code: "approved_command_identity_mismatch".to_string(),
            });
        }
        Ok(())
    }
}

// DRY:HELPER:commands_match — Compare approved (allowlist) entry to actual command
/// Returns true if the approved pattern matches the command (normalized comparison).
/// Handles exact command-identity match after trim + whitespace collapse.
/// Prefix, substring, starts_with, shell-fragment, and chained-command expansion matching are forbidden.
fn commands_match(approved: &str, command: &str) -> bool {
    let norm = |s: &str| s.trim().split_whitespace().collect::<Vec<_>>().join(" ");
    let a = norm(approved);
    let c = norm(command);
    c == a
}
```

### 2.3 Pattern Loading


```rust
// FileSafe pattern-loading helper example

use regex::Regex;
use std::fs;
use std::path::Path;
use anyhow::{Context, Result};

// DRY:FN:load_patterns — Load destructive command patterns from file
/// Load destructive command patterns from file
///
/// # File Format
///
/// - One regex pattern per line
/// - Lines starting with `#` are comments (ignored)
/// - Empty lines are ignored
/// - Patterns are case-insensitive (automatically prefixed with `(?i)`)
/// - Patterns match against the full command string
///
/// # Examples
///
/// ```
/// # PHP / Laravel
/// artisan\s+migrate:(fresh|reset|refresh)
/// artisan\s+db:(wipe|seed\s+--force)
/// ```
///
/// # Errors
///
/// - Returns error if file cannot be read
/// - Returns error if any pattern is invalid regex
/// - Invalid patterns stop loading (fail-fast)
pub fn load_patterns(pattern_file: &Path) -> Result<Vec<Regex>> {
    let content = fs::read_to_string(pattern_file)
        .with_context(|| format!("Failed to read pattern file: {}", pattern_file.display()))?;
    
    let mut patterns = Vec::new();
    let mut line_number = 0;
    
    for line in content.lines() {
        line_number += 1;
        let line = line.trim();
        
        // Skip comments and empty lines
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        
        // Compile regex (case-insensitive)
        // Note: Some patterns may already include (?i), but adding it again is safe (no-op)
        let pattern = if line.starts_with("(?i)") {
            line.to_string()
        } else {
            format!("(?i){}", line)
        };
        
        match Regex::new(&pattern) {
            Ok(regex) => patterns.push(regex),
            Err(e) => {
                return Err(anyhow!(
                    "Invalid regex pattern at line {} in {}: {}\nPattern: {}",
                    line_number,
                    pattern_file.display(),
                    e,
                    line
                ));
            }
        }
    }
    
    if patterns.is_empty() {
        warn!("No patterns loaded from {}", pattern_file.display());
    } else {
        info!("Loaded {} patterns from {}", patterns.len(), pattern_file.display());
    }
    
    Ok(patterns)
}

// DRY:FN:load_patterns_with_merge — Load patterns from multiple files and merge
/// Load patterns from multiple files and merge them
///
/// # Arguments
///
/// * `default_file` - Default/bundled pattern file (required)
/// * `local_file` - Project-specific pattern file (optional)
///
/// # Behavior
///
/// - Loads default patterns first
/// - If local file exists, loads and appends local patterns
/// - Duplicate patterns are kept (no deduplication)
/// - Returns combined vector
pub fn load_patterns_with_merge(
    default_file: &Path,
    local_file: Option<&Path>,
) -> Result<Vec<Regex>> {
    let mut patterns = load_patterns(default_file)?;
    
    if let Some(local) = local_file {
        if local.exists() {
            let local_patterns = load_patterns(local)
                .context("Failed to load local patterns")?;
            patterns.extend(local_patterns);
            info!("Merged {} local patterns", local_patterns.len());
        }
    }
    
    Ok(patterns)
}
```

### 2.4 Configuration Integration


**Add to `puppet-master-rs/src/config/gui_config.rs`:**

Config keys remain `bash_guard` / `file_guard` for backward compatibility; GUI labels: "Command blocklist", "Write scope", "Security filter".

```rust
// Add to GuiConfig struct:
pub struct GuiConfig {
    // ... existing fields ...
    pub filesafe: FileSafeConfig,
}

// New FileSafeConfig (internal keys: bash_guard, file_guard; GUI labels: Command blocklist, Write scope)
#[derive(Debug, Clone, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct FileSafeConfig {
    pub bash_guard: BashGuardConfig,
    pub file_guard: FileGuardConfig,
    pub security_filter: SecurityFilterConfig,
    #[serde(default)]
    pub approved_commands: Vec<String>,  // Whitelist: commands from Assistant chat approved by user
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BashGuardConfig {
    #[serde(default = "default_true")]
    pub enabled: bool,
    #[serde(default)]
    pub destructive_override_requested: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub destructive_override_receipt_ref: Option<String>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub custom_patterns_path: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FileGuardConfig {
    #[serde(default = "default_true")]
    pub enabled: bool,
    #[serde(default)]
    pub strict_mode: bool,  // false softens advisory reporting only; missing allowlist still blocks
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SecurityFilterConfig {
    #[serde(default = "default_true")]
    pub enabled: bool,
}

fn default_true() -> bool {
    true
}

impl Default for BashGuardConfig {
    fn default() -> Self {
        Self {
            enabled: true,
            destructive_override_requested: false,
            destructive_override_receipt_ref: None,
            custom_patterns_path: None,
        }
    }
}

impl Default for FileGuardConfig {
    fn default() -> Self {
        Self {
            enabled: true,
            strict_mode: true,  // Default: block, not warn
        }
    }
}

impl Default for SecurityFilterConfig {
    fn default() -> Self {
        Self {
            enabled: true,
        }
    }
}
```

**Wire to Orchestrator Config (`PuppetMasterConfig`):**

The orchestrator reads from `PuppetMasterConfig` (YAML), not `GuiConfig`. Follow Option B pattern from `Plans/WorktreeGitImprovement.md` §5.2 (Chosen approach: Option B -- Build run config from GUI):

1. Add `FileSafeConfig` to `PuppetMasterConfig` type (in `src/types/config.rs`)
2. When orchestrator starts, build run config from `GuiConfig::filesafe` → `PuppetMasterConfig::filesafe`
3. Pass FileSafe config to `BaseRunner::new()` via orchestrator context

ContractRef: CodePath:puppet-master-rs/src/config/gui_config.rs, CodePath:puppet-master-rs/src/types/config.rs

**Compatibility/effective snapshot illustration (`puppet-master.yaml`):** F2-134/141/213 now resolve immutable run config through the Settings owner and its sole level writers. The example fields are not a live single-file authority or permission to persist ordinary values outside their level.
Keys: `bashGuard` (Command blocklist), `fileGuard` (Write scope), `securityFilter`, `approvedCommands`.

ContractRef: ConfigKey:filesafe.bashGuard.enabled, ConfigKey:filesafe.bashGuard.allowDestructive, ConfigKey:filesafe.bashGuard.customPatternsPath, ConfigKey:filesafe.fileGuard.enabled, ConfigKey:filesafe.fileGuard.strictMode, ConfigKey:filesafe.securityFilter.enabled, ConfigKey:filesafe.approvedCommands

```yaml
filesafe:
  bashGuard:    # Command blocklist
    enabled: true
    allowDestructive: false
    customPatternsPath: ".puppet-master/destructive-commands.local.txt"  # Optional (additive-only; see AutoDecision below)
  fileGuard:    # Write scope
    enabled: true
    strictMode: true
  securityFilter:
    enabled: true
  approvedCommands: []   # Commands approved from Assistant chat; user can add/remove in settings
```

AutoDecision: `filesafe.bashGuard.customPatternsPath` is additive-only. If unset or the file is missing/unreadable, ignore it and proceed with bundled patterns (do not disable FileSafe). (ContractRef: PolicyRule:Plans/Decision_Policy.md§2)

---

## 3. Integration with Platform Runner

### 3.1 Modify BaseRunner

Update `puppet-master-rs/src/platforms/runner.rs`:

```rust
use crate::filesafe::BashGuard;

pub struct BaseRunner {
    // ... existing fields ...
    bash_guard: Arc<BashGuard>,
}

impl BaseRunner {
    pub fn new(command: String, platform: Platform) -> Result<Self> {
        // ... existing initialization ...
        
        // Initialize FileSafe guards
        // Mandatory bundled/fallback baseline always loads first; project-specific file appends additively
        let local_patterns_file = std::env::current_dir()
            .ok()
            .and_then(|cwd| {
                let local = cwd.join(".puppet-master/destructive-commands.local.txt");
                if local.exists() {
                    Some(local)
                } else {
                    None
                }
            });
        
        let bash_guard = Arc::new(
            BashGuard::new(local_patterns_file)
                .map_err(|e| StartupDiagnostic::filesafe_guard_init_failed("bash_guard", e))?
        );
        
        // Initialize write scope (needs plan metadata, will be populated per-request)
        let file_guard = Arc::new(FileGuard::new(HashSet::new(), true));
        
        // Initialize security filter
        let security_filter = Arc::new(
            SecurityFilter::new()
                .map_err(|e| StartupDiagnostic::filesafe_guard_init_failed("security_filter", e))?
        );
        
        Ok(Self {
            // ... existing fields ...
            bash_guard,
        })
    }
    
    pub async fn execute_command(
        &self,
        request: &ExecutionRequest,
        args: Vec<String>,
        stdin_input: Option<String>,
    ) -> Result<ExecutionResult> {
        // ... existing checks ...
        
        // Branch on guard choice (§10a): on the guarded path, check each actual normalized
        // segment of the expanded structured invocation; accepted No guards skips this filter
        // while keeping path resolution, jail containment, pre-write safe points, permissions, and audit.
        if !request.has_accepted_no_guards() {
            for command in command_segments {
                if let Err(e) = self.bash_guard.check_command(command, Some(request)) {
                    self.log_blocked_command(e.rejected_segment_or(command), &e).await;
                    return Err(anyhow!("Destructive command blocked: {}", e));
                }
            }
        }

        // ... continue with existing spawn logic ...
    }
}
```

### 3.2 Platform Runner Integration Example

**Complete Integration Flow (Cursor Example):**

The helpers below illustrate the integration order. Before loading any context-file bytes, apply the path and read checks in §11.3 at the actual read boundary. Supply the admitted attachments to prompt compilation.

```rust
// Platform-runner path, before building CLI args (§10a for accepted No guards):
async fn execute(&self, request: &ExecutionRequest) -> Result<ExecutionResult> {
    // 1. Admit context reads at the §11.3 read boundary, then compile the prompt.
    let mut effective_request = request.clone();
    // append_prompt_attachments admits each read at the §11.3 read boundary before opening
    // the file: one SensitiveReadApproval per sensitive interview read (F2-129), consumed once
    // there. It binds each approved sensitive read to immutable bytes or a reference to an
    // immutable copy (never passing the live original path to the adapter); any later read of
    // the original needs a fresh approval. In accepted No guards (§10a) it skips only the
    // sensitivity filter during admission. Refusal stops compilation and provider send.
    effective_request.prompt =
        append_prompt_attachments(request, &self.base.security_filter, "").await?;
    // Read attachments are consumed at admission: the provider-facing request carries only the
    // compiled prompt (approved immutable bytes or immutable snapshot references), never the
    // original context paths. Dispatch write checks run on actual mutation targets only.
    consume_read_attachments(&mut effective_request);
    // 2. Check the compiled prompt before building args, with current request evidence when guards
    // are active (skipped only for an accepted No guards YOLO run under §10a; interviews are outside
    // YOLO). Prompt text and a verification tag alone cannot authorize a match; §11.4 governs any
    // override. Recheck the actual action at dispatch.
    if !request.has_accepted_no_guards() {
        if let Err(e) = self.base.bash_guard.check_prompt(&effective_request.prompt, Some(request)) {
            // Prompt-stage refusal is a diagnostic only: warn with the bounded, scrubbed rejected
            // segment from `e`, never the whole prompt. It emits no filesafe.command_denied; the
            // dispatch-time check_command recheck is that event's only producer (CV-550).
            warn!("Prompt-stage refusal (diagnostic): {} [identity {}]",
                bounded_scrubbed_preview(&e), normalized_segment_identity(&e));
            return Err(anyhow!("Destructive command in prompt blocked: {}", e));
        }
    }

    // 3. Build CLI args after context admission and compiled-prompt checks.
    let args = self.build_args(&effective_request);
    
    // 5. Continue with execution via BaseRunner
    // (BaseRunner will check command string again before spawning)
    // The compiled prompt travels in the platform inputs. Keep the original request for write-path inference.
    self.base.execute_command(request, args, stdin_input).await
}
```

**Key Points:**
- Check **compiled prompt** (after `append_prompt_attachments()`)
- Check each **context file** at the actual read boundary before its bytes enter compilation (§11.3); accepted No guards skips only the security filter (§10a)
- Check **before** building CLI args (early failure)
- Use the operation tag (`PUPPET_MASTER_OPERATION_TYPE`) for classification only. Section 11.4 governs destructive-command overrides, and section 11.3 governs interview reads.
- Log all blocked operations to event log: prompt-stage refusals as diagnostics only, dispatch-time `check_command` denials as `filesafe.command_denied` (CV-550)

### 3.3 BaseRunner Integration
`BaseRunner::execute_command()` performs FileSafe validation after request expansion but before spawn. FileSafe-managed path checks are fail-closed: candidate paths are resolved relative to `working_directory`, canonicalized, and denied if canonicalization fails. Worktree symlink scope, including OC-FILE-201/202, uses the same case-fold comparison posture as permission path matching.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/WorktreeGitImprovement.md

```rust
let candidate_path = if file_path.is_absolute() {
    file_path.clone()
} else {
    request.working_directory.join(&file_path)
};

// §11.1.1 create-aware resolution: an existing path canonicalizes with realpath(); a create
// target ("create src/auth.rs") canonicalizes its nearest existing parent and appends exactly one
// normalized final segment. A missing parent or ambiguous symlink/case behavior fails closed,
// never the unresolved path, and the target is rechecked immediately before mutation.
let normalized_path = resolve_mutation_target(&candidate_path)
    .map_err(|e| anyhow!(
        "File write blocked: canonical path required for FileSafe scope checks ({}): {}",
        candidate_path.display(),
        e
    ))?;

// Path resolution, jail containment, pre-write safe points, independent permissions, and audit run on both paths.
self.enforce_jail_containment(&normalized_path, &request.working_directory)?;
self.prepare_pre_write_safe_point(&normalized_path, request).await?;

if !request.has_accepted_no_guards() {
    self.file_guard
        .check_file_write(&normalized_path, &request.working_directory, &allowed_files)?;
    self.security_filter.check_file_access(&normalized_path)?;
}
```

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Executor_Protocol.md

The fallback pattern `canonicalize().unwrap_or_else(|_| resolved_path)` is prohibited in FileSafe-managed write-scope code paths. If PM cannot compute the canonical real path, it denies access instead of comparing against a symlink alias or unresolved relative path.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/WorktreeGitImprovement.md
### 3.4 Multi-Provider Support

The guard must work across all providers:

- **Cursor:** `agent -p "..."` -- check compiled prompt content
- **Codex:** `codex exec "..."` -- check compiled prompt content
- **Claude Code:** `claude -p "..."` -- check compiled prompt content
- **Gemini:** Gemini is a Direct API provider; check compiled prompt content via API request inspection.
- **GitHub Copilot:** `copilot -p "..."` -- check compiled prompt content (with `@path` tokens)
- **OpenCode (server-bridged):** enforce the guard inside Puppet Master before sending requests to the OpenCode server.

Provider metadata and projection notes:
- Non-JSON `codex exec` exposes `session id`, selected model `/provider/effort`, and a final `tokens used` summary; FileSafe may record those values as execution metadata but must not treat them as authorization by themselves.
- provider-specific proxy/plugin patterns may support session-stickiness and quota-aware selection, but `/plugin` projection remains subordinate to FileSafe's PM-owned command/path checks.
- `provider_usage_source_kind?` and `provider_signal_confidence?` may annotate provider-discovery evidence quality only as compatibility/evidence-signal aliases. They normalize to `source_class`, `source_confidence`, and `source_authority` before UsageRecord persistence, accounting, GUI display, rollups, or runtime-artifact projection, and they must not become FileSafe permission authority, accounting authority, live overlay policy, or full projection details in every runtime snapshot.

**Strategy:** 
1. Check **context files** at the actual read boundary (§11.3).
2. Check **compiled prompt** after context compilation at platform-runner level.
3. Check actual command segments at BaseRunner dispatch.
4. Check **write candidates** (write scope + security filter) at BaseRunner level.

This provides defense-in-depth: multiple checks at different stages of execution.

---

## 4. Pattern File

Create `puppet-master-rs/config/destructive-commands.txt`:

```
# Puppet Master Destructive Command Blocklist
# One regex pattern per line. Case-insensitive matching.


# Lines starting with # are comments. Empty lines ignored.

# === PHP / Laravel ===
artisan\s+migrate:(fresh|reset|refresh)
artisan\s+db:(wipe|seed\s+--force)

# === Ruby / Rails ===
(rails|rake)\s+db:(drop|reset|schema:load)
bundle\s+exec\s+rake\s+db:(drop|reset)

# === Python / Django ===
manage\.py\s+(flush|sqlflush)
django-admin\s+flush

# === Node.js / Prisma ===
prisma\s+migrate\s+reset
prisma\s+db\s+push\s+--force-reset
npx\s+prisma\s+migrate\s+reset

# === Node.js / Knex ===
knex\s+migrate:rollback\s+--all

# === Node.js / Sequelize ===
sequelize(-cli)?\s+db:drop
npx\s+sequelize(-cli)?\s+db:drop

# === Node.js / TypeORM ===
typeorm\s+schema:drop

# === Node.js / Drizzle ===
drizzle-kit\s+push\s+--force

# === Go ===
migrate\s+.*-database\s+.*drop

# === Rust / Diesel ===
diesel\s+database\s+reset
diesel\s+migration\s+revert\s+--all

# === Rust / SQLx ===
sqlx\s+database\s+drop

# === Elixir / Phoenix / Ecto ===
mix\s+ecto\.(drop|reset)
mix\s+ecto\.rollback\s+--all

# === Raw SQL via CLI clients ===


(mysql|psql|sqlite3)\s+.*DROP\s+(DATABASE|TABLE)
(mysql|psql|sqlite3)\s+.*TRUNCATE
mongosh?\s+.*DROP\s+(DATABASE|TABLE)

# === MongoDB shell ===
mongosh?\s+.*dropDatabase
mongosh?\s+.*\.drop\s*\(

# === Redis ===
redis-cli\s+FLUSH(ALL|DB)

# === Docker (volume destruction) ===
docker-compose\s+down\s+.*-v
docker\s+compose\s+down\s+.*-v
docker\s+volume\s+(rm|prune)
docker\s+system\s+prune.*--volumes

# === File system (database files) ===
rm\s+(-rf?\s+)?\S*\.sqlite3?\b
rm\s+(-rf?\s+)?\S*\.db\b
rm\s+(-rf?\s+)?/var/lib/(mysql|postgresql|mongodb)
```

### 4.1 Embedded Minimal Fallback Baseline

The embedded fallback baseline is a compiled-in emergency baseline used when the bundled pattern file cannot be loaded (custom/project-specific patterns remain additive on top of it and never replace the baseline). It is not a disabled guard state and it is not a weaker runtime mode. PM emits `filesafe.policy_degraded` with `degraded_component = destructive_pattern_source` and `authoritative_enforcement_intact = true` when this baseline is used. A bundled file that is present but holds no patterns, or fails to parse, counts as one that cannot be loaded.

Minimum fallback patterns:

```text
rm\s+-r?f\s+/
rm\s+-r?f\s+\.
rm\s+-r?f\s+\*
git\s+reset\s+--hard
git\s+clean\s+-f[dDxX]*
git\s+push\s+.*--force
(mysql|psql|sqlite3)\s+.*DROP\s+(DATABASE|TABLE|SCHEMA)
redis-cli\s+FLUSH(ALL|DB)
docker\s+(system|volume)\s+prune
docker\s+compose\s+down\s+.*-v
artisan\s+migrate:(fresh|reset|refresh)
artisan\s+db:(wipe|seed\s+--force)
(rails|rake)\s+db:(drop|reset|schema:load)
bundle\s+exec\s+rake\s+db:(drop|reset)
manage\.py\s+(flush|sqlflush)
django-admin\s+flush
prisma\s+migrate\s+reset
prisma\s+db\s+push\s+--force-reset
npx\s+prisma\s+migrate\s+reset
knex\s+migrate:rollback\s+--all
sequelize(-cli)?\s+db:drop
npx\s+sequelize(-cli)?\s+db:drop
typeorm\s+schema:drop
drizzle-kit\s+push\s+--force
migrate\s+.*-database\s+.*drop
diesel\s+database\s+reset
diesel\s+migration\s+revert\s+--all
sqlx\s+database\s+drop
mix\s+ecto\.(drop|reset)
mix\s+ecto\.rollback\s+--all
```

Amended 2026-12-02 (DL-2612): the embedded fallback carries every rule of the bundled list's framework database-reset sections (PHP / Laravel through Elixir / Phoenix / Ecto) unchanged, so a reset such as `migrate:fresh` or `django-admin flush` still needs a grant while the fallback is in use. The §8.1 reset regressions run against both baseline sources: the bundled file and this embedded fallback, each with and without a project addition.

If PM cannot load either the bundled baseline or this embedded fallback, BashGuard initialization fails closed and emits `filesafe.guard_init_failed`.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md, ContractName:Plans/Architecture_Invariants.md

---

## 5. Configuration Options

### 5.1 Environment Variable Override

`PUPPET_MASTER_ALLOW_DESTRUCTIVE=1` is an override request signal only. It cannot bypass FileSafe by itself. PM may consider the request only when it is paired with an authenticated operator authorization grant that names the auth realm, operator identity, reason, scoped project/run/worktree boundary, expiry, and emitted audit receipt.

```rust
// Check environment variable as a request signal only.
let destructive_override_requested = std::env::var("PUPPET_MASTER_ALLOW_DESTRUCTIVE")
    .map(|v| v == "1")
    .unwrap_or(false);

let destructive_override = if destructive_override_requested {
    resolve_authenticated_destructive_override_grant()?
} else {
    None
};
```

### 5.2 Config File Toggle

DL-259, D8 A (Jared 2026-10-31): onboarding presents one default-on FileSafe switch covering command blocklist, write scope, security filter and pre-write safe points. Settings retains the individual guards. Requested configuration cannot bypass a required guard or turn an initialization/baseline/safe-point failure into disabled success; the existing fail-closed requirements remain binding.



FileSafe keeps the existing single Protect files and commands switch and individual Advanced guard controls. Their own values use Settings admitted level transactions and resolved run config (F2-134/136/141/213), not a second puppet-master.yaml writer. Authenticated human relaxations remain explicit and auditable.

```yaml
filesafe:
  bashGuard:   # Command blocklist
    enabled: true  # Default: true
    allowDestructive: false  # Default: false
    customPatternsPath: ".puppet-master/destructive-commands.local.txt"  # Optional
  fileGuard:   # Write scope
    enabled: true
    strictMode: true
  securityFilter:
    enabled: true
  approvedCommands: []
```

### 5.3 Project-Specific Patterns

Allow projects to extend patterns via `.puppet-master/destructive-commands.local.txt`:

```rust
// Load default patterns
let mut patterns = load_patterns(&default_patterns_path)?;

// Load project-specific patterns if exists
if let Some(local_path) = &config.custom_patterns_path {
    if local_path.exists() {
        let local_patterns = load_patterns(local_path)?;
        patterns.extend(local_patterns);
    }
}
```

---

## 6. Event Logging
**Contract:** FileSafe emits a structured event for every block or approved override (command blocklist, write scope, security filter, or compiled-prompt safety check) into the canonical event stream.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

Authoritative logging path:
- FileSafe events are written to seglog as canonical `EventRecord` entries.
- No `filesafe-events.jsonl` file or other JSON mirror of FileSafe history is kept always-on; the file name is retired. FileSafe events live only in seglog. People read them with `pm tail`, `pm inspect`, `pm db dump` or the in-app record inspector, and `pm export` writes JSONL or JSON on request. Amended 2026-10-31 (DL-270): SP-339 retires the mirror.
- PM MUST NOT maintain a second authoritative FileSafe append log alongside seglog, and recovery logic MUST NOT prefer a FileSafe-only mirror over the canonical event stream.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Runtime_Artifacts_Panel.md

**FileSafeEvent payload (minimum canonical fields):**

```rust
pub struct FileSafeEvent {
    pub event_type: String,
    pub guard_type: String,
    pub decision: String,
    pub denial_code: Option<String>,
    pub pattern_matched: Option<String>,
    pub command_preview: Option<String>,
    pub path_preview: Option<String>,
    pub normalized_command_identity: Option<String>,
    pub filesafe_scope_ref: Option<String>,
    pub permission_snapshot_id: Option<String>,
    pub override_receipt_id: Option<String>,
    pub operator_identity_ref: Option<String>,
    pub auth_realm: Option<String>,
    pub override_reason: Option<String>,
    pub override_scope: Option<DestructiveOverrideScope>,
    pub override_expires_at: Option<DateTime<Utc>>,
    pub agent: Option<String>,
    pub timestamp: DateTime<Utc>,
    pub allowed: bool,
}
```

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md

FileSafe uses these stable `EventRecord.event_type` values for this security boundary:
- `filesafe.guard_init_failed`
- `filesafe.command_denied`
- `filesafe.path_denied`
- `filesafe.destructive_override_requested`
- `filesafe.destructive_override_granted`
- `filesafe.destructive_override_denied`
- `filesafe.policy_degraded` only for non-authoritative advisory degradation after fail-closed enforcement remains intact

`filesafe.policy_degraded` must not be emitted as a success-shaped substitute for missing baseline/allowlist enforcement. Missing or empty authoritative allowlists, missing destructive baselines, unresolved roots, and stale guard-visible inputs block through `filesafe.guard_init_failed`, `filesafe.command_denied`, or `filesafe.path_denied`.

ContractRef: EventType:filesafe.guard_init_failed, EventType:filesafe.command_denied, EventType:filesafe.path_denied, EventType:filesafe.destructive_override_requested, EventType:filesafe.destructive_override_granted, EventType:filesafe.destructive_override_denied, EventType:filesafe.policy_degraded, ContractName:Plans/Contracts_V0.md

Logging call semantics:
- guard blocks and approved overrides are emitted on the main execution path before the user-facing result is returned
- event-write failure MUST surface as a structured diagnostic; it is not silently ignored
- analytics, dashboards, and gate reports read FileSafe history from the canonical event stream or its derived projections

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Decision_Policy.md
## 7. Error Messages

User-friendly error messages:

```rust
match error {
    GuardError::DestructiveCommand { command, pattern } => {
        format!(
            "Blocked: destructive command detected ({})\n\
             Command: {}\n\
             Hint: request an authenticated, scoped destructive override with reason, \
             expiry, audit event, and receipt, or run the command manually outside Puppet Master.\n\
             See: config/destructive-commands.txt for the full blocklist.",
            pattern,
            command.chars().take(100).collect::<String>()
        )
    }
    GuardError::ParseError { message } => {
        format!("Blocked: cannot validate command ({})", message)
    }
}
```

---

## 8. Testing

### 8.1 Unit Tests

```rust
#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_blocks_migrate_fresh() {
        let guard = BashGuard::new(None).unwrap();
        let cmd = "php artisan migrate:fresh --seed";
        assert!(guard.check_command(cmd, None).is_err());
    }

    #[test]
    fn test_blocks_migrate_fresh_with_project_addition_and_no_grant() {
        // Project additions append to the admitted mandatory baseline and never replace it.
        let dir = tempfile::tempdir().unwrap();
        let local = dir.path().join("destructive-commands.local.txt");
        std::fs::write(&local, "custom_dangerous_script\\b\n").unwrap();
        let guard = BashGuard::new(Some(local)).unwrap();
        assert!(guard.check_command("php artisan migrate:fresh --seed", None).is_err());
        assert!(guard.check_command("custom_dangerous_script --now", None).is_err());
    }
    
    #[test]
    fn test_blocks_framework_resets_on_embedded_fallback_without_project_addition() {
        // Embedded fallback alone (§4.1): framework database resets still need a grant.
        let guard = BashGuard::new_with_embedded_fallback_for_test(None).unwrap();
        assert!(guard.check_command("php artisan migrate:fresh --seed", None).is_err());
        assert!(guard.check_command("django-admin flush", None).is_err());
        assert!(guard.check_command("php artisan migrate", None).is_ok());
    }

    #[test]
    fn test_blocks_migrate_fresh_on_embedded_fallback_with_project_addition() {
        // The same reset regression runs against the embedded fallback baseline (§4.1). The test-only
        // constructor admits the embedded fallback as if the bundled file could not be loaded.
        let dir = tempfile::tempdir().unwrap();
        let local = dir.path().join("destructive-commands.local.txt");
        std::fs::write(&local, "custom_dangerous_script\\b\n").unwrap();
        let guard = BashGuard::new_with_embedded_fallback_for_test(Some(local)).unwrap();
        assert!(guard.check_command("php artisan migrate:fresh --seed", None).is_err());
        assert!(guard.check_command("custom_dangerous_script --now", None).is_err());
    }

    #[test]
    fn test_allows_safe_migrate() {
        let guard = BashGuard::new(None).unwrap();
        let cmd = "php artisan migrate";
        assert!(guard.check_command(cmd, None).is_ok());
    }
    
    #[test]
    fn test_env_var_alone_does_not_override() {
        std::env::set_var("PUPPET_MASTER_ALLOW_DESTRUCTIVE", "1");
        let guard = BashGuard::new(None).unwrap();
        let cmd = "php artisan migrate:fresh";
        assert!(guard.check_command(cmd, None).is_err());
        std::env::remove_var("PUPPET_MASTER_ALLOW_DESTRUCTIVE");
    }
    
    #[test]
    fn test_allows_safe_commands() {
        let guard = BashGuard::new(None).unwrap();
        let safe_commands = vec![
            "php artisan migrate",
            "npm install",
            "cargo build",
            "git status",
            "ls -la",
        ];
        for cmd in safe_commands {
            assert!(guard.check_command(cmd, None).is_ok(), "Safe command blocked: {}", cmd);
        }
    }
    
    #[test]
    fn test_blocks_various_destructive_patterns() {
        let guard = BashGuard::new(None).unwrap();
        let destructive_commands = vec![
            "php artisan migrate:fresh",
            "rails db:drop",
            "django-admin flush",
            "prisma migrate reset",
            "diesel database reset",
            "mix ecto.drop",
        ];
        for cmd in destructive_commands {
            assert!(guard.check_command(cmd, None).is_err(), "Destructive command allowed: {}", cmd);
        }
    }
    
    #[test]
    fn test_prompt_extraction() {
        let guard = BashGuard::new(None).unwrap();
        let prompt = r#"
        Please run this command:
        ```bash
        php artisan migrate:fresh --seed
        ```
        "#;
        assert!(guard.check_prompt(prompt, None).is_err());
    }
    
    #[test]
    fn test_explicit_config_off_requires_current_override_receipt() {
        let grant = test_destructive_override_grant();
        let guard = BashGuard::explicit_config_off(grant);
        assert!(guard.check_command("php artisan migrate:fresh", None).is_ok());
    }
}
```

### 8.2 Integration Tests

Test with actual platform runners:

```rust
#[tokio::test]
async fn test_runner_blocks_destructive() {
    let runner = BaseRunner::new("php".to_string(), Platform::Cursor);
    let request = ExecutionRequest {
        prompt: "Run php artisan migrate:fresh".to_string(),
        // ...
    };
    
    let result = runner.execute(&request).await;
    assert!(result.is_err());
    assert!(result.unwrap_err().to_string().contains("Blocked"));
}
```

---

## 9. Implementation Checklist
This checklist tracks implementation work for the already-locked FileSafe canon. Checklist items must implement the owner rules in Sections 11.1.1-11.1.2a and MUST NOT reopen those rules as design questions.

Resolved fidelity blockers `LF-002` and `LF-005` are mutation-integrity obligations, not open checklist design items. The implementation checklist cross-references `#### 11.1.2a Optimistic concurrency for mutable rewrites` for the locked hard-error and post-staging verification behavior, and treats `/alias` wording only as retired legacy vocabulary for unresolved path aliases.

The `rewrite-conflict` presentation label maps to `error.concurrent_edit_conflict` and does not create a second FileSafe conflict taxonomy.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md

- [ ] **Create FileSafe module structure**
  - [ ] Create `crates/puppet-master-core/src/filesafe/mod.rs`
  - [ ] Create `crates/puppet-master-core/src/filesafe/types.rs`
  - [ ] Create `crates/puppet-master-core/src/filesafe/scope.rs`
  - [ ] Create `crates/puppet-master-core/src/filesafe/bash_guard.rs`
  - [ ] Create `crates/puppet-master-core/src/filesafe/snapshot.rs`
  - [ ] Create `crates/puppet-master-core/src/filesafe/validator.rs`
- [ ] **Port pattern file**
  - [ ] Copy destructive command patterns from OpenCode `backend/src/security/bash.ts`
  - [ ] Convert JS regex patterns to Rust `regex::Regex`
  - [ ] Port scope checking logic from OpenCode `backend/src/security/bash.ts`
  - [ ] For FileSafe security-pattern comparisons, the inspected OpenCode upstream dev checkout baseline is `9330bc5339b3ca82975f768200450d4c9aabcd35`; later OpenCode changes require an external-reference currentness refresh before changing FileSafe canon.
  - [ ] Adapt to PM project model and remote-mode path handling
- [ ] **Implement BashGuard**
  - [ ] Port `buildScopeRegex()` logic from OpenCode
  - [ ] Port `bashCommandBlocks` array from OpenCode
  - [ ] Port `fileEditBlocks` array from OpenCode
  - [ ] Implement `check_bash_command()` for shell execution
  - [ ] Implement `check_file_edit()` for edit operations
  - [ ] Add PM-specific safe zones and allowlisted temp patterns
- [ ] **Integrate with BaseRunner**
  - [ ] Add `filesafe: Arc<FileSafe>` field to `BaseRunner`
  - [ ] Initialize FileSafe in runner construction
  - [ ] Add guard checks in platform runners:
    - [ ] Validate context-file paths and authorize each actual read before consuming bytes (§11.3), including one SensitiveReadApproval for each sensitive interview read (F2-129).
    - [ ] Compile admitted attachments into the prompt view and validate the compiled output before provider send.
    - [ ] Apply §11.4 to any destructive match with guards active, requiring the scoped authenticated operator grant and current receipt or an exact F2-213 action.
  - [ ] Add guard checks in `BaseRunner::execute_command()` before spawn:
    - [ ] Build the command string and check destructive patterns
    - [ ] Extract file paths from the request
    - [ ] Implement the locked realpath-before-scope-check invariant from Section 11.1.1: resolve relative paths against `working_directory`, canonicalize with fail-closed behavior, compare scope/security rules against the canonical real path, and reject unresolved or non-canonical worktree aliases instead of falling back to unresolved paths
    - [ ] Implement the locked optimistic-concurrency and snapshot-integrity contract from Section 11.1.2a, including hard-error handling for `git add`, `git commit`, `git stash`, and `git checkout`, plus post-`git add` verification via `git status --porcelain`
  - [ ] Implement helper methods:
    - [ ] `FileSafe::check_command(context_files, prompt, command, working_directory)`
    - [ ] `FileSafe::check_edit(file_path, old_content, new_content, working_directory)`
    - [ ] Evaluate the current command-bound §11.4 verification override receipt alongside the operation tag.
  - [ ] Integrate with verification gates and plan-apply paths
  - [ ] Return clear, actionable guard errors to the caller

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/GitHub_Integration.md

- [ ] **Add configuration**
  - [ ] Add `filesafe.enabled` to settings
  - [ ] Add `filesafe.verification_gate_exemptions` for read-only verification tools. Use it as configuration input to §11.4 for the narrower verification baseline or test-fixture allowance.
  - [ ] Apply scope and admission checks to read-only verification tools. A blocked destructive verification command still requires the authenticated, scoped operator grant and current override receipt for that exact command, or an exact F2-213 action, under §11.4.
  - [ ] Consume declared Settings Computer/Project own guard values; filesafe.project_scope_overrides is compatibility input, not a new resolver
  - [ ] Carry exact Project or application working-root/Host/Environment identity under F2-213
- [ ] **Event logging**
  - [ ] Emit the applicable `filesafe.command_denied`, `filesafe.path_denied`, or `filesafe.guard_init_failed` event under its selected payload schema. A rendered blocked episode uses `blocked_reason_code = filesafe_blocked` and mints no eighth family.
  - [ ] Emit compatibility `filesafe.snapshot_created`, `filesafe.snapshot_conflict`, and `filesafe.snapshot_restore` events only when they map to the Contracts-owned `safe_point.created` / `safe_point.restored` payload contract, with stable snapshot/safe-point identifiers and conflict or restore outcome fields where applicable
  - [ ] Ensure logs distinguish dry-run validation from hard blocking

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/FileSafe.md

- [ ] **Testing**
  - [ ] Unit tests for destructive command detection
  - [ ] Unit tests for scope validation
  - [ ] Test scoped verification overrides, including refusal when the request has only the verification tag.
  - [ ] Unit tests for optimistic concurrency conflict detection
  - [ ] Unit tests for git snapshot error handling and post-stage verification
  - [ ] Integration tests with real shell commands
  - [ ] Integration tests for plan apply and rewrite paths
  - [ ] Remote-mode tests covering mounted project paths and canonicalization failures

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md
## 10. Relationship to Other Plans


### 10.1 Orchestrator Plan

The guarded path checks each final normalized dispatch segment in `BaseRunner::execute_command()` which is called by platform runners during orchestrator execution. No changes needed to orchestrator logic itself.

### 10.2 Interview Plan

The guard protects all agent-executed commands, including those run during interview phases. No interview-specific changes needed.

### 10.3 Worktree Plan

The guard applies to commands executed in worktrees. No worktree-specific changes needed.

### 10.4 MiscPlan

The guard complements cleanup policies by preventing destructive operations before they occur.

### 10.5 newfeatures (Hooks and FileSafe)

**Plans/newfeatures.md §9** (Hook system) defines a **user/plugin extension point**: events (e.g. PreToolUse), scripts that return continue/block/modify. Dangerous-command blocking is part of **FileSafe**: the Command blocklist and PreToolUse integration use the same blocklist and extension point. FileSafe is the **core pre-execution guard** in the runner; hooks can call into FileSafe (e.g. PreToolUse invokes FileSafe blocklist checks) or provide optional user-defined rules. Use one blocklist and one integration point; see newfeatures §17.4 "FileSafe first."

### 10.6 Tools.md (tool permissions and OpenCode alignment)

**Plans/Tools.md** defines the central tool registry and permission model (allow/deny/ask) and aligns with [OpenCode Permissions](https://opencode.ai/docs/permissions/). FileSafe and tool permissions are **complementary**: tool permission = "may the agent call this tool?"; FileSafe = "may this specific invocation proceed?" (e.g. bash allowed but command blocked). Tools.md §2.5 maps FileSafe to OpenCode-style granular rules: **command blocklist** ≈ bash deny patterns; **write scope** ≈ edit path allowlist; **security filter** ≈ read path deny (e.g. .env). Implement via a single **central policy engine**; see Tools.md §2.4 and §8.2.

---

## 10a. FileSafe and Assistant YOLO mode

**Context and authority:** Amended 2026-12-01 (DL-2612). Guarded YOLO (No pauses) means task-scoped ordinary automation under Permissions PS-146/148, including ordinary push/publication, not removal of every human/guard boundary. Exact PS-147 build grants authorize listed hands-off Project build operations and verified build-created cleanup. S15 loosening, durable Always, protected auth/secrets/trust/disclosure and ungranted risky effects retain their owner choices.

**FileSafe remains the same guard owner:** For guarded YOLO, resolve the one switch and individual guard settings through Settings; Computer On defeats Project Off. Show resolved active state and keep the Settings route easy to reach. No separate Assistant-only bypass, automatic per-chat switch, agent self-relaxation or environment-variable-only override follows from YOLO.

**Guarded execution:** Actual roots/command identity, sensitive exclusions, pre-write safe points, DAE and recovery holds remain enforced. Structured Y1/build-resource evidence can admit only its exact eligible operation through F2-213 after all other guards; it never removes blocklist patterns or permits an unowned target. A retained ask can stop headless work, with its exact reason and recovery action. The ordinary YOLO publication yes is not restored by FileSafe.

**No guards:** For a run using No guards, FileSafe allows all commands without asking or blocking, including destructive commands, access to sensitive files and writes outside the task’s write roots. Pre-write safe points for undo, receipts and logs stay on. Both YOLO choices use the same mandatory DAE strategy. An interview is outside YOLO. Each sensitive read in an interview still requires its own approval under CEN1. Settings › Permissions › Protected Files › File protection shows the effective state and links back to the mode picker.

---

## 11. Additional FileSafe Features

### 11.1 FileSafe: Write scope (CRITICAL)

dirty-layer freshness from grep/search acceleration does not weaken FileSafe mutation or `/path-guard` behavior. Any accelerated search result that leads to a write, patch, restore, or generated edit must still pass FileSafe canonicalization, write-scope, security-filter, and optimistic-concurrency checks before mutation.

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/storage-plan.md


#### 11.1.1 Realpath-before-scope-check invariant

All file paths submitted to FileSafe write-scope or security-filter checks MUST be resolved through `realpath()` before any scope comparison.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Architecture_Invariants.md

Required behavior:
- normalize relative paths against `working_directory`
- resolve symlinks through `realpath()`
- if resolution fails for any reason, deny access (fail-closed)
- non-existent target paths for create operations resolve by canonicalizing the nearest existing parent directory with `realpath()`, then appending exactly one normalized final path segment; if the parent is missing, crosses a symlink boundary, fails permission checks, or case/collision checks are ambiguous, deny access
- never fall back to comparing the unresolved path against `allowed_files`
- re-run canonicalization and scope/security comparison immediately before mutation, open, spawn, or promote; any drift between initial check and pre-dispatch/pre-rename recheck is a TOCTOU failure and emits `filesafe.path_denied` with `denial_code = path_toc_tou_recheck_failed`

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md

The fallback pattern `canonicalize().unwrap_or_else(|_| original_path)` is prohibited for FileSafe-managed write-scope checks.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Tools.md

#### 11.1.2 Atomic write and /durability contract

All FileSafe-managed file mutations MUST use the durable atomic-replace pattern `temp -> fsync -> rename -> fsync(parent directory)` in the target directory, fsyncing the affected parent directory before reporting durable success and failing closed when the platform cannot establish equivalent directory-entry durability. Direct `os.WriteFile`-style writes are not allowed for managed mutations.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md

Managed overwrite safety:
- if the target already exists and the mutation is not append-only, PM creates a recoverable pre-write backup or safe point before the atomic rename
- backup lineage is keyed by session/run/turn and target path so undo and recovery never share snapshot state across unrelated sessions
- if backup creation or backup-metadata persistence fails, the mutation fails closed before the target path is modified

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Contracts_V0.md

Temp-file lifecycle rules:
- replacement writes MUST use same-directory temp files only: `<target>.tmp.<random>` in the target directory, `fsync(temp)`, then atomic rename over the target; per-session temp directories are valid for scratch artifacts and janitor-managed temp state, but MUST NOT be used for replacement writes that rely on same-filesystem atomic rename
- boot/startup janitor sweeps stale `.tmp.*` artifacts from incomplete writes
- stale-temp cleanup emits a structured recovery event when artifacts are removed
- janitor cleanup MUST NOT delete live session backups or safe-point records that are still referenced by an active session lineage

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Architecture_Invariants.md


#### 11.1.2a Optimistic concurrency for mutable rewrites

All mutable FileSafe rewrite paths (plan apply, patch apply, safe auto-fix, context file rewrite, and verification-driven rewrite) MUST follow the same optimistic-concurrency / CAS contract.

Resolved fidelity blocker `LFA-002` makes this anchor (`#### 11.1.2a Optimistic concurrency for mutable rewrites`) the FileSafe owner for managed-mutation integrity. Rewrite alignment, executive summary, init, logging, and historical checklist anchors are under-targeted for this obligation.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md

Required behavior:
- Before any mutable rewrite, the runner captures `read_revision={mtime_ns, content_sha256}` for the target file and records the current head state when a git worktree exists.
- During the `/pre-promote` / pre-rename check immediately before rename/promote, the rewrite attempt re-reads the target state and compares it to the captured `read_revision`.
- If the current target state no longer matches the captured `read_revision`, the rewrite aborts with `error.concurrent_edit_conflict` rather than silently overwriting newer content.
- Conflict handling must surface a structured result to the caller so the run can request reconciliation, retry from fresh state, or escalate to the user according to mode/approval policy.
- Successful rewrites update the tracked post-write state that later verification, undo, and follow-up actions consume.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/GitHub_Integration.md

FileSafe uses optimistic concurrency here rather than mandatory file locking for ordinary mutable rewrites. Append-only seglog/event writers remain outside this rewrite path and do not use `error.concurrent_edit_conflict` for ordinary append durability.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FileSafe.md

Snapshot and undo isolation:
- Snapshot indexes and safe points are scoped to the active run/session lineage. Restoring one safe point must never invalidate or delete other snapshots that were preserved for different sessions or legal-hold reasons.
- Snapshot identifiers must be unique across the retained set; no restore path may assume a single global scratch snapshot directory.
- Any git or shell subprocess used to materialize a reversible checkpoint must record enough metadata to tell whether a checkpoint was actually created.

Git subprocess integrity for snapshot materialization:
- Non-zero exits from `git add`, `git commit`, `git stash`, `git checkout`, or equivalent mutation-sensitive commands are hard errors.
- After `git add`, PM MUST verify staged state with `git status --porcelain` before snapshot metadata is accepted as durable.
- The `nothing to commit` case may remain informational for commit-only flows, but it MUST NOT downgrade real staging, stash, or checkout failures into success-shaped state.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/FileSafe.md

This contract applies to both local and remote-mode project mutations. Read-only operations and evidence capture do not require snapshot creation, but any path that claims reversibility MUST satisfy the full contract above.

#### 11.1.2b Exact-replace safe-point restore and Chat-revert transaction

This section is the FileSafe owner for snapshot materialization, manifest integrity and equality, exact-replace application, rollback, and restart reconciliation. `Plans/storage-plan.md` and the storage value registry own safe-point keys, closed persisted record schemas, alias migration, transaction custody, storage-root selection, maintenance exclusion, and retention policy. `Plans/Contracts_V0.md` owns closed restore outcomes, conflict reasons, and event payloads. `Plans/WorktreeGitImprovement.md` owns the filesystem/Git effect of each `baseline_target`; `Plans/Executor_Protocol.md` owns recovery-command admission and new-attempt lineage; `Plans/assistant-chat-design.md` owns conversation restore-point lifecycle and Chat target selection; and `Plans/UI_Command_Catalog.md` owns command identifiers and argument shapes. FileSafe MUST consume those owners and MUST NOT create peer key, event, command, baseline, or conversation-lifecycle canon.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/UI_Command_Catalog.md

##### Canonical manifest and equality boundary

FileSafe exact-replace operations use a versioned canonical JSON manifest whose SHA-256 is the only equality authority. `git status`, mtimes, path counts, or a successful subprocess are diagnostic inputs only and MUST NOT independently establish `restore_skipped`, `restored_clean`, or rollback equality.

The safe-point worktree manifest records, in canonical path order:
- `repo_id`, `worktree_id`, canonical worktree-root identity, branch name, exact `HEAD` OID, and Git index entries and stages;
- every tracked path and its presence/deletion state;
- every untracked non-ignored path;
- ignored paths in the authorized write set or change ledger, including every ignored path affected in the jail by an accepted No guards run (a No guards manifest carries its own `content_scope_version` value, so a reader never compares manifests across the two scopes);
- regular-file bytes and size, supported path type, symlink target bytes without following the link, Git mode or submodule gitlink OID, portable executable bit, POSIX mode when supported, and Windows read-only attribute when supported; and
- the manifest format version, content-scope version, entry count, total bytes, referenced blob hashes and lengths, and the canonical serialization/hash algorithm.

The scope excludes `.git` internals, other worktrees, paths outside the canonical worktree root, ignored paths outside the recoverable mutation set, directory mtimes, hard-link identity, ACLs, xattrs/resource forks, sockets, FIFOs, device nodes, and nested submodule contents without a separately authorized nested-project safe point. Required parent directories may be represented for type and existence, but their mtimes are never equality inputs. Unsupported entry types or ambiguous case/symlink scope fail safe-point creation before mutation. A parent safe point records only a submodule gitlink OID unless the nested project has its own authorized safe point. Before the first change to each affected in-jail path in No guards, capture its original bytes and metadata or its prior absence, including both sides of a rename. Bind that evidence to the run safe-point manifest and whole-turn undo material before allowing the change. For delegated writes whose paths cannot be known in advance, capture the recoverable in-jail preimage before spawn. Missing required material blocks mutation.

`restored_clean` and `restore_skipped` assert equality only inside the manifest's declared content scope; they do not claim restoration of excluded host metadata. The full safe-point profile covers the worktree scope above. The Chat-revert profile uses the same format, hashing, metadata, path-canonicalization, and blob-verification rules but is bounded to the immutable whole-turn mutation set supplied by the Chat owner: every path affected by the resolved assistant turn, plus Git index or SCM identity when that turn mutated them. It MUST NOT claim that unrelated worktree paths were restored.

##### Snapshot custody and compatibility lookup

Snapshot bodies are content-addressed and off-worktree. FileSafe materializes manifests and blobs below the storage-owner-resolved active storage root, using manifest refs equivalent to `snapshots/manifests/<sha256>.json`. Amended 2026-10-31 (DL-270): snapshot blob bodies go to the SP-337 payload store (BLAKE3 ids, append-only packs, reference-counted, garbage collection honouring holds and backups), not one file per blob, so the per-file layout `snapshots/blobs/<sha256>` is retired. FileSafe keeps the manifest refs and the SHA-256 manifest hash that decides restore equality. The exact root layout and persisted keys remain storage-owned. Snapshot bodies inherit the storage owner's sensitive local custody, are owner-only, are not included in routine exports, logs, events, or redb values, and are never copied into the worktree merely to make restore possible. Persisted values and events carry stable refs, hashes, lengths, and redaction metadata rather than captured file bodies.

For an SSH/remote project, manifest enumeration, blob custody, verification, staging, restore, and rollback occur on the authorized remote host under its resolved Puppet Master storage root. The local process may retain refs and hashes permitted by the contract, but MUST NOT silently create or restore from an unrelated local snapshot. Remote unavailability before mutation is a refusal; remote unavailability after a prepared transaction preserves the fence and routes to recovery-required reconciliation.

FileSafe requests safe points by the storage-owned canonical identity `sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}` and never writes a new legacy primary key. `safe_point.sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}` is consumed only through the storage-owned read/migrate alias, and `safe_point:<safe_point_id>` is consumed only through the storage-owned unique lookup index. FileSafe proceeds only after alias resolution returns one canonical key and a verified record. Zero matches maps to the Contracts-owned missing-snapshot reason; multiple matches or an alias/canonical mismatch is an integrity refusal. FileSafe does not own alias retention or copy-forward deletion.

##### Exact-replace transaction and durable journal

Safe-point restore is exact replacement of the target manifest, never merge. `cmd.chat.revert` is exact replacement of the resolved whole-turn manifest scope, never a conversation rewind and never a hidden merge path. FileSafe promises logical transaction atomicity, not a portable whole-tree atomic rename: an external filesystem observer may see intermediate per-path states, but Puppet Master keeps the named worktree fenced and reports no resolved terminal result until equality with the target or the recorded pre-restore state is proven.

The ordered restore algorithm is:

1. Resolve one canonical target record and exact repo/worktree identity. Acquire the exclusive FileSafe mutation lease for that worktree, stop Executor dispatch into it, and obtain the storage-owner-required writer/maintenance admission needed to persist the restore transaction and pin snapshot material. Viewer or blocked storage posture cannot start a restore.
2. Canonicalize every in-scope path using §11.1.1 and recapture the current canonical manifest as the admission state. Revalidate permission, worktree, branch, `HEAD`, index, scope-version, remote-host, and target-owner preconditions without substituting a different worktree or moving ref.
3. Read the target manifest; recompute its canonical manifest SHA-256; verify every referenced blob hash and length; verify entry scope, supported types/metadata, SCM identity, and authorization. Missing, corrupt, unsupported-scope, stale, unauthorized, or ambiguous input is refused before target-path mutation.
4. If the admission manifest equals the target within the declared profile, durably record `restore_skipped`, perform zero path mutations, and release the lease after the result is persisted.
5. Otherwise materialize and independently verify an off-worktree pre-restore rollback manifest and blobs for the complete operation scope. Fsync new blobs/manifests and required parent directories. Failure to create, persist, or re-read this rollback snapshot refuses the restore before target-path mutation.
6. Build a deterministic ordered operation ledger. Each entry records an operation ID, canonical path ref/hash, operation kind, expected-before hash/type, target hash/type, stage/tombstone ref, and state. Persist and durably flush the storage-owned transaction in `prepared`, including target and rollback refs/digests, mutation-lease ref, and the full operation list, before the first target-path mutation.
7. For creation or replacement, persist intent, stage on the target filesystem in the same directory, fsync staged content where supported, re-run canonical-path and expected-before CAS checks, promote by same-directory atomic rename, fsync the affected parent, and durably advance the journal cursor. Deletion uses a transaction-owned same-directory tombstone/rollback path rather than an unjournaled unlink. An already-target-matching path is idempotently applied; an expected-before-matching path is pending; any third state is `concurrent_edit_conflict` and MUST NOT be overwritten.
8. Recompute the complete target-scope manifest. Only exact target digest and SCM equality may advance through target verification to committed and emit `restored_clean`.
9. On apply or post-verification failure, durably enter rollback and restore through the same CAS, staging, rename, parent-fsync, and cursor rules. Only exact equality with the recorded admission digest may finalize rolled back and emit `restore_failed`.
10. If target equality and rollback equality are both unproven, rollback material is missing/corrupt, a third-party state prevents safe continuation, or the authorized remote becomes unavailable, durably enter recovery-required. Retain the mutation fence and all safe-point/transaction/worktree holds; disable mutation-capable execution; and emit the Contracts-owned recovery-required outcome without claiming success or preserved original state.

The durable transaction phases consumed from storage are `prepared | applying | verifying_target | committed | rolling_back | verifying_rollback | rolled_back | recovery_required`. `committed` and `rolled_back` are automatically resolved terminal phases. `recovery_required` is durable and fenced, not a success-shaped terminal result. FileSafe does not redefine the storage record schema or the Contracts enum.

##### Restart reconciliation and truthful producer constraints

Before ordinary Executor recovery, new worktree dispatch, or janitor deletion, FileSafe reconciles every nonterminal restore transaction for that worktree:
- live target-scope equality plus valid target refs finalizes committed / `restored_clean` with restart-recovery evidence;
- live rollback-scope equality plus valid rollback refs finalizes rolled back / `restore_failed` with restart-recovery evidence;
- otherwise the operation journal may resume idempotently only when every current path equals its recorded expected-before or target state; and
- any third state, corrupt/unavailable input, or unreachable authorized remote enters or retains recovery-required and keeps dispatch fenced.

FileSafe producer rules for the Contracts-owned closed outcomes are:
- `restored_clean`: post-state target equality is proven and no unresolved conflict exists;
- `restore_skipped`: preflight equality is proven and zero target-path mutations occurred;
- `restore_refused`: a precondition failed before target-path mutation and the observed admission state remains unchanged;
- `restore_failed`: apply failed or post-verification failed, rollback completed, and final equality with the recorded admission manifest is proven;
- `restore_recovery_required`: neither target nor original equality can be proven, so fencing and the blocked episode remain active; and
- `restored_with_conflicts`: compatibility for a future explicitly merge-capable owner only; safe-point restore and `cmd.chat.revert` MUST NOT emit it.

Snapshot missing and snapshot corrupt remain distinct. A corrupt manifest, missing/corrupt blob, unsupported content scope, stale identity, concurrent third state, or historical-commit resolution failure MUST use the exact Contracts-owned reason when available; FileSafe MUST NOT collapse them to generic `restore_failed`. Compatibility producer names such as `filesafe.snapshot_restore` remain wrappers over the Contracts-owned `safe_point.restored` event and do not create a second outcome family.

##### Recovery holds, retention, and cleanup interaction

FileSafe co-owns only the trigger and release request for recovery holds; storage owns hold records, retention evaluation, legal-hold authority, TTL/cardinality values, compaction, and janitor execution.

- Before exposing `restore_safe_point_then_retry` as the only legal rerun action, FileSafe MUST receive durable proof that the blocked episode, canonical safe-point record, manifest/blob refs, and blocked recovery hold were published as one storage-defined durability unit.
- An active attempt, unresolved restore-required blocked episode, nonterminal restore transaction, preserved run, or legal hold keeps the named safe point and every manifest/blob/worktree dependency ineligible for cleanup. Starting a restore adds its transaction hold before target mutation.
- FileSafe requests release only for `resolved`, `superseded_with_verified_successor`, or explicit `abandoned_by_user`, and only when no successor/restorable lineage still references the safe point. Age, process exit, run archival, worktree unbinding, or ordinary run completion MUST NOT release the last legal recovery path.
- After the final durable hold release, storage applies its approved released-safe-point retention and cardinality policy. FileSafe MUST NOT implement a competing timer or delete snapshot bodies directly.
- If an older installation already lost or corrupted required snapshot material, the episode becomes recovery-unavailable with the exact reason, remains blocked/anchored, and preserves local work and worktree ownership. Restore is disabled; explicit inspect, isolated replan/fresh-attempt, verified recovery, or abandon actions remain owner-routed. Cleanup loss alone can never mark the episode resolved.
- Janitor may remove staging or tombstone material only after the transaction is verified terminal and storage says its refs are unheld and retention-eligible. Storage migration, compaction, store restore, salvage, and backup-boundary capture remain mutually exclusive under the storage maintenance owner; FileSafe must respect that admission and MUST NOT bypass it to read or delete snapshot custody.

##### Chat-revert parity and lifecycle boundary

The Chat owner resolves `cmd.chat.revert` to one immutable assistant-turn mutation record. An omitted target selects the latest eligible mutating assistant turn under the Chat contract; no eligible turn returns `no_eligible_mutating_turn` without a FileSafe restore transaction. The resolved record supplies the complete affected-path set using recorded canonical absolute identities, the expected whole-turn manifest hash, project/repo/worktree identity, and mutation lineage. FileSafe MUST NOT reinterpret a relative path through the current `working_directory`, select a different turn, rewind transcript state, or apply only a subset of a multi-file turn.

Once resolved, Chat revert uses the same target verification, rollback snapshot, durable journal, path CAS, same-directory promotion, post-state equality, outcome constraints, restart reconciliation, remote-host rule, and retention holds as safe-point restore. A failure on file N of M rolls back the whole manifest scope or remains recovery-required; partial success is never reported. Transcript/conversation state remains unchanged by FileSafe. Editor refresh, confirmation copy, command registration, and conversation history remain consumer/lifecycle responsibilities outside this owner section.

##### Case L acceptance oracles

- `RSP-ATOMIC-001`: kill after every multi-file operation boundary; restart proves exact target or exact rollback equality and emits only the matching outcome.
- `RSP-ATOMIC-002`: injected apply failure plus successful verified rollback emits only `restore_failed`, with post digest equal to admission digest.
- `RSP-ATOMIC-003`: a concurrent third-party edit is not overwritten; the result is recovery-required and dispatch stays fenced.
- `RSP-EQUAL-001`: complete declared-scope equality emits `restore_skipped` with zero target mutations.
- `RSP-INTEGRITY-001` and `RSP-INTEGRITY-002`: corrupt manifest or missing/corrupt blob refuses before mutation with the exact reason and unchanged admission digest.
- `RSP-INTEGRITY-003`: post-apply mismatch rolls back and proves `restore_failed` or remains recovery-required; it never emits `restored_clean`.
- `RSP-SCOPE-001`: tracked, staged, unstaged, untracked, explicitly scoped ignored, symlink, executable, and submodule fixtures round-trip exactly within the declared manifest boundary; exclusions remain deterministic.
- `RSP-RETENTION-001` through `RSP-RETENTION-003`: blocked holds outlive ordinary retention, final verified release permits later storage-owned cleanup, and pre-existing missing/corrupt material preserves local work without false resolution.
- `RSP-KEY-001` consumer assertion: FileSafe writes only the canonical `sp:` identity; deterministic alias migration/lookup may resolve it, while ambiguous lookup fails closed.
- `RSP-CHAT-001`: multi-file `cmd.chat.revert` under failure and kill injection has the same FileSafe transaction truth as safe-point restore and never rewinds the conversation.

These are specification oracles for the repository's testing owners, not evidence that runtime restore has executed. Validator success does not prove filesystem atomicity, crash convergence, remote custody, or behavioral completion.

#### 11.1.3 Case folding and file-record lifecycle

FileSafe and permission matching MUST use the same filesystem-awareness for case sensitivity; this closes the OC-FILE-201/202 symlink-scope pair together with the case-fold comparison contract.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md

Case-sensitivity detection contract:
- At admitted working-root initialization (Project/worktree/chat/granted write root), PM probes .pm_case_probe versus .PM_CASE_PROBE on the actual Host/Environment. A read-only home grant does not allow creating the probe there.
- If the probe succeeds (both names resolve to the same inode), the filesystem is case-insensitive.
- If the probe cannot be created (read-only filesystem, permission error, or other I/O failure), PM defaults to case-sensitive mode (the stricter assumption).
- Cache the detected flag per normalized actual working root plus Host/Environment/filesystem identity for the session; FileSafe and Permissions use the same result. Equal path strings on different Computers never share the cache.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md

Normalization rules:
- On case-insensitive filesystems: apply Unicode NFC normalization followed by locale-independent lowercasing before path comparison.
- On case-sensitive filesystems: compare paths byte-for-byte after NFC normalization only.
- The normalization method MUST be identical in FileSafe write-scope checks and Permissions_System path-pattern matching. Divergence between the two is a security defect.
- Symlink handling always compares the final canonical real path and the canonical real allowed root, never the lexical alias used in the request.
- Non-existent create targets compare the canonical existing parent path plus the normalized final segment and must be rechecked after temp-file creation and immediately before rename/promote.
- Case-fold behavior must reject ambiguous sibling collisions, including two directory entries that normalize to the same comparison key on a case-insensitive or Unicode-normalized filesystem.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Tools.md

In-memory file records are bounded by an LRU cap of 10,000 entries. Eviction rebuilds from canonical event state on next access; it does not silently lose guard correctness.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md

### 11.1.4 Cross-owner guard-consumer alignment

FileSafe's 11.1.x mutation-integrity rules are consumers of adjacent runtime, prompt, storage, usage, auth, permission, and orchestrator contracts; FileSafe owns whether a mutation may proceed, not the full policy surface for those owners. Any wording that under-specifies or leaves over-summarized owner boundaries is non-canonical. `### 15.12 Integration Checklist` is historical checklist lineage only; the live checklist anchor is `## 9. Implementation Checklist`.

Packet anchor-staleness is guard evidence, not FileSafe ownership expansion. Adjacent owner routing stays outside FileSafe: orchestrator cleanup must hit the later `Gap #45`, `child-runtime`, and crew-summary sections rather than earlier executive/config blocks; `Plans/CLI_Bridged_Providers.md` owns provider-facade and ingestion gaps rather than retry/backoff text; `Plans/Run_Modes.md` owns kill conditions, outcome naming, and `/lifecycle`; `Plans/storage-plan.md` owns usage snapshot/runtime identity wording, durability, `/migration/startup`, unsafe-filesystem fallback, and migration backups rather than naming/root precedence alone; `Plans/Prompt_Pipeline.md` owns compaction `/cache/history` rather than only top-level SSOT wording; and `Plans/assistant-chat-design.md` owns `## 12. Context usage display` rather than `### 23.4 Adopted enhancements`.

`research_packet.json` path-level over-scope is also guard evidence only: a stale extra `Plans/MCP_Integration.md` (`/MCP_Integration.md`) packet path does not expand FileSafe ownership unless the MCP material creates a concrete compiled-prompt, executable-surface, write-scope, or mutation-safety concern.

Drift-risk checks that compare `Contracts_V0.md#4.1 AuthState` against omission/null-padding rules and `FileSafe.md#11.1.2a Optimistic concurrency for mutable rewrites` against exact contract identifiers are valid verification inputs, but stale packet over-coverage and stale replacement bodies must be removed instead of copied into owner text.

`LFA-002` remains the FileSafe managed-mutation integrity check: any stale packet body that omits the exact `#### 11.1.2a Optimistic concurrency for mutable rewrites` anchor, `/pre-promote` / pre-rename recheck, `read_revision={mtime_ns, content_sha256}`, `error.concurrent_edit_conflict`, or post-`git add` `git status --porcelain` verification is under-targeted LFA evidence and must be replaced before packetization.

Dispatch gating consumes `### 8.2 Policy application order and invocation flow` from `Plans/Tools.md`: `validate_tool_args` and no-dispatch-on-length always block before spawn, and—when FileSafe guards are active (branching around the blocking filters only for an accepted No guards YOLO run under §10a while keeping path resolution, jail containment, pre-write safe points, independent permissions, and audit on both paths)—compiled-output safety and FileSafe write-scope checks block before spawn. Listener and child-run supervision consumes orchestrator `task-envelope`, `child-runtime`, and `parent-clamped` authority: `/listener` cleanup, budget-overrun handling, and similarity-based doom-loop evidence must be preserved without widening child authority beyond parent policy.

Prompt and mode safety consumes `## 0. Scope and SSOT status` and `## 7. Mode effects on context management` from `Plans/Run_Modes.md`, plus `## 12. Context usage display`, context-detail, concurrent-thread, `/global`, `## 2. Compaction and pruning`, `### 2.1 Context assembly and cache preservation`, and `### 2.2 Dynamic context shrinking` from `Plans/Prompt_Pipeline.md` and `Plans/assistant-chat-design.md`. FileSafe validates the compiled view, but Prompt Pipeline owns giant-instruction-file handling, `/on-demand` retrieval, `cachedContent` cache markers, TTL refresh behavior, non-open-ended cache lifetime, and token-savings calculations; FileSafe treats `/truncatable` context only as a safety input, not as permission to drop protected evidence.

Storage and usage safety consumes `### Naming and migration rules`, the app-data-root selection, `/unsafe-filesystem` fallback, bounded-collections retention, and the canonical usage cost field `cost_microdollars: u64`. The legacy `estimated_cost_usd: f64` value is display or migration evidence only and cannot authorize a mutation, budget decision, or usage ledger update.

Account and billing safety consumes `### 4.1 AuthState` and `### Billing entity field contract` from `Plans/Contracts_V0.md`: selected `billing_entity` values are omitted when not applicable and are not null-padded, with `/presence` determined by the owner contract. `/null-padding`, `auth_realm = null`, `account_id = null`, and `auth_surface = null` are stale example values; FileSafe cares only about presence or absence of the effective auth and billing inputs that affect mutation safety. FileSafe-as-owner wording is invalid for auth state, billing state, or context-compilation state; FileSafe only consumes the resulting effective runtime and safety inputs.

FileSafe subagents scope consumes `Plans/orchestrator-subagent-integration.md` `### 4. Subagent -- Backend` and `Plans/Tools.md` (`/Tools.md`) `### 2.3 Session vs run; subagents` for child-run/tool identity before applying guard outcomes.
Subagent concurrency and cleanup consume the runtime caps `max_concurrent_agents_per_crew=8` and `max_concurrent_crews_per_platform=4`. FileSafe may block or defer mutations when those caps, parent-clamped write scope, or child-runtime cleanup requirements are violated, but it does not redefine crew scheduling policy.

Credential and tool-list resilience is security-relevant when it affects compiled prompts or executable surfaces. OAuth flows with `/ephemeral/manual` callback modes have TTL-bound credentials and stable `clientId` identity; a lazy-load LESSON applies to MCP/tool discovery: do not re-fetch the full tool list for every LLM step when a TTL-valid cache exists, and never turn one transient discovery miss into permanent executable access.

Auto-loaded executable surfaces such as `/custom-tool/plugin/executable` require explicit approval or `/signing` evidence before FileSafe allows execution-modifying behavior. Path matching shared with `Plans/Permissions_System.md` remains filesystem-aware case-folding, using the same case probe and normalization rules as Section 11.1.3.

Atomic replacement uses the atomic-write contract from Section 11.1.2: same-directory temp-dir files, `temp -> fsync -> rename -> fsync(parent directory)`, and boot/startup `/janitor` cleanup for stale rewrite remnants. Fail closed when equivalent directory-entry durability is unavailable under INV-017. File records remain bounded by the LRU cap above, and LRU eviction must rebuild from canonical event state before it influences write-scope decisions.

Rewrite-conflict detection is not mtime-based alone: every managed-mutation records `read_revision={mtime_ns, content_sha256}` and re-checks both components before promotion. Mismatches emit the canonical `concurrent_edit_conflict` / `error.concurrent_edit_conflict` GuardError, preserve same-directory-only replacement safety, and never fall back through `unwrap_or_else(|_| resolved_path)` or `canonicalize()` failure; `unwrap_or_else(\|_\| resolved_path)` is retained only as stale escaped legacy-row wording.

Doc-set searches and stale-legacy-term audits are verification evidence, not FileSafe policy. EXEC/file-record map concerns are satisfied by the LRU cap above, and unresolved TODO items for symlink handling are closed by the realpath-before-scope-check and case-folding contracts.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md

### 11.2 Security Filter (CRITICAL)


**Problem:** Agents may access sensitive files (`.env`, credentials, keys) during execution.

**Solution:** Block read/write access to sensitive file patterns.

```rust
// DRY:DATA:SecurityFilter — Blocks access to sensitive files
pub struct SecurityFilter {
    sensitive_patterns: Vec<Regex>,
    enabled: bool,
}

impl SecurityFilter {
    // DRY:FN:check_file_access — Check if file access is allowed
    pub fn check_file_access(&self, file_path: &Path) -> Result<(), GuardError> {
        if !self.enabled {
            return Ok(());
        }
        self.classify_sensitive_path(file_path)
    }

    // Used on a resolved path by the interview read check, even during a scoped suspension.
    pub fn classify_sensitive_path(&self, file_path: &Path) -> Result<(), GuardError> {
        let path_str = file_path.to_string_lossy();
        for pattern in &self.sensitive_patterns {
            let left_out = pattern.as_str() == ENV_FILES && is_env_template(file_path);
            if pattern.is_match(&path_str) && !left_out {
                return Err(GuardError::SensitiveFileAccess {
                    file: file_path.to_path_buf(),
                    pattern: pattern.as_str().to_string(),
                });
            }
        }
        
        Ok(())
    }
}
```

**Sensitive patterns (default set):** Implement as a fixed list of regex patterns, compiled once in `SecurityFilter::new()`. Use case-insensitive path matching. Suggested default patterns (one per line, converted to regex; escape literal dots):

- `\.env` (and common variants: `.env.local`, `.env.*`) -- pattern: `\.env(\..*)?$` or `\.env` (`ENV_FILES` in the code above). This pattern leaves out a file named `.env.example`, `.env.sample` or `.env.template`, which lists the names of the settings and holds no secret (`is_env_template`). The regex crate has no look-ahead, so the code compares the file name instead. Every other pattern still applies to such a file: `secrets/.env.example` stays blocked.
- `.*secret.*`, `.*key.*`, `.*credential.*` (path contains segment)
- `\.(pem|key|p12|pfx)$` (key/cert files)
- `id_rsa`, `id_ed25519`, `\.pub$` (SSH keys)
- `config/secrets\.`, `secrets/` (secrets dir or config secrets files)

**Owner contract:** default_sensitive_patterns() -> Vec<Regex> remains mandatory baseline; Computer-owned additive patterns cover cloud/service/AI sign-in roots, browser profiles, mail, keychains and password stores. Optional .puppet-master/security-filter.local.txt adds Project restrictions only. F2-097/213 own resolution; baseline exclusions are never removed by a Project, a home-read grant or a guarded YOLO run. Accepted No guards (§10a, DL-2612) suspends the sensitivity filter for that run only: jail containment still keeps every Computer-owned root outside the jail unreachable, and an interview never suspends it.

### 11.3 Prompt Content Checking & Context Compilation

**Problem:** Agents may include destructive commands in their prompts, not just CLI args. Additionally, context files may contain destructive commands that get compiled into the final prompt.

**Context Compilation Flow:**

1. **Initial Prompt:** `ExecutionRequest.prompt` contains the base instruction
2. **Context Files:** `ExecutionRequest.context_files` contains file paths to include
3. **Context Compilation:** Platform runners call `append_prompt_attachments()` to merge admitted attachments into the prompt.
4. **Final Prompt:** The platform receives the checked compiled prompt and attachments through the existing approved route.

**Context-file admission:** Resolve the path against the request's recorded working directory and canonicalize it fail-closed before checking scope and sensitivity. Classify the resolved path for interview reads even during a scoped suspension of the general security filter. Keep the mandatory baseline and other access checks in force. If the path is sensitive, require the one `SensitiveReadApproval` for that interview and reading (F2-129). Pass that decision to the actual read boundary, which verifies the same resolved path and current, unused approval and consumes it once when allowing the read, with the required receipt. A path-only attachment that the platform opens must use the same mediated read boundary. Withhold it when the platform cannot enforce that boundary. The approval grants no write or command authority and leaves existing attachment forwarding and storage restrictions in force.

**Current Implementation (`src/platforms/context_files.rs`):**
```rust
// DRY:FN:append_prompt_attachments — Authorize context files and compile verified content into prompt
pub async fn append_prompt_attachments(
    request: &ExecutionRequest,
    security_filter: &SecurityFilter,
    token_prefix: &str,  // "" for Cursor/Codex/Claude, "@" for Gemini/Copilot (non-sensitive paths only)
) -> Result<String> {
    // 1. Canonicalize each context_file, enforce jail containment and independent read authorization,
    //    then, unless the request has accepted No guards (§10a), check
    //    security_filter.check_file_access() BEFORE opening. Accepted No guards skips only that
    //    sensitivity check; a sensitive file it admits is still bound to immutable content (step 2).
    //    Interviews are outside YOLO and always require one SensitiveReadApproval per sensitive read (F2-129).
    // 2. For any approved sensitive read, read the file once and bind that approval to immutable content:
    //    either the approved bytes compiled directly into the prompt or a reference to a read-only
    //    immutable snapshot copy. Never pass the live original path to any provider adapter.
    //    Another read of the original file requires a fresh approval.
    let attachments = authorize_and_format_prompt_attachments(
        request,
        security_filter,
        token_prefix,
    ).await?;
    if attachments.is_empty() {
        Ok(request.prompt.clone())
    } else {
        Ok(format!("{}{}", request.prompt, attachments))
    }
}

// Example output for Gemini/Copilot (non-sensitive paths only):
// "Original prompt\n\nReference attachments:\n- @/path/to/file1.rs\n- @/path/to/file2.md"
// Approved sensitive reads pass only the approved immutable bytes or an immutable snapshot reference,
// never the live original path.
```

**Platform-Specific Context Compilation:**

| Platform | Token Prefix | Context Format (non-sensitive paths; approved sensitive reads use immutable content) | Example |
|----------|--------------|----------------|---------|
| **Cursor** | `""` (empty) | Non-sensitive file paths appended as text; approved sensitive reads pass immutable bytes or an immutable copy reference | `"\n\nReference attachments:\n- /path/to/file.rs"` |
| **Gemini** | `"@"` | `@path` tokens for non-sensitive files; approved sensitive reads pass approved immutable bytes or an `@` reference to a read-only immutable copy, never the live original path | `"\n\nReference attachments:\n- @/path/to/file.rs"` |
| **Copilot** | `"@"` | `@path` tokens for non-sensitive files; approved sensitive reads pass approved immutable bytes or an `@` reference to a read-only immutable copy, never the live original path | `"\n\nReference attachments:\n- @/path/to/file.rs"` |
| **Codex** | `""` (empty) | Non-sensitive file paths appended as text (do not rely on `--add-dir` for prompt attachment semantics); approved sensitive reads pass immutable bytes or an immutable copy reference | `"\n\nReference attachments:\n- /path/to/file.rs"` |
| **Claude** | `""` (empty) | Non-sensitive file paths appended as text (use `--append-system-prompt-file` only as an implementation detail when needed); approved sensitive reads pass immutable bytes or an immutable copy reference | `"\n\nReference attachments:\n- /path/to/file.rs"` |

**Approved sensitive attachment binding (Amended 2026-12-01, DL-2612):** `append_prompt_attachments()` authorizes every context file before opening it (per F2-043 and F2-102). In an accepted No guards run (§10a) admission skips only the sensitivity filter: canonical path resolution, jail containment and independent read authorization still run, and each sensitive file admitted that way is bound to immutable content as below. Each approved sensitive read—including every sensitive interview read approved by its SensitiveReadApproval (F2-129)—is bound once to immutable content (the approved bytes or a reference to a read-only immutable copy). Provider adapters (including Gemini and Copilot, whose CLIs open `@path` references after host prompt inspection) receive only those approved bytes or that immutable copy reference, never the live original path. Any subsequent read of the original path requires a fresh approval.

**FileSafe integration point:**

FileSafe must check the **compiled prompt** (after context compilation), not just the original prompt. This ensures:
- Destructive commands in context files are caught
- File paths in context attachments are validated
- The final prompt sent to the platform is safe

**Solution:** Check prompt content for destructive patterns **after** context compilation, before sending to platform CLI.

This check is defense-in-depth. It can block suspicious compiled prompt content, but prompt/free-text extraction is not authoritative command identity. The final structured tool invocation, normalized command segment, permission snapshot, and resolved path scope must still be checked before dispatch. A parser miss or ambiguous prose extraction never authorizes execution.

```rust
impl BashGuard {
    // DRY:FN:check_prompt — Check prompt content for destructive commands
    pub fn check_prompt(&self, prompt: &str, request: Option<&ExecutionRequest>) -> Result<(), GuardError> {
        // The guard is evaluated with the current request's structured evidence.
        // A free-text match can use only evidence bound to this exact action and target.
        // Text alone cannot establish a lease or ownership. Dispatch checks again.
        for cmd in extract_commands_from_prompt(prompt) {
            self.check_command(&cmd, request)?;
        }
        Ok(())
    }

    // DRY:HELPER:extract_commands_from_prompt — Extract shell commands from prompt text
    /// Extract potential shell commands from prompt content
    ///
    /// Looks for:
    /// 1. Code blocks with bash/shell language tags: ```bash ... ``` or ```sh ... ```
    /// 2. Shell prompt lines: lines starting with `$ ` or `> ` (common in documentation)
    /// 3. SQL statements: DROP, TRUNCATE, DELETE without WHERE, etc.
    /// 4. Direct command mentions in text (less reliable, may have false positives)
    ///
    /// Returns vector of command strings to check against patterns.
    fn extract_commands_from_prompt(prompt: &str) -> Vec<String> {
        use regex::Regex;
        let mut commands = Vec::new();
        
        // 1. Extract code blocks with bash/shell language tags
        let code_block_re = Regex::new(r"(?s)```(?:bash|sh|shell|sql)\s*\n(.*?)```").unwrap();
        for cap in code_block_re.captures_iter(prompt) {
            let code_content = &cap[1];
            // Extract individual lines that look like commands
            for line in code_content.lines() {
                let line = line.trim();
                // Skip comments and empty lines
                if line.is_empty() || line.starts_with('#') {
                    continue;
                }
                // Skip variable assignments (e.g., VAR=value)
                if line.contains('=') && !line.contains("==") && !line.contains("!=") {
                    continue;
                }
                commands.push(line.to_string());
            }
        }
        
        // 2. Extract shell prompt lines ($ command or > command)
        let shell_prompt_re = Regex::new(r"(?m)^\s*[$>]\s+(.+)$").unwrap();
        for cap in shell_prompt_re.captures_iter(prompt) {
            let cmd = cap[1].trim();
            if !cmd.is_empty() && !cmd.starts_with('#') {
                commands.push(cmd.to_string());
            }
        }
        
        // 3. Extract SQL statements (DROP, TRUNCATE, DELETE without WHERE)
        let sql_re = Regex::new(r"(?i)\b(DROP\s+(?:DATABASE|TABLE|SCHEMA)\s+\w+|TRUNCATE\s+TABLE\s+\w+|DELETE\s+FROM\s+\w+(?:\s+WHERE\s+.+)?)").unwrap();
        for cap in sql_re.captures_iter(prompt) {
            commands.push(cap[1].trim().to_string());
        }
        
        // 4. Extract common destructive command patterns in text
        // This is less reliable but catches commands mentioned in prose
        let destructive_mentions = vec![
            r"(?i)\bmigrate[:.]fresh\b",
            r"(?i)\bdb[:.]drop\b",
            r"(?i)\breset\s+--hard\b",
        ];
        
        for pattern_str in destructive_mentions {
            if let Ok(pattern_re) = Regex::new(pattern_str) {
                for cap in pattern_re.captures_iter(prompt) {
                    // Extract surrounding context (up to 50 chars before/after)
                    let start = cap.get(0).unwrap().start().saturating_sub(50);
                    let end = (cap.get(0).unwrap().end() + 50).min(prompt.len());
                    let context = &prompt[start..end];
                    // Try to extract the full command
                    if let Some(cmd_match) = Regex::new(r"(\S+(?:\s+\S+)*)").unwrap().find(context) {
                        commands.push(cmd_match.as_str().to_string());
                    }
                }
            }
        }
        
        // Deduplicate and return
        commands.sort();
        commands.dedup();
        commands
    }
}
```

**Integration with Context Compilation:**

FileSafe must check the **compiled prompt** (after context files are merged), not the original prompt. This requires checking at the right point in the execution flow:

```rust
// Platform-runner path, before building CLI args (§10a for accepted No guards):
async fn execute(&self, request: &ExecutionRequest) -> Result<ExecutionResult> {
    // 1. Admit context reads at the §11.3 read boundary, then compile the prompt.
    let mut effective_request = request.clone();
    // append_prompt_attachments admits each read at the §11.3 read boundary before opening
    // the file: one SensitiveReadApproval per sensitive interview read (F2-129), consumed once
    // there. It binds each approved sensitive read to immutable bytes or a reference to an
    // immutable copy (never passing the live original path to the adapter); any later read of
    // the original needs a fresh approval. In accepted No guards (§10a) it skips only the
    // sensitivity filter during admission. Refusal stops compilation and provider send.
    effective_request.prompt =
        append_prompt_attachments(request, &self.base.security_filter, self.token_prefix()).await?;
    // Read attachments are consumed at admission: the provider-facing request carries only the
    // compiled prompt (approved immutable bytes or immutable snapshot references), never the
    // original context paths. Dispatch write checks run on actual mutation targets only.
    consume_read_attachments(&mut effective_request);
    // 2. Check the compiled prompt before building args, with current request evidence when guards
    // are active (skipped only for an accepted No guards YOLO run under §10a; interviews are outside
    // YOLO). Prompt text and a verification tag alone cannot authorize a match; §11.4 governs any
    // override. Recheck the actual action at dispatch.
    if !request.has_accepted_no_guards() {
        if let Err(e) = self.base.bash_guard.check_prompt(&effective_request.prompt, Some(request)) {
            // Prompt-stage refusal is a diagnostic only: warn with the bounded, scrubbed rejected
            // segment from `e`, never the whole prompt. It emits no filesafe.command_denied; the
            // dispatch-time check_command recheck is that event's only producer (CV-550).
            warn!("Prompt-stage refusal (diagnostic): {} [identity {}]",
                bounded_scrubbed_preview(&e), normalized_segment_identity(&e));
            return Err(anyhow!("Destructive command in prompt blocked: {}", e));
        }
    }

    // 3. Build args and continue with execution
    let args = self.build_args(&effective_request);
    // ... rest of execution
}
```

**Key Points:**
- Check **compiled prompt** (after `append_prompt_attachments()`)
- Check each **context file** at the actual read boundary before its bytes enter compilation (§11.3); accepted No guards skips only the security filter (§10a)
- Check **before** building CLI args (early failure)
- Use the operation tag for classification. Section 11.4 governs verification overrides, and section 11.3 governs interview reads.

### 11.3A Structured chat attachments and forwarded document selections


FileSafe applies to structured chat attachments, not just freeform prompt text and context-file paths.

Rules:
- FileSafe must inspect the compiled prompt plus structured attachments together before platform send.
- `document_selection_context` attachments must pass the same mandatory secret-scrub pipeline before seglog/redb/index/blob persistence.
- Path-based sensitive sources such as `.env`, key/cert paths, credential files, and equivalent secret-bearing locations are not eligible for selection forwarding.
- If attachment forwarding is blocked, the runtime must emit an explicit block result and visible reason code; it must not pretend the context was sent successfully.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md, PolicyRule:no_secrets_in_storage

Default handling:
- Heuristic secret-ish redaction remains off by default.
- Mandatory secret scrubbing remains on for all structured attachments before persistence.
- Search/indexing stores bounded summaries and provenance only, not unbounded raw selected text.
- `/sensitive-storage` boundaries apply before any `send-to-chat` chip or structured-revision prompt is persisted.
- Heuristic `secret-ish` redaction stays OFF by default; blocked forwarding uses explicit FileSafe signals and visible block reasons instead of guessed redaction.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Prompt_Pipeline.md

### 11.4 Integration with Verification Gates

**Problem:** FileSafe operates independently of verification gates, potentially blocking valid operations.

**Solution:** Coordinate guards with verification gates through scoped gate override grants. Verification-gate context can request a narrower baseline or test-fixture allowance, but it does not bypass FileSafe. With guards active, a destructive segment requires the scoped operator grant and receipt or an exact F2-213 action.

Attachment gating remains active even when verification gates run: `/sensitive-storage` boundaries apply before any `send-to-chat` chip or structured-revision prompt is persisted, and heuristic `secret-ish` redaction stays OFF by default unless a concrete FileSafe signal blocks forwarding with a visible reason.

Pending selection chips that cannot be restored safely because the source is missing, sensitivity is blocked, or the target thread was deleted must restore as explicit blocked or `/expired` chips instead of disappearing. Searchable records are `/searchable` only as bounded summaries plus `/provenance`; unbounded raw selected text is never stored for search. Path-based sensitive sources include `.env`, key or `/cert` material, credential files, and equivalent secret-bearing paths, and secret scrubbing must run before any seglog, `/redb/index/blob`, search, or attachment persistence. If forwarding is blocked, the UI records a visible reason code and `/audit` event; it must not silently redact the intended text into a misleading successful send.

With guards active, BaseRunner checks each final normalized command segment against the destructive patterns before spawn. For each match it verifies the current scoped grant or the exact structured F2-213 action (including lease or build-resource ownership) against that segment and target. Missing evidence denies the invocation. The verification tag and the QA reset setting can request a grant. Neither supplies one.

**Verification gate detection:** Check request operation type via `PUPPET_MASTER_OPERATION_TYPE == "verification_gate"`. (ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE)

### 11.5 Event Logging Integration

**Problem:** Blocked commands are logged separately from other events, making debugging difficult.

**Solution:** Integrate with existing event logging system.

```rust
// Use existing event logging infrastructure
use crate::logging::EventLogger;

impl BashGuard {
    async fn log_blocked_command(
        &self,
        rejected_segment: &str,
        error: &GuardError,
        event_logger: &EventLogger,
    ) {
        // Derive bounded, scrubbed preview and identity from the rejected segment in `error`,
        // never from an entire compiled prompt or unrelated attachment text.
        let segment = error.rejected_segment_or(rejected_segment);
        let scrubbed_segment = scrub_secrets(segment);
        let event = FileSafeEvent {
            event_type: "filesafe.command_denied".to_string(),
            guard_type: "bash_guard".to_string(),
            decision: "denied".to_string(),
            // Only the dispatch producer's own codes (CV-550): a saved-approval mismatch keeps
            // approved_command_identity_mismatch (F2-116); pattern matches use destructive_pattern_match.
            // Prompt-stage codes such as sql_injection_pattern_match never reach this event.
            denial_code: Some(match error {
                GuardError::CommandDenied { denial_code, .. }
                    if denial_code == "approved_command_identity_mismatch" => denial_code.clone(),
                _ => "destructive_pattern_match".to_string(),
            }),
            command_preview: Some(scrubbed_segment.chars().take(100).collect()),
            normalized_command_identity: Some(normalize_command_identity(&scrubbed_segment)),
            pattern_matched: match error {
                GuardError::DestructiveCommand { pattern, .. } => Some(pattern.clone()),
                _ => None,
            },
            agent: None, // Will be populated from ExecutionRequest if available
            timestamp: Utc::now(),
            allowed: false,
        };
        
        event_logger.log_filesafe_event(event).await;
    }
}
```

---

## 12. Gaps and Potential Issues


### 12.1 Pattern Matching Accuracy

**Issue:** Regex patterns may be too broad (blocking safe commands) or too narrow (missing variants).

**Mitigation:**
- Test all patterns against real-world command variations
- Use word boundaries (`\b`) where appropriate
- Document pattern rationale in comments
- Allow project-specific overrides via local patterns file

### 12.2 False Positives

**Issue:** Legitimate commands may match destructive patterns (e.g., `migrate:fresh` in documentation).

**Mitigation:**
- Check prompt context (code block vs documentation)
- Allow override via environment variable
- Log all blocks for review
- Provide clear error messages with override instructions

### 12.3 Performance Impact


**Issue:** Pattern matching on every command may add latency.

**Mitigation:**
- Compile regex patterns once at initialization
- Use efficient regex engine (Rust's `regex` crate is fast)
- Cache pattern compilation results
- Benchmark and optimize hot paths

### 12.4 Multi-Platform Prompt Checking

**Issue:** Different platforms format prompts differently, making extraction difficult.

**Mitigation:**
- Platform-specific prompt parsers
- Fallback to simple pattern matching
- Document platform-specific behavior
- Test across all providers

### 12.5 Write-scope plan integration

**Issue:** Plans may not always specify exact file paths, making write-scope enforcement too restrictive.

**Mitigation:**
- Prefer directory-level permissions in the allowed list; wildcard patterns are a future enhancement (not MVP)
- Allow directory-level permissions
- Provide clear error messages when writes are blocked
- Allow override for exploratory phases

### 12.6 Implementation-Ready Clarifications (resolved)

AutoDecision: Request metadata uses `ExecutionRequest.env_vars` only; do not add a `tags` field.  
ContractRef: CodePath:puppet-master-rs/src/types/execution.rs, EnvVar:PUPPET_MASTER_OPERATION_TYPE, EnvVar:PUPPET_MASTER_ALLOWED_FILES

AutoDecision: `PUPPET_MASTER_OPERATION_TYPE` values are fixed: `normal` (default), `verification_gate`, `interview`. Tags grant no exception. With guards active, guard enforcement may loosen only for scoped allowances under §11.4 (a scoped operator grant or an exact F2-213 action) or one approved sensitive read during an interview (F2-129). During an interview, only the per-read approval grants authority for a sensitive read. Explicit `strict_file_guard` configuration can soften write-scope advisory reporting after a valid enforcement baseline is in place. Accepted No guards is a separate YOLO run choice (§10a); interviews stay guarded.
ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE

Allowed write scope uses PUPPET_MASTER_ALLOWED_FILES from finalized canonical request context. Project declarations use their actual worktree/working_directory; planless app declarations use exact task files/directories within admitted chat/granted roots on the actual Host/Environment. Missing/empty input while file_guard.enabled is true remains empty and fail-closed regardless of strict_mode; non-authoritative advisory reporting never widens enforcement.
ContractRef: EnvVar:PUPPET_MASTER_ALLOWED_FILES, ConfigKey:filesafe.fileGuard.strictMode

Allowed-files derivation belongs to each admitted request producer through the same F2-114/146/213 canonical contract: Orchestrator uses its current subtask/context declarations; app chat/Goal/Crew/Assistant Plan/scheduled work uses finalized task declarations within actual working roots. The removed legacy source path is lineage only and is not an implementation target.
ContractRef: CodePath:puppet-master-rs/src/core/orchestrator.rs, CodePath:puppet-master-rs/src/platforms/context_files.rs

AutoDecision: Missing/unreadable custom pattern file is ignored (bundled patterns still apply). If bundled patterns are unavailable at runtime, fall back to an embedded minimal default list and log a warning; do not disable FileSafe.  
ContractRef: ConfigKey:filesafe.bashGuard.customPatternsPath

AutoDecision: `approved_commands` matching is **exact** after normalization (`trim` + collapse whitespace). Do not use prefix/substring matching.  
ContractRef: ConfigKey:filesafe.approvedCommands

AutoDecision: For multi-line or chained commands (`\n`, `&&`, `;`, `||`, `|`), check each segment independently; if any segment is blocked, block the whole invocation.  
ContractRef: CodePath:puppet-master-rs/src/platforms/runner.rs#BaseRunner::execute_command

---

## 13. Enhancements

### 13.1 Git Destructive Commands Guard

Extend bash guard to block destructive git commands:

```rust
// Add to destructive-commands.txt
git\s+reset\s+--hard
git\s+push\s+.*--force
git\s+push\s+.*-f
git\s+branch\s+-D
git\s+clean\s+-fd
```

### 13.2 SQL Injection Pattern Detection

Detect SQL injection attempts in prompts:

```rust
// DRY:FN:check_sql_injection — Detect SQL injection patterns
pub fn check_sql_injection(prompt: &str) -> Result<(), GuardError> {
    // Check for common SQL injection patterns
    // UNION SELECT, DROP TABLE, etc.
    // On a match: Err(GuardError::CommandDenied { command_preview, rejected_segment, denial_code: "sql_injection_pattern_match" })
    // This is a prompt-stage refusal: it is logged as a diagnostic only, never as filesafe.command_denied (CV-550).
}
```

### 13.3 Rate Limiting for Blocked Commands

**Enhancement:** If an agent repeatedly tries destructive commands, temporarily increase guard strictness or block the agent.

```rust
// DRY:DATA:GuardRateLimiter — Rate limit guard violations
pub struct GuardRateLimiter {
    violations: HashMap<String, Vec<DateTime<Utc>>>,
    max_violations: usize,
    window_seconds: i64,
}
```

### 13.4 GUI Integration (configurable, easy on/off)

FileSafe settings must be **configurable in the GUI** and centrally inspectable. All FileSafe controls live in one place (dedicated FileSafe tab or clearly grouped section). Any control that reduces enforcement must route through explicit authenticated operator authorization, scoped duration/reason, and audit receipt.

**Required:**
- **Single entry point:** One FileSafe section or tab in Config. User can open it and see all FileSafe toggles at a glance.
- **Granular controls:** Separate visible state per feature so the user can inspect active enforcement and request scoped overrides where policy permits:
  - **Command blocklist** -- "Block destructive commands" (enforced/request scoped override). Override requires authenticated grant and audit receipt.
  - **Write scope** -- "Restrict writes to plan" (enforced/request scoped override). Missing or empty allowlist still blocks.
  - **Security filter** -- "Block sensitive files" (enforced/request scoped override). Missing baseline still blocks.
  Each feature can be toggled independently; optional sub-options (e.g. strict mode for Write scope) stay under that feature's subsection.
- **Override:** "Request destructive override" (with prominent warning) for Command blocklist. It never succeeds from UI state alone; it requires auth realm, operator identity, reason, scope, expiry, audit event, and receipt.
- **Optional:** Pattern path override.
- **Optional:** Pattern management (view/edit), event log viewer (browse blocked commands).
**Approved-commands list (Assistant chat):**
- Approve once is run-scoped. Add to approved list is an explicit person choice at an admissible owner home under F2-122/213 and PS-144. Path-independent commands may be Everywhere with declared Project additions; host/path-dependent commands are Computer/Project only.
- Use the existing safety.protection.approved-commands owner record and Settings preview/apply/rollback, with origin, revision and revoke/remove. No new durable list or independent YAML writer is created, and a YOLO skip never adds an entry.
- Runtime still uses exact normalized whole-command segments. A generic bash pattern suggestion or tool approval does not bypass FileSafe command identity, roots, secret/destructive policy or the exact structured Y1/grant exception.

**Widget reuse:** Use existing widgets from `src/widgets/` per DRY Method.

---

## 14. Historical note on moved context-compilation canon


The context-compilation and token-efficiency material that previously lived in this section is no longer canonical here.

`Plans/Prompt_Pipeline.md` is now the canonical owner for:
- context compilation algorithms
- delta context selection
- cache heuristics
- marker-file / compaction-aware reread behavior
- skill bundling and prompt-compaction policy

FileSafe remains responsible only for safety checks over the fully compiled prompt and related attachments after Prompt Pipeline assembly and before provider dispatch.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Tools.md

---

## 15. System Integration Analysis

### 15.1 Integration with BaseRunner

**Current Architecture:**
- `BaseRunner::execute_command()` spawns platform CLI processes
- Already has circuit breaker, quota manager, rate limiter, permission audit
- Guards fit naturally into the pre-execution check sequence

**Integration Points:**
```rust
// In BaseRunner::execute_command(), add guards BEFORE existing checks:
pub async fn execute_command(...) -> Result<ExecutionResult> {
    // 1. Circuit breaker check (existing)
    if self.circuit_breaker.is_open() { ... }

    // 2. QUOTA CHECK (existing)
    if let Err(e) = self.quota_manager.enforce_quota(...) { ... }

    // 3. RATE LIMIT (existing)
    self.rate_limiter.acquire(...).await?;

    // 4. Branch on guard choice (§10a). Path resolution, jail containment, pre-write
    // safe points, independent permissions, and audit run on BOTH paths. In accepted
    // No guards, skip only the three FileSafe blocking filters below (command blocklist,
    // write-scope filter, sensitivity filter) and their compiled-prompt equivalent.
    let guards_active = !request.has_accepted_no_guards();

    if guards_active {
        // Guarded dispatch path. Evaluate the actual normalized command segments with
        // the current request's evidence under §11.4. Reject the invocation on any denial.
        // command comes from the structured invocation after policy expansion. The
        // adapter supplies one normalized segment at a time, preserving shell boundaries.
        for command in command_segments {
            if let Err(e) = self.bash_guard.check_command(command, Some(request)) {
                // Emit the typed denial once, with its own denial_code (F2-116), before refusing.
                self.log_blocked_command(e.rejected_segment_or(command), &e).await;
                return Err(anyhow!("Command blocked: {}", e));
            }
        }
    }

    // Always resolve canonical paths, enforce jail containment, and capture pre-write safe points.
    let allowed_files = if guards_active {
        FileGuard::load_allowed_files_from_request(&request)?
    } else {
        HashSet::new()
    };
    // extract_file_paths_from_request returns the request's mutation targets only; attachment
    // reads were admitted at the §11.3 read boundary and consumed there, so they do not reach
    // these write checks.
    for file_path in self.extract_file_paths_from_request(&request)? {
        let resolved_path = if file_path.is_absolute() {
            file_path
        } else {
            request.working_directory.join(&file_path)
        };

        // §11.1.1 create-aware realpath-before-scope-check (both paths): an existing path
        // canonicalizes; a create target canonicalizes its nearest existing parent and appends
        // one normalized final segment. Fail closed on resolution error; recheck before mutation.
        let normalized_path = resolve_mutation_target(&resolved_path)
            .map_err(|e| GuardError::SymlinkResolution {
                original: resolved_path.clone(),
                reason: e.to_string(),
            })?;

        self.enforce_jail_containment(&normalized_path, &request.working_directory)?;
        self.prepare_pre_write_safe_point(&normalized_path, &request).await?;

        if guards_active {
            if let Err(e) = self.file_guard.check_file_write(
                &normalized_path, &request.working_directory, &allowed_files
            ) {
                return Err(anyhow!("File write blocked: {}", e));
            }
            if let Err(e) = self.security_filter.check_file_access(&normalized_path) {
                return Err(anyhow!("Sensitive file access blocked: {}", e));
            }
        }
    }

    // 5. PERMISSION AUDIT (existing)
    if let Some(ref audit) = self.permission_audit { ... }

    // 6. Continue with spawn logic...
}
```

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Architecture_Invariants.md

**Key integration rules:**
- Guards are initialized in `BaseRunner::new()` alongside other components
- All guards use `Arc<>` for thread-safe sharing
- Guard errors are logged via existing logging infrastructure.
- The pre-spawn write check processes write candidates independently of context-file admission. A context path becomes a write candidate when independently indicated by mutation input. Structured tool and resolved-path checks remain mandatory.
- Guard violations are logged to the canonical seglog event stream only. No `filesafe-events.jsonl` mirror is written (SP-339, DL-270); readers use `pm tail`, `pm db dump`, `pm inspect` or the record inspector, and `pm export` writes JSONL on request.
- Path resolution follows §11.1.1 through `resolve_mutation_target`: an existing path uses `canonicalize()`, and a create target canonicalizes its nearest existing parent and appends one normalized final segment; `canonicalize()` failure produces `GuardError::SymlinkResolution`, never a silent fallback to the unresolved path
- The fallback pattern `canonicalize().unwrap_or_else(|_| original_path)` is prohibited in all FileSafe-managed code paths

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Executor_Protocol.md

### 15.2 Integration with Orchestrator

**Current Architecture:**
- Orchestrator calls `BaseRunner::execute_command()` for each iteration
- Verification gates run AFTER iteration completion
- Gates check evidence, tests, acceptance criteria

**Integration Points:**

1. **Verification Gate Detection:**
    - Need to tag `ExecutionRequest` when it's a verification gate operation
    - AutoDecision: use `ExecutionRequest.env_vars["PUPPET_MASTER_OPERATION_TYPE"] = "verification_gate"` (no `tags` field)
    - Orchestrator sets this env var when calling runner for gate verification

```rust
// In orchestrator.rs, when running verification gate:
let mut request = ExecutionRequest::new(...);
request = request.with_env("PUPPET_MASTER_OPERATION_TYPE", "verification_gate");
```

2. **Gate Operation Detection:**
```rust
impl BaseRunner {
    // DRY:FN:is_verification_gate_operation — Check if request is a verification gate operation
    /// Classify the request for §11.4. The tag by itself grants no access.
    ///
    /// Verification gates may legitimately need destructive commands:
    /// - QA operations may reset test databases (`migrate:fresh`)
    /// - Security audits may need to read sensitive files
    /// - Performance tests may need to drop caches
    ///
    /// Returns true if request is tagged as verification gate operation.
    fn is_verification_gate_operation(&self, request: &ExecutionRequest) -> bool {
        // Check env var tag
        request.env_vars.get("PUPPET_MASTER_OPERATION_TYPE")
            .map(|v| v == "verification_gate")
            .unwrap_or(false)
    }
    
    // DRY:FN:is_interview_operation — Check if request is an interview operation
    /// Check if this is an interview operation
    ///
    /// Interview operations have no standing security-filter relaxation:
    /// - Research may need to read `.env` to understand config, with one SensitiveReadApproval per read (F2-129)
    /// - Architecture phase follows the same per-read approval rule for any sensitive file
    ///
    /// Returns true if request is tagged as interview operation.
    fn is_interview_operation(&self, request: &ExecutionRequest) -> bool {
        request.env_vars.get("PUPPET_MASTER_OPERATION_TYPE")
            .map(|v| v == "interview")
            .unwrap_or(false)
    }
    
    // DRY:FN:extract_file_paths_from_request — Extract file paths from ExecutionRequest
    /// Extract the mutation targets of an ExecutionRequest (Amended 2026-12-02, DL-2612)
    ///
    /// Looks for:
    /// 1. Structured write targets the invocation declares (tool-call or plan write set)
    /// 2. Never prompt text: a phrase with a write verb (e.g., "create src/auth.rs", "write to
    ///    config.yaml") is an advisory hint only, a negated instruction ("Do not edit X") is never a
    ///    target, and read references (context files consumed at attachment admission; quoted,
    ///    backticked or "file:" mentions) are never write targets
    /// 3. Files mentioned in extra_args
    /// A context-file reference alone is a read. A structured write target naming the same path
    /// still goes through all write and security checks.
    ///
    /// Returns the declared mutation targets to check.
    fn extract_file_paths_from_request(&self, request: &ExecutionRequest) -> Result<Vec<PathBuf>> {
        let mut paths = Vec::new();
        
        // 1. Structured write targets the invocation declares (tool-call or plan write set).
        //    Read attachments (context_files) were consumed at admission and are never write targets.
        paths.extend(structured_write_targets(request));
        
        // 2. Prompt text is never a source of dispatch write targets. Phrases such as "create FILE",
        //    "write to FILE" or "edit FILE" are advisory hints only (a preview may show them; they
        //    never reach FileGuard or the sensitivity filter), and a negated instruction such as
        //    "Do not edit X" never becomes a target.
        
        // 3. Extract from extra_args (may contain file paths)
        for arg in &request.extra_args {
            // Check if arg looks like a file path
            if arg.contains('/') || arg.contains('\\') || arg.ends_with(".rs") || arg.ends_with(".ts") {
                paths.push(PathBuf::from(arg));
            }
        }
        
        // Deduplicate
        paths.sort();
        paths.dedup();
        
        Ok(paths)
    }
}
```

3. **Write-scope plan integration:**
   - Write scope needs access to current task/subtask plan to know allowed files
   - Orchestrator should pass plan metadata to `ExecutionRequest`
   - AutoDecision: do not add an `allowed_files` field; pass allowed files via `ExecutionRequest.env_vars["PUPPET_MASTER_ALLOWED_FILES"]`

```rust
// In orchestrator.rs, when building ExecutionRequest:
let mut request = ExecutionRequest::new(...);
if let Some(allowed_files) = get_allowed_files_for_current_subtask(&tier_state) {
    // Pass to write scope via request metadata
    request = request.with_env("PUPPET_MASTER_ALLOWED_FILES", 
        serde_json::to_string(&allowed_files).unwrap_or_default());
}
```

### 15.3 Integration with Interview Flow

**Current Architecture:**
- Interview orchestrator spawns agents for research, validation, document generation
- Uses same `BaseRunner` infrastructure
- No special FileSafe considerations currently

**Integration Points:**

1. **Interview-Specific Guards:**
   - Research operations may need to read sensitive files (e.g., `.env` for understanding config); each such read is approved once, names the file and the reason, expires, and leaves a receipt in the log (F2-129)
   - Ask once for each sensitive reading. A refusal ends that reading. A later, separately requested reading needs its own decision.
   - Use the exact `interview` operation value from F2-113 to classify the request. The old `starts_with("interview_")` helper is retired source lineage and must not be copied as implementation guidance.

2. **Interview Config:**
   - Configure `strict_file_guard` explicitly in `InterviewGuiConfig.filesafe` to soften write-scope advisory reporting once a valid enforcement baseline exists. The default is false when no plan exists. Missing authoritative write-scope inputs still fail closed. Each sensitive read requires its own approval.
   ```rust
   pub struct InterviewGuiConfig {
       // ... existing fields ...
       pub filesafe: InterviewFileSafeConfig,
   }
   
   pub struct InterviewFileSafeConfig {
       pub strict_file_guard: bool,          // Default: false (no plan yet)
   }
   ```

### 15.4 Integration with Worktrees

**Current Architecture:**
- Worktrees are created per subtask for parallel execution
- `BaseRunner` receives `working_directory` which may be a worktree path
- Guards must operate in the correct working directory context

**Integration Points:**

1. **Worktree-aware write scope:**
   - Project Plan paths resolve against the admitted working_directory/worktree context; app planless tasks use finalized declarations within their chat/granted roots, never a fabricated Project root
   - Guards must resolve paths relative to `working_directory` (which may be a worktree)
   - Write-scope checks must account for worktree structure

```rust
impl FileGuard {
    pub fn check_file_write(&self, file_path: &Path, working_dir: &Path, allowed_files: &HashSet<PathBuf>) -> Result<(), GuardError> {
        // Resolve path relative to working directory
        let resolved_path = if file_path.is_absolute() {
            file_path.to_path_buf()
        } else {
            working_dir.join(file_path)
        };
        
        // §11.1.1 create-aware realpath-before-scope-check, the same resolver as dispatch: an existing
        // path canonicalizes; a create target canonicalizes its nearest existing parent and appends one
        // normalized final segment. Fail closed on resolution error; recheck before mutation.
        let normalized = resolve_mutation_target(&resolved_path)
            .map_err(|e| GuardError::SymlinkResolution {
                original: resolved_path.clone(),
                reason: e.to_string(),
            })?;
        
        // Check against allowed files (also normalized)
        // AutoDecision: match only against `allowed_files` computed from request metadata; FileGuard does not store request-scoped allowlists.
        // ...
    }
}
```

2. **Worktree Cleanup Coordination:**
   - Write-scope violations should not prevent worktree cleanup
   - MiscPlan cleanup should respect write-scope allowed files (don't delete allowed files)
   - Coordinate with `cleanup_after_execution` in runner contract
   - Structured gate details use `Plans/evidence.schema.json` (`/evidence.schema.json`) gate-specific blocks or a dedicated `wiring-evidence` block so machine-readable wiring results do not remain prose-only.
   - FileSafe treats `/schema` and `/evidence` promises as enforceable only when the machine-readable contract can represent the same guard, gate, or wiring outcome.

### 15.5 GUI Integration

**Authority:** **Plans/FinalGUISpec.md §7.4 (Advanced tab)** and **§7.16 (Assistant Chat)** are the canonical GUI spec. This section aligns FileSafe.md with that spec.

**Legacy architecture source-lineage:**
- Config view had 8 tabs: Tiers, Branching, Verification, Memory, Budgets, Advanced, Interview, YAML. This is a retired compatibility note only; live Settings placement follows FinalGUISpec §7.4.4 and the required Advanced-card placement below.
- Settings own values persist only at their declared level writer; GuiConfig is the resolved effective run view, and YAML is compatibility/import-export only (F2-134/141/213)
- Config is loaded by orchestrator via `ConfigManager`

**Required GUI Placement (FinalGUISpec §7.4):**
- FileSafe is **not** a separate tab. It lives under **Settings > Advanced** as a **collapsible card** titled **"FileSafe Guards"**.
- Same Advanced tab contains MCP Configuration, Tool permissions, and Other (experimental, cleanup, etc.). FileSafe is one collapsible card among these.

**1. FileSafe collapsible card (Advanced tab)**

- **Three independent enforcement controls** (product labels; internal keys remain `bash_guard` / `file_guard` / `security_filter`):
  - **"Block destructive commands"** -- Command blocklist state and scoped override request.
  - **"Restrict writes to plan"** -- Write scope state and scoped override request; empty/missing allowlist remains blocked.
  - **"Block sensitive files"** -- Security filter state and scoped override request; missing baseline remains blocked.
- **Override:** "Request destructive override" control with **prominent warning styling** (e.g. danger/warning variant per widget catalog).
- **Approved commands:** Existing owner list with explicit Everywhere/Computer/Project home, revision and person choice; scrollable entries, Remove and Add command manually use F2-122/213 and PS-144. Path/host identities never go Everywhere; no second YAML writer.
- **Optional:** Custom pattern path, pattern management (view/edit), **Event log viewer** (browse recent blocked commands): opens the log and audit inspector (F3-148) with the event-family filter set to FileSafe events, read from seglog (SP-339, DL-270); a row will open the record inspector (F3-666) once its own production wiring row lands. Help text names `pm tail` and `pm inspect` as the CLI equivalents. No FileSafe-only log file is read.
- **Widget reuse:** Use existing widgets from `src/widgets/` per DRY Method (e.g. `toggler`, `help_tooltip(tooltip_key, tooltip_variant, theme, scaled)`, `styled_button`). See `docs/gui-widget-catalog.md`. **Tooltip keys** (for localization and help system): `filesafe.bash_guard`, `filesafe.file_guard`, `filesafe.security_filter` (three toggles); optionally `filesafe.override`, `filesafe.approved_commands` for override toggle and approved list. Document in widget catalog or central tooltip doc.

**Effective config view:** GuiConfig.filesafe: FileSafeConfig retains BashGuardConfig/FileGuardConfig/SecurityFilterConfig and approved_commands: Vec<String>, populated by the one Settings resolver. F2-134/141/213 own the level-aware persistence and snapshot boundary; the view is not a second writer.

**2. Assistant Chat and YOLO (FinalGUISpec §7.16)**

- **YOLO + FileSafe:** When YOLO is enabled and FileSafe guards are active, show a **persistent warning chip** in the input toolbar: **"[!] YOLO active -- FileSafe guards still apply."**
- Amended 2026-12-01 (DL-2612). When No guards is active, the composer toolbar and active run header show `[!] No guards` on a tinted warning surface with icon and label. On hover or focus show `Safety guards are off for this run. Safe points and logs are still on. Click to change mode.` Selecting it opens the mode picker.
- **In-chat approval when blocked:** When FileSafe blocks a command during YOLO (or when a blocked command is shown in chat), display an **inline card** in the chat stream:
  - **Style:** Orange left border; command text in monospace; guard name that triggered (e.g. "Command blocklist").
  - **Actions:** **"Approve once"** requests authority for this invocation. **"Approve & add to list"** also saves an exact ordinary command approval. A saved entry never supplies a destructive grant, lease or build-resource identity.
  - **Timeout:** Card auto-dismisses after **60 seconds** with message "Timed out -- command skipped."
  - **Logging:** Blocked commands are logged to the FileSafe event log; accessible from Settings > Advanced (event log viewer or link).
- **Terminal (FinalGUISpec §7.16):** When a command is blocked by FileSafe, terminal output uses **RED** with prefix **"[BLOCKED] Blocked by FileSafe"**.

Amended 2026-10-09 (DL-181, DL-184): the blocked line is for a command an agent sent that FileSafe refused; it uses the active terminal scheme's red under the contrast floor (`Plans/FinalGUISpec.md#F3-642`) rather than a fixed RED, and the in-chat card above shows its state with a tinted surface and text label instead of an orange left border, which DL-184 bans (`Plans/DRY_Rules.md#DR-069`, `#F2-135`).

**3. Dashboard / status (FinalGUISpec §7.2)**

- **FileSafe status (optional):** Compact card showing guard count (e.g. "FileSafe: 3/3 guards active") with link to **Settings > Advanced > FileSafe**.

**4. Message enum and update flow**

- Add FileSafe-related messages (e.g. `FileSafeBashGuardToggled(bool)`, `FileSafeAllowDestructiveToggled(bool)`, `FileSafeFileGuardToggled(bool)`, `FileSafeFileGuardStrictToggled(bool)`, `FileSafeSecurityFilterToggled(bool)`, `FileSafeRemoveApprovedCommand(usize)`, `FileSafeAddApprovedCommandClicked`, `FileSafeAddApprovedCommand(String)`, `FileSafeViewEventLog`). Amended 2026-10-31 (DL-270): `FileSafeViewEventLog` opens the record inspector filtered to FileSafe event types, read from seglog (SP-339); FileSafe keeps no log file of its own.
- Config save: FileSafe changes persist with the rest of Advanced tab (Save Changes per tab or global).

**5. Config Wiring (Critical):**
- FileSafe config must be wired to `PuppetMasterConfig` (orchestrator config).
- Follow Option B pattern from `Plans/WorktreeGitImprovement.md` §5.2 (Chosen approach: Option B -- Build run config from GUI): build run config from GUI config at orchestrator start.
- Ensure FileSafe settings (and `approved_commands`) are available to `BaseRunner` initialization so the command blocklist whitelist is applied at runtime.

### 15.6 Integration with Verification Gates

**Current Architecture:**
- Verification gates run AFTER iteration completion
- Gates check evidence, run tests, verify acceptance criteria
- Gate operations may legitimately need destructive commands (e.g., test database resets)

**Integration Points:**

1. **Gate Operation Tagging:**
   - When orchestrator calls `run_verification_gate()`, tag the operation
   - Pass tag to `BaseRunner` via `ExecutionRequest`
   - Guards check tag before blocking

2. **Gate-Specific Allowances:**
   - QA operations may need `migrate:fresh` for test database setup
   - Security audits may need to read `.env` files
   - Add gate-specific override list:

```rust
pub struct FileSafeConfig {
    // ... existing fields ...
    pub gate_overrides: GateOverrideConfig,
}

pub struct GateOverrideConfig {
    pub qa_destructive_override_policy: ScopedOverridePolicy,
    pub security_audit_sensitive_access_policy: ScopedOverridePolicy,
}
```

3. **Gate Evidence Integration:**
   - Blocked commands should be logged as gate evidence
   - Add to `GateReport` if guard blocks occur during gate execution
   - Helps track FileSafe violations during verification
   - `GATE-010` must have a verification home for route-aware FileSafe checks: stale or `/degraded` revalidation, `allowed_action_ids[]`, blocked-action admissibility, route-payload mismatch, alias/deprecation findings, and passthrough/correlation failures use named machine-readable-detail arrays aligned with `GATE-011` and `GATE-012`, not text-heavy freeform `details`.

### 15.7 Integration with State Management
**Current Architecture:**
- State is managed via `prd.json`, `progress.txt`, `AGENTS.md`, and rewrite-owned runtime stores.
- Orchestrator tracks tier state, iterations, gate results, and child lineage.
- State persists across sessions.

**Integration Points:**

1. **FileSafe event state**
   - FileSafe history is canonical in seglog.
   - State snapshots, dashboards, or diagnostic mirrors derive from seglog or its projector state.
   - No standalone `filesafe-events.jsonl` file exists (SP-339, DL-270 retire it, even as a rebuildable mirror). FileSafe history is read through `pm tail`, `pm inspect`, `pm db dump` and the in-app record inspector; `pm export` writes JSONL on request.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md

2. **Guard configuration state**
   - Guard own values persist at their declared Settings owner level; GuiConfig/puppet-master.yaml is an effective/compatibility view, not live authority (F2-141/213).
   - Guard settings persist across sessions.
   - Default values remain safe (guards enabled by default).

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md

3. **Plan metadata for write scope**
   - Finalized allowed-file declarations come from the actual request producer: Project subtask/context or app task/working roots.
   - BaseRunner consumes canonical request metadata; no plan is fabricated for a planless thread.
   - Compare only canonical recorded paths within the actual worktree/Project or chat/granted roots, with exact Host/Environment and fresh F2-213 permission/safe-point evidence.

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md
### 15.8 Integration with Cleanup (MiscPlan)

**Current Architecture:**
- Cleanup runs `prepare_working_directory` and `cleanup_after_execution`
- Uses git clean with allowlist
- Write scope should coordinate with cleanup

**Integration Points:**

1. **Cleanup vs write scope:**
   - Cleanup removes untracked files (except allowlist)
   - Write scope blocks writes to files not in plan
   - These are complementary but need coordination:
     - Write scope blocks DURING execution
     - Cleanup removes files AFTER execution
     - Write-scope allowed files should be in cleanup allowlist

2. **Security Filter vs Cleanup:**
   - Cleanup should NEVER delete sensitive files (even if untracked)
   - Security filter patterns should be added to cleanup allowlist
   - Prevents accidental deletion of credentials

### 15.9 Gaps Identified


#### Gap 1: ExecutionRequest Metadata


**Issue:** No way to tag operations as verification gates, interview phases, etc.
**Impact:** Guards can't distinguish legitimate destructive operations
**Fix:** AutoDecision: use `ExecutionRequest.env_vars["PUPPET_MASTER_OPERATION_TYPE"]` (fixed values: `normal`, `verification_gate`, `interview`). (ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE)

#### Gap 2: Plan Metadata Access
**Issue:** Write scope needs current plan's allowed files list, but plans aren't accessible to `BaseRunner`
**Impact:** Write scope can't enforce plan boundaries
**Fix:** Pass plan metadata via `ExecutionRequest` or context files

#### Gap 3: Config Wiring
**Issue:** FileSafe config in GUI may not be wired to orchestrator config (same issue as WorktreeGitImprovement)
**Impact:** FileSafe settings from GUI won't be applied at runtime
**Fix:** Implement Option B config wiring (build run config from GUI at orchestrator start)

#### Gap 4: Worktree Path Resolution

**Issue:** Write-scope checks must resolve relative paths correctly in worktree context without trusting symlink aliases.

**Impact:** Inconsistent normalization can either block legitimate writes or allow writes outside the intended worktree scope.

**Resolved contract:** Normalize candidate paths relative to `working_directory`, then resolve `realpath()` before any scope check. If canonicalization fails, deny access. The real worktree root, not a symlink alias, is the base path for guard comparison.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/WorktreeGitImprovement.md

#### Gap 5: Interview Phase Detection
**Issue:** No way to detect interview operations, so a per-read approval cannot be tied to the interview that asked
**Impact:** Security filter blocks legitimate research operations until each read is approved
**Fix:** Tag interview operations in `ExecutionRequest`, and accept one approved read at a time in guards (F2-129)

#### Gap 6: Event Log Integration
**Issue:** FileSafe events logged separately from other events
**Impact:** Difficult to correlate FileSafe violations with execution context
**Fix:** Integrate with existing event logging system or add FileSafe events to gate reports

### 15.10 Potential Issues

#### Issue 1: False Positives in Documentation


**Problem:** Agents may include destructive commands in documentation or comments
**Risk:** Guards block legitimate documentation work
**Mitigation:** 
- Check prompt context (code block vs markdown)
- Allow override via environment variable
- Log all blocks for review and pattern refinement

#### Issue 2: Performance Impact
**Problem:** Pattern matching on every command adds latency
**Risk:** Slows down iteration execution
**Mitigation:**
- Compile regex patterns once at initialization
- Use efficient regex engine (Rust's `regex` crate)
- Benchmark and optimize hot paths
- Consider async guard checks if needed

#### Issue 3: Plan File List Completeness
**Problem:** Plans may not list all files that need to be written
**Risk:** Write scope too restrictive, blocks legitimate operations
**Mitigation:**
- Support wildcard patterns in plan file lists
- Allow directory-level permissions
- Provide clear error messages with override instructions
- Optional advisory mode may reduce non-authoritative warning severity only after a valid allowlist exists; missing or empty authoritative allowlists still block fail-closed.

#### Issue 4: Multi-Platform Prompt Parsing
**Problem:** Different platforms format prompts differently
**Risk:** Prompt content checking misses destructive commands
**Mitigation:**
- Platform-specific prompt parsers
- Fallback to simple pattern matching
- Test across all providers
- Document platform-specific behavior

#### Issue 5: Guard Initialization Failure
**Problem:** If guard initialization fails, execution may be blocked entirely
**Risk:** System unusable if pattern file corrupted or missing
**Mitigation:**
- Surface a typed startup/runtime diagnostic with `filesafe.guard_init_failed`
- Block the affected guarded execution path until an authenticated operator repairs the guard inputs or chooses an explicit scoped config-off state with audit receipt
- Doctor check validates guard initialization

### 15.11 Enhancements for Existing Systems


#### Enhancement 1: Doctor check for FileSafe
**Add to `src/doctor/checks/`:**
```rust
// DRY:FN:check_filesafe — Verify FileSafe guards are initialized correctly
pub fn check_filesafe() -> DoctorCheck {
    // Check pattern file exists and is readable
    // Check patterns compile as valid regex
    // Check guards initialize without errors
    // Check config is valid
}
```

#### Enhancement 2: FileSafe events in gate reports


**Enhance `GateReport` to include FileSafe violations:**
```rust
pub struct GateReport {
    // ... existing fields ...
    pub filesafe_violations: Vec<FileSafeViolation>,  // New field
}

pub struct FileSafeViolation {
    pub guard_type: String,  // "bash_guard", "file_guard", "security_filter"
    pub violation_type: String,  // "destructive_command", "file_not_in_plan", etc.
    pub details: String,
    pub timestamp: DateTime<Utc>,
    pub allowed: bool,  // Was override applied?
}
```

#### Enhancement 3: FileSafe metrics dashboard
**Add to GUI status/overview:**
- Count of blocked commands (total, by guard type)
- Most common violations
- Override usage statistics
- FileSafe event timeline

#### Enhancement 4: Plan File List Validation
**Enhance plan generation to include file lists:**
- Interview/planning phases should generate file lists for write scope
- Validate file lists are complete before execution
- Doctor check validates plan file lists

#### Enhancement 5: Guard Configuration Profiles
Allow different guard strictness by **runtime profile**, not by deprecated tier names.

```rust
pub struct FileSafeProfileSet {
    pub plan_read_only: FileSafeConfig,
    pub standard_execution: FileSafeConfig,
    pub debug_investigation: FileSafeConfig,
    pub delegated_child: FileSafeConfig,
    pub maintenance_recovery: FileSafeConfig,
}
```

Profile rules:
- `plan_read_only` is the strictest profile and denies mutation-capable execution except explicitly allowed read-only planning tools.
- `standard_execution` is the default for normal agent execution.
- `debug_investigation` allows bounded temporary instrumentation and cleanup-sensitive operations under stronger disclosure/logging rules.
- `delegated_child` may be narrower than its parent run based on the delegated work package.
- `maintenance_recovery` is reserved for restore/cleanup/recovery flows and must not silently broaden into general execution.

Profile selection derives from effective run mode, operation class, and target capabilities. It MUST NOT depend on legacy Phase/Task/Subtask/Iteration naming.

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md

### 15.12 Integration Checklist
This section is a resolved integration map for implementers. It does not reopen design questions; the owner sections above define the canonical FileSafe behavior.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/WorktreeGitImprovement.md

**ExecutionRequest integration**
- operation metadata continues to travel through `env_vars`, using `PUPPET_MASTER_OPERATION_TYPE` for operation classification and `PUPPET_MASTER_ALLOWED_FILES` for write-scope declarations
- FileSafe does not require new `ExecutionRequest` fields; every launch path that constructs an `ExecutionRequest` MUST populate those canonical env vars before BaseRunner executes the request

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/storage-plan.md

**BaseRunner integration**
- `BaseRunner` owns guard initialization, full rendered-command validation, write-scope checks, and security-filter checks before any managed spawn path executes
- helper functions such as `is_verification_gate_operation`, `is_interview_operation`, and `extract_file_paths_from_request` remain implementation obligations, not open design questions
- any FileSafe denial in BaseRunner surfaces a canonical blocked outcome and does not silently downgrade to a best-effort retry path

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md

**Orchestrator and interview integration**
- orchestrator-owned verification-gate operations tag their operation type, pass allowed-file metadata, and integrate FileSafe violations into gate reporting rather than inventing a parallel error channel
- interview-owned operations tag interview context explicitly; a sensitive read during an interview is approved one read at a time - the file is named, the reason stated, the approval expires, and a receipt is logged - and no stored setting relaxes the security filter for an interview (F2-129)

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/Permissions_System.md

**Worktree integration**
- canonical path/worktree guard behavior is already locked by this owner doc and `Plans/WorktreeGitImprovement.md`; implementers consume that canon rather than reopening it as checklist uncertainty
- candidate paths are normalized relative to `working_directory`, canonicalized with fail-closed behavior, compared against the real worktree root rather than a symlink alias, and rejected when unresolved-path aliases remain
- The stale TODOs for real-worktree-root comparison and unresolved-alias rejection are already-resolved owner canon; checklist prose must use this /cross-reference instead of presenting them as open TODO / TODOs.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md

**GUI and derived projections**
- `GuiConfig` carries FileSafe configuration, the Config surface owns FileSafe controls, and orchestrator startup consumes that config without inventing a second configuration path
- FileSafe-related UI messages remain projections over canonical runtime/FileSafe state
- any FileSafe event-log viewer is a derived projection only; seglog remains the canonical event source

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md
## 16. References

- **AGENTS.md:** DRY Method, platform_specs, Pre-Completion Verification Checklist
- **Plans/FinalGUISpec.md:** §7.4 (Settings > Advanced, FileSafe Guards card), §7.16 (Assistant Chat, YOLO + FileSafe, in-chat approval)
- **Plans/orchestrator-subagent-integration.md:** BaseRunner execution flow, verification gates, tier execution
- **Plans/interview-subagent-integration.md:** Interview execution flow, research operations
- **Plans/WorktreeGitImprovement.md:** Worktree execution context, path resolution, Option B config wiring
- **Plans/MiscPlan.md:** Cleanup policies, runner contract, file management
- **Plans/storage-plan.md:** Seglog, redb, analytics scan (for FileSafe event emission post-rewrite)
- **Plans/rewrite-tie-in-memo.md:** Central tool registry, patch pipeline, event stream alignment
- **puppet-master-rs/src/platforms/runner.rs:** BaseRunner implementation
- **puppet-master-rs/src/platforms/context_files.rs:** Context file handling, append_prompt_attachments
- **puppet-master-rs/src/config/gui_config.rs:** GUI config structure
- **puppet-master-rs/src/types/execution.rs:** ExecutionRequest structure
- **puppet-master-rs/src/core/orchestrator.rs:** Orchestrator execution flow
- **docs/gui-widget-catalog.md:** Widget reuse for FileSafe UI

---

## 17. Implementation Order and Dependencies


Use this section to derive a phased implementation plan. Dependencies are stated so an agent can order tasks and avoid gaps.

**Phase 1 -- Core guards (no GUI, no Assistant)**  
1. Create the `crates/puppet-master-core/src/filesafe/` module files listed in §9 Implementation Checklist.
2. Implement pattern loading (§2.3), bundled + project-local resolution (§2.2).  
3. Implement `BashGuard` (new, disabled, check_command, **commands_match** §2.2, approved_commands from config).  
4. Implement **check_prompt** and **extract_commands_from_prompt** (§11.3).  
5. Implement write-scope enforcement (**per-request update** §11.1, check-file-write behavior).  
6. Implement sensitive-file filtering (**default_sensitive_patterns** §11.2, check-file-access behavior).  
7. Add `FileSafeConfig` to `GuiConfig` and YAML (§2.4, §5.2); config load/save only (no UI yet).  
8. Integrate into **BaseRunner**: add guard fields, init in `new()` (with config from orchestrator when wired), in **execute_command()** call check_command (after building full command string), then compute `allowed_files` from request (§11.1), then check_file_write and check_file_access for extracted file paths.  
9. **ExecutionRequest:** ensure allowed files and operation type are passed via env_vars (`PUPPET_MASTER_ALLOWED_FILES`, `PUPPET_MASTER_OPERATION_TYPE`).  
10. Implement **extract_file_paths_from_request** (§15.2), **is_verification_gate_operation**, **is_interview_operation** (§15.2).  
11. In **platform runners** (e.g. Cursor): apply §11.3 at each actual context read (the security filter is skipped only for an accepted No guards YOLO run, §10a), then call **check_prompt** on the compiled prompt after **append_prompt_attachments** and before building args (also skipped only in accepted No guards). Use **PUPPET_MASTER_OPERATION_TYPE** to classify requests; apply the scoped grant rule in §11.4.
12. Event logging: **FileSafeEvent** struct (§6), write to seglog only. Build no `filesafe-events.jsonl` mirror (SP-339, DL-270). Test reads through `pm tail`, `pm db dump` and the record inspector; `pm export` covers JSONL on request.  
13. Pattern file: create `config/destructive-commands.txt` (§4); verify regexes.  
14. Unit tests: pattern match, commands_match, check_prompt extraction, FileGuard allowed/blocked, SecurityFilter, disabled/override behavior.

**Phase 2 -- Config wiring and GUI**  
15. Wire **GuiConfig::filesafe** → **PuppetMasterConfig::filesafe** at orchestrator start (Option B per `Plans/WorktreeGitImprovement.md` §5.2).  
16. Pass FileSafe config (and approved_commands) into BaseRunner construction.  
17. **Advanced tab:** Add **FileSafe Guards** collapsible card (§15.5, FinalGUISpec §7.4): three toggles, override with warning, approved commands list (scrollable, remove, optional add), optional event log link. Use existing widgets and help_tooltip keys.  
18. Message enum and update handlers for all FileSafe toggles and list actions.  
19. Persist approved_commands; ensure runtime blocklist checks whitelist from config.

**Phase 3 -- Assistant Chat and YOLO**  
20. In guarded YOLO with FileSafe guards active, show **warning chip** "[!] YOLO active -- FileSafe guards still apply." For accepted No guards, show the distinct "[!] No guards" warning under §15.5 and DL-2612 (FinalGUISpec §7.16).
21. **In-chat approval UI:** On block, show inline card (tinted surface and text label for its state, command in mono, guard name, "Approve once" / "Approve & add to list"), 60s timeout, log to event log.  
22. Terminal: on block, output the active terminal scheme's red under the contrast floor (`Plans/FinalGUISpec.md#F3-642`) with "[BLOCKED] Blocked by FileSafe".  
23. Optional: Dashboard FileSafe status card with link to Settings > Advanced.

**Phase 4 -- Prompt Pipeline-owned context compilation follow-up**  
24. Implement context compiler, delta context, cache, handoff schemas, compaction marker, and skill bundling from `Plans/Prompt_Pipeline.md`; FileSafe participates only through compiled-prompt safety checks and event logging integration.

**Risks and mitigations:**  
- **Gap -- plan metadata:** Orchestrator must set allowed files on each ExecutionRequest for write scope; implement **get_allowed_files_for_current_subtask** and pass via env or request field (§15.9 Gap 2).  
- **Worktree paths (resolved):** Path normalization and symlink handling are specified by §11.1.1 (realpath-before-scope-check invariant) and §11.1.3 (case-folding and probe-file detection contract), including the OC-FILE-201/202 symlink-scope pair.
- **False positives:** Log all blocks; allow override and approved list; tune patterns from feedback (§12.2).

---

**End of Implementation Plan**

## Runtime Blocked-State Integration Addendum (2026-03-08)

### 1. FileSafe outcomes are first-class blocked outcomes


FileSafe decisions must integrate with the shared runtime blocked taxonomy.

Required rule:
- a FileSafe block becomes `blocked_reason_code = filesafe_blocked`
- it is not an execution failure and is not auto-retryable

### 2. Recovery options

When FileSafe allows user recovery, runtime/UI surfaces must expose exact options.
- Per DL-430, a FileSafe block saves only its dedicated FileSafe refusal entry and never emits `tool.denied`; general tool-denial history is reserved for policy or user refusals. The tool view shows the FileSafe reason and ordered allowed recovery actions using the normalized `filesafe_blocked` outcome taxonomy. The block is distinct from execution failure and is never retried automatically.
- Blocked-state payloads use `blocked_reason_code`, ordered `allowed_action_ids[]`, `blocked_sequence`, `preserved_local_work`, `requires_safe_point_restore?`, prerequisite metadata, `failure_class?`, `timeout_class?`, `wait_state_class?` and `detail_ref?`; the optional class fields appear only when the block's origin or known wait justifies them, and deprecated field names such as `allowed_actions[]` and `blocked_reason` must not appear in new canonical schemas.
- Graph-local `Retry/Replan/Reopen/Approve/Deny` and `/Replan/Reopen/Approve/Deny` labels normalize to canonical `cmd.runtime` / `cmd.runtime.*` recovery commands before display or persistence.
- `/interview` and `/remediation` flows use the shared `failure_class`, `blocked_reason_code`, and `allowed_action_ids[]` taxonomy; wizard/interview blocked-state is persistent runtime state, not thread-local conversational metadata.
- Durable FileSafe event families include switch outcomes such as `threshold_preemptive_switch` and `no eligible backup` instead of relying only on notification copy.
- Account-pressure and switching outcomes preserve projected pressure before hard failure, confidence `/source`, soft vs hard switching, `no-backup-account`, `policy-disallowed`, and role/account interactions so FileSafe recovery does not flatten guard-relevant `/account` state into a generic denial.
- non-blocking pressure remains advisory until it changes execution authority: use a warning banner, optional toast, and quiet period first, and escalate further only if the condition becomes execution-blocking.
- Bulk recovery actions require exact target preview: retry-many-node, graph-patch-multiple-scope, approve-many-`HITL` `/runtime` blocked actions, and cleanup `/remove` over live lanes or `/worktrees` must not share one generic confirm.
- `UI_Command_Catalog.md` (`UI_Command_Catalog`) is a projection over canonical FileSafe `/recovery` payloads; catalog copy must not contradict the runtime action IDs or allowed-action ordering.
- Attention routing for blocked state includes Dashboard, Orchestrator, and `chat-thread` surfaces for `live-run` status, Docker `/registry` side effects, FileSafe blocks, and optional `HITL` boundaries.

Allowed examples:
- `Approve once`
- `Approve & add to list`
- `Cancel`

If recovery is not allowed for the specific guard, the runtime must say so explicitly.

### 3. Event and analytics requirements

FileSafe event payloads must remain rich enough for both analytics and runtime recovery surfaces.

The closed v2 payloads are selected by the event family registry under DL-2301, DL-2305 and DL-2306. Both denial payloads require `schema_version`, `operation_id`, `scope`, `ts`, `guard_type`, `denial_code`, `project_id` (nullable per scope), and `execution_context`.
- CV-550 (`filesafe.command_denied`) also requires `command_preview` and `normalized_command_identity`. It carries `pattern_matched` when the command matched a pattern.
- CV-555 (`filesafe.path_denied`) also requires `path_preview`, `path_kind`, and `operation`.
- Either denial may carry `run_id`, `worktree_id`, and ordered `allowed_action_ids[]` for applicable recovery under its selected schema. CV-554 (`filesafe.guard_init_failed`) uses its own diagnostic payload.

Resolve all required, nullable and optional fields through the selected schema for the exact family and scope.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md
### 4. Safe-point interaction


A FileSafe block that occurs before execution does not consume a mutation safe point and does not require rollback.

### 5. Acceptance criteria

- FileSafe blocks appear as blocked outcomes with explicit reason codes.
- FileSafe blocks are not auto-retried.
- Recovery-capable FileSafe blocks present exact allowed actions.
- FileSafe analytics data remains usable after runtime integration.
## FileSafe Blocked Outcome Alignment Addendum (2026-03-09)

FileSafe denials that stop execution are blocked outcomes, not generic execution failures.

### Required behavior
- classify as `blocked_reason_code = filesafe_blocked`
- preserve completed local work when safe to do so
- emit allowed recovery actions such as inspect denial, change policy, or rerun
- require safe-point restore before retry when policy says the workspace must be rolled back to a known baseline

FileSafe must not silently convert a denial into a retryable transient error.
## FileSafe Runtime Blocked and Restore Override Consolidation Addendum (2026-03-09)


This section defines fileSafe Action Mapping and Persistence.

### Shared runtime fields
FileSafe blocked payloads MUST use the canonical blocked payload:
- `blocked_reason_code = filesafe_blocked`
- `allowed_action_ids[]`
- `blocked_sequence`
- `preserved_local_work`
- `requires_safe_point_restore?`
- prerequisite metadata
- `failure_class?`, `timeout_class?` and `wait_state_class?` only when the block's origin or known wait justifies them
- `detail_ref?`

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md

### Shared vs local actions
Shared runtime action IDs remain the canonical recovery families. Labels such as `Approve and add to allowlist` and `Edit and retry` are FileSafe-local affordances layered on top of shared actions and metadata. They are not new shared runtime action IDs unless the global action enum explicitly adopts them.

Required rules:
- runtime-facing FileSafe blocks use canonical `blocked_reason_code` plus ordered `allowed_action_ids[]`
- FileSafe blocked-action recovery maps to `approve_once`, `filesafe_add_rule`, and `open_filesafe_settings` when the current surface can safely offer them; user-facing copy may say approve once/add rule/open FileSafe settings, but the runtime payload keeps the canonical action IDs.
- `recovery_options[]` and `allowed_actions[]` are not canonical shared runtime fields
- child runs blocked by FileSafe remain child runs with canonical lineage and status history
- rerun and restore behavior must preserve canonical child/run/worktree identities

### Restore override
`filesafe_blocked` is not retryable by default.

If a mutation-capable attempt performed local changes before the FileSafe block was finalized, the blocked projection MUST expose:
- `preserved_local_work = true`
- `requires_safe_point_restore = true`

When `requires_safe_point_restore = true`, the only legal rerun path is `restore_safe_point_then_retry`.

The rerun action is admissible only after storage returns one verified canonical `sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}` record and durable proof that the blocked recovery hold protects its manifest, blobs, transaction lineage, and named worktree. FileSafe executes the exact-replace transaction in §11.1.2b; it does not interpret `restore_safe_point_then_retry` as merge, best-effort checkout, or retry-before-restore. Missing/corrupt snapshot material changes the episode to recovery-unavailable, preserves local work, and leaves ordinary retry illegal.

### Persistence
A FileSafe block is a persistent blocked runtime episode until resolved or superseded.

When the episode requires safe-point restore, the blocked episode, safe-point refs, and blocked hold are one storage-defined durability unit before the sole recovery action is exposed. A nonterminal restore transaction is reconstructed before ordinary Executor dispatch or janitor cleanup. FileSafe requests hold release only after `resolved`, `superseded_with_verified_successor`, or explicit `abandoned_by_user`, and never because of age, process exit, archival, worktree unbinding, or missing cleanup material.

Context-shaping and handoff rule:
- FileSafe does not define alternate child continuity or alternate memory behavior.
- any rerun or restore after FileSafe denial uses canonical handoff reconstruction.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/FileSafe.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### F2-002 - FileSafe Document Authority And Status

```yaml
plan_unit_id: F2-002
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe.md is a Plan Document Only implementation plan for Puppet Master with CRITICAL
  priority, deterministic defaults under Decision_Policy, and no open questions while retaining
  FileSafe as the source for the described safety policy.
gui_related: false
gui_classification_reason: >-
  This unit records document governance and status rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Guard initialization failure emits a typed startup/runtime diagnostic and blocks affected command/file execution instead of disabling the guard."
- "Missing or empty command/path allowlists and missing destructive baselines fail closed regardless of strict_mode."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_document_authority_and_status
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0001"
preserved_exact_tokens:
- "FileSafe -- Implementation Plan"
- "Puppet Master"
- "No open questions"
- "deterministic defaults"
- "CRITICAL"
- "Plan Document Only"
- "Plans/DRY_Rules.md"
- "Plans/Contracts_V0.md"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "FileSafe.md follows DRY_Rules and references SSOT contracts in Contracts_V0."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-003 - DRY Implementation Compliance

```yaml
plan_unit_id: F2-003
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe implementation work must follow DRY principles by tagging reusable functions, data
  structures, and helpers, using platform_specs functions for platform data instead of hardcoding,
  and checking the GUI widget catalog before creating new UI widgets.
gui_related: true
gui_classification_reason: >-
  The span includes the user-visible docs/gui-widget-catalog.md UI widget creation rule.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Approving git status does not approve git status && rm -rf /."
- "Approved-command UI stores exact normalized command identities rather than prefixes or shell fragments."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: dry_implementation_compliance
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0002"
preserved_exact_tokens:
- "// DRY:FN:<name>"
- "// DRY:DATA:<name>"
- "// DRY:HELPER:<name>"
- "platform_specs::"
- "docs/gui-widget-catalog.md"
- "never hardcode"
- "All code in this plan MUST follow DRY principles."
negative_constraints:
- "Platform data must use platform_specs:: functions and must not be hardcoded."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-004 - Rewrite Era FileSafe Authority Boundary

```yaml
plan_unit_id: F2-004
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  In the rewrite, FileSafe remains authoritative only for safety policy and is implemented
  primarily through the central tool registry and policy engine, the patch/apply/verify/rollback
  pipeline, and canonical seglog guard events while Prompt Pipeline owns context compilation and
  related heuristics.
gui_related: false
gui_classification_reason: >-
  This unit defines safety-policy and runtime ownership boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe mutation is applied through the patch/apply/verify/rollback pipeline, and its guard events land on the canonical seglog event stream."
- "Context compilation and its related heuristics belong to Prompt Pipeline rather than to FileSafe."
- "FileSafe's authority reaches no further than safety policy, exercised through the central tool registry and policy engine."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: rewrite_era_filesafe_authority_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "FileSafe safety policy only"
- "central tool registry + policy engine"
- "permissions, validation, and normalized tool outcomes"
- "patch/apply/verify/rollback pipeline"
- "canonical seglog event stream"
- "Context compilation"
- "Prompt_Pipeline.md"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Prompt_Pipeline.md owns context compilation, delta-context selection, cache heuristics, marker files, skill bundling, and compaction strategy."
- "FileSafe may reference adjacent flows only to define where safety checks run against compiled output."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-005 - Guard Ready Adjacent Inputs And Fail Closed Seams

```yaml
plan_unit_id: F2-005
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe consumes adjacent owner-doc contracts only as guard-visible inputs for mutation
  authorization, rollback, reveal/open routing, runtime dispatch, recovery, or event logging, and
  it fails closed when required inputs are absent or stale while packet-level elaboration remains
  non-authoritative until owners expose guard-ready contracts.
gui_related: false
gui_classification_reason: >-
  This unit defines guard input contracts and fail-closed seams.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When a required guard-visible input is absent or stale, the mutation does not proceed: FileSafe fails closed."
- "Adjacent owner-doc contracts reach FileSafe only as guard-visible inputs for mutation authorization, rollback, reveal/open routing, runtime dispatch, recovery or event logging."
- "Which inputs mutation authorization, rollback, routing and recovery each need before they run has provenance: gap; gap_note: F2-005 names those seams but not the inputs each requires."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: guard_ready_adjacent_inputs_and_fail_closed_seams
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "FileManager shared-buffer /file-tree behavior"
- "preview /file-type behavior"
- "/cache/offline/LSP/degraded-state"
- "/watchers/degraded-state"
- "/snapshot"
- "/trust/fallback"
- "Guard-visible inputs"
- "/open/reveal/save"
- "/dirty/recovery/on-disk"
- "/undo"
- "/redo"
- "/symlink/case-sensitivity"
- "/IME/accessibility"
- "/browser/session"
- "/webview"
- "search-in-diff"
- "heat-map"
- "/change-marker"
negative_constraints:
- "FileSafe must fail closed when guard-visible inputs are absent or stale."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "External implementation-reference findings do not create FileSafe ownership over FileManager, FinalGUI, preview/browser, terminal, platform-adapter, diff/review, SSH/remote, preview/media, drag/drop, or file explorer correctness."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-006 - Portable Rust And Slint Guard Boundary

```yaml
plan_unit_id: F2-006
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe implementation guidance keeps a hard boundary between portable product ideas and
  implementation patterns tied to Electron or DOM-heavy stacks so guard logic, canonicalization,
  mutation safety, durability, atomic write, optimistic concurrency, and event logging remain safe
  for Rust + Slint across macOS, Linux, and Windows.
gui_related: false
gui_classification_reason: >-
  This unit constrains implementation portability rather than visual behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Guard logic, canonicalization and event logging run on Rust + Slint across macOS, Linux and Windows, and no guard path needs a DOM process, browser storage or an Electron-only lifecycle."
- "A FileSafe write is atomic, so an interrupted write leaves the file at either its old content or its new content."
- "A managed rewrite whose pre-promote target state no longer matches its captured read_revision aborts with error.concurrent_edit_conflict and returns the structured reconciliation result rather than overwriting the newer content."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: portable_rust_and_slint_guard_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "Rust + Slint"
- "macOS/Linux/Windows"
- "DOM process"
- "browser storage"
- "Electron-only lifecycle behavior"
- "Guard logic"
- "canonicalization"
- "mutation-safety"
- "/durability"
- "atomic write"
- "optimistic concurrency"
- "event logging"
negative_constraints:
- "FileSafe guard behavior must not depend on DOM process, browser storage, or Electron-only lifecycle behavior."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-007 - Command And Route Input Normalization

```yaml
plan_unit_id: F2-007
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Cross-surface commands and routing/open seams are guard-visible only when arguments derive from
  shared route schemas and owner-doc contracts; route_target must not carry source-buffer
  realization details, file/evidence and attempt/generated surfaces must expose first-class
  identity, and open-by-identity plus wiring normalization must come from owner docs.
gui_related: false
gui_classification_reason: >-
  This unit defines route and command verification inputs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: command_and_route_input_normalization
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "cmd.orchestrator.open_in_source_control"
- "shared route schema"
- "custom arg shapes"
- "route_target"
- "source-buffer"
- "/file/evidence"
- "/attempt/generated"
- "/open-by-identity"
- "/wiring"
negative_constraints:
- "route_target must not carry source-buffer realization details."
- "Open-by-identity and wiring normalization must come from owner-doc contracts rather than addendum-only concepts."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Cross-surface command argument shapes are guard-visible inputs, not separate FileSafe command contracts."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-008 - Projection Trust And Hostability Context

```yaml
plan_unit_id: F2-008
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Projection trust and hostability become FileSafe guard-visible context when actions launch from FinalGUISpec,
  Widget_System.md, or Orchestrator_Page.md, requiring trust-state coverage for projection-backed tabs, widgets and
  panels, terminal widget identity, Dashboard and Progress hostability, filters, focused-run scope, and widget-local
  display config.
  Amended 2026-10-09 (DL-181): terminal widget identity means the terminal tab's identity in the universal panels, its
  panel tab id and its terminal_session_id (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`).
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible shell, projection, widget, tab, and hostability context needed
  for safe FileSafe actions.
split_recommended: false
depends_on:
- DL-181
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An action launched from FinalGUISpec, Widget_System.md or Orchestrator_Page.md carries trust-state coverage for the projection-backed tab, widget or panel it came from."
- "Terminal widget identity is the terminal tab's identity in the universal panels, its panel tab id and its terminal_session_id."
- "Dashboard and Progress hostability, filters, focused-run scope and widget-local display config travel with the launch as guard-visible context."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: projection_trust_and_hostability_context
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "trust-state"
- "FinalGUISpec"
- "Widget_System.md"
- "Orchestrator_Page.md"
- "projection-backed tabs"
- "/widgets/panels"
- "terminal widget identity"
- "/Dashboard"
- "Progress hostability"
- "page/tab/global"
- "/tab/global"
- "focused-run"
- "widget-local display config"
negative_constraints: []
compatibility_only_notes:
- "terminal widget identity is the lineage name for the terminal tab's identity since 2026-10-09 (DL-181)."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-181): terminal widget identity reads as the terminal tab's panel tab id and terminal_session_id."
owner_boundary_notes:
- "FinalGUISpec, Widget_System.md, and Orchestrator_Page.md provide projection and hostability context that FileSafe consumes when relevant to guard decisions."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-009 - Runtime Blocked Identity And Decision Authority

```yaml
plan_unit_id: F2-009
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Orchestrator live-status dependencies for FileSafe-relevant actions bind through canonical
  runtime blocked identity, request-centric HITL bindings and blocked-projection bindings cannot
  compete, and Decision_Policy.md remains the authority for concern acknowledgements, promotion
  revocation, corroboration outcomes, and blocked-state ownership before guard recovery or
  promotion-related actions are allowed.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked identity and decision authority rather than presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A request-centric HITL binding and a blocked-projection binding for the same blocked runtime do not compete: one canonical runtime blocked identity carries it."
- "Concern acknowledgements, promotion revocation, corroboration outcomes and blocked-state ownership come from Decision_Policy.md before a guard recovery or promotion-related action runs."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_blocked_identity_and_decision_authority
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "live-status"
- "canonical runtime blocked identity"
- "HITL"
- "blocked-projection bindings"
- "Decision_Policy.md"
- "concerns"
- "revoke promotions"
- "corroboration outcomes"
- "blocked states"
- "guard recovery"
negative_constraints:
- "Request-centric HITL bindings and blocked-projection bindings cannot compete or decide recovery authority independently."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Decision_Policy.md owns concern acknowledgement, promotion revocation, corroboration outcomes, and blocked states under the overseer model."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-010 - Ordered Open By Identity Reconciliation And Spec Integrity

```yaml
plan_unit_id: F2-010
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe treats routing/open-by-identity reconciliation as ordered rather than broad invention:
  close the owner-doc structural gap, then command and wiring normalization, then accept bounded
  stale consumer reconciliations as guard-ready inputs; runtime-era concepts are insufficient
  until registration, verification, or routing owners expose them, and missing owner sections are
  spec-integrity failures when FileSafe relies on them.
gui_related: false
gui_classification_reason: >-
  This unit defines spec integrity and reconciliation ordering.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Reconciliation runs in order: the owner-doc structural gap closes first, then command and wiring normalization, and only then are bounded stale consumer reconciliations accepted as guard-ready inputs."
- "A missing owner section that FileSafe relies on is recorded as a spec-integrity failure."
- "A runtime-era concept stays insufficient until its registration, verification or routing owner exposes it."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: ordered_open_by_identity_reconciliation_and_spec_integrity
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "routing/open-by-identity tranche"
- "ordered reconciliation"
- "owner-doc structural gap"
- "command/wiring normalization gap"
- "runtime-era"
- "/verification/routing"
- "spec-integrity"
- "Orchestrator_Page.md"
- "runtime-artifact schemas"
- "command catalog references"
negative_constraints:
- "FileSafe must record missing owner sections as spec-integrity failures when relying on those claims for guard-visible routing or verification."
compatibility_only_notes: []
stale_retired_dispositions:
- "Stale consumer reconciliations are accepted only after owner-doc structural and command/wiring gaps are closed."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-011 - Execution Transport Guard Boundary

```yaml
plan_unit_id: F2-011
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Execution/runtime transport remains a separate seam with explicit request, response, and error
  ownership before spawn, and FileSafe may block terminal-first, Unix-native, browser-runner,
  auth, polling, asset serving, persistence, remote bootstrap, packaging, startup, or
  portability-dependent paths that bypass canonical scope, recovery, or event logging.
gui_related: false
gui_classification_reason: >-
  This unit defines execution transport safety boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe holds authority to block a terminal-first, Unix-native, browser-runner, auth, polling, asset-serving, persistence, remote bootstrap, packaging or startup path that bypasses canonical scope, recovery or event logging."
- "Execution/runtime transport stays a separate seam whose request, response and error ownership is explicit before spawn."
- "Which component owns request, response and error for a spawn has provenance: gap; gap_note: F2-011 requires explicit ownership before spawn without naming the owner."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: execution_transport_guard_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0003"
preserved_exact_tokens:
- "Execution/runtime transport"
- "request/response/error ownership"
- "terminal-first"
- "Unix-native"
- "single-snippet"
- "/browser-runner"
- "/bin/sh"
- "Unix signals"
- "VTE/TTY"
- "/input/cursor/selection"
- "IME"
- "/reveal"
- "/compile"
- "/auth"
- "/polling"
- "asset serving"
- "remote /bootstrap"
- "packaging/startup"
negative_constraints:
- "FileSafe may block execution/runtime paths that bypass canonical scope, recovery, or event logging."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-012 - Canonical Guardrail Summary And Prompt Boundary

```yaml
plan_unit_id: F2-012
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe is the canonical guardrail layer for blocking destructive commands, constraining write
  scope, filtering sensitive access, validating compiled prompt content, and recording guard
  outcomes in the canonical event stream, while Prompt_Pipeline.md owns context selection and
  compilation algorithms and doc-change mutation authority is narrowed to Contracts_V0 payloads
  plus FileSafe guard outcomes.
gui_related: false
gui_classification_reason: >-
  This unit defines guardrail and prompt-boundary contracts.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A destructive command is blocked, a write outside the allowed scope is constrained and a sensitive file access is filtered, and each of those guard outcomes is recorded in the canonical event stream."
- "Doc-change mutation authority rests on Contracts_V0 payloads plus FileSafe guard outcomes, and a doc that only consumes those records mints no competing authority."
- "Context selection and compilation algorithms stay with Prompt_Pipeline.md, so FileSafe validates the compiled prompt without choosing the context."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: canonical_guardrail_summary_and_prompt_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0004"
preserved_exact_tokens:
- "canonical guardrail layer"
- "blocks destructive commands"
- "constrains write scope"
- "filters sensitive file access"
- "validates compiled prompt content"
- "canonical event stream"
- "Prompt/context compilation"
- "structured attachments"
- "run/node/attempt identity"
- "Doc-change mutation surfaces"
- "Contracts_V0.md"
negative_constraints:
- "Other docs may consume doc-change mutation records but must not mint a competing doc-change authority."
compatibility_only_notes:
- "Prompt/context compilation is adjacent but separately owned by Prompt_Pipeline.md."
stale_retired_dispositions: []
owner_boundary_notes:
- "Prompt_Pipeline.md owns run/work-package/node/attempt-scoped context selection, delta compilation, cache heuristics, skill bundling, and compaction behavior."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-013 - Core FileSafe Function Set

```yaml
plan_unit_id: F2-013
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Part A FileSafe owns the core guard function set: command blocklist, write scope, security
  filter, compiled prompt checking, and verification/override integration.
gui_related: false
gui_classification_reason: >-
  This unit enumerates core safety functions rather than UI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With the command guard enabled, a destructive segment matching the blocklist is denied before spawn when it has no exact approved-command match, current override or authorized structured exception."
- "With prompt checking enabled, FileSafe checks the fully assembled prompt before provider dispatch."
- "An application destructive override requires a durable scope-bound owner receipt, an authenticated operator, a reason and expiry."
- "With FileSafe write-scope enforcement active, a write whose path escapes its admitted root through a symlink is refused."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: core_filesafe_function_set
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0005"
preserved_exact_tokens:
- "Part A -- FileSafe"
- "FileSafe: Command blocklist"
- "FileSafe: Write scope"
- "FileSafe: Security filter"
- "Compiled prompt checking"
- "Verification and override integration"
- "canonical allowed-file scope"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Permissions_System.md, Tools.md, and Run_Modes.md are referenced for permissions, tooling, and run-mode behavior."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-014 - Compiled Context Safety Boundary

```yaml
plan_unit_id: F2-014
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Part B FileSafe checks the fully compiled prompt after Prompt Pipeline assembly and before
  provider dispatch, validates structured attachments, forwarded document selections, and file
  references against security and write-scope policy, and emits structured allow/block outcomes to
  seglog.
gui_related: false
gui_classification_reason: >-
  This unit governs prompt-dispatch safety checks rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The fully compiled prompt is checked after Prompt Pipeline assembly and before provider dispatch, so a blocked prompt is never the one the provider receives."
- "A structured attachment, forwarded document selection or file reference that fails security or write-scope policy yields a structured block outcome in seglog."
- "A prompt that passes validation emits its structured allow outcome to seglog on the same stream."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: compiled_context_safety_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0006"
preserved_exact_tokens:
- "Part B -- Compiled-context safety boundary"
- "fully compiled prompt"
- "after Prompt Pipeline assembly"
- "before provider dispatch"
- "structured attachments"
- "forwarded document selections"
- "file references"
- "allow/block outcomes"
- "seglog"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Prompt_Pipeline.md owns assembly; FileSafe owns the post-assembly safety boundary before provider dispatch."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-015 - Three Layer Defense And Pre Execution Primacy

```yaml
plan_unit_id: F2-015
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe architecture uses a three-layer defense with pre-execution guard, agent prompt rules,
  and post-execution audit, and Layer 1 is primary because it blocks destructive commands before
  execution regardless of model behavior.
gui_related: false
gui_classification_reason: >-
  This unit defines guard architecture rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A destructive command is blocked before execution whatever the model asked for, because the pre-execution guard is the primary layer."
- "A destructive command that the agent prompt rules fail to prevent is still stopped by the pre-execution guard before it runs."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: three_layer_defense_and_pre_execution_primacy
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0009"
preserved_exact_tokens:
- "Pre-execution guard"
- "Agent prompt rules"
- "Post-execution audit"
- "Deterministic (regex match)"
- "Probabilistic (model compliance)"
- "Layer 1 is the fix"
- "Before every Bash/command call"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-016 - Effective Runtime Configuration Rendering

```yaml
plan_unit_id: F2-016
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe GUI configuration recomputes predicted requested and effective state for
  effective-runtime interactions when provider, account, model, threshold, or effort settings
  change, preserving account/model/threshold/effort context and keeping inherit/override,
  requested/effective, and provider honored/skipped/clamped states visually distinct.
gui_related: true
gui_classification_reason: >-
  This unit governs visible FileSafe GUI configuration state and labels.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Changing the provider, account, model, threshold or effort re-renders the predicted requested and effective state in the FileSafe GUI configuration."
- "The inherit/override, requested/effective and provider honored/skipped/clamped labels stay distinct, so one toggle state never stands for all three."
- "The recomputed state keeps the account, model, threshold and effort context it was rendered from."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: effective_runtime_configuration_rendering
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0010"
preserved_exact_tokens:
- "FileSafe GUI configuration"
- "requested/effective"
- "/account/model/threshold/effort"
- "inherit/override"
- "honored/skipped/clamped"
- "/override"
- "/effective"
- "/skipped/clamped"
negative_constraints:
- "inherit/override, requested/effective, and provider honored/skipped/clamped labels must not be collapsed into one toggle state."
compatibility_only_notes: []
stale_retired_dispositions:
- "FileSafe GUI configuration must not show stale requested/effective state after provider/account/model/threshold/effort changes."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-017 - Runtime Identity And Provider Account Normalization

```yaml
plan_unit_id: F2-017
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Runtime snapshots may include model, auth, and account credentials, but FileSafe also records
  non-provider operational identities when write scope, prompt safety, or recovery depends on
  account, instruction bundle, runtime binding, lane, or policy layer, and it consumes shared
  provider_account_id identity rather than minting local provider or account IDs.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime identity and guard logging contracts.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A guard log or runtime snapshot that names an account carries the shared provider_account_id identity and mints no local provider or account ID."
- "Where write scope, prompt safety or recovery depends on the account, instruction bundle, runtime binding, lane or policy layer, the runtime snapshot records that non-provider operational identity."
- "Execution correlation does not drift back to tier-era labels, and tier_id stays human-readable grouping metadata only."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_identity_and_provider_account_normalization
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0010"
preserved_exact_tokens:
- "/model/auth/account"
- "provider_account_id"
- "account, instruction bundle, runtime binding, lane, or policy layer"
- "guard logs"
- "runtime snapshots"
- "tier_id"
negative_constraints:
- "FileSafe must not mint local provider/account IDs for guard logs or runtime snapshots."
- "Execution correlation must not drift back to tier-era labels; tier_id is human-readable grouping metadata only."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-018 - Lane Aware Model And Worktree Isolation Inputs

```yaml
plan_unit_id: F2-018
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Model and provider enforcement is lane-aware, a Security Lane may require a specific model
  before FileSafe allows execution, and WorktreeGitImprovement.md owns worktree strategy so source
  labels, explicit no-worktrees, and per-subtask worktrees cannot override FileSafe guard-visible
  isolation.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime lane and worktree isolation policy.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When the Security Lane requires a specific model, FileSafe allows execution only with that model."
- "A source label, an explicit no-worktrees setting or a per-subtask worktree cannot override the guard-visible isolation FileSafe sees."
- "Worktree strategy stays with WorktreeGitImprovement.md, and FileSafe consumes only its isolation input."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: lane_aware_model_and_worktree_isolation_inputs
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0010"
preserved_exact_tokens:
- "Security Lane"
- "Plans/Models_System.md"
- "Plans/WorktreeGitImprovement.md"
- "chain-wizard-flexibility"
- "chain-wizard-flexibility.md"
- "no-worktrees"
- "per-subtask worktrees"
- "guard-visible isolation contract"
negative_constraints:
- "Source labels, explicit no-worktrees, and per-subtask worktrees cannot override FileSafe guard-visible isolation."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Worktree strategy is resolved by Plans/WorktreeGitImprovement.md."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-019 - Multi Node Role Specific Write Scope

```yaml
plan_unit_id: F2-019
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe write scope is multi-node and role-specific: sharded node scopes under
  puppet-master/project/plan_graph/ and /project/plan_graph/ map by Task/Subtask/Iteration, active
  node or work package, and allowed-file metadata rather than one monolithic puppet-master plan
  file.
gui_related: false
gui_classification_reason: >-
  This unit defines write-scope policy and allowed-file metadata.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "For a Project node-bound request, the role and active node or work package determine which sharded allowed-file declarations apply. A relative declaration is resolved from the explicit working_directory on the actual Host and checked against the admitted root."
- "For planless application work, FileSafe derives the allowed files from the finalized task and its actual admitted roots without requiring Project plan-graph metadata."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: multi_node_role_specific_write_scope
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0010"
preserved_exact_tokens:
- "multi-node and role-specific"
- "puppet-master/project/plan_graph/"
- "/project/plan_graph/"
- "/Task/Subtask/Iteration"
- "active node/work package"
- "allowed-file metadata"
- "one monolithic puppet-master plan file"
negative_constraints:
- "FileSafe write scope must not collapse to one monolithic puppet-master plan file."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-020 - Account Instruction Runtime Override Policy

```yaml
plan_unit_id: F2-020
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Agent-Config shell ownership remains in FinalGUISpec.md, but FileSafe configuration carries
  account/instruction/runtime context when guard decisions depend on it, and provider-specific
  divergence requires an explicit Manual Override toggle before FileSafe permits behavior outside
  the shared state model.
gui_related: true
gui_classification_reason: >-
  This unit governs visible Agent-Config shell state and Manual Override behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe permits provider-specific divergence only after the explicit Manual Override toggle is set."
- "The FileSafe configuration carries account, instruction and runtime context wherever a guard decision depends on it."
- "Agent-Config shell ownership stays with FinalGUISpec.md, so FileSafe reads that shell instead of owning it."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: account_instruction_runtime_override_policy
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0010"
preserved_exact_tokens:
- "Agent-Config"
- "Plans/FinalGUISpec.md"
- "/account/instruction/runtime"
- "Manual Override"
- "provider-specific divergence"
- "provider-specific GUI wording/flows"
- "account/runtime model"
negative_constraints:
- "Provider-specific divergence requires an explicit Manual Override toggle before FileSafe allows behavior that departs from the shared state model."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "FinalGUISpec.md owns Agent-Config shell state; FileSafe consumes the account/instruction/runtime contract for write-scope and prompt-safety decisions."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-021 - BaseRunner Pre Spawn Guard Hook

```yaml
plan_unit_id: F2-021
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The guard integration point is before process spawn in BaseRunner::execute_command, where
  bash_guard.check_command blocks destructive commands and returns a Destructive command blocked
  error; the old puppet-master-rs path is preserved as a legacy implementation reference that must
  be validated against the Rust + Slint rebuild before implementation.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime integration and legacy codepath reference.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A destructive command reaching BaseRunner::execute_command is blocked before the process is spawned, and the call returns the Destructive command blocked error."
- "The guard check sits before process spawn in BaseRunner::execute_command rather than after the command has run."
- "The old puppet-master-rs path counts only as a legacy implementation reference and is validated against the Rust + Slint rebuild before implementation."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_pre_spawn_guard_hook
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0011"
preserved_exact_tokens:
- "BaseRunner::execute_command()"
- "puppet-master-rs/src/platforms/runner.rs"
- "CodePath:puppet-master-rs/src/platforms/runner.rs#BaseRunner::execute_command"
- "bash_guard.check_command"
- "Destructive command blocked"
- "Before spawning the process"
- "line ~266"
negative_constraints: []
compatibility_only_notes:
- "The puppet-master-rs CodePath is preserved as legacy/path reference and must be validated against the Rust + Slint rebuild before implementation."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-022 - Startup And Orchestrator Guard Initialization

```yaml
plan_unit_id: F2-022
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  At startup, the app loads GuiConfig, extracts FileSafeConfig, validates fail-closed guard
  prerequisites, and stores validated config; when the orchestrator starts, it builds runtime
  config from validated GUI config, resolves FileSafe guard inputs and canonical roots, and passes
  FileSafe config into runner construction.
gui_related: false
gui_classification_reason: >-
  This unit defines startup and orchestrator guard initialization flow.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "On startup with defaults selected, the app extracts FileSafeConfig and validates guard prerequisites before storing the effective configuration in app state."
- "When the orchestrator starts, the runner receives the FileSafe configuration built from the validated GUI view after guard inputs and canonical roots have been resolved."
- "For an admitted run, the FileSafe values come from the Settings resolver for its context and are resolved once for its immutable run snapshot."
- "If a required guard cannot initialize, the affected execution path stays blocked. Runner construction does not turn the failed guard off."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: startup_and_orchestrator_guard_initialization
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0013"
preserved_exact_tokens:
- "GuiConfig"
- "FileSafeConfig"
- "fail-closed guard prerequisites"
- "app state"
- "orchestrator starts"
- "validated GUI config"
- "FileSafe guard inputs"
- "canonical roots"
- "runner construction"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Tools.md, Permissions_System.md, Architecture_Invariants.md, orchestrator-subagent-integration.md, Run_Modes.md, and storage-plan.md supply referenced contracts."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-023 - Runtime Guard Construction And Request Binding

```yaml
plan_unit_id: F2-023
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  When BaseRunner is created, FileSafe initializes BashGuard, FileGuard, and SecurityFilter as
  shared runtime objects only after initialization succeeds; per ExecutionRequest, it binds
  canonical allowed-file scope, resolves root/path mode, runs checks before provider process spawn
  or tool dispatch, and emits structured allow/block outcomes to the canonical event stream.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime guard lifecycle and request binding.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "BashGuard, FileGuard and SecurityFilter are initialized as shared runtime objects when BaseRunner is created, and only after initialization succeeds."
- "For each ExecutionRequest the guards bind the canonical allowed-file scope and resolve the canonical root and path mode before any check runs."
- "Checks run before provider process spawn or tool dispatch, and each emits a structured allow or block outcome to the canonical event stream."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_guard_construction_and_request_binding
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0013"
preserved_exact_tokens:
- "BaseRunner"
- "BashGuard"
- "FileGuard"
- "SecurityFilter"
- "shared runtime objects"
- "ExecutionRequest"
- "canonical allowed-file scope"
- "canonical root"
- "path mode"
- "provider process spawn"
- "tool dispatch"
- "structured allow/block outcomes"
- "canonical event stream"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Contracts_V0.md, Tools.md, storage-plan.md, and Runtime_Artifacts_Panel.md provide referenced contracts for guard outcomes and event state."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-024 - Fail Closed Config Scope And Pattern Handling

```yaml
plan_unit_id: F2-024
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe fail-closed handling blocks affected execution paths when a guard cannot initialize,
  allows unreadable external pattern sources only when a bundled canonical baseline, or the
  approved embedded fallback baseline of §4.1 when the bundled file cannot be loaded, remains
  trustworthy, fails requests closed when canonical-root or scope resolution fails, and permits
  invalid config to normalize only to stricter safe defaults.
gui_related: false
gui_classification_reason: >-
  This unit defines fail-closed safety behavior for guard initialization, external pattern
  sources, and request scope resolution.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Guard initialization failure emits filesafe.guard_init_failed and blocks affected command/file execution instead of disabling the guard."
- "Missing or empty command/path allowlists and missing destructive baselines fail closed regardless of strict_mode."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: fail_closed_config_scope_and_pattern_handling
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0013"
preserved_exact_tokens:
- "Fail-closed error handling"
- "guard cannot initialize"
- "structured startup/runtime error"
- "configured external pattern source is unreadable"
- "bundled canonical baseline"
- "no trustworthy baseline"
- "canonical-root or scope resolution fails"
- "stricter safe default"
- "MUST NOT silently widen authority"
negative_constraints:
- "Invalid config may normalize only to a stricter safe default; it MUST NOT silently widen authority."
- "If no trustworthy baseline exists, destructive-command execution remains blocked."
- "Canonical-root or scope resolution failure must fail closed instead of guessing case mode or write scope."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-025 - FileSafe Module Layout

```yaml
plan_unit_id: F2-025
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The FileSafe module layout is under crates/puppet-master-core/src/filesafe with mod.rs, types.rs, scope.rs,
  bash_guard.rs, snapshot.rs, and validator.rs, and scope.rs owns scope and canonical-path
  enforcement.
gui_related: false
gui_classification_reason: >-
  This unit defines module architecture and source layout.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The FileSafe module under crates/puppet-master-core/src/filesafe contains mod.rs, types.rs, scope.rs, bash_guard.rs, snapshot.rs and validator.rs."
- "Scope and canonical-path enforcement reside in scope.rs. For two requests with different admitted file sets, BaseRunner binds the canonical allowed-file scope separately for each ExecutionRequest."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_module_layout
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0014"
preserved_exact_tokens:
- "crates/puppet-master-core/src/filesafe/"
- "mod.rs"
- "types.rs"
- "scope.rs"
- "bash_guard.rs"
- "snapshot.rs"
- "validator.rs"
- "Scope and canonical-path enforcement"
- "Module Declaration"
- "pub mod bash_guard"
- "pub mod scope"
- "pub mod snapshot"
- "pub mod types"
- "pub mod validator"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-026 - Destructive Pattern Source Resolution And Exports

```yaml
plan_unit_id: F2-026
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Destructive command pattern sources always load the mandatory bundled (or approved embedded
  fallback) baseline first and append optional custom path or project-specific
  .puppet-master/destructive-commands.local.txt patterns additively to the admitted baseline
  vector (never replacing the baseline), with bundled/runtime/project-specific locations preserved and
  fail-closed behavior if no trustworthy baseline exists; mod.rs re-exports BashGuard and
  GuardError.
gui_related: false
gui_classification_reason: >-
  This unit defines pattern source resolution and public guard exports.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With both Computer and Project pattern additions configured, the effective guard retains bundled mandatory protection along with both sets of additions."
- "When no trustworthy pattern baseline can be initialized, affected execution paths remain blocked."
- "Code using the FileSafe module can import BashGuard and GuardError from its module root."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: destructive_pattern_source_resolution_and_exports
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0014"
preserved_exact_tokens:
- "Bundled"
- "Runtime"
- "Project-specific"
- ".puppet-master/destructive-commands.local.txt"
- "Resolution order"
- "Custom path → Project-specific → Bundled baseline"
- "fail closed"
- "pub use bash_guard::{BashGuard, GuardError};"
- "FileSafe — guards for preventing destructive operations"
negative_constraints:
- "Pattern resolution must fail closed if no trustworthy baseline exists."
- "Project-specific or custom pattern files append additively to the mandatory baseline and must never replace it."
compatibility_only_notes: []
stale_retired_dispositions:
- 'The earlier "Custom path → Project-specific → Bundled baseline" single-file replacement order is retired; the mandatory bundled or embedded fallback baseline always loads first.'
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-027 - BashGuard State And GuardError Taxonomy

```yaml
plan_unit_id: F2-027
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BashGuard models the command blocklist state, including regex patterns, authenticated destructive
  override receipts, enabled state, exact approved command list, and GuardError variants for guard
  init failure, destructive commands, command denial, out-of-plan files, path denial, sensitive file
  access, and parse errors.
gui_related: false
gui_classification_reason: >-
  This unit defines backend guard data and error taxonomy rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When BashGuard is enabled, an unapproved destructive segment matching the blocklist yields GuardError::DestructiveCommand before spawn if it has neither a current override nor an admitted structured exception."
- "In the exact approved-command list, trimming and whitespace normalization permit a whole-command match. A prefix or substring alone does not match."
- "BashGuard state carries the regex patterns, the enabled flag, the exact approved command list and the authenticated destructive override receipts."
- "For an application destructive override, the durable scope-bound owner receipt identifies the authenticated operator, reason and expiry."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: bashguard_state_and_guarderror_taxonomy
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "DRY:DATA:BashGuard"
- "BashGuard"
- "patterns: Vec<Regex>"
- "destructive_override"
- "enabled"
- "approved_commands: Vec<String>"
- "GuardError"
- "GuardInitFailed"
- "DestructiveCommand"
- "CommandDenied"
- "FileNotInPlan"
- "PathDenied"
- "SensitiveFileAccess"
- "ParseError"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This is a FileSafe guard model and not GUI configuration ownership."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-028 - BashGuard Initialization And Fail Closed Baseline Selection

```yaml
plan_unit_id: F2-028
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BashGuard initialization always loads the mandatory bundled destructive-command baseline
  (puppet-master-rs/config/destructive-commands.txt, or the approved embedded fallback baseline
  under §4.1 when the bundled file is unavailable) and appends optional config_path or
  project-specific .puppet-master/destructive-commands.local.txt patterns to the admitted
  baseline vector; a project or custom file never replaces the baseline, so documented
  resets such as migrate:fresh still require a grant when a project addition is loaded. It also
  loads FileSafeConfig-approved commands and an optional authenticated destructive-override grant;
  PUPPET_MASTER_ALLOW_DESTRUCTIVE is only a request signal, and initialization fails closed when
  no trustworthy pattern baseline is available.
gui_related: false
gui_classification_reason: >-
  This unit defines backend guard initialization and baseline selection.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 alone never authorizes destructive execution."
- "A destructive override requires authenticated operator identity, auth realm, reason, scope, expiry, audit event, and receipt."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: bashguard_initialization_and_fail_closed_baseline_selection
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "DRY:FN:new"
- "config_path"
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE"
- ".puppet-master/destructive-commands.local.txt"
- "puppet-master-rs/config/destructive-commands.txt"
- "load_patterns"
- "Pattern file not found"
- "Fail closed until a trustworthy baseline is available"
- "enabled = true"
- "Populated from FileSafeConfig"
negative_constraints:
- "No trustworthy destructive-command baseline means initialization error and fail-closed behavior."
- "Environment variables must not be treated as sufficient destructive override authority."
- "Project-specific or custom pattern files append additively to the mandatory bundled or approved fallback baseline and must never replace it."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-029 - Bundled Pattern File Lookup Fallbacks

```yaml
plan_unit_id: F2-029
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Bundled destructive-command pattern lookup searches development/build, binary-relative,
  config-relative, and executable-relative locations and returns a fallback path for the caller to
  handle when no candidate exists.
gui_related: false
gui_classification_reason: >-
  This unit defines bundled pattern lookup behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: bundled_pattern_file_lookup_fallbacks
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "DRY:FN:find_bundled_patterns_file"
- "puppet-master-rs/config/destructive-commands.txt"
- "../config/destructive-commands.txt"
- "config/destructive-commands.txt"
- "std::env::current_exe"
- "caller will handle missing file"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This unit records concrete lookup behavior and does not duplicate the broader pattern-source authority carried by F2-026."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-030 - Deliberate Disabled Guard State

```yaml
plan_unit_id: F2-030
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'An explicitly configured-off BashGuard state is only for authenticated, auditable, scoped operator grants,
  initializes with empty patterns and approved commands, carries the current override receipt, and must not be used as
  an initialization-failure fallback. DL-259, Jared 2026-10-31: D8 A: onboarding has one FileSafe switch, default on,
  covering command blocklist, write scope, security filter and pre-write safe points together. Individual controls remain
  in Settings. The switch expresses a requested owner configuration, never approval to bypass a required guard, an absent
  allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence. Mandatory
  policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently turns
  a guard off.'
gui_related: false
gui_classification_reason: >-
  This unit defines backend disabled guard state.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- Explicit config-off state cannot be constructed without a current override receipt.
- Initialization failure does not construct a config-off guard state.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- 'DL-259, Jared 2026-10-31: D8 A: onboarding has one FileSafe switch, default on, covering command blocklist, write
  scope, security filter and pre-write safe points together. Individual controls remain in Settings. The switch expresses
  a requested owner configuration, never approval to bypass a required guard, an absent allowlist/baseline, failed canonical-path
  resolution, failed initialization or failed safe-point persistence. Mandatory policy and effective guard state win;
  a refused change stays refused with a clear reason. No failure silently turns a guard off.'
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: deliberate_disabled_guard_state
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "DRY:FN:explicit_config_off"
- "explicitly configured-off guard instance"
- "deliberate config-off states"
- "not init-failure fallback"
- "enabled: false"
- "patterns: Vec::new()"
- "destructive_override"
negative_constraints:
- "Disabled guard state must not be used as fallback for initialization failure."
- "Config-off guard state must not exist without authenticated operator scope and receipt."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-031 - Command Blocklist Evaluation And Error Emission

```yaml
plan_unit_id: F2-031
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  With guards active, check_command classifies each normalized segment before consulting approved_commands.
  For pattern.is_match(command), only a scoped, current destructive_override or exact F2-213 action permits
  that segment. Otherwise return GuardError::DestructiveCommand with command and pattern. After destructive
  classification, consulting ordinary saved approvals uses exact commands_match against approved_commands;
  any mismatch returns GuardError::CommandDenied with denial_code approved_command_identity_mismatch (F2-116).
  check_command only returns the typed error to its caller: the dispatch-time caller records
  filesafe.command_denied (F2-041, CV-550), and a prompt-stage caller logs a diagnostic only.
gui_related: false
gui_classification_reason: >-
  This unit defines command-evaluation behavior and error emission.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "A prefix bypass such as approving git status must reject git status && rm -rf /."
- "Destructive override emits requested/granted/denied audit events and a receipt before execution."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: command_blocklist_evaluation_and_error_emission
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "check_command"
- "destructive_override"
- "approved_commands"
- "commands_match"
- "pattern.is_match(command)"
- "GuardError::DestructiveCommand"
- "command"
- "pattern"
negative_constraints:
- "Saved commands cannot authorize a destructive match."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-032 - Approved Command Exact Normalization Boundary

```yaml
plan_unit_id: F2-032
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  commands_match normalizes approved and actual commands with trim and whitespace collapsing, then
  permits only exact command-identity equality; prefix, substring, starts_with, shell-fragment, and
  chained-command expansion matching are retired source-lineage only and forbidden in active canon.
gui_related: false
gui_classification_reason: >-
  This unit records backend command-normalization source lineage and compatibility constraints.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Approved command git status does not approve git status && rm -rf /."
- "Retired prefix-match snippets cannot be copied as implementation guidance."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: approved_command_exact_normalization_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0015"
preserved_exact_tokens:
- "DRY:HELPER:commands_match"
- "exact match"
- "prefix match"
- "normalized whitespace"
- "trim"
- "split_whitespace"
- "c == a"
negative_constraints:
- "Do not use prefix, substring, starts_with, shell-fragment, or chained-command expansion matching for approved_commands."
compatibility_only_notes:
- "The historical starts_with implementation is retired source-lineage only because live FileSafe canon requires exact approved_commands matching after normalization."
stale_retired_dispositions:
- "Prefix/substring approved-command matching is stale relative to later FileSafe exact-match canon."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-033 - Pattern File Parsing And Fail Fast Regex Validation

```yaml
plan_unit_id: F2-033
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  load_patterns reads one destructive-command regex pattern per non-empty non-comment line,
  applies case-insensitive matching, preserves full-command-string matching, reports invalid regex
  errors with file and line details, and fails fast rather than silently ignoring invalid
  patterns.
gui_related: false
gui_classification_reason: >-
  This unit defines pattern parser behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Given a pattern file with blank lines, hash-prefixed comments and two valid regex lines, load_patterns loads the two regexes and applies each case-insensitively to the full command string."
- "An invalid regex stops loading and is reported as an invalid regex pattern error carrying file and line details, instead of the pattern being dropped silently."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: pattern_file_parsing_and_fail_fast_regex_validation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0016"
preserved_exact_tokens:
- "DRY:FN:load_patterns"
- "One regex pattern per line"
- "Lines starting with #"
- "Empty lines are ignored"
- "(?i)"
- "full command string"
- "artisan\\s+migrate:(fresh|reset|refresh)"
- "Invalid patterns stop loading (fail-fast)"
- "Invalid regex pattern"
- "No patterns loaded"
negative_constraints:
- "Invalid regex patterns must fail fast rather than being silently ignored."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-034 - Default And Local Pattern Merge Behavior

```yaml
plan_unit_id: F2-034
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  load_patterns_with_merge loads default bundled patterns first, optionally loads and appends
  local patterns when a local file exists, keeps duplicate patterns without deduplication, and
  reports local-pattern loading failures. It is a file-to-file utility: BashGuard::new appends
  local patterns to the already admitted baseline vector instead, so the same append also works
  on the embedded fallback (§4.1).
gui_related: false
gui_classification_reason: >-
  This unit defines default/local pattern merge behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: default_and_local_pattern_merge_behavior
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0016"
preserved_exact_tokens:
- "DRY:FN:load_patterns_with_merge"
- "default_file"
- "local_file"
- "Loads default patterns first"
- "local file exists"
- "appends local patterns"
- "Duplicate patterns are kept (no deduplication)"
- "Failed to load local patterns"
- "Merged {} local patterns"
negative_constraints: []
compatibility_only_notes:
- "The next FileSafe configuration span contains additive-only config behavior for missing or unreadable custom paths, so this helper’s local-file error semantics require reconciliation there."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-035 - Backward Compatible FileSafe Config Keys And GUI Labels

```yaml
plan_unit_id: F2-035
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe configuration keeps internal bash_guard and file_guard keys for compatibility while GUI
  labels expose Command blocklist, Write scope, and Security filter, and approved_commands are
  commands approved from Assistant chat that users can add or remove in settings.
gui_related: true
gui_classification_reason: >-
  This unit preserves GUI labels and settings-surface vocabulary for FileSafe configuration.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The configuration keeps the internal bash_guard and file_guard keys while the GUI labels read Command blocklist, Write scope and Security filter."
- "An Assistant-chat block offers a run-scoped Approve once and a separate Add to approved list, and only the explicit Add to approved list at an admissible owner home puts the command in approved_commands, where the user can remove it in settings."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: backward_compatible_filesafe_config_keys_and_gui_labels
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0017"
preserved_exact_tokens:
- "bash_guard"
- "file_guard"
- "Command blocklist"
- "Write scope"
- "Security filter"
- "approved_commands"
- "Commands approved from Assistant chat"
- "user can add/remove in settings"
- "Config keys remain `bash_guard` / `file_guard` for backward compatibility"
negative_constraints: []
compatibility_only_notes:
- "Config keys remain bash_guard / file_guard for backward compatibility while GUI labels use Command blocklist, Write scope, and Security filter."
stale_retired_dispositions: []
owner_boundary_notes:
- "FileSafe owns guard config semantics; visual settings rendering remains a GUI consumer boundary."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-036 - FileSafe Config Defaults And Strict Guard Baselines

```yaml
plan_unit_id: F2-036
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafeConfig contains BashGuardConfig, FileGuardConfig, SecurityFilterConfig, and
  approved_commands; defaults keep guards enabled, destructive_override_requested false,
  destructive_override_receipt_ref absent, file guard strict_mode true, and a security filter
  with no interview setting, so a sensitive read is approved one read at a time (F2-129).
gui_related: false
gui_classification_reason: >-
  This unit defines backend configuration defaults and strict guard baselines.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A fresh FileSafeConfig has the guards enabled, destructive_override_requested false, no destructive_override_receipt_ref and strict_mode true."
- "Under default settings the file guard blocks rather than warns."
- "The default SecurityFilter remains strict for interviews and its configuration exposes no setting that relaxes that posture for interviews."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_config_defaults_and_strict_guard_baselines
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0017"
preserved_exact_tokens:
- "FileSafeConfig"
- "BashGuardConfig"
- "FileGuardConfig"
- "SecurityFilterConfig"
- "enabled: true"
- "destructive_override_requested: false"
- "destructive_override_receipt_ref: None"
- "strict_mode: true"
- "allow_during_interview: false"
- "default_true"
- "Default: block, not warn"
- "Default: strict even during interview"
negative_constraints:
- "The default FileGuard mode is block, not warn-only."
- "The default SecurityFilter posture is strict for an interview as for any other run, and no setting relaxes it."
compatibility_only_notes:
- "The tokens allow_during_interview: false and Default: strict even during interview are retired lineage since 2026-12-01 (CEN1, DL-2608); the security filter keeps no interview setting and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-037 - GuiConfig To PuppetMasterConfig Runtime Bridge

```yaml
plan_unit_id: F2-037
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The orchestrator reads PuppetMasterConfig YAML rather than GuiConfig and follows the
  WorktreeGitImprovement Option B pattern by building run config from GuiConfig::filesafe into
  PuppetMasterConfig::filesafe and passing FileSafe config to BaseRunner::new via orchestrator
  context.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime config transfer rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: guiconfig_to_puppetmasterconfig_runtime_bridge
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0017"
preserved_exact_tokens:
- "PuppetMasterConfig"
- "YAML"
- "GuiConfig"
- "Option B -- Build run config from GUI"
- "GuiConfig::filesafe"
- "PuppetMasterConfig::filesafe"
- "BaseRunner::new()"
- "puppet-master-rs/src/config/gui_config.rs"
- "puppet-master-rs/src/types/config.rs"
negative_constraints: []
compatibility_only_notes:
- "puppet-master-rs code paths are legacy/path references that must be validated against the Rust + Slint rebuild before implementation."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-038 - FileSafe YAML Keys And Additive Custom Patterns Path

```yaml
plan_unit_id: F2-038
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe YAML uses bashGuard, fileGuard, securityFilter, and approvedCommands keys;
  customPatternsPath and .puppet-master/destructive-commands.local.txt are additive-only
  (appended to the admitted mandatory bundled or approved fallback baseline vector and
  never replacing it), so missing or unreadable custom pattern files are ignored when
  bundled patterns, or the approved embedded fallback (§4.1) when the bundled file cannot be
  loaded, remain available and must not disable FileSafe.
gui_related: false
gui_classification_reason: >-
  This unit defines config file and guard behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The FileSafe compatibility YAML view represents its guard settings with bashGuard, fileGuard, securityFilter and approvedCommands."
- "With FileSafe enabled and trustworthy bundled protection available, a missing customPatternsPath file cannot disable the guard or remove the bundled protection."
- "With FileSafe enabled, if bundled patterns cannot be loaded but the approved embedded fallback is available, an unreadable optional pattern file leaves the guard enabled and the fallback baseline in force."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_yaml_keys_and_additive_custom_patterns_path
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0017"
preserved_exact_tokens:
- "bashGuard"
- "fileGuard"
- "securityFilter"
- "approvedCommands"
- "customPatternsPath"
- ".puppet-master/destructive-commands.local.txt"
- "additive-only"
- "missing/unreadable"
- "bundled patterns"
- "do not disable FileSafe"
- "PolicyRule:Plans/Decision_Policy.md§2"
negative_constraints:
- "Optional custom patterns may be ignored only when bundled baseline remains available, or the approved embedded fallback baseline (§4.1) when the bundled file cannot be loaded; missing or unreadable custom paths must not disable FileSafe."
compatibility_only_notes:
- "Reconcile additive-only customPatternsPath behavior with F2-034 local-pattern failure semantics."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-039 - BaseRunner Guard Attachment And Scope Placeholders

```yaml
plan_unit_id: F2-039
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner attaches BashGuard, initializes it from the mandatory bundled or approved fallback
  destructive-command baseline plus additive project-specific patterns when present (never
  replacing the baseline), and also initializes write-scope and security-filter placeholders for
  per-request population.
gui_related: false
gui_classification_reason: >-
  This unit defines backend runner guard attachment behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "After successful runner initialization, BaseRunner has a BashGuard. For a Project with local additions, that guard retains the mandatory baseline and any configured additive Computer patterns alongside the Project patterns."
- "Given two requests with different allowed files, BaseRunner binds each request’s canonical write scope independently and the shared FileGuard holds no mutable allowed_files list."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_guard_attachment_and_scope_placeholders
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0019"
preserved_exact_tokens:
- "use crate::filesafe::BashGuard"
- "bash_guard: Arc<BashGuard>"
- ".puppet-master/destructive-commands.local.txt"
- "FileGuard::new(HashSet::new(), true)"
- "SecurityFilter::new()"
- "Pattern file resolution: try project-specific, then bundled"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'The earlier "Pattern file resolution: try project-specific, then bundled" replacement order is retired; project-specific patterns append additively on top of the mandatory baseline.'
owner_boundary_notes:
- "This unit adds later example details and does not replace F2-021 pre-spawn authority or F2-023 runtime guard construction."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-040 - Initialization Failure Disabled Fallback Compatibility Boundary

```yaml
plan_unit_id: F2-040
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The BaseRunner example includes disabled fallbacks for failed bash guard and security filter
  initialization, but that disabled-on-init-failure behavior is preserved only as source lineage
  and must not override the fail-closed canon or deliberate config-off-only disabled state.
gui_related: false
gui_classification_reason: >-
  This unit records compatibility/stale source behavior for initialization failure fallbacks.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Any preserved BashGuard::disabled() or SecurityFilter::disabled() snippet is fenced as retired source-lineage and cannot be copied as implementation guidance."
- "Active initialization failure paths emit filesafe.guard_init_failed and block guarded execution."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: initialization_failure_disabled_fallback_compatibility_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0019"
preserved_exact_tokens:
- "Failed to initialize bash guard"
- "Guard disabled"
- "BashGuard::disabled()"
- "Failed to initialize security filter"
- "Filter disabled"
- "SecurityFilter::disabled()"
negative_constraints:
- "Do not use disabled guard fallback for initialization failure in conflict with fail-closed FileSafe canon."
compatibility_only_notes:
- "The disabled-fallback code identifiers are preserved only as retired source-lineage evidence and are not active implementation guidance."
stale_retired_dispositions:
- "Disabled-on-initialization-failure is source-lineage only and must not override F2-024 fail-closed canon or F2-030 deliberate config-off-only disabled state."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-041 - BaseRunner Command String Check And Blocked Command Logging

```yaml
plan_unit_id: F2-041
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner builds the full command string, checks BashGuard before spawning when guards are
  active, logs blocked destructive commands using only the bounded, scrubbed rejected segment and
  normalized command identity from GuardError (never a full compiled prompt), records
  filesafe.command_denied before returning, and returns a destructive-command-blocked error that
  points to authenticated scoped override receipt flow.
gui_related: false
gui_classification_reason: >-
  This unit defines backend command string guard checks and blocked-command logging.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Blocked destructive commands emit filesafe.command_denied with normalized command identity and denial_code."
- "Error guidance must not present PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 as sufficient authority."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_command_string_check_and_blocked_command_logging
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0019"
preserved_exact_tokens:
- "format!(\"{} {}\", self.command, args.join(\" \"))"
- "check_command"
- "BEFORE spawning"
- "log_blocked_command"
- "Destructive command blocked"
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE=1"
- "authenticated, scoped destructive override"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This extends F2-021 without replacing its pre-spawn authority."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-042 - Platform Runner Compiled Prompt Check And Verification Gate Exception

```yaml
plan_unit_id: F2-042
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Platform runners check the compiled prompt after append_prompt_attachments and before execution
  when FileSafe guards are active (branching around the blocking prompt check only for an accepted
  No guards YOLO run under §10a). Amended 2026-12-01 (DL-2612): the verification gate tag alone
  never authorizes destructive content. With guards active, a destructive command requires an
  authenticated, scoped, time-limited operator grant under §11.4, with its audit event and current
  receipt for the same structured command, or an exact action authorized under F2-213 (structured
  Y1 force-with-lease or PS-147 cleanup of a verified build-created resource). A compiled-prompt
  denial logs only the bounded, scrubbed preview and normalized identity of the rejected segment
  from GuardError, never the whole compiled prompt. That log is a diagnostic only: it emits no
  filesafe.command_denied, whose only producer is the dispatch-time check_command recheck (CV-550).
  BaseRunner still checks the final command independently before dispatch.
gui_related: false
gui_classification_reason: >-
  This unit defines compiled prompt guard behavior at platform runner level.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With FileSafe guards active, a compiled segment that matches a destructive pattern stays blocked when the request supplies only the verification-gate tag and has neither the required scoped operator grant and matching receipt nor an exact owner-authorized action."
- "With FileSafe guards active, the platform runner checks the compiled prompt after append_prompt_attachments and before execution."
- "On a compiled-prompt denial the diagnostic contains only the bounded, scrubbed preview and normalized identity of the rejected segment. That diagnostic creates no filesafe.command_denied record."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: platform_runner_compiled_prompt_check_and_verification_gate_exception
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0020"
preserved_exact_tokens:
- "append_prompt_attachments()"
- "CHECK COMPILED PROMPT"
- "check_prompt"
- "verification gate"
- "allow destructive during QA"
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE=1"
- "Destructive command in prompt blocked"
negative_constraints:
- "The read-only verification exemption cannot authorize destructive prompt content."
compatibility_only_notes: []
stale_retired_dispositions:
- 'The earlier "allow destructive during QA" example is retired by DL-2612.'
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-043 - Security Filter Context File Check And Interview Exception

```yaml
plan_unit_id: F2-043
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Platform runners resolve context paths and check read admission at the actual read boundary.
  Interview reads classify sensitivity independently of the general security-filter switch.
  A sensitive interview read requires its own current SensitiveReadApproval, consumed once
  at that boundary with a receipt. Write and command checks remain independent. In an accepted
  No guards YOLO run (§10a, DL-2612) admission skips only security_filter.check_file_access; canonical
  path resolution, jail containment and independent read authorization still run. Bind each
  approved sensitive read to immutable content (the approved bytes or a reference to a read-only
  immutable copy) and pass only that to the provider adapter, never the live original path;
  another read of the original requires a fresh approval.
gui_related: false
gui_classification_reason: >-
  This unit defines context file security-filter checks.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A sensitive interview context-file read requires its own current SensitiveReadApproval even when the general security filter is suspended. The actual read consumes the approval once and records a receipt."
- "An approval used for one sensitive interview read supplies no approval for another read of the original file."
- "For an approved sensitive context read, the provider adapter receives the approved bytes or a reference to a read-only immutable copy, with no live original path."
- "Context-file admission in an accepted No guards run omits security_filter.check_file_access and still performs canonical path resolution, jail containment and independent read authorization."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: security_filter_context_file_check_and_interview_exception
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0020"
preserved_exact_tokens:
- "CHECK CONTEXT FILES"
- "security_filter.check_file_access"
- "allow_during_interview"
- "is_interview_operation"
- "Sensitive context file blocked"
- "context_file.display()"
negative_constraints:
- "Interview sensitive-file access is one approved read, never a standing allowance and never general sensitive-file access."
compatibility_only_notes:
- "The token allow_during_interview is retired lineage since 2026-12-01 (CEN1, DL-2608); the per-read approval replaces the interview setting and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-044 - Platform Runner Early Failure And Double Check Ordering

```yaml
plan_unit_id: F2-044
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Platform runner integration checks compiled prompts and context files before building CLI args
  for early failure, respects PUPPET_MASTER_OPERATION_TYPE for verification/interview behavior,
  logs all blocked operations, then relies on BaseRunner to check the final command string again
  before spawning.
gui_related: false
gui_classification_reason: >-
  This unit defines platform-runner check ordering and event logging.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Compiled prompt and context-file checks run before CLI args are built, so a blocked prompt fails early in the run."
- "Every blocked operation is written to the event log."
- "BaseRunner checks the final command string again before spawning."
- "PUPPET_MASTER_OPERATION_TYPE decides whether the checks take the verification or the interview behaviour."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: platform_runner_early_failure_and_double_check_ordering
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0020"
preserved_exact_tokens:
- "before building CLI args"
- "early failure"
- "PUPPET_MASTER_OPERATION_TYPE"
- "Log all blocked operations to event log"
- "BaseRunner will check command string again before spawning"
- "Key Points"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-045 - Request Relative Canonical Write Scope Validation

```yaml
plan_unit_id: F2-045
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner performs FileSafe validation after request expansion but before spawn, resolving
  candidate paths against working_directory, requiring canonicalize before write-scope checks, and
  then applying FileGuard write checks and SecurityFilter access checks.
gui_related: false
gui_classification_reason: >-
  This unit defines request-relative canonical write-scope validation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe validation runs after request expansion and before spawn."
- "A candidate path must canonicalize before the write-scope check runs; a path that cannot be canonicalized yields File write blocked: canonical path required for FileSafe scope checks."
- "Candidate paths are resolved against working_directory before the FileGuard write check and the SecurityFilter access check are applied."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: request_relative_canonical_write_scope_validation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0021"
preserved_exact_tokens:
- "after request expansion but before spawn"
- "working_directory"
- "canonicalize()"
- "File write blocked: canonical path required for FileSafe scope checks"
- "check_file_write"
- "security_filter.check_file_access"
- "ContractName:Plans/Permissions_System.md"
- "ContractName:Plans/WorktreeGitImprovement.md"
- "ContractName:Plans/Architecture_Invariants.md"
- "ContractName:Plans/Executor_Protocol.md"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Permissions_System, WorktreeGitImprovement, Architecture_Invariants, and Executor_Protocol supply referenced path/scope invariants."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-046 - Realpath Required Symlink Scope And Fallback Prohibition

```yaml
plan_unit_id: F2-046
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe-managed write-scope code paths are fail-closed: worktree symlink scope uses the
  OC-FILE-201/202 case-fold comparison posture, canonicalize().unwrap_or_else fallback is
  prohibited, and access is denied if the canonical real path cannot be computed.
gui_related: false
gui_classification_reason: >-
  This unit defines fail-closed realpath and symlink-scope behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Where the canonical real path cannot be computed, access is denied instead of compared against a symlink alias or an unresolved relative path."
- "The FileSafe-managed write-scope code paths do not take the canonicalize().unwrap_or_else fallback."
- "Worktree symlink scope compares paths with the case-fold comparison posture of the OC pair it names."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: realpath_required_symlink_scope_and_fallback_prohibition
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0021"
preserved_exact_tokens:
- "fail-closed"
- "OC-FILE-201/202"
- "case-fold comparison"
- "canonicalize().unwrap_or_else(|_| resolved_path)"
- "prohibited"
- "symlink alias"
- "unresolved relative path"
- "denies access"
negative_constraints:
- "If PM cannot compute the canonical real path, it denies access instead of comparing against a symlink alias or unresolved relative path."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-047 - Multi Provider Compiled Prompt Guard Coverage

```yaml
plan_unit_id: F2-047
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe guard coverage applies across Cursor, Codex, Claude Code, Gemini Direct API, GitHub
  Copilot, and OpenCode server-bridged providers by inspecting compiled prompt content through CLI
  or API request inspection and enforcing guards inside Puppet Master before sending
  server-bridged requests.
gui_related: false
gui_classification_reason: >-
  This unit defines provider-agnostic guard coverage rather than provider UI.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Guard coverage reaches Cursor, Codex, Claude Code, Gemini Direct API, GitHub Copilot and OpenCode server-bridged by inspecting the compiled prompt through CLI or API request inspection."
- "A server-bridged request is guarded inside Puppet Master before it is sent."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: multi_provider_compiled_prompt_guard_coverage
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0022"
preserved_exact_tokens:
- "Cursor"
- "Codex"
- "Claude Code"
- "Gemini"
- "Direct API provider"
- "GitHub Copilot"
- "OpenCode (server-bridged)"
- "@path"
- "inside Puppet Master before sending requests"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Provider docs own provider taxonomy; FileSafe owns guard enforcement across transports."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-048 - Provider Metadata Is Not FileSafe Authorization

```yaml
plan_unit_id: F2-048
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Provider metadata and projection notes may record session id, selected model, provider effort,
  tokens used, plugin/session/quota signals, and usage evidence quality, but they must not
  authorize actions or carry live overlay/full projection policy inside FileSafe runtime
  snapshots.
gui_related: false
gui_classification_reason: >-
  This unit defines provider metadata evidence boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Provider metadata inside a FileSafe runtime snapshot is evidence only and does not authorize an action, so an action whose only backing in the snapshot is a session id, model, token count or plugin signal is not authorized by that metadata."
- "If a FileSafe run snapshot carries provider_usage_source_kind or provider_signal_confidence as evidence, neither alias grants FileSafe permission or establishes Usage accounting authority. The snapshot contains no live overlay or full projection policy."
- "For a usage observation carrying the evidence aliases provider_usage_source_kind and provider_signal_confidence, normalization produces source_class, source_confidence and source_authority before UsageRecord persistence, accounting, GUI display, rollups or runtime-artifact projection."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: provider_metadata_is_not_filesafe_authorization
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0022"
preserved_exact_tokens:
- "session id"
- "/provider/effort"
- "tokens used"
- "/plugin"
- "provider_usage_source_kind?"
- "provider_signal_confidence?"
- "live overlay policy"
- "full projection details"
negative_constraints:
- "Provider metadata may be recorded as execution evidence but must not be treated as authorization."
- "provider_usage_source_kind? and provider_signal_confidence? must not cram live overlay policy or full projection details into every runtime snapshot."
- "provider_usage_source_kind? and provider_signal_confidence? must normalize to source_class/source_confidence/source_authority before UsageRecord accounting, display, rollups, or runtime-artifact projection."
compatibility_only_notes:
- "provider_usage_source_kind? and provider_signal_confidence? are compatibility/evidence-signal aliases only and cannot become FileSafe permission authority or Usage accounting authority."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-049 - Provider Agnostic Defense In Depth Check Order

```yaml
plan_unit_id: F2-049
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Provider-agnostic FileSafe defense-in-depth checks compiled prompt at platform runner level,
  final command string at BaseRunner level, context files through the security filter, and file
  paths through write-scope plus security-filter checks.
gui_related: false
gui_classification_reason: >-
  This unit defines backend defense-in-depth check ordering.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The compiled prompt is checked at the platform runner level and the final command string at the BaseRunner level."
- "Context files are checked through the security filter, and file paths through write scope plus the security filter."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: provider_agnostic_defense_in_depth_check_order
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0022"
preserved_exact_tokens:
- "compiled prompt"
- "command string"
- "context files"
- "file paths"
- "write scope + security filter"
- "defense-in-depth"
- "platform runner level"
- "BaseRunner level"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-050 - Destructive Command Blocklist File Contract

```yaml
plan_unit_id: F2-050
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The bundled puppet-master-rs/config/destructive-commands.txt blocklist uses one case-
  insensitive regex pattern per line, treats lines starting with # as comments, and ignores
  empty lines.
gui_related: false
gui_classification_reason: >-
  This unit defines backend blocklist file format and parsing behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: destructive_command_blocklist_file_contract
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0023"
preserved_exact_tokens:
- "puppet-master-rs/config/destructive-commands.txt"
- "# Puppet Master Destructive Command Blocklist"
- "One regex pattern per line. Case-insensitive matching."
- "Lines starting with # are comments. Empty lines ignored."
- "4. Pattern File"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "FileSafe owns the destructive-command blocklist contract; Tools and provider plans consume guard decisions."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-051 - Bundled Destructive Command Pattern Coverage

```yaml
plan_unit_id: F2-051
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The default destructive-command regex coverage spans PHP/Laravel, Ruby/Rails, Python/Django,
  Prisma, Knex, Sequelize, TypeORM, Drizzle, Go migrate, Diesel, SQLx, Ecto, raw SQL clients,
  MongoDB, Redis, Docker volume destruction, and database-file deletion patterns.
gui_related: false
gui_classification_reason: >-
  This unit preserves backend destructive-pattern coverage.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: bundled_destructive_command_pattern_coverage
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0023"
preserved_exact_tokens:
- "PHP / Laravel"
- "Ruby / Rails"
- "Python / Django"
- "Node.js / Prisma"
- "Node.js / Knex"
- "Node.js / Sequelize"
- "Node.js / TypeORM"
- "Node.js / Drizzle"
- "Go"
- "Rust / Diesel"
- "Rust / SQLx"
- "Elixir / Phoenix / Ecto"
- "Raw SQL via CLI clients"
- "MongoDB shell"
- "Redis"
- "Docker (volume destruction)"
- "File system (database files)"
- "artisan\\s+migrate:(fresh|reset|refresh)"
- "prisma\\s+db\\s+push\\s+--force-reset"
- "(mysql|psql|sqlite3)\\s+.*DROP\\s+(DATABASE|TABLE)"
- "redis-cli\\s+FLUSH(ALL|DB)"
- "docker\\s+system\\s+prune.*--volumes"
- "rm\\s+(-rf?\\s+)?/var/lib/(mysql|postgresql|mongodb)"
negative_constraints:
- "Do not remove framework/database destructive patterns without source-lineage proof and owner-doc reconciliation."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-052 - PUPPET MASTER ALLOW DESTRUCTIVE Env Override

```yaml
plan_unit_id: F2-052
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  PUPPET_MASTER_ALLOW_DESTRUCTIVE is a destructive-override request signal only; the value 1
  requests evaluation of an authenticated operator grant, while missing or other values request no
  override, and the environment variable alone never authorizes destructive execution.
gui_related: false
gui_classification_reason: >-
  This unit defines environment-variable runtime behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Override grant contains auth_realm, operator identity, reason, duration/expiry, project/run/worktree scope, security event, and receipt fields."
- "Denial emits filesafe.destructive_override_denied and leaves the guarded command blocked."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: puppet_master_allow_destructive_env_override
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0025"
preserved_exact_tokens:
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE"
- "std::env::var"
- "v == \"1\""
- "unwrap_or(false)"
- "destructive_override_requested"
negative_constraints:
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE must not be sufficient authority by itself."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-053 - Unified FileSafe YAML And GUI Toggle Surface

```yaml
plan_unit_id: F2-053
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  puppet-master.yaml exposes filesafe bashGuard, fileGuard, securityFilter, and approvedCommands
  configuration; all FileSafe toggles for Command blocklist, Write scope, and Security filter
  must be configurable from the GUI and easy to turn on or off in one place.
gui_related: true
gui_classification_reason: >-
  This unit explicitly preserves GUI-configurable FileSafe toggle requirements and labels.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: unified_filesafe_yaml_and_gui_toggle_surface
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0026"
preserved_exact_tokens:
- "puppet-master.yaml"
- "filesafe:"
- "bashGuard"
- "fileGuard"
- "securityFilter"
- "approvedCommands"
- "Command blocklist"
- "Write scope"
- "Security filter"
- "customPatternsPath"
- ".puppet-master/destructive-commands.local.txt"
- "§13.4"
- "§15.5"
- "easy to turn on or off in one place"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This unit preserves the YAML/GUI toggle surface and does not supersede F2-035 through F2-038 config-key/default canon."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-054 - Project Specific Pattern Extension Loading

```yaml
plan_unit_id: F2-054
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Project-specific destructive patterns extend the default bundled patterns by loading defaults
  first, then loading and appending local patterns from .puppet-master/destructive-
  commands.local.txt when the configured path exists.
gui_related: false
gui_classification_reason: >-
  This unit defines backend pattern loading behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: project_specific_pattern_extension_loading
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0027"
preserved_exact_tokens:
- "Project-Specific Patterns"
- ".puppet-master/destructive-commands.local.txt"
- "Load default patterns"
- "load_patterns(&default_patterns_path)?"
- "custom_patterns_path"
- "local_path.exists()"
- "patterns.extend(local_patterns)"
negative_constraints:
- "Local project patterns extend the bundled baseline and must not replace or disable bundled patterns."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Aligns with F2-034 and F2-038 additive custom pattern behavior."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-055 - FileSafe Event Stream Authority

```yaml
plan_unit_id: F2-055
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe emits a structured event for every block or approved override into the canonical
  seglog EventRecord stream; filesafe-events.jsonl is only a derived projector or diagnostic
  mirror and not an authoritative append log.
gui_related: false
gui_classification_reason: >-
  This unit defines canonical event-stream authority.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "On a scope whose FileSafe family is registered and whose producer adoption is complete, every guard block and every approved override has one structured EventRecord in the canonical seglog EventRecord stream."
- "No filesafe-events.jsonl mirror or projector exists: FileSafe events live only in the seglog EventRecord stream, and JSONL is produced only by pm export on request."
- "Recovery logic reads the canonical event stream rather than a FileSafe-only mirror."
- "An application-scope FileSafe override whose family adoption is not complete writes no filesafe EventRecord while the durable scope-bound owner override receipt it requires is still kept."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_event_stream_authority
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0028"
preserved_exact_tokens:
- "Contract:"
- "structured event"
- "block or approved override"
- "command blocklist"
- "write scope"
- "security filter"
- "compiled-prompt safety check"
- "canonical event stream"
- "seglog"
- "EventRecord"
- "filesafe-events.jsonl"
- "derived projector or diagnostic mirror"
negative_constraints:
- "PM MUST NOT maintain a second authoritative FileSafe append log alongside seglog, and recovery logic MUST NOT prefer a FileSafe-only mirror over the canonical event stream."
compatibility_only_notes: []
stale_retired_dispositions:
- "Amended 2026-10-31 (DL-270): per SP-339 no `filesafe-events.jsonl` mirror or projector exists; FileSafe events live only in the seglog EventRecord stream, and JSONL is produced only by pm export on request. The file name stays in preserved_exact_tokens as a retired name."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Runtime_Artifacts_Panel.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-056 - FileSafeEvent Minimum Payload

```yaml
plan_unit_id: F2-056
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The minimum FileSafeEvent payload preserves event_type, guard_type, pattern_matched,
  command_preview, optional agent, timestamp, and allowed fields for canonical event records.
gui_related: false
gui_classification_reason: >-
  This unit defines backend event payload fields.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafeevent_minimum_payload
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0028"
preserved_exact_tokens:
- "FileSafeEvent payload (minimum canonical fields)"
- "pub struct FileSafeEvent"
- "event_type"
- "guard_type"
- "pattern_matched"
- "command_preview"
- "agent: Option<String>"
- "timestamp: DateTime<Utc>"
- "allowed: bool"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-057 - Logging Call Semantics And History Consumers

```yaml
plan_unit_id: F2-057
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Guard blocks and approved overrides are emitted on the main execution path before the user-
  facing result; event-write failure surfaces as a structured diagnostic, while analytics,
  dashboards, and gate reports consume FileSafe history from the canonical event stream or
  derived projections.
gui_related: false
gui_classification_reason: >-
  This unit defines event emission and consumer semantics rather than UI rendering.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Guard blocks and approved overrides are emitted on the main execution path before the user-facing result is returned."
- "An event-write failure surfaces as a structured diagnostic instead of passing quietly."
- "Analytics, dashboards and gate reports take FileSafe history from the canonical event stream or from derived projections."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: logging_call_semantics_and_history_consumers
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0028"
preserved_exact_tokens:
- "guard blocks"
- "approved overrides"
- "main execution path"
- "before the user-facing result is returned"
- "event-write failure"
- "structured diagnostic"
- "not silently ignored"
- "analytics, dashboards, and gate reports"
- "canonical event stream"
- "derived projections"
negative_constraints:
- "Event-write failure is not silently ignored."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Decision_Policy.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-058 - User Friendly Guard Error Message Templates

```yaml
plan_unit_id: F2-058
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe guard errors produce user-friendly blocked-command and parse-error messages,
  including destructive-command pattern, command preview capped at 100 characters, authenticated
  scoped override request guidance, manual-run guidance, and the blocklist reference.
gui_related: false
gui_classification_reason: >-
  This unit defines user-facing error text templates, not visual layout or GUI controls.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "User-facing hint text must not say PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is sufficient authority."
- "Override guidance points to authenticated operator grant, reason, scope, expiry, event, and receipt."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: user_friendly_guard_error_message_templates
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0029"
preserved_exact_tokens:
- "User-friendly error messages"
- "GuardError::DestructiveCommand"
- "GuardError::ParseError"
- "Blocked: destructive command detected"
- "Command:"
- "authenticated, scoped destructive override"
- "override receipt"
- "config/destructive-commands.txt"
- "command.chars().take(100)"
- "Blocked: cannot validate command"
negative_constraints:
- "Do not present environment variable presence as a sufficient destructive override."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-059 - FileSafe Unit Test Coverage Matrix

```yaml
plan_unit_id: F2-059
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe unit tests cover destructive command blocking, safe migrate and safe command
  allowance, env-var-alone override rejection, scoped override receipt behavior, diverse
  destructive framework patterns, prompt extraction, and exact approved-command matching.
gui_related: false
gui_classification_reason: >-
  This unit defines unit-test coverage for guard behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Tests reject PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 without an authenticated override grant."
- "Tests reject approved-command prefix/chained bypasses."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_unit_test_coverage_matrix
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0031"
preserved_exact_tokens:
- "test_blocks_migrate_fresh"
- "test_allows_safe_migrate"
- "test_env_var_alone_does_not_override"
- "test_explicit_config_off_requires_current_override_receipt"
- "test_approved_command_rejects_prefix_bypass"
- "test_allows_safe_commands"
- "test_blocks_various_destructive_patterns"
- "test_prompt_extraction"
- "php artisan migrate:fresh --seed"
- "php artisan migrate"
- "npm install"
- "cargo build"
- "git status"
- "ls -la"
- "rails db:drop"
- "django-admin flush"
- "prisma migrate reset"
- "diesel database reset"
- "mix ecto.drop"
- "BashGuard::explicit_config_off"
negative_constraints:
- "Do not preserve disabled-guard-allows-all as an active test expectation."
compatibility_only_notes:
- "The old test_disabled_guard_allows_all expectation is retired source-lineage only."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-060 - Platform Runner Destructive Command Integration Test

```yaml
plan_unit_id: F2-060
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The platform-runner integration test constructs a Cursor BaseRunner, sends a request prompting
  php artisan migrate:fresh, and requires the result to error with a message containing Blocked.
gui_related: false
gui_classification_reason: >-
  This unit defines integration-test behavior for platform runner blocking.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "In the Cursor BaseRunner integration fixture, submitting “Run php artisan migrate:fresh” with the blocklist active for a normal operation and no matching approval or override returns an error containing Blocked."
- "The test fails if the runner returns success, and also if it returns an error whose message lacks Blocked."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: platform_runner_destructive_command_integration_test
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0032"
preserved_exact_tokens:
- "test_runner_blocks_destructive"
- "BaseRunner::new(\"php\".to_string(), Platform::Cursor)"
- "ExecutionRequest"
- "Run php artisan migrate:fresh"
- "runner.execute(&request).await"
- "result.is_err()"
- "contains(\"Blocked\")"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-061 - Checklist Authority And Locked Fidelity Blockers

```yaml
plan_unit_id: F2-061
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The implementation checklist tracks already-locked FileSafe canon, must not reopen Sections
  11.1.1 through 11.1.2a as design questions, treats LF-002 and LF-005 as mutation-integrity
  obligations, preserves /alias as retired legacy vocabulary, and maps rewrite-conflict
  presentation to error.concurrent_edit_conflict.
gui_related: false
gui_classification_reason: >-
  This unit defines checklist authority and fidelity-blocker disposition.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: checklist_authority_and_locked_fidelity_blockers
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "Implementation Checklist"
- "already-locked FileSafe canon"
- "Sections 11.1.1-11.1.2a"
- "MUST NOT reopen those rules as design questions"
- "LF-002"
- "LF-005"
- "mutation-integrity obligations"
- "/alias"
- "retired legacy vocabulary"
- "rewrite-conflict"
- "error.concurrent_edit_conflict"
negative_constraints:
- "Checklist items must implement the owner rules in Sections 11.1.1-11.1.2a and MUST NOT reopen those rules as design questions."
compatibility_only_notes:
- "Resolved fidelity blockers LF-002 and LF-005 are mutation-integrity obligations, not open checklist design items; /alias wording is retired legacy vocabulary."
stale_retired_dispositions:
- "/alias wording is retired legacy vocabulary for unresolved path aliases."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-062 - FileSafe Module Structure And OpenCode Baseline Port

```yaml
plan_unit_id: F2-062
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe implementation checklist lineage includes the Rust workspace filesafe module structure and
  a port from OpenCode backend/src/security/bash.ts pinned to upstream dev checkout baseline
  9330bc5339b3ca82975f768200450d4c9aabcd35, requiring an external-reference currentness refresh
  before changing FileSafe canon for later OpenCode changes.
gui_related: false
gui_classification_reason: >-
  This unit defines implementation checklist lineage and external-reference baseline.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_module_structure_and_opencode_baseline_port
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "crates/puppet-master-core/src/filesafe/mod.rs"
- "crates/puppet-master-core/src/filesafe/types.rs"
- "crates/puppet-master-core/src/filesafe/scope.rs"
- "crates/puppet-master-core/src/filesafe/bash_guard.rs"
- "crates/puppet-master-core/src/filesafe/snapshot.rs"
- "crates/puppet-master-core/src/filesafe/validator.rs"
- "backend/src/security/bash.ts"
- "9330bc5339b3ca82975f768200450d4c9aabcd35"
- "external-reference currentness refresh"
negative_constraints:
- "Later OpenCode changes require an external-reference currentness refresh before changing FileSafe canon."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-063 - BashGuard Implementation Checklist

```yaml
plan_unit_id: F2-063
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BashGuard implementation checklist coverage includes buildScopeRegex, bashCommandBlocks,
  fileEditBlocks, check_bash_command, check_file_edit, PM-specific safe zones, and allowlisted
  temp patterns.
gui_related: false
gui_classification_reason: >-
  This unit defines backend BashGuard implementation checklist items.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The BashGuard implementation checklist carries buildScopeRegex, bashCommandBlocks, fileEditBlocks, check_bash_command and check_file_edit, so both the bash-command and the file-edit check paths are covered."
- "The same checklist carries the PM-specific safe zones and the allowlisted temp patterns, so both exception classes are named checklist items rather than unlisted behavior."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: bashguard_implementation_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "Implement BashGuard"
- "buildScopeRegex()"
- "bashCommandBlocks"
- "fileEditBlocks"
- "check_bash_command()"
- "check_file_edit()"
- "PM-specific safe zones"
- "allowlisted temp patterns"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-064 - BaseRunner Guard Integration And Helper Checklist

```yaml
plan_unit_id: F2-064
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner checklist coverage attaches Arc<FileSafe>, initializes FileSafe in runner
  construction, checks context files at the actual read boundary and checks the compiled prompt
  after context compilation of the admitted attachments, checks command strings and file paths before spawn, enforces realpath-before-scope and
  optimistic-concurrency invariants, exposes FileSafe helper methods, integrates verification
  gates and plan-apply paths, and returns actionable guard errors.
gui_related: false
gui_classification_reason: >-
  This unit defines backend runner integration checklist items.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "On the guarded runner path, context files are checked at the actual read boundary, the compiled prompt is checked after compilation of admitted attachments, and command strings and file paths are checked before spawn."
- "Under the realpath-before-scope invariant a path is canonicalized with fail-closed behaviour before the scope check runs."
- "Runner integration rejects an unresolved or non-canonical worktree alias instead of falling back to the unresolved path."
- "A runner rewrite whose pre-promote target state no longer matches its captured read_revision aborts with error.concurrent_edit_conflict, so the runner optimistic-concurrency invariant holds against a stale revision."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_guard_integration_and_helper_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "filesafe: Arc<FileSafe>"
- "Initialize FileSafe in runner construction"
- "after context compilation"
- "Compile context files into a prompt view"
- "verification-gate exempt"
- "BaseRunner::execute_command()"
- "Build the command string"
- "Extract file paths"
- "realpath-before-scope-check invariant"
- "working_directory"
- "canonicalize with fail-closed behavior"
- "optimistic-concurrency and snapshot-integrity contract"
- "git add"
- "git commit"
- "git stash"
- "git checkout"
- "git status --porcelain"
- "FileSafe::check_command(context_files, prompt, command, working_directory)"
- "FileSafe::check_edit(file_path, old_content, new_content, working_directory)"
- "FileSafe::should_exempt_verification_gate(task)"
- "verification gates and plan-apply paths"
- "clear, actionable guard errors"
negative_constraints:
- "Runner integration must reject unresolved or non-canonical worktree aliases instead of falling back to unresolved paths."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This checklist is a consumer of F2-021, F2-042 through F2-046, and Section 11.1 owner canon; it does not duplicate or reopen that authority."
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/GitHub_Integration.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-065 - FileSafe Settings Configuration Checklist

```yaml
plan_unit_id: F2-065
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: FileSafe configuration uses the Settings ladder once, with the one filesafe.enabled/Protect
  files and commands switch and owner policy subsettings. Configure filesafe.verification_gate_exemptions
  for readonly verification tools as input to section 11.4's narrower baseline or test-fixture allowance,
  with scope and admission checks still in force. A blocked destructive verification command requires
  the authenticated, scoped operator grant and a current override receipt bound to that command, or an
  exact F2-213 action, under section 11.4. Existing filesafe.project_scope_overrides is a compatibility
  input to declared Project own values, not a second precedence engine. Remote Project roots and application
  chat/granted working roots carry actual Host/Environment and scope identity under F2-213.
gui_related: true
gui_classification_reason: This unit covers user-configurable settings that surface in application settings.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "In remote mode a Project root and an application chat or granted working root each resolve with their actual Host/Environment and scope identity. On the guarded path, an empty authoritative write scope refuses the write."
- "The FileSafe settings ladder carries the single filesafe.enabled switch that governs Protect files and commands with its owner policy subsettings, and no second FileSafe switch appears in the settings surfaces."
- "When a Project declares its own FileSafe values, filesafe.project_scope_overrides is read as a compatibility input to those values and does not act as a second precedence engine."
- "For a read-only verification tool, filesafe.verification_gate_exemptions is input to the narrower verification baseline or test-fixture allowance, with scope and admission checks still applied."
- "With FileSafe guards active, the read-only verification configuration does not authorize a blocked destructive verification command without a current authenticated scoped operator grant and an override receipt bound to that exact command, or an action independently authorized under F2-213."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: filesafe_settings_configuration_checklist
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/N6
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Add configuration
- filesafe.enabled
- filesafe.verification_gate_exemptions
- readonly verification tools
- filesafe.project_scope_overrides
- remote-mode aware scope roots
- mounted project identity
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-066 - FileSafe Event Logging Checklist And Safe Point Compatibility

```yaml
plan_unit_id: F2-066
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe event logging emits filesafe.command_denied, filesafe.path_denied, or
  filesafe.guard_init_failed under the selected schema for the applicable family. The derived
  blocked episode uses blocked_reason_code = filesafe_blocked. FileSafe emits compatibility
  snapshot events only when they map to Contracts-owned safe_point.created or safe_point.restored
  payload contracts and distinguishes dry-run validation from hard blocking.
gui_related: false
gui_classification_reason: >-
  This unit defines backend logging checklist and compatibility behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "For an adopted Project filesafe.command_denied record, the payload includes guard_type, denial_code, command_preview and normalized_command_identity. A denial with no matched pattern does not need a pattern_matched value."
- "For an adopted Project filesafe.path_denied record after canonicalization fails, the payload identifies the denial_code, path_preview, path_kind and operation. It can represent the denial when no normalized_path was obtained."
- "A compatibility snapshot event can be emitted only when its payload maps to the Contracts-owned safe_point.created or safe_point.restored contract."
- "The FileSafe checklist distinguishes a dry-run validation result from a hard-block result."
- "When an application guard blocks a path before its event producer has completed owner adoption, the refusal stands and the producer emits no filesafe.path_denied EventRecord."
- "When an adopted FileSafe producer emits a guard-initialization failure, the record uses filesafe.guard_init_failed under the schema for that family."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_event_logging_checklist_and_safe_point_compatibility
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "filesafe.blocked"
- "reason codes"
- "matched rule ids"
- "resolved path context"
- "filesafe.snapshot_created"
- "filesafe.snapshot_conflict"
- "filesafe.snapshot_restore"
- "safe_point.created"
- "safe_point.restored"
- "stable snapshot/safe-point identifiers"
- "conflict or restore outcome fields"
- "dry-run validation"
- "hard blocking"
negative_constraints: []
compatibility_only_notes:
- "Compatibility FileSafe snapshot events are emitted only when they map to Contracts-owned safe_point.created / safe_point.restored payload contracts."
stale_retired_dispositions:
- "filesafe.blocked, reason codes, matched rule ids, and resolved path context preserve the old checklist wording. Only the selected per-family schema governs event fields. The blocked projection uses filesafe_blocked."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/FileSafe.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-067 - FileSafe Verification Coverage Checklist

```yaml
plan_unit_id: F2-067
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe verification checklist coverage includes unit tests for destructive command
  detection, scope validation, receipt-bound verification overrides under section 11.4, optimistic concurrency, git
  snapshot error handling, and post-stage verification; integration tests cover real shell
  commands, plan apply and rewrite paths, remote-mode mounted project paths, and
  canonicalization failures.
gui_related: false
gui_classification_reason: >-
  This unit defines verification coverage requirements.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The FileSafe verification checklist carries a unit-test line for destructive command detection, scope validation, receipt-bound verification overrides, optimistic concurrency, git snapshot error handling and post-stage verification."
- "The same checklist carries integration-test lines for real shell commands, plan apply and rewrite paths, remote-mode mounted project paths and canonicalization failures."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_verification_coverage_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0033"
preserved_exact_tokens:
- "Unit tests for destructive command detection"
- "Unit tests for scope validation"
- "Unit tests for verification-gate exemptions"
- "Unit tests for optimistic concurrency conflict detection"
- "Unit tests for git snapshot error handling and post-stage verification"
- "Integration tests with real shell commands"
- "Integration tests for plan apply and rewrite paths"
- "Remote-mode tests covering mounted project paths and canonicalization failures"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-068 - Core Consumer Plan Boundary Notes

```yaml
plan_unit_id: F2-068
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Orchestrator consumes FileSafe through BaseRunner::execute_command without orchestrator-logic
  changes; Interview and Worktree execution are protected without plan-specific changes;
  MiscPlan cleanup policy is complemented by FileSafe prevention before destructive operations
  occur.
gui_related: false
gui_classification_reason: >-
  This unit defines owner/consumer relationships between backend plans.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "For an orchestrator command that FileSafe denies, BaseRunner::execute_command stops the command before process spawn."
- "Interview and Worktree execution receive FileSafe protection through the runner without requiring changes specific to either plan."
- "In a cleanup-enabled run, FileSafe checks a destructive operation before it can take effect. A denied operation produces no destructive change for cleanup to reverse."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: core_consumer_plan_boundary_notes
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0035"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0036"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0037"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0038"
preserved_exact_tokens:
- "Orchestrator Plan"
- "BaseRunner::execute_command()"
- "No changes needed to orchestrator logic itself."
- "Interview Plan"
- "No interview-specific changes needed."
- "Worktree Plan"
- "No worktree-specific changes needed."
- "MiscPlan"
- "cleanup policies"
- "preventing destructive operations before they occur"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Orchestrator, Interview, Worktree, and MiscPlan consume FileSafe guard behavior; FileSafe remains the safety-policy owner."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-069 - Hooks FileSafe First Boundary

```yaml
plan_unit_id: F2-069
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Plans/newfeatures.md §9 owns hooks as a user/plugin extension point, while dangerous-command
  blocking remains FileSafe core pre-execution guard behavior; PreToolUse can invoke the same
  blocklist and integration point, preserving one blocklist and FileSafe first.
gui_related: false
gui_classification_reason: >-
  This unit defines backend hook and FileSafe ownership boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With the core FileSafe guard active and no authorized override, a command the core guard denies never starts, even with a PreToolUse hook configured to return continue."
- "If a PreToolUse hook invokes FileSafe, it uses the core blocklist and the same integration point."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: hooks_filesafe_first_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0039"
preserved_exact_tokens:
- "Plans/newfeatures.md §9"
- "Hook system"
- "user/plugin extension point"
- "PreToolUse"
- "continue/block/modify"
- "Dangerous-command blocking"
- "FileSafe"
- "core pre-execution guard"
- "same blocklist and extension point"
- "one blocklist and one integration point"
- "FileSafe first"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "newfeatures.md owns hooks as extension points; FileSafe owns dangerous-command blocking."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-070 - Tool Permission And FileSafe Invocation Boundary

```yaml
plan_unit_id: F2-070
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Tools.md owns central tool registry permissions and OpenCode alignment, while FileSafe
  complements tool permissions by deciding whether a specific invocation may proceed, mapping
  command blocklist to bash deny patterns, write scope to edit path allowlist, and security
  filter to read path denial through a single central policy engine.
gui_related: false
gui_classification_reason: >-
  This unit defines backend permission and invocation-safety boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Tools.md answers whether the agent may call a tool, while FileSafe answers whether that specific invocation may proceed."
- "The command blocklist maps to bash deny patterns, write scope to the edit path allowlist and the security filter to read path denial, all through one central policy engine."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: tool_permission_and_filesafe_invocation_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0040"
preserved_exact_tokens:
- "Plans/Tools.md"
- "central tool registry"
- "permission model (allow/deny/ask)"
- "OpenCode Permissions"
- "FileSafe and tool permissions are complementary"
- "may the agent call this tool?"
- "may this specific invocation proceed?"
- "command blocklist ≈ bash deny patterns"
- "write scope ≈ edit path allowlist"
- "security filter ≈ read path deny (e.g. .env)"
- "single central policy engine"
- "Tools.md §2.4"
- "§2.5"
- "§8.2"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Tools.md owns registry-level permission policy; FileSafe owns invocation-specific guard decisions."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-071 - Assistant YOLO Shared FileSafe Config And Guard Primacy

```yaml
plan_unit_id: F2-071
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Guarded YOLO skips ordinary tool prompts under Permissions PS-146/148 and allows ordinary push/publication,
  but uses the same single resolved FileSafe policy as every other run. Root, secret, destructive-command,
  pre-write safe-point, DAE and protected-human checks remain. A build grant never disables FileSafe; exact
  Y1/grant evidence is evaluated by its structured admission path. No Assistant-only bypass or agent-authored
  relaxation is created. Amended 2026-12-01 (DL-2612). For a run using No guards, FileSafe allows all commands without asking or blocking, including destructive commands, access to sensitive files and writes outside the task’s write roots. Pre-write safe points for undo, receipts and logs stay on. Both YOLO choices use the same mandatory DAE strategy. An interview is outside YOLO. Each sensitive read in an interview still requires its own approval under CEN1.
gui_related: false
gui_classification_reason: This unit defines backend guard primacy and shared config behavior for Assistant
  YOLO mode.
split_recommended: false
depends_on:
- PS-146
- PS-147
- PS-148
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Guarded YOLO skips ordinary tool prompts and allows ordinary push and publication while taking the same single resolved FileSafe policy as other guarded runs."
- "For a guarded YOLO run with its FileSafe guards active, root, secret, destructive-command, pre-write safe-point, DAE and protected-human checks still run."
- "A build grant does not disable FileSafe, and the grant evidence is evaluated by its structured admission path."
- "Guarded YOLO creates no Assistant-only FileSafe bypass and no agent-authored relaxation."
- "Both YOLO choices use mandatory DAE. For an accepted No guards run, pre-write safe points, receipts and logs are still recorded and jail containment and independent permissions still apply."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: assistant_yolo_shared_filesafe_config_and_guard_primacy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0041
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- YOLO mode
- maximum permissions
- no permission prompts
- no human approval step
- primary protection layer
- Same FileSafe config for Assistant
- Command blocklist
- Write scope
- Security filter
- No separate "Assistant-only" bypass unless explicitly configured
- 10a. FileSafe and Assistant YOLO mode
negative_constraints:
- No separate Assistant-only FileSafe bypass or implicit relaxation follows from YOLO.
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Assistant YOLO mode removes permission prompts and the human approval step, so Assistant
  chat and YOLO runs must use the same FileSafe settings as the rest of the app and FileSafe remains the primary
  protection layer for destructive commands, write scope, and sensitive files.'
owner_boundary_notes:
- Assistant chat owns chat mode semantics; FileSafe owns guard enforcement and safety state consumed by Assistant
  YOLO runs.
owner_hints:
- Plans/FileSafe.md
```

### F2-072 - YOLO FileSafe Visible State And Explicit Override Surface

```yaml
plan_unit_id: F2-072
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: YOLO shows active resolved FileSafe state and keeps its owner Settings route easy to reach.
  The existing one switch and individual Advanced guard settings use SSYS-059 safety combination; Computer
  On defeats Project Off. Any authenticated human relaxation is explicit, labelled, scoped and audited under
  the current owner policy, never an automatic per-chat switch or a way for an agent to clear its own block. Amended 2026-12-01 (DL-2612). The person can select No guards in the shared mode picker and must accept its warning before FileSafe stops enforcing the guards for that run.
gui_related: true
gui_classification_reason: This unit defines GUI-visible FileSafe state, warning, and per-context override
  presentation for YOLO mode.
split_recommended: false
depends_on:
- PS-144
- PS-148
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With YOLO on, the interface shows the active resolved FileSafe state and keeps the owner Settings route easy to reach."
- "A human relaxation of FileSafe is explicit, labelled, scoped and audited under the owner policy, and no automatic per-chat switch performs it."
- "An agent cannot use a relaxation surface to clear a block it is under."
- "When Computer is On and Project is Off, Computer On decides the safety combination."
- "Selecting No guards opens its warning in the shared mode picker. Declining retains the preceding mode and default, and FileSafe guard suspension for the run requires acceptance."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: yolo_filesafe_visible_state_and_explicit_override_surface
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0041
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Recommend FileSafe on when YOLO is on
- FileSafe protects you when YOLO is on
- small indicator
- Configurable and visible
- §13.4
- §15.5
- relax FileSafe for this chat only
- explicit, clearly labeled setting--not the default
- FileSafe should be the main line of defense
negative_constraints:
- Per-context FileSafe relaxation is not the default when YOLO is on.
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 S3/Y1: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: When YOLO is enabled, the GUI should recommend or warn that FileSafe remain enabled,
  expose active FileSafe state without deep navigation, keep FileSafe toggles easy to find, and allow any per-chat
  FileSafe relaxation only through an explicit clearly labeled non-default setting.'
owner_boundary_notes:
- Final GUI and Assistant UI consume FileSafe state visibility requirements; FileSafe owns safety state.
owner_hints:
- Plans/FileSafe.md
```

### F2-073 - Dirty Layer Search Results Do Not Weaken Mutation Guards

```yaml
plan_unit_id: F2-073
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Dirty-layer freshness from grep/search acceleration does not weaken FileSafe mutation or
  /path-guard behavior; any accelerated search result that leads to a write, patch, restore, or
  generated edit still passes canonicalization, write-scope, security-filter, and optimistic-
  concurrency checks before mutation.
gui_related: false
gui_classification_reason: >-
  This unit defines backend mutation guard requirements for accelerated search results.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A write, patch, restore or generated edit that started from an accelerated search result still passes canonicalization, write-scope and security-filter checks before the mutation."
- "Dirty-layer freshness from grep or search acceleration does not weaken FileSafe mutation behaviour or the /path-guard."
- "A write or patch that started from a dirty-layer accelerated search result is checked against optimistic concurrency before it mutates, and a stale revision aborts with error.concurrent_edit_conflict instead of overwriting newer content."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: dirty_layer_search_results_do_not_weaken_mutation_guards
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0043"
preserved_exact_tokens:
- "dirty-layer freshness"
- "grep/search acceleration"
- "/path-guard"
- "write, patch, restore, or generated edit"
- "FileSafe canonicalization"
- "write-scope"
- "security-filter"
- "optimistic-concurrency checks"
- "11.1 FileSafe: Write scope (CRITICAL)"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/storage-plan.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-074 - Realpath Before Scope Check Owner Invariant

```yaml
plan_unit_id: F2-074
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  All file paths submitted to FileSafe write-scope or security-filter checks resolve through
  realpath before scope comparison, normalize relative paths against working_directory, resolve
  symlinks, fail closed on resolution failure, compare non-existent create targets through the
  canonical nearest existing parent plus normalized final segment, recheck before dispatch/promote
  to close TOCTOU gaps, and never compare unresolved paths against allowed_files.
gui_related: false
gui_classification_reason: >-
  This unit is the owner-anchor PlanUnit for backend realpath-before-scope behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Non-existent create targets deny if the nearest existing parent cannot be canonicalized or introduces ambiguous case/symlink behavior."
- "Pre-dispatch and pre-rename path rechecks emit filesafe.path_denied on TOCTOU drift."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: realpath_before_scope_check_owner_invariant
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0044"
preserved_exact_tokens:
- "realpath()"
- "working_directory"
- "resolve symlinks"
- "fail-closed"
- "allowed_files"
- "TOCTOU"
- "filesafe.path_denied"
- "canonicalize().unwrap_or_else(|_| original_path)"
- "prohibited"
- "11.1.1 Realpath-before-scope-check invariant"
negative_constraints:
- "Never fall back to comparing the unresolved path against allowed_files."
- "The fallback pattern canonicalize().unwrap_or_else(|_| original_path) is prohibited for FileSafe-managed write-scope checks."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Architecture_Invariants.md"
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md"
- "ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Tools.md"
- "F2-046 is earlier integration/consumer coverage; this unit is the owner-anchor for the invariant."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-075 - Atomic Replacement Write Pattern And Direct Write Prohibition

```yaml
plan_unit_id: F2-075
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  All FileSafe-managed file mutations follow INV-017 and section 11.1.2. In the target directory,
  use temp -> fsync -> rename -> fsync(parent directory) before reporting durable success.
  Fail closed when equivalent directory-entry durability is unavailable.
  Direct os.WriteFile-style writes are prohibited for managed mutations.
gui_related: false
gui_classification_reason: >-
  This unit defines backend atomic replacement requirements.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe-managed mutation writes a temporary file in the target directory, fsyncs it, renames it over the target, then fsyncs the parent directory before reporting durable success."
- "No managed mutation takes a direct os.WriteFile-style write."
- "When the platform cannot establish equivalent directory-entry durability, a FileSafe-managed replacement fails closed and does not report durable success."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: atomic_replacement_write_pattern_and_direct_write_prohibition
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0045"
preserved_exact_tokens:
- "Atomic write and /durability contract"
- "temp -> fsync -> rename"
- "target directory"
- "Direct `os.WriteFile`-style writes are not allowed"
- "managed mutations"
negative_constraints:
- "Direct os.WriteFile-style writes are not allowed for managed mutations."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-076 - Managed Overwrite Backup Lineage And Fail Closed Metadata

```yaml
plan_unit_id: F2-076
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  When a managed mutation overwrites an existing target and is not append-only, PM creates a
  recoverable pre-write backup or safe point keyed by session/run/turn and target path; backup
  creation or backup-metadata persistence failure fails closed before modifying the target.
gui_related: false
gui_classification_reason: >-
  This unit defines backend overwrite backup and metadata durability behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An overwrite of an existing target that is not append-only leaves a recoverable pre-write backup or safe point keyed by session/run/turn and target path."
- "When the backup or its metadata cannot be persisted, the target is not modified."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: managed_overwrite_backup_lineage_and_fail_closed_metadata
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0045"
preserved_exact_tokens:
- "Managed overwrite safety"
- "recoverable pre-write backup"
- "safe point"
- "session/run/turn"
- "target path"
- "undo and recovery"
- "backup creation"
- "backup-metadata persistence"
- "fails closed before the target path is modified"
negative_constraints:
- "Backup creation or backup-metadata persistence failure must fail closed before the target path is modified."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Contracts_V0.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-077 - Same Directory Temp Lifecycle And Janitor Boundaries

```yaml
plan_unit_id: F2-077
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Replacement writes use same-directory temp files named <target>.tmp.<random>, fsync the temp,
  and atomically rename over the target; startup janitor cleanup may remove stale .tmp.*
  artifacts and emit recovery events but must not delete active session backups or referenced
  safe-point records.
gui_related: false
gui_classification_reason: >-
  This unit defines backend temp-file lifecycle and janitor boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A replacement write puts its temp file next to the target as <target>.tmp.<random>, fsyncs that temp, and renames it over the target."
- "A replacement write does not use a per-session temp directory, because the rename relies on the same filesystem."
- "A startup janitor sweep that removes a stale .tmp.* artifact emits the structured recovery event for that removal, and a sweep that removes nothing emits none."
- "The janitor deletes no live session backup and no safe-point record still referenced by an active session lineage."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: same_directory_temp_lifecycle_and_janitor_boundaries
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0045"
preserved_exact_tokens:
- "Temp-file lifecycle rules"
- "same-directory temp files only"
- "<target>.tmp.<random>"
- "fsync(temp)"
- "atomic rename"
- "per-session temp directories"
- "MUST NOT be used for replacement writes"
- "boot/startup janitor"
- "stale `.tmp.*` artifacts"
- "structured recovery event"
- "MUST NOT delete live session backups or safe-point records"
negative_constraints:
- "Per-session temp directories must not be used for replacement writes that rely on same-filesystem atomic rename."
- "Janitor cleanup must not delete live session backups or safe-point records that are still referenced by an active session lineage."
compatibility_only_notes: []
stale_retired_dispositions:
- "Boot/startup janitor and stale-temp cleanup details are recovery lineage that must remain bounded by active-session backup and safe-point preservation."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Architecture_Invariants.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-078 - Mutable Rewrite CAS Owner Anchor And Read Revision Capture

```yaml
plan_unit_id: F2-078
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  All mutable FileSafe rewrite paths, including plan apply, patch apply, safe auto-fix, context
  file rewrite, and verification-driven rewrite, follow the same optimistic-concurrency CAS
  contract by capturing read_revision={mtime_ns, content_sha256} and current git head state
  before rewrite and rechecking at /pre-promote before rename.
gui_related: false
gui_classification_reason: >-
  This unit defines backend CAS owner-anchor and read-revision capture behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Each mutable rewrite path, including plan apply, patch apply, safe auto-fix, context file rewrite and verification-driven rewrite, captures read_revision={mtime_ns, content_sha256} and the current head state before the rewrite."
- "The captured revision is rechecked at /pre-promote before the rename."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: mutable_rewrite_cas_owner_anchor_and_read_revision_capture
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0046"
preserved_exact_tokens:
- "11.1.2a Optimistic concurrency for mutable rewrites"
- "plan apply"
- "patch apply"
- "safe auto-fix"
- "context file rewrite"
- "verification-driven rewrite"
- "optimistic-concurrency / CAS contract"
- "LFA-002"
- "read_revision={mtime_ns, content_sha256}"
- "current head state"
- "/pre-promote"
- "pre-rename check"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Resolved fidelity blocker LFA-002 makes this anchor the FileSafe owner for managed-mutation integrity."
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-079 - Concurrent Edit Conflict Surface And Post Write State

```yaml
plan_unit_id: F2-079
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  If pre-promote target state no longer matches captured read_revision, the rewrite aborts with
  error.concurrent_edit_conflict, surfaces a structured result for
  reconciliation/retry/escalation, and successful rewrites update tracked post-write state for
  verification, undo, and follow-up actions.
gui_related: false
gui_classification_reason: >-
  This unit defines backend concurrent-edit conflict and post-write state behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When the pre-promote target state no longer matches the captured read_revision, the rewrite aborts with error.concurrent_edit_conflict instead of silently overwriting the newer content."
- "The aborted rewrite surfaces a structured result that offers request reconciliation, retry from fresh state or escalation to the user."
- "A successful rewrite updates the tracked post-write state that verification, undo and follow-up actions read."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: concurrent_edit_conflict_surface_and_post_write_state
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0046"
preserved_exact_tokens:
- "error.concurrent_edit_conflict"
- "silently overwriting newer content"
- "structured result"
- "request reconciliation"
- "retry from fresh state"
- "escalate to the user"
- "Successful rewrites"
- "tracked post-write state"
- "verification, undo, and follow-up actions"
negative_constraints:
- "Managed rewrites must not silently overwrite newer content."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/GitHub_Integration.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-080 - Optimistic Concurrency Boundary For Rewrite Vs Append Durability

```yaml
plan_unit_id: F2-080
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe uses optimistic concurrency rather than mandatory file locking for ordinary mutable
  rewrites, while append-only seglog and event writers remain outside this rewrite path and do
  not use error.concurrent_edit_conflict for ordinary append durability.
gui_related: false
gui_classification_reason: >-
  This unit defines the backend boundary between mutable rewrites and append-only durability.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An ordinary mutable rewrite runs under optimistic concurrency, with no mandatory file lock taken."
- "An ordinary append to seglog or an event writer reports no error.concurrent_edit_conflict, because those writers stay outside the rewrite path."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: optimistic_concurrency_boundary_for_rewrite_vs_append_durability
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0046"
preserved_exact_tokens:
- "optimistic concurrency"
- "mandatory file locking"
- "ordinary mutable rewrites"
- "Append-only seglog/event writers"
- "outside this rewrite path"
- "error.concurrent_edit_conflict"
- "ordinary append durability"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FileSafe.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-081 - Snapshot And Undo Lineage Isolation

```yaml
plan_unit_id: F2-081
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Snapshot indexes and safe points are scoped to active run/session lineage, restore must not
  invalidate or delete snapshots preserved for other sessions or legal-hold reasons, identifiers
  are unique across retained snapshots, and restore paths cannot assume a single global scratch
  snapshot directory.
gui_related: false
gui_classification_reason: >-
  This unit defines backend snapshot and undo isolation behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Restoring one safe point leaves the snapshots preserved for other sessions and for legal-hold reasons intact."
- "Snapshot identifiers are unique across the retained set, so two retained snapshots never share one identifier."
- "No restore path assumes a single global scratch snapshot directory; each resolves snapshots through its run or session lineage."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: snapshot_and_undo_lineage_isolation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0046"
preserved_exact_tokens:
- "Snapshot and undo isolation"
- "active run/session lineage"
- "Restoring one safe point"
- "different sessions"
- "legal-hold reasons"
- "Snapshot identifiers"
- "unique across the retained set"
- "single global scratch snapshot directory"
- "reversible checkpoint"
- "metadata"
negative_constraints:
- "Restoring one safe point must never invalidate or delete other snapshots preserved for different sessions or legal-hold reasons."
- "No restore path may assume a single global scratch snapshot directory."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-082 - Git Snapshot Subprocess Integrity And Reversibility Claims

```yaml
plan_unit_id: F2-082
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Git or shell subprocesses used for reversible checkpoints treat non-zero exits from mutation-
  sensitive commands as hard errors, verify staged state with git status --porcelain after git
  add, and never downgrade real staging, stash, or checkout failures into success-shaped state;
  any path claiming reversibility must satisfy the full contract.
gui_related: false
gui_classification_reason: >-
  This unit defines backend git checkpoint integrity and reversibility claims.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An actual staging, stash or checkout failure during reversible checkpoint creation produces a hard error even in a flow that treats an empty commit as informational."
- "After git add, the staged state is verified with git status --porcelain before the snapshot metadata is accepted as durable."
- "A git or shell subprocess used to materialize a reversible checkpoint records enough metadata to say whether a checkpoint was actually created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: git_snapshot_subprocess_integrity_and_reversibility_claims
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0046"
preserved_exact_tokens:
- "Git subprocess integrity for snapshot materialization"
- "git add"
- "git commit"
- "git stash"
- "git checkout"
- "hard errors"
- "git status --porcelain"
- "nothing to commit"
- "success-shaped state"
- "local and remote-mode project mutations"
- "claims reversibility"
- "full contract"
negative_constraints:
- "The nothing to commit case must not downgrade real staging, stash, or checkout failures into success-shaped state."
- "Any path that claims reversibility must satisfy the full snapshot and undo contract."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/FileSafe.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-083 - Filesystem Case Sensitivity Probe And Session Cache

```yaml
plan_unit_id: F2-083
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: At each actual working-root initialization, including a chat folder or granted application
  root, PM probes case sensitivity with .pm_case_probe versus .PM_CASE_PROBE, uses the existing stricter case-sensitive
  fallback if probe creation fails, and caches the result by normalized root plus Host/Environment/filesystem
  identity for the session. FileSafe and Permissions share that result. A read-only home-read grant does not
  authorize creating a probe file there.
gui_related: false
gui_classification_reason: This unit defines backend filesystem case-sensitivity detection.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "At each actual working-root initialization, including a chat folder and a granted application root, PM probes .pm_case_probe versus .PM_CASE_PROBE on the actual Host/Environment."
- "When the probe cannot be created, PM takes the stricter case-sensitive setting."
- "The probe result is cached by normalized root plus Host/Environment/filesystem identity for the session, and FileSafe and Permissions read that one result."
- "A read-only home-read grant does not authorize creating a probe file in that root."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: filesystem_case_sensitivity_probe_and_session_cache
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0047
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Case-sensitivity detection contract
- .pm_case_probe
- .PM_CASE_PROBE
- same inode
- case-insensitive
- read-only filesystem
- permission error
- defaults to case-sensitive mode
- cached per project root
- project session
negative_constraints:
- If the case-sensitivity probe cannot be created, PM defaults to case-sensitive mode.
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N6: current behavior is the replacement canonical_text; superseded source remains lineage only.
  Superseded clause: At project or worktree root initialization, PM probes filesystem case sensitivity with
  a temporary .pm_case_probe file, checks whether .PM_CASE_PROBE resolves to the same inode, defaults to case-sensitive
  mode if the probe cannot be created, and caches the detected flag per project root for FileSafe and permission
  comparisons within the session.'
owner_boundary_notes:
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md'
owner_hints:
- Plans/FileSafe.md
```

### F2-084 - Shared NFC Case Fold Path Comparison Contract

```yaml
plan_unit_id: F2-084
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe write-scope checks and Permissions_System path-pattern matching use identical
  filesystem-aware normalization: Unicode NFC plus locale-independent lowercasing on case-
  insensitive filesystems, and byte-for-byte comparison after NFC only on case-sensitive
  filesystems.
gui_related: false
gui_classification_reason: >-
  This unit defines backend shared path normalization requirements.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "On a case-insensitive filesystem the FileSafe write-scope check and the Permissions_System path matching both compare after NFC plus locale-independent lowercasing."
- "On a case-sensitive filesystem the comparison is byte-for-byte after NFC normalization only."
- "For the same path, FileSafe write-scope checks and Permissions_System path-pattern matching produce identical normalized comparison results."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: shared_nfc_case_fold_path_comparison_contract
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0047"
preserved_exact_tokens:
- "Unicode NFC normalization"
- "locale-independent lowercasing"
- "case-insensitive filesystems"
- "case-sensitive filesystems"
- "byte-for-byte"
- "NFC normalization only"
- "identical in FileSafe write-scope checks and Permissions_System path-pattern matching"
- "Divergence between the two is a security defect"
negative_constraints:
- "Divergence between FileSafe and Permissions_System path normalization is a security defect."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Tools.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-085 - File Record LRU Cap And Event State Rebuild

```yaml
plan_unit_id: F2-085
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  In-memory file records are bounded by an LRU cap of 10,000 entries, and eviction rebuilds from
  canonical event state on next access without silently losing guard correctness.
gui_related: false
gui_classification_reason: >-
  This unit defines backend file-record lifecycle behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "In-memory file records stay under an LRU cap of 10,000 entries."
- "After eviction the next access rebuilds the record from canonical event state instead of a guard-local copy."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: file_record_lru_cap_and_event_state_rebuild
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0047"
preserved_exact_tokens:
- "In-memory file records"
- "LRU cap of 10,000 entries"
- "Eviction rebuilds"
- "canonical event state"
- "next access"
- "does not silently lose guard correctness"
negative_constraints:
- "LRU eviction must not silently lose guard correctness."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-086 - FileSafe Mutation Owner Boundary And Checklist Anchor Authority

```yaml
plan_unit_id: F2-086
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe 11.1.x mutation-integrity rules consume adjacent runtime, prompt, storage, usage,
  auth, permission, and orchestrator contracts; FileSafe owns whether a mutation may proceed,
  not those owners full policy surfaces, and historical ### 15.12 Integration Checklist lineage
  is superseded by live ## 9. Implementation Checklist authority.
gui_related: false
gui_classification_reason: >-
  This unit defines backend owner-boundary and checklist-anchor authority.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe decides whether a mutation may proceed, while the runtime, prompt, storage, usage, auth, permission and orchestrator owners keep their full policy surfaces."
- "The historical integration checklist lineage is superseded, and the live implementation checklist section carries authority."
- "Which adjacent contract supplies each mutation-integrity check has provenance: gap; gap_note: F2-086 names the neighbouring owners without mapping a check to one."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_mutation_owner_boundary_and_checklist_anchor_authority
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "11.1.x mutation-integrity rules"
- "consumers of adjacent runtime, prompt, storage, usage, auth, permission, and orchestrator contracts"
- "FileSafe owns whether a mutation may proceed"
- "not the full policy surface"
- "non-canonical"
- "### 15.12 Integration Checklist"
- "historical checklist lineage only"
- "## 9. Implementation Checklist"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "### 15.12 Integration Checklist is historical checklist lineage only; the live checklist anchor is ## 9. Implementation Checklist."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-087 - Packet Over Scope And Adjacent Owner Routing Dispositions

```yaml
plan_unit_id: F2-087
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Packet anchor-staleness and research_packet.json path-level over-scope are guard evidence
  only, not FileSafe ownership expansion; adjacent owner routing stays outside FileSafe and
  stale extra packet paths such as Plans/MCP_Integration.md do not expand FileSafe ownership
  unless they create a concrete compiled-prompt, executable-surface, write-scope, or mutation-
  safety concern.
gui_related: false
gui_classification_reason: >-
  This unit defines backend owner-routing and stale packet disposition.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: packet_over_scope_and_adjacent_owner_routing_dispositions
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "Packet anchor-staleness"
- "guard evidence"
- "FileSafe ownership expansion"
- "Gap #45"
- "child-runtime"
- "crew-summary"
- "Plans/CLI_Bridged_Providers.md"
- "Plans/Run_Modes.md"
- "Plans/storage-plan.md"
- "Plans/Prompt_Pipeline.md"
- "Plans/assistant-chat-design.md"
- "research_packet.json"
- "Plans/MCP_Integration.md"
- "/MCP_Integration.md"
- "compiled-prompt"
- "executable-surface"
- "write-scope"
- "mutation-safety concern"
negative_constraints:
- "Stale packet over-coverage and stale packet paths do not expand FileSafe ownership."
compatibility_only_notes: []
stale_retired_dispositions:
- "Packet anchor-staleness and research_packet.json path-level over-scope are guard evidence only, not FileSafe ownership expansion."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-088 - LFA 002 Drift Evidence And Under Targeted Packet Replacement

```yaml
plan_unit_id: F2-088
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Drift-risk checks comparing Contracts_V0.md#4.1 AuthState and FileSafe.md#11.1.2a against
  exact contract identifiers are valid verification inputs, but stale packet over-coverage and
  under-targeted stale replacement bodies must be removed or replaced before packetization.
gui_related: false
gui_classification_reason: >-
  This unit defines backend verification evidence handling for LFA-002 drift.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: lfa_002_drift_evidence_and_under_targeted_packet_replacement
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "Contracts_V0.md#4.1 AuthState"
- "FileSafe.md#11.1.2a Optimistic concurrency for mutable rewrites"
- "exact contract identifiers"
- "stale packet over-coverage"
- "stale replacement bodies"
- "LFA-002"
- "/pre-promote"
- "pre-rename recheck"
- "read_revision={mtime_ns, content_sha256}"
- "error.concurrent_edit_conflict"
- "git status --porcelain"
- "under-targeted LFA evidence"
- "before packetization"
negative_constraints:
- "Stale packet bodies must be replaced before packetization when they omit required LFA-002 managed-mutation details."
compatibility_only_notes: []
stale_retired_dispositions:
- "Under-targeted stale packet bodies are evidence to replace, not owner text to copy forward."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-089 - Dispatch Gating And Child Runtime Authority Consumption

```yaml
plan_unit_id: F2-089
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Dispatch gating consumes Tools policy application order so validate_tool_args and
  no-dispatch-on-length always block before spawn, and—when FileSafe guards are active (branching
  around the blocking filters only for accepted No guards under §10a while keeping path resolution,
  jail containment, pre-write safe points, independent permissions, and audit on both paths)—
  compiled-output safety and FileSafe write-scope checks block before spawn; listener and child-run
  supervision consume orchestrator task-envelope, child-runtime, and parent-clamped authority
  without widening child authority beyond parent policy.
gui_related: false
gui_classification_reason: >-
  This unit defines backend dispatch and child-runtime safety inputs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With FileSafe guards active, compiled-output safety and FileSafe write-scope failures block before spawn in Tools policy application order."
- "A child run takes its authority from the parent-clamped values and never widens it beyond the parent policy."
- "Argument-validation and length denials prevent spawn in both guarded execution and an accepted No guards run."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: dispatch_gating_and_child_runtime_authority_consumption
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "### 8.2 Policy application order and invocation flow"
- "validate_tool_args"
- "no-dispatch-on-length"
- "compiled-output safety"
- "FileSafe write-scope checks"
- "block before spawn"
- "task-envelope"
- "child-runtime"
- "parent-clamped"
- "/listener"
- "budget-overrun handling"
- "similarity-based doom-loop evidence"
- "without widening child authority beyond parent policy"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Tools.md owns policy application order; orchestrator owns listener and child-run supervision authority."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-090 - Prompt Mode Compiled Context Safety Boundary

```yaml
plan_unit_id: F2-090
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe validates the compiled prompt/context safety view, while Run Modes, Prompt Pipeline,
  and assistant chat own mode effects, context assembly, cache preservation, dynamic shrinking,
  on-demand retrieval, cachedContent markers, TTL refresh behavior, non-open-ended cache
  lifetime, and token-savings calculations.
gui_related: false
gui_classification_reason: >-
  This unit defines backend prompt and mode safety ownership boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: prompt_mode_compiled_context_safety_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "## 0. Scope and SSOT status"
- "## 7. Mode effects on context management"
- "## 2. Compaction and pruning"
- "### 2.1 Context assembly and cache preservation"
- "### 2.2 Dynamic context shrinking"
- "/on-demand"
- "cachedContent"
- "TTL refresh behavior"
- "non-open-ended cache lifetime"
- "token-savings calculations"
- "/truncatable"
negative_constraints:
- "FileSafe treats /truncatable context only as a safety input, not as permission to drop protected evidence."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Run_Modes, Prompt_Pipeline, and assistant-chat-design own mode and context behavior consumed by FileSafe."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-091 - Assistant Chat Context Display Consumer Boundary

```yaml
plan_unit_id: F2-091
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Assistant chat owns visible context display and related route references that FileSafe may
  consume as safety inputs, including context usage display, context-detail, concurrent-thread,
  and global context markers.
gui_related: true
gui_classification_reason: >-
  This unit preserves GUI/user-visible assistant chat context-display ownership references.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: assistant_chat_context_display_consumer_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "## 12. Context usage display"
- "context-detail"
- "concurrent-thread"
- "/global"
- "### 23.4 Adopted enhancements"
- "visible context display"
- "FileSafe safety inputs"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "### 23.4 Adopted enhancements is stale owner-routing evidence when assistant-chat-design owns ## 12. Context usage display."
owner_boundary_notes:
- "Plans/assistant-chat-design.md owns context usage display and visible chat context surfaces."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-092 - Storage Usage Auth Billing Input Boundary

```yaml
plan_unit_id: F2-092
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Storage, usage, auth, and billing owner contracts supply effective runtime inputs to FileSafe,
  but FileSafe does not own or authorize auth state, billing state, usage ledgers, budget
  decisions, or context-compilation state; legacy cost and null-padding examples are display or
  migration evidence only.
gui_related: false
gui_classification_reason: >-
  This unit defines backend storage, usage, auth, and billing input boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: storage_usage_auth_billing_input_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "### Naming and migration rules"
- "app-data-root"
- "/unsafe-filesystem"
- "bounded-collections retention"
- "cost_microdollars: u64"
- "estimated_cost_usd: f64"
- "### 4.1 AuthState"
- "### Billing entity field contract"
- "billing_entity"
- "/presence"
- "/null-padding"
- "auth_realm = null"
- "account_id = null"
- "auth_surface = null"
- "FileSafe-as-owner wording is invalid"
negative_constraints:
- "Legacy estimated_cost_usd and null-padding examples cannot authorize a mutation, budget decision, or usage ledger update."
- "FileSafe-as-owner wording is invalid for auth state, billing state, or context-compilation state."
compatibility_only_notes:
- "estimated_cost_usd: f64 is display or migration evidence only."
- "Null-padded auth and billing example values are stale examples; effective presence or absence is determined by owner contracts."
stale_retired_dispositions:
- "/null-padding, auth_realm = null, account_id = null, and auth_surface = null are stale example values."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-093 - Subagent Scope Credential Cache And Executable Surface Gating

```yaml
plan_unit_id: F2-093
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe consumes subagent tool identity, child-run scope, concurrency caps, credential
  callback modes, TTL-valid tool discovery cache, and explicit approval or signing evidence for
  executable plugin surfaces as safety inputs without redefining crew scheduling or tool
  discovery policy.
gui_related: false
gui_classification_reason: >-
  This unit defines backend subagent, credential, cache, and executable-surface safety inputs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An executable plugin surface needs explicit approval or signing evidence before FileSafe allows execution-modifying behaviour."
- "A transient tool discovery miss does not turn into permanent executable access."
- "FileSafe takes subagent tool identity, child-run scope, concurrency caps, credential callback modes and the TTL-valid discovery cache as safety inputs without redefining crew scheduling or tool discovery policy."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: subagent_scope_credential_cache_and_executable_surface_gating
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "Plans/orchestrator-subagent-integration.md"
- "### 4. Subagent -- Backend"
- "Plans/Tools.md"
- "### 2.3 Session vs run; subagents"
- "max_concurrent_agents_per_crew=8"
- "max_concurrent_crews_per_platform=4"
- "/ephemeral/manual"
- "TTL-bound credentials"
- "clientId"
- "lazy-load LESSON"
- "TTL-valid cache"
- "transient discovery miss"
- "permanent executable access"
- "/custom-tool/plugin/executable"
- "/signing"
negative_constraints:
- "A transient tool discovery miss must not become permanent executable access."
- "Executable plugin surfaces require explicit approval or signing evidence before FileSafe allows execution-modifying behavior."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Subagent scheduling and tool discovery owners define policy; FileSafe consumes effective safety inputs."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-094 - Atomic CAS Restatement And Legacy Audit Evidence Boundary

```yaml
plan_unit_id: F2-094
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  S0048 restates atomic replacement and CAS contracts as safety inputs and classifies stale
  legacy-term audits, escaped legacy fallback wording, EXEC/file-record map concerns, and
  unresolved symlink TODOs as verification evidence rather than independent FileSafe policy.
gui_related: false
gui_classification_reason: >-
  This unit defines backend restatement and stale-audit evidence boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A managed rewrite whose target no longer matches the recorded read_revision={mtime_ns, content_sha256} at the pre-promote re-check emits error.concurrent_edit_conflict instead of replacing the file, because the atomic replacement and CAS contracts stay safety inputs."
- "Doc-set searches and stale-legacy-term audits are recorded as verification evidence of the FileSafe plan, and never as FileSafe policy."
- "A FileSafe-managed mutation uses the temp -> fsync -> rename pattern in the target directory, because the atomic replacement contract of S0048 remains a safety input."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: atomic_cas_restatement_and_legacy_audit_evidence_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0048"
preserved_exact_tokens:
- "temp -> fsync -> rename"
- "/janitor"
- "read_revision={mtime_ns, content_sha256}"
- "concurrent_edit_conflict"
- "error.concurrent_edit_conflict"
- "unwrap_or_else(|_| resolved_path)"
- "canonicalize() failure"
- "unwrap_or_else(\\|_\\| resolved_path)"
- "stale escaped legacy-row wording"
- "Doc-set searches"
- "stale-legacy-term audits"
- "EXEC/file-record"
- "TODO"
- "realpath-before-scope-check"
- "case-folding contracts"
negative_constraints:
- "Doc-set searches and stale-legacy-term audits are verification evidence, not FileSafe policy."
compatibility_only_notes: []
stale_retired_dispositions:
- "unwrap_or_else(\\|_\\| resolved_path) is retained only as stale escaped legacy-row wording."
- "Doc-set searches and stale-legacy-term audits are verification evidence, not FileSafe policy."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-095 - SecurityFilter Access Check And GuardError Emission

```yaml
plan_unit_id: F2-095
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  SecurityFilter stores sensitive path regexes, respects the enabled flag, converts checked
  paths to string form, and returns GuardError::SensitiveFileAccess with the file path and
  matched pattern when a sensitive pattern matches.
gui_related: false
gui_classification_reason: >-
  This unit defines backend SecurityFilter access-check behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A path matching a sensitive pattern returns GuardError::SensitiveFileAccess carrying the file path and the matched pattern."
- "The enabled flag decides whether the sensitive-path check applies at all."
- "A checked path is converted to string form before it is matched."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: securityfilter_access_check_and_guarderror_emission
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0049"
preserved_exact_tokens:
- "Security Filter (CRITICAL)"
- "DRY:DATA:SecurityFilter — Blocks access to sensitive files"
- "pub struct SecurityFilter"
- "sensitive_patterns: Vec<Regex>"
- "enabled: bool"
- "DRY:FN:check_file_access"
- "file_path: &Path"
- "Result<(), GuardError>"
- "to_string_lossy"
- "GuardError::SensitiveFileAccess"
- "pattern.as_str()"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-096 - Default Sensitive Pattern Set And Case Insensitive Matching

```yaml
plan_unit_id: F2-096
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  SecurityFilter default sensitive patterns are implemented as a fixed list of regex patterns
  compiled once in SecurityFilter::new using case-insensitive path matching, covering env files,
  secret/key/credential paths, key/cert extensions, SSH keys, and secrets directories or config
  files. The pattern for env files leaves out files named .env.example, .env.sample and
  .env.template, and every other pattern still applies to them.
gui_related: false
gui_classification_reason: >-
  This unit defines backend sensitive-pattern defaults.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The default sensitive patterns are one fixed list compiled once in SecurityFilter::new()."
- "Matching against the default patterns is case-insensitive, so an upper-case variant of a sensitive path is matched too."
- "The default set covers env files, secret, key and credential paths, key and cert extensions, SSH keys, and secrets directories or config files."
- "With the default set .env, .env.local and .env.production are blocked, and .env.example, .env.sample and .env.template can be read, in any letter case. secrets/.env.example is blocked."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: default_sensitive_pattern_set_and_case_insensitive_matching
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0049"
preserved_exact_tokens:
- "Sensitive patterns (default set)"
- "fixed list of regex patterns"
- "compiled once in `SecurityFilter::new()`"
- "case-insensitive path matching"
- "\\.env(\\..*)?$"
- ".env.example"
- ".env.sample"
- ".env.template"
- ".*secret.*"
- ".*key.*"
- ".*credential.*"
- "\\.(pem|key|p12|pfx)$"
- "id_rsa"
- "id_ed25519"
- "\\.pub$"
- "config/secrets\\."
- "secrets/"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-097 - Additive Security Filter Overrides And AGENTS Documentation Hook

```yaml
plan_unit_id: F2-097
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: default_sensitive_patterns() -> Vec<Regex> remains the mandatory sensitive baseline. Additive
  Computer-owned patterns cover cloud/service/AI sign-in directories, browser profiles, password managers,
  keychains and mail; optional .puppet-master/security-filter.local.txt remains additive Project-owned input.
  None may remove baseline secret exclusions; global home-read permission never reaches protected data.
gui_related: false
gui_classification_reason: This unit defines backend security-filter override and documentation behavior.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "default_sensitive_patterns() stays the mandatory sensitive baseline, and the Computer-owned and Project-owned patterns are additive only."
- "No added pattern removes a baseline secret exclusion."
- "A global home-read permission never reaches protected data."
- ".puppet-master/security-filter.local.txt is an optional additive input owned by the Project."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: additive_security_filter_overrides_and_agents_documentation_hook
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0049
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/N6
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- FileSafe validation layer
- default_sensitive_patterns() -> Vec<Regex>
- .puppet-master/security-filter.local.txt
- additive patterns only
- Document in AGENTS.md
negative_constraints:
- Project security-filter overrides are additive-only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-098 - Prompt And Context Compilation Safety Threat Model

```yaml
plan_unit_id: F2-098
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  ExecutionRequest.prompt and ExecutionRequest.context_files are compiled into the final
  platform prompt, so destructive prompt text and destructive content from context files are in
  FileSafe scope before platform CLI execution.
gui_related: false
gui_classification_reason: >-
  This unit defines backend prompt and context compilation threat model behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Destructive prompt text and destructive content from context files fall inside FileSafe scope before the platform CLI runs."
- "ExecutionRequest.prompt and ExecutionRequest.context_files are compiled into the final platform prompt that FileSafe inspects."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: prompt_and_context_compilation_safety_threat_model
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0050"
preserved_exact_tokens:
- "ExecutionRequest.prompt"
- "ExecutionRequest.context_files"
- "append_prompt_attachments()"
- "Final Prompt"
- "platform CLI"
- "destructive commands in their prompts"
- "context files may contain destructive commands"
- "11.3 Prompt Content Checking & Context Compilation"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Aligns with existing compiled-context FileSafe units and does not replace them."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-099 - Platform Attachment Token Format Contract

```yaml
plan_unit_id: F2-099
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  append_prompt_attachments authorizes each context file before opening it (aligned with F2-043 and
  F2-102) and formats non-sensitive context file references with platform-specific token prefixes,
  using empty prefixes for Cursor, Codex, and Claude text attachments and @ path tokens for Gemini
  and Copilot, while Codex must not rely on --add-dir for prompt attachment semantics and Claude
  append-system-prompt-file is only an implementation detail. For any approved sensitive read
  (including sensitive interview reads under CEN1), bind the approval to immutable content (the
  approved bytes or a reference to a read-only immutable copy) and pass only that to the provider
  adapter—never the live original path—so provider CLIs such as Gemini and Copilot cannot open the
  live original after host checks; another read of the original requires a fresh approval.
gui_related: false
gui_classification_reason: >-
  This unit defines backend platform attachment formatting behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: platform_attachment_token_format_contract
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0050"
preserved_exact_tokens:
- "DRY:FN:append_prompt_attachments"
- "token_prefix"
- "\"\""
- "\"@\""
- "Reference attachments:"
- "@/path/to/file.rs"
- "Cursor"
- "Gemini"
- "Copilot"
- "Codex"
- "Claude"
- "do not rely on `--add-dir`"
- "--append-system-prompt-file"
- "Platform-Specific Context Compilation"
negative_constraints:
- "Codex must not rely on --add-dir for prompt attachment semantics."
- "Claude --append-system-prompt-file usage is an implementation detail only when needed."
- "Never pass a live original sensitive file path to a provider adapter; pass only approved immutable bytes or a reference to an immutable copy, and require a fresh approval for any later read of the original."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-100 - Compiled Prompt FileSafe Integration Point

```yaml
plan_unit_id: F2-100
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe checks the compiled prompt after context compilation and before sending to the
  platform CLI, not just the original prompt, so destructive commands in context files and file
  paths in context attachments are validated.
gui_related: false
gui_classification_reason: >-
  This unit defines backend compiled prompt guard integration.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe checks the compiled prompt after context compilation and before the send to the platform CLI, not only the original prompt."
- "A destructive command carried in a context file is caught by that check."
- "File paths in context attachments are validated before the final prompt is sent."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: compiled_prompt_filesafe_integration_point
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0050"
preserved_exact_tokens:
- "FileSafe integration point"
- "compiled prompt"
- "after context compilation"
- "not just the original prompt"
- "before sending to platform CLI"
- "Destructive commands in context files are caught"
- "File paths in context attachments are validated"
- "final prompt sent to the platform is safe"
negative_constraints:
- "FileSafe must not check only the original prompt."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-101 - Prompt Command Extraction And Deduplication

```yaml
plan_unit_id: F2-101
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BashGuard.check_prompt extracts advisory candidate commands from bash, sh, shell, and SQL code
  blocks, shell prompt lines, SQL statements, and common destructive mentions in prose, then sorts
  and deduplicates commands before checking each against destructive patterns; this prompt/free-text
  extraction is defense-in-depth and never replaces final structured command/path enforcement.
gui_related: false
gui_classification_reason: >-
  This unit defines backend prompt command extraction logic.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Free-text extraction misses or ambiguity never authorize command execution or file mutation."
- "The DELETE without WHERE prose/example mismatch is resolved by treating free-text SQL extraction as advisory and structured dispatch checks as authoritative."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: prompt_command_extraction_and_deduplication
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0050"
preserved_exact_tokens:
- "DRY:FN:check_prompt"
- "DRY:HELPER:extract_commands_from_prompt"
- "bash|sh|shell|sql"
- "$ "
- "> "
- "DROP"
- "TRUNCATE"
- "DELETE without WHERE"
- "migrate[:.]fresh"
- "db[:.]drop"
- "reset\\s+--hard"
- "commands.sort()"
- "commands.dedup()"
- "Extract potential shell commands from prompt content"
negative_constraints: []
compatibility_only_notes:
- "Historical prompt extraction mismatch is preserved only as source-lineage; active canon treats prompt extraction as advisory."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-102 - Effective Request Guard Ordering Example

```yaml
plan_unit_id: F2-102
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The platform runner example clones the request into effective_request, applies section 11.3
  at each actual context read (one SensitiveReadApproval per sensitive interview read, F2-129),
  binds each approved sensitive read to immutable content (approved bytes or a reference to a
  read-only immutable copy, never the live original path; another read of the original requires a
  fresh approval), and compiles the admitted attachments into the prompt with
  append_prompt_attachments. When FileSafe guards are active (branching around the blocking prompt
  check only for an accepted No guards YOLO run under §10a), it checks the compiled prompt with
  request-bound evidence before building CLI args and on denial logs only the bounded, scrubbed
  preview and normalized identity of the rejected segment from GuardError, never the whole compiled
  prompt, as a diagnostic only; filesafe.command_denied comes only from the dispatch-time
  check_command recheck (CV-550). Operation classification selects the applicable policy; section
  11.4 governs any destructive-command override.
gui_related: false
gui_classification_reason: >-
  This unit preserves backend guard-ordering example lineage.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With FileSafe guards active, the platform runner authorizes each actual context read before compilation and checks the compiled prompt with request-bound evidence before building CLI args."
- "The request is cloned into effective_request, and that copy carries the compiled prompt."
- "When the guarded prompt check denies the compiled prompt, the diagnostic contains only the rejected segment's bounded, scrubbed preview and normalized identity. Only the dispatch-time recheck can produce filesafe.command_denied."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: effective_request_guard_ordering_example
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0050"
preserved_exact_tokens:
- "effective_request"
- "CHECK COMPILED PROMPT HERE"
- "is_verification_gate_operation"
- "Sensitive context file blocked"
- "PUPPET_MASTER_OPERATION_TYPE"
- "before building CLI args"
- "append_prompt_attachments"
- "security_filter.check_file_access"
- "allow_during_interview"
- "Key Points"
negative_constraints: []
compatibility_only_notes:
- "The token allow_during_interview is retired lineage since 2026-12-01 (CEN1, DL-2608); the ordering example's context-file check now takes one approved read instead. The token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes:
- "This is example/lineage coverage for F2-042 through F2-044 and does not replace their authority."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-103 - Structured Attachment Pre Send FileSafe Gate

```yaml
plan_unit_id: F2-103
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe applies to structured chat attachments as well as freeform prompt text and context-
  file paths, inspecting compiled prompt plus structured attachments together before platform
  send and requiring document_selection_context attachments to pass mandatory secret scrub
  before persistence; blocked forwarding emits an explicit block result and visible reason code
  instead of pretending success.
gui_related: false
gui_classification_reason: >-
  This unit defines backend pre-send attachment safety gates.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The compiled prompt and the structured attachments are inspected together before the platform send."
- "A document_selection_context attachment passes the mandatory secret scrub before it is persisted."
- "Blocked forwarding emits an explicit block result with a visible reason code and does not pretend the context was sent."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: structured_attachment_pre_send_filesafe_gate
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0051"
preserved_exact_tokens:
- "structured chat attachments"
- "freeform prompt text"
- "context-file paths"
- "compiled prompt plus structured attachments"
- "document_selection_context"
- ".env"
- "key/cert"
- "credential files"
- "explicit block result"
- "visible reason code"
- "must not pretend the context was sent successfully"
- "no_secrets_in_storage"
negative_constraints:
- "Blocked attachment forwarding must not pretend the context was sent successfully."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md, PolicyRule:no_secrets_in_storage"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-104 - Structured Attachment Storage And Redaction Defaults

```yaml
plan_unit_id: F2-104
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Heuristic secret-ish redaction stays off by default, mandatory secret scrubbing remains on for
  all structured attachments before persistence, search and indexing store bounded summaries and
  provenance only, and sensitive-storage boundaries apply before send-to-chat chips or
  structured-revision prompts are persisted.
gui_related: false
gui_classification_reason: >-
  This unit defines backend attachment persistence and redaction defaults.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Every structured attachment passes mandatory secret scrubbing before it is persisted, while heuristic secret-ish redaction stays off by default."
- "Search and indexing hold bounded summaries and provenance only, never unbounded raw selected text."
- "The sensitive-storage boundary applies before a send-to-chat chip or a structured-revision prompt is persisted."
- "Blocked forwarding uses explicit FileSafe signals and visible block reasons instead of guessed redaction success."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: structured_attachment_storage_and_redaction_defaults
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0051"
preserved_exact_tokens:
- "Heuristic secret-ish redaction remains off by default"
- "Mandatory secret scrubbing remains on"
- "bounded summaries and provenance only"
- "/sensitive-storage"
- "send-to-chat"
- "structured-revision"
- "secret-ish"
- "OFF by default"
- "blocked forwarding uses explicit FileSafe signals"
- "visible block reasons"
negative_constraints:
- "Search/indexing must not store unbounded raw selected text."
- "Blocked forwarding must use explicit FileSafe signals and visible block reasons instead of guessed redaction success."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Prompt_Pipeline.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-105 - Verification Gate Operation Type Guard Exception

```yaml
plan_unit_id: F2-105
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe guards run before verification gates. Amended 2026-12-01 (DL-2612):
  PUPPET_MASTER_OPERATION_TYPE == "verification_gate" identifies the operation only. With guards active, normal and verification_gate destructive commands,
  including test database resets during QA, require an authenticated, scoped, time-limited operator
  grant with its audit event and current FileSafe override receipt under §11.4, or an exact action
  authorized under F2-213 (structured Y1 force-with-lease or PS-147 cleanup of a verified
  build-created resource).
gui_related: false
gui_classification_reason: >-
  This unit defines backend verification-gate guard exception behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "With guards active, a destructive command in a normal or verification_gate operation remains blocked without a current authenticated, scoped, time-limited operator grant with its audit event and override receipt, or an exact action authorized under F2-213."
- "With FileSafe guards active, those guards run before the verification gate."
- "The operation type is read from PUPPET_MASTER_OPERATION_TYPE, whose verification value is verification_gate."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: verification_gate_operation_type_guard_exception
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0052"
preserved_exact_tokens:
- "Check guards BEFORE verification gates"
- "test database resets during QA"
- "PUPPET_MASTER_OPERATION_TYPE == \"verification_gate\""
- "Destructive command blocked"
- "verification_gate"
- "normal"
- "Verification gate detection"
negative_constraints:
- "The verification_gate tag alone never authorizes destructive commands. With guards active, guard enforcement may loosen only for scoped allowances under section 11.4 and for one approved sensitive read during an interview."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-106 - Attachment Gate Persistence And Visible Recovery

```yaml
plan_unit_id: F2-106
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Attachment gating remains active even during verification gates: sensitive-storage boundaries
  apply before send-to-chat or structured-revision persistence, blocked or unrestorable pending
  selection chips restore as explicit blocked or expired chips, searchable records are bounded
  summaries plus provenance, and the UI records visible reason codes and audit events instead of
  silently redacting intended text into misleading success.
gui_related: true
gui_classification_reason: >-
  This unit defines GUI-visible blocked/expired chip recovery and visible reason-code behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Attachment gating remains active even during a verification gate."
- "A blocked or unrestorable pending selection chip comes back as an explicit blocked or expired chip."
- "A searchable record holds a bounded summary plus provenance, and unbounded raw selected text is never stored for search."
- "The UI records visible reason codes and audit events instead of silently redacting intended text into a misleading success."
- "During a verification gate, an attachment whose content crosses the sensitive-storage boundary is not stored into the send-to-chat record or the structured revision, because that boundary applies before either persistence."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: attachment_gate_persistence_and_visible_recovery
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0052"
preserved_exact_tokens:
- "/sensitive-storage"
- "/expired"
- "/searchable"
- "/provenance"
- ".env"
- "/cert"
- "/redb/index/blob"
- "/audit"
- "heuristic secret-ish redaction stays OFF"
- "Pending selection chips"
- "visible reason code"
- "must not silently redact"
- "misleading successful send"
negative_constraints:
- "The UI must not silently redact intended text into a misleading successful send."
- "Unbounded raw selected text is never stored for search."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "FileSafe owns block signals; chat/GUI own chip rendering and visible reasons; storage owns persisted records."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-107 - Blocked Command Event Logging Helper

```yaml
plan_unit_id: F2-107
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The BashGuard event logging helper logs blocked commands through EventLogger by building a
  FileSafeEvent with a bounded, scrubbed command_preview and normalized_command_identity derived
  strictly from the rejected segment in GuardError (never from a whole compiled prompt or unrelated
  attachment text), matched pattern, optional agent, timestamp, and asynchronous
  log_filesafe_event call; the earlier bash_guard_block and 40-character preview example stays
  lineage only while F2-055 through F2-057 own the canonical event stream.
gui_related: false
gui_classification_reason: >-
  This unit preserves backend blocked-command logging helper behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "On an admitted and issued FileSafe event record for a destructive command blocked at dispatch, after the exact selected schema and scope, original custody, current permission, receipt and required producer adoption conditions are met, command_preview is a bounded, scrubbed preview taken only from the rejected segment in GuardError, and for an oversized rejected segment it does not exceed the preview bound."
- "With the applicable schema and scope held fixed and the exact selected schema and scope, original custody, current permission, receipt and required producer adoption conditions met, two admitted and issued FileSafe event records whose rejected GuardError segment is identical but whose surrounding prompt or attachment content differs carry the same normalized_command_identity."
- "On an admitted and issued FileSafe event record, after the exact selected schema and scope, original custody, current permission, receipt and required producer adoption conditions are met, a blocked command whose arguments carry a credential leaves no copy of that credential in command_preview or normalized_command_identity."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: blocked_command_event_logging_helper
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0053"
preserved_exact_tokens:
- "EventLogger"
- "log_blocked_command"
- "FileSafeEvent"
- "\"bash_guard_block\""
- "command_preview: command.chars().take(40).collect()"
- "GuardError::DestructiveCommand"
- "pattern_matched"
- "agent: None"
- "Utc::now()"
- "event_logger.log_filesafe_event(event).await"
negative_constraints:
- "Never log an entire compiled prompt or unrelated attachment text as command_preview or normalized_command_identity; derive both from the bounded, scrubbed rejected segment in GuardError."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This helper is lineage only; event stream authority remains F2-055 through F2-057."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-108 - Pattern Matching Accuracy Risk

```yaml
plan_unit_id: F2-108
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe pattern matching accuracy risks include regexes being too broad or too narrow,
  mitigated by testing patterns against real-world command variations, using word boundaries
  where appropriate, documenting pattern rationale in comments, and allowing project-specific
  overrides via local patterns files.
gui_related: false
gui_classification_reason: >-
  This unit captures backend pattern accuracy risk and mitigation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: pattern_matching_accuracy_risk
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0055"
preserved_exact_tokens:
- "Pattern Matching Accuracy"
- "too broad"
- "too narrow"
- "real-world command variations"
- "word boundaries"
- "\\b"
- "pattern rationale"
- "project-specific overrides"
- "local patterns file"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-109 - False Positive Review

```yaml
plan_unit_id: F2-109
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'False-positive handling for migrate:fresh and documentation examples uses prompt-context checks,
  block logging and clear authenticated override instructions. The former environment override wording is retired:
  PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is request-only, and F2-207/F2-213 require exact operator/scope/expiry/security
  receipt evidence. An environment variable alone never admits execution.'
gui_related: false
gui_classification_reason: This unit captures backend false-positive risk and user-facing error mitigation.
split_recommended: false
depends_on:
- F2-207
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is request-only, and an environment variable alone never admits a destructive execution."
- "A destructive override needs exact operator, scope, expiry and security receipt evidence."
- "A false positive such as migrate:fresh is handled through prompt-context checks, block logging and clear authenticated override instructions, with no environment variable standing in for the authenticated override."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: false_positive_review
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0056
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- False Positives
- migrate:fresh
- documentation
- Check prompt context
- environment variable
- Log all blocks for review
- clear error messages
- override instructions
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N6/Y1: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: False-positive risk covers legitimate commands or documentation examples such as
  migrate:fresh matching destructive patterns, mitigated through prompt context checks, environment override,
  block logging, and clear override instructions.'
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-110 - Pattern Performance Mitigation

```yaml
plan_unit_id: F2-110
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Pattern matching on every command may add latency, so regex patterns are compiled once at
  initialization, Rust regex is used as the efficient engine, compilation results are cached,
  and hot paths are benchmarked and optimized.
gui_related: false
gui_classification_reason: >-
  This unit captures backend performance risk and mitigation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: pattern_performance_mitigation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0057"
preserved_exact_tokens:
- "Performance Impact"
- "latency"
- "Compile regex patterns once at initialization"
- "Rust's regex crate"
- "Cache pattern compilation results"
- "Benchmark and optimize hot paths"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-111 - Multi Platform Prompt Parser Risk

```yaml
plan_unit_id: F2-111
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Different platforms format prompts differently, so FileSafe prompt checking uses platform-
  specific prompt parsers where needed, falls back to simple pattern matching, documents
  platform-specific behavior, and tests across all providers.
gui_related: false
gui_classification_reason: >-
  This unit captures backend multi-platform prompt parsing risk.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: multi_platform_prompt_parser_risk
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0058"
preserved_exact_tokens:
- "Multi-Platform Prompt Checking"
- "Different platforms format prompts differently"
- "Platform-specific prompt parsers"
- "Fallback to simple pattern matching"
- "Document platform-specific behavior"
- "Test across all providers"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-112 - Write Scope Plan Integration Risk

```yaml
plan_unit_id: F2-112
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Write-scope enforcement can be too restrictive when plans do not specify exact file paths, so
  MVP mitigation prefers directory-level permissions, keeps wildcard patterns as a future
  enhancement, gives clear blocked-write messages, and allows override for exploratory phases.
gui_related: false
gui_classification_reason: >-
  This unit captures backend write-scope planning risk.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A Project plan may explicitly declare a bounded directory as write scope when it lacks an exact file list. An empty authoritative allowlist grants no writes, even in advisory mode."
- "When write scope blocks an exploratory edit, the error explains the block and gives scoped override instructions."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: write_scope_plan_integration_risk
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0059"
preserved_exact_tokens:
- "Write-scope plan integration"
- "exact file paths"
- "directory-level permissions"
- "wildcard patterns are a future enhancement (not MVP)"
- "clear error messages"
- "exploratory phases"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-113 - Execution Request Operation Metadata Boundary

```yaml
plan_unit_id: F2-113
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Resolved FileSafe request metadata uses ExecutionRequest.env_vars only, does not add a tags
  field, and PUPPET_MASTER_OPERATION_TYPE values are fixed to normal by default,
  verification_gate, and interview. Operation tags confer no authority. With guards active, guard
  enforcement may loosen only for scoped allowances under section 11.4 and for one approved
  sensitive read during an interview. Only accepted No guards suspends the three FileSafe guards
  for a YOLO run. Interviews stay guarded.
gui_related: false
gui_classification_reason: >-
  This unit defines backend request metadata and operation type constraints.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Classifying a request as normal or verification_gate does not loosen FileSafe guards. An interview tag alone does not admit a sensitive read without a current approval for that read."
- "With no operation type supplied, FileSafe uses normal. Explicit verification_gate and interview requests retain their respective PUPPET_MASTER_OPERATION_TYPE classifications."
- "The resolved operation type is carried in ExecutionRequest.env_vars, and the request metadata defines no tags field."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: execution_request_operation_metadata_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0060"
preserved_exact_tokens:
- "ExecutionRequest.env_vars"
- "do not add a `tags` field"
- "PUPPET_MASTER_OPERATION_TYPE"
- "normal"
- "verification_gate"
- "interview"
- "never for `normal`"
- "puppet-master-rs/src/types/execution.rs"
negative_constraints:
- "Do not add a tags field to ExecutionRequest metadata."
- "Operation tags alone never loosen guards, including for normal operations. With guards active, guard enforcement may loosen only for scoped allowances under section 11.4 and for one approved sensitive read during an interview."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: CodePath:puppet-master-rs/src/types/execution.rs, EnvVar:PUPPET_MASTER_OPERATION_TYPE, EnvVar:PUPPET_MASTER_ALLOWED_FILES"
- "ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-114 - Allowed Files Env Scope Derivation And Fail Closed Strictness

```yaml
plan_unit_id: F2-114
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'PUPPET_MASTER_ALLOWED_FILES carries authoritative scope declarations derived by the owning
  request producer: current subtask files/context for Project work, or finalized task file/directory metadata
  within admitted application working roots for planless chat/Goal/Crew/Assistant Plan tasks. Relative paths
  resolve against explicit working_directory plus Host/Environment; absolute declared directories remain bound
  to their recorded root identity. Missing/empty authoritative input while file_guard.enabled is true stays
  empty and fail-closed, regardless of strict_mode.'
gui_related: false
gui_classification_reason: This unit defines backend allowed-file scope derivation and fail-closed behavior.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- Missing or empty PUPPET_MASTER_ALLOWED_FILES blocks writes regardless of strict_mode.
- strict_mode=false cannot permit writes when the allowlist, baseline, root, or guard input is absent.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: allowed_files_env_scope_derivation_and_fail_closed_strictness
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0060
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Q11/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- PUPPET_MASTER_ALLOWED_FILES
- JSON array
- repo-relative paths
- explicit directories
- missing or empty
- empty allowlist
- file_guard.enabled == true
- strict_mode
- puppet-master-rs/src/core/orchestrator.rs
- request.context_files
- context files are implicitly allowed
negative_constraints:
- Missing or empty PUPPET_MASTER_ALLOWED_FILES must be treated as an empty allowlist when file_guard.enabled
  is true.
- strict_mode=false must not turn an empty authoritative allowlist into warn-only execution.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Orchestrator owns allowed-files derivation; FileSafe enforces the effective allowlist.
- 'ContractRef: EnvVar:PUPPET_MASTER_ALLOWED_FILES, ConfigKey:filesafe.fileGuard.strictMode'
- 'ContractRef: CodePath:puppet-master-rs/src/core/orchestrator.rs, CodePath:puppet-master-rs/src/platforms/context_files.rs'
owner_hints:
- Plans/FileSafe.md
```

### F2-115 - Pattern Source Fallback Does Not Disable FileSafe

```yaml
plan_unit_id: F2-115
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Custom-pattern absence does not disable bundled/embedded fallback protection. The emergency
  embedded baseline still detects root deletion, hard reset/clean/force-push, database drop/flush and Docker
  prune families and emits filesafe.policy_degraded. A matching force-push or build cleanup is admitted only
  by the exact structured PS-146 Y1 or PS-147 grant-created-resource exception after all other guards; no regex
  deletion or blanket command allow implements the exception.
gui_related: false
gui_classification_reason: This unit defines backend pattern-source fallback behavior.
split_recommended: false
depends_on:
- PS-146
- PS-147
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- Embedded fallback baseline includes the minimum pattern list in Section 4.1.
- If bundled and embedded fallback baselines are unavailable, BashGuard emits filesafe.guard_init_failed and
  blocks.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: pattern_source_fallback_does_not_disable_filesafe
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0060
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- filesafe.bashGuard.customPatternsPath
- missing/unreadable custom pattern file
- bundled patterns still apply
- embedded minimal default list
- filesafe.policy_degraded
- rm\s+-r?f\s+/
- git\s+reset\s+--hard
- git\s+push\s+.*--force
- redis-cli\s+FLUSH(ALL|DB)
- do not disable FileSafe
negative_constraints:
- Missing custom patterns or unavailable bundled patterns must not disable FileSafe.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Reconciles with fail-closed FileSafe canon by treating embedded minimal defaults as fallback baseline, not
  a disabled guard state.
- 'ContractRef: ConfigKey:filesafe.bashGuard.customPatternsPath'
owner_hints:
- Plans/FileSafe.md
```

### F2-116 - Approved Commands Exact Normalized Match Boundary

```yaml
plan_unit_id: F2-116
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  approved_commands matching is exact after trim and whitespace-collapse normalization, and
  FileSafe must not use prefix, substring, starts_with, shell-fragment, or concatenated/chained
  command matching.
gui_related: false
gui_classification_reason: >-
  This unit defines backend approved command matching behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Approving git status rejects git status && rm -rf /."
- "Mismatch emits filesafe.command_denied with denial_code approved_command_identity_mismatch."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: approved_commands_exact_normalized_match_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0060"
preserved_exact_tokens:
- "approved_commands"
- "exact"
- "trim"
- "collapse whitespace"
- "prefix/substring"
- "starts_with"
- "shell-fragment"
- "filesafe.approvedCommands"
negative_constraints:
- "Do not use prefix, substring, starts_with, shell-fragment, or chained-command expansion matching for approved_commands."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Aligns with F2-032 approved command normalization."
- "ContractRef: ConfigKey:filesafe.approvedCommands"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-117 - Chained Command Segment Guard Evaluation

```yaml
plan_unit_id: F2-117
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  For multi-line or chained commands using newline, &&, semicolon, ||, or pipe separators,
  FileSafe checks each segment independently and blocks the whole invocation if any segment is
  blocked.
gui_related: false
gui_classification_reason: >-
  This unit defines backend chained-command evaluation behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "For a command chained with newline, &&, semicolon, || or pipe, FileSafe checks each segment on its own, so a blocked segment later in the chain is still found."
- "When one segment of a chained command is blocked, the whole invocation is blocked, so its allowed segments do not run."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: chained_command_segment_guard_evaluation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0060"
preserved_exact_tokens:
- "multi-line or chained commands"
- "\\n"
- "&&"
- ";"
- "||"
- "|"
- "check each segment independently"
- "if any segment is blocked, block the whole invocation"
- "BaseRunner::execute_command"
negative_constraints:
- "If any segment of a chained command is blocked, FileSafe blocks the whole invocation."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: CodePath:puppet-master-rs/src/platforms/runner.rs#BaseRunner::execute_command"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-118 - Git Destructive Command Pattern Enhancement

```yaml
plan_unit_id: F2-118
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Destructive Git patterns still detect hard reset, force push, branch deletion and clean -fd.
  Y1 permits only force-with-lease on a current branch PM created for this work, never main/default/protected,
  with exact repo/remote/branch/provenance/expected-head checks at dispatch. Retained destructive actions still
  ask; a PS-147 build exception is restricted to listed operations on verified grant-created resources, never
  an unowned target or broad prune.
gui_related: false
gui_classification_reason: This unit captures backend git destructive-command enhancement.
split_recommended: false
depends_on:
- PS-146
- PS-147
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The destructive Git patterns still catch hard reset, force push, branch deletion and clean -fd."
- "Y1 allows force-with-lease only on a branch PM created for this work, never on main, default or protected, with repo, remote, branch, provenance and expected-head checks at dispatch."
- "A retained destructive action still asks before it runs."
- "A build exception covers only the listed operations on verified grant-created resources, never an unowned target or a broad prune."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: git_destructive_command_pattern_enhancement
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0062
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Git Destructive Commands Guard
- destructive-commands.txt
- git\s+reset\s+--hard
- git\s+push\s+.*--force
- git\s+push\s+.*-f
- git\s+branch\s+-D
- git\s+clean\s+-fd
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Extends F2-050 and F2-051 blocklist coverage.
owner_hints:
- Plans/FileSafe.md
```

### F2-119 - SQL Injection Prompt Pattern Enhancement

```yaml
plan_unit_id: F2-119
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The SQL injection enhancement adds check_sql_injection(prompt) to detect common SQL injection
  patterns such as UNION SELECT and DROP TABLE in prompts. It returns Result<(), GuardError>: Ok(()) when no pattern
  matches, and on a match GuardError::CommandDenied with denial_code sql_injection_pattern_match and command_preview
  holding the first 100 characters of the prompt.
gui_related: false
gui_classification_reason: >-
  This unit captures backend SQL injection prompt checking enhancement.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "check_sql_injection returns Ok(()) when no SQL injection pattern matches the prompt."
- "A prompt matching UNION SELECT or DROP TABLE returns GuardError::CommandDenied with denial_code sql_injection_pattern_match."
- "The denial's command_preview holds the first 100 characters of the prompt."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: sql_injection_prompt_pattern_enhancement
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0063"
preserved_exact_tokens:
- "SQL Injection Pattern Detection"
- "DRY:FN:check_sql_injection"
- "UNION SELECT"
- "DROP TABLE"
- "Result<(), GuardError>"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Extends F2-101 prompt extraction and SQL command checking coverage."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-120 - Guard Violation Rate Limiter Enhancement

```yaml
plan_unit_id: F2-120
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The guard violation rate limiter enhancement tracks repeated destructive command attempts and
  may temporarily increase guard strictness or block the agent using GuardRateLimiter violation
  timestamps, max_violations, and window_seconds.
gui_related: false
gui_classification_reason: >-
  This unit captures backend guard rate-limit enhancement behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Repeated destructive attempts are counted by GuardRateLimiter against max_violations inside window_seconds."
- "After repeated destructive attempts the guard may temporarily increase its strictness or block the agent."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: guard_violation_rate_limiter_enhancement
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0064"
preserved_exact_tokens:
- "Rate Limiting for Blocked Commands"
- "GuardRateLimiter"
- "violations: HashMap<String, Vec<DateTime<Utc>>>"
- "max_violations"
- "window_seconds"
- "temporarily increase guard strictness or block the agent"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-121 - FileSafe GUI Single Entry Toggle Surface

```yaml
plan_unit_id: F2-121
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe controls are configurable in the GUI from a single Config entry point and expose
  independent enforcement-state controls for Command blocklist, Write scope, Security filter,
  authenticated destructive override requests, optional pattern and event-log controls, and shared
  widget reuse.
gui_related: true
gui_classification_reason: >-
  This unit defines GUI configuration surface and control grouping for FileSafe.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Controls that reduce enforcement require scoped authenticated operator grant and audit receipt."
- "Missing allowlist/baseline/root inputs remain blocked even when advisory strictness is reduced."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_gui_single_entry_toggle_surface
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0065"
preserved_exact_tokens:
- "configurable in the GUI"
- "easy to turn on or off"
- "Single entry point"
- "\"Block destructive commands\""
- "\"Restrict writes to plan\""
- "\"Block sensitive files\""
- ".env`/credentials"
- "strict mode"
- "allow-during-interview"
- "\"Request destructive override\""
- "Pattern management"
- "event log viewer"
- "src/widgets/"
- "DRY Method"
- "13.4 GUI Integration (configurable, easy on/off)"
negative_constraints:
- "GUI controls must not present enforcement reduction as a sufficient unauthenticated toggle."
compatibility_only_notes:
- "The earlier dedicated FileSafe tab wording is compatibility-only; F2-132 and FinalGUISpec place FileSafe under Settings > Advanced as a collapsible card."
- "The phrase easy to turn on or off is retained as source-lineage UI wording only; active canon uses enforcement-state controls and scoped override requests."
- "The token allow-during-interview is retired lineage since 2026-12-01 (CEN1, DL-2608); no Settings switch relaxes the security filter for interviews, and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-122 - Assistant Approved Commands UX And Settings List

```yaml
plan_unit_id: F2-122
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Assistant blocked-command approval offers run-scoped Approve once and explicit Add to approved
  list at an admissible owner home. Approved commands use the existing safety.protection.approved-commands
  owner setting, Everywhere for path-independent normalized identities with declared Project additions; path-,
  executable-location- or Computer-dependent entries target This computer or the exact Project, never Everywhere.
  No YOLO skip creates a list entry. Exact normalized whole-command matching, Settings revocation and permission/guard
  intersection remain mandatory.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
split_recommended: false
depends_on:
- PS-144
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A path-independent normalized identity may be approved with Everywhere scope, while a path-, executable-location- or Computer-dependent entry targets This computer or the exact Project and never Everywhere."
- "An approval offers run-scoped Approve once or an explicit add to the approved list at an admissible owner home."
- "No YOLO skip creates a list entry."
- "Approved-command matching stays whole-command and normalized, never prefix or substring, and Settings revocation stays available."
- "An exact match in the approved command list still intersects with the tool permission and the retained FileSafe guard, so a listed command whose permission denies it is not executed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: assistant_approved_commands_ux_and_settings_list
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0065
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- Approved-commands list (Assistant chat)
- approve this run
- add to approved list
- approvedCommands
- whitelist overrides blocklist
- exact match or normalized match
- strip extra whitespace
- '"Blocked: <command>"'
- '"Approve once"'
- '"Approve and add to list"'
- scrollable list
- remove button per row
- filesafe.approvedCommands
- puppet-master.yaml
negative_constraints:
- Do not weaken F2-116 exact normalized approved-command matching into prefix or substring matching.
compatibility_only_notes:
- Any dedicated approved-command file is a projection or implementation detail, not a competing settings authority.
- The phrase whitelist overrides blocklist is source-lineage shorthand only; active canon allows only exact
  normalized approved command identities.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-123 - Prompt Pipeline Owns Moved Context Compilation Canon

```yaml
plan_unit_id: F2-123
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The context-compilation and token-efficiency material formerly in FileSafe is no longer
  canonical there; Prompt_Pipeline owns context compilation algorithms, delta context selection,
  cache heuristics, marker-file and compaction-aware reread behavior, skill bundling, and
  prompt-compaction policy, while FileSafe checks the fully compiled prompt and related
  attachments after assembly and before provider dispatch.
gui_related: false
gui_classification_reason: >-
  This unit defines backend owner-doc boundary for moved context compilation canon.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe checks the fully compiled prompt and its related attachments after Prompt Pipeline assembly and before provider dispatch."
- "Context compilation algorithms, delta context selection, cache heuristics and prompt-compaction policy belong to Prompt_Pipeline, not to FileSafe."
- "The context-compilation and token-efficiency material is no longer canonical in FileSafe."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: prompt_pipeline_owns_moved_context_compilation_canon
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0066"
preserved_exact_tokens:
- "no longer canonical here"
- "Plans/Prompt_Pipeline.md"
- "context compilation algorithms"
- "delta context selection"
- "cache heuristics"
- "marker-file / compaction-aware reread behavior"
- "skill bundling and prompt-compaction policy"
- "fully compiled prompt"
- "after Prompt Pipeline assembly"
- "before provider dispatch"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Tools.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-124 - BaseRunner Pre Spawn Guard Sequence

```yaml
plan_unit_id: F2-124
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner::execute_command integrates FileSafe after circuit breaker, quota, and rate-limit
  checks and before permission audit and spawn. Both guarded and accepted No guards paths keep
  canonical path resolution, jail containment, pre-write safe points, independent permissions, and
  audit; when guards are active, BaseRunner branches into bash_guard.check_command,
  file_guard.check_file_write, and security_filter.check_file_access on the final command string
  and resolved file paths while platform runners check compiled prompt content after context
  compilation, skipping those three blocking filters and their compiled-prompt equivalent only for
  an accepted No guards YOLO run under §10a.
gui_related: false
gui_classification_reason: >-
  This unit defines backend BaseRunner pre-spawn guard ordering.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "In BaseRunner::execute_command FileSafe runs after the circuit breaker, quota and rate-limit checks and before the permission audit and spawn."
- "With guards active, BaseRunner applies the three FileSafe guards to the final command and resolved paths, while the platform runner checks the compiled prompt after context compilation."
- "In both the guarded and accepted No guards paths, dispatch retains canonical path resolution, jail containment, pre-write safe points, independent permissions and audit."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_pre_spawn_guard_sequence
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0068"
preserved_exact_tokens:
- "BaseRunner::execute_command()"
- "BEFORE existing checks"
- "Circuit breaker check"
- "QUOTA CHECK"
- "RATE LIMIT"
- "FileSafe"
- "Prompt content is checked at platform runner level"
- "final command string"
- "bash_guard.check_command"
- "FileGuard::load_allowed_files_from_request"
- "check_file_write"
- "check_file_access"
- "PERMISSION AUDIT"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Architecture_Invariants.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-125 - BaseRunner Guard Runtime Rules And Realpath Prohibition

```yaml
plan_unit_id: F2-125
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner guard runtime rules initialize guards in BaseRunner::new, share guards through Arc,
  log errors through existing logging infrastructure into the canonical event stream, treat
  filesafe-events.jsonl as a derived mirror only, and fail closed with
  GuardError::SymlinkResolution on canonicalize errors without unresolved-path fallback.
gui_related: false
gui_classification_reason: >-
  This unit defines backend BaseRunner guard runtime and fail-closed path behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A canonicalize error fails closed with GuardError::SymlinkResolution instead of falling back to the unresolved path."
- "Guard errors go through the existing logging infrastructure into the canonical event stream."
- "The guards are initialized in BaseRunner::new and shared through Arc."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_guard_runtime_rules_and_realpath_prohibition
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0068"
preserved_exact_tokens:
- "BaseRunner::new()"
- "Arc<>"
- "thread-safe sharing"
- "existing logging infrastructure"
- "canonical event stream"
- "filesafe-events.jsonl"
- "derived mirror only"
- "GuardError::SymlinkResolution"
- "canonicalize()"
- "canonicalize().unwrap_or_else(|_| original_path)"
- "prohibited in all FileSafe-managed code paths"
negative_constraints:
- "Fallback to unresolved paths is prohibited for FileSafe-managed code paths."
- "FileSafe-only event log mirrors are not authoritative."
compatibility_only_notes: []
stale_retired_dispositions:
- "Amended 2026-10-31 (DL-270): per SP-339 BaseRunner logs guard errors only into the canonical seglog stream and writes no `filesafe-events.jsonl` mirror; they are read through pm inspect, pm tail or the record inspector."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Executor_Protocol.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-126 - Verification Gate Operation Env Tagging

```yaml
plan_unit_id: F2-126
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Orchestrator tags verification gate requests by setting
  ExecutionRequest.env_vars["PUPPET_MASTER_OPERATION_TYPE"] to verification_gate, and BaseRunner
  detects the env value via is_verification_gate_operation without adding an ExecutionRequest
  tags field.
gui_related: false
gui_classification_reason: >-
  This unit defines backend verification-gate env tagging behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: verification_gate_operation_env_tagging
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0069"
preserved_exact_tokens:
- "Integration with Orchestrator"
- "Verification Gate Detection"
- "ExecutionRequest.env_vars[\"PUPPET_MASTER_OPERATION_TYPE\"] = \"verification_gate\""
- "no `tags` field"
- "request.with_env"
- "DRY:FN:is_verification_gate_operation"
- "verification_gate"
- "migrate:fresh"
- ".env"
negative_constraints:
- "Do not add an ExecutionRequest.tags field for verification gate detection."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Aligns with F2-105 and F2-113 operation metadata boundary."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-127 - ExecutionRequest Interview Detection And Path Extraction Helpers

```yaml
plan_unit_id: F2-127
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner helper obligations include detecting interview operations from
  PUPPET_MASTER_OPERATION_TYPE and extracting mutation targets from the invocation's declared
  structured write targets and extra_args, sorting and deduplicating the resulting paths. Amended
  2026-12-02 (DL-2612): prompt text is never a source of dispatch write targets; phrases such as
  create FILE, write to FILE or edit FILE are advisory hints only, a negated instruction never
  becomes a target, and consumed context_files and read references are never write targets. A
  path in context_files is subject to section 11.3 read admission; a structured write target
  naming the same path still receives the write and security-filter checks.
gui_related: false
gui_classification_reason: >-
  This unit defines backend request helper behavior for interview detection and path extraction.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "is_interview_operation returns true when PUPPET_MASTER_OPERATION_TYPE is interview and false when it is normal or verification_gate."
- "A path that the prompt mentions only through create FILE, write to FILE, edit FILE or a negated instruction never becomes a write target."
- "A context_files entry or read reference alone supplies no write target, even though an independently declared write target can name the same path. At the section 11.3 boundary, a sensitive interview read goes through only with the required current, unused SensitiveReadApproval for that interview and resolved path."
- "With FileSafe guards active, when a structured write target names a path that also appears in context_files, the path receives the write and security-filter checks."
- "With one mutation path only in the declared structured write targets, one only in extra_args and one in both, extraction returns all three paths sorted, with the common path appearing once."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: executionrequest_interview_detection_and_path_extraction_helpers
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0069"
preserved_exact_tokens:
- "DRY:FN:is_interview_operation"
- "DRY:FN:extract_file_paths_from_request"
- "PUPPET_MASTER_OPERATION_TYPE"
- "interview"
- "create FILE"
- "write to FILE"
- "edit FILE"
- "context_files"
- "extra_args"
- "http://"
- "https://"
- "paths.sort()"
- "paths.dedup()"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Path extraction feeds FileSafe checks; operation values remain governed by F2-113."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-128 - Orchestrator Allowed Files Env Handoff

```yaml
plan_unit_id: F2-128
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Write scope receives allowed files through
  ExecutionRequest.env_vars["PUPPET_MASTER_ALLOWED_FILES"], with orchestrator deriving the JSON
  value from current subtask plan metadata and passing it to FileSafe rather than adding an
  allowed_files field to ExecutionRequest.
gui_related: false
gui_classification_reason: >-
  This unit defines backend orchestrator-to-FileSafe allowlist handoff.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The allowed files of the write scope arrive through ExecutionRequest.env_vars[\"PUPPET_MASTER_ALLOWED_FILES\"], and no allowed_files field is added to ExecutionRequest."
- "The orchestrator derives that JSON value from the current subtask plan metadata and passes it to FileSafe."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: orchestrator_allowed_files_env_handoff
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0069"
preserved_exact_tokens:
- "Write-scope plan integration"
- "do not add an `allowed_files` field"
- "PUPPET_MASTER_ALLOWED_FILES"
- "get_allowed_files_for_current_subtask(&tier_state)"
- "serde_json::to_string(&allowed_files).unwrap_or_default()"
- "request.with_env"
negative_constraints:
- "Do not add an allowed_files field to ExecutionRequest."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Aligns with F2-114; orchestrator derives allowed files, FileSafe enforces the effective allowlist."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-129 - Interview FileSafe Relaxation Config Boundary

```yaml
plan_unit_id: F2-129
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Interview research and architecture phases hold no standing allowance for sensitive reads:
  each sensitive read requires a single-use SensitiveReadApproval naming the resolved file and
  the reason, with an expiry and a receipt in the log. The actual read boundary consumes the
  approval once under section 11.3. A denial ends that reading. The
  `InterviewGuiConfig.filesafe` field holds `InterviewFileSafeConfig` with only `strict_file_guard`.
  Softening write-scope advisory reporting requires explicit InterviewGuiConfig and
  InterviewFileSafeConfig configuration and a valid enforcement baseline, with the existing false
  default when no plan exists. Missing authoritative inputs fail closed.
gui_related: false
gui_classification_reason: >-
  This unit defines backend interview FileSafe config boundary rather than visual layout.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Each sensitive interview read needs its own unused, unexpired SensitiveReadApproval naming the resolved file and reason. The actual read consumes it once and the log contains its receipt."
- "InterviewGuiConfig.filesafe has only strict_file_guard, which defaults false when there is no plan. Softening write-scope advisory reporting requires explicit configuration and a valid enforcement baseline."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: interview_filesafe_relaxation_config_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0070"
preserved_exact_tokens:
- "InterviewGuiConfig"
- "InterviewFileSafeConfig"
- "allow_sensitive_file_read"
- "Default: true for research"
- "strict_file_guard"
- "Default: false (no plan yet)"
- "Research may need to read `.env`"
- "Security filter should be more permissive"
- "DRY:FN:is_interview_operation"
- "interview_"
negative_constraints:
- "No stored setting relaxes the security filter for an interview; each sensitive read needs its own SensitiveReadApproval naming the file and the reason, and that approval expires."
- "A SensitiveReadApproval supplies no command authority and never stands in for the destructive-command override in verification, which still needs its scoped operator override or an exact F2-213 action (FileSafe section 11.4)."
compatibility_only_notes:
- "The prefix-form helper is source-lineage compatibility only against F2-113's fixed PUPPET_MASTER_OPERATION_TYPE value interview; the live body tests equality on `interview`."
- "The tokens allow_sensitive_file_read, Default: true for research and Security filter should be more permissive are retired lineage since 2026-12-01 (CEN1, DL-2608); the per-read approval replaces them and the token list needs the owner's migration note. InterviewFileSafeConfig remains live for strict_file_guard."
stale_retired_dispositions:
- "The interview_ prefix form is stale helper wording, retired from section 15.3 in favour of equality against the fixed interview operation value."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-130 - Worktree Aware Write Scope Canonicalization

```yaml
plan_unit_id: F2-130
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Allowed-file declarations come from finalized canonical request context, resolve relative to
  explicit working_directory on the actual Host/Environment, and compare canonical paths within the admitted
  worktree/Project or application chat/granted roots. Planless app work derives declarations from its task
  and roots; it does not fabricate current-plan metadata or reuse a Project root. Realpath/nearest-parent create
  handling, fail-closed empty input, TOCTOU recheck and request-local allowlists remain. No mutable allowed_files
  state is stored in FileGuard.
gui_related: false
gui_classification_reason: This unit defines backend worktree path canonicalization behavior.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Given a relative allowed-file declaration, FileSafe resolves it against working_directory on the request’s actual Host and Environment and compares the canonical result to the admitted worktree, Project or application roots for that request. For a non-existent create target, FileSafe validates the canonical nearest existing parent plus normalized final segment against admitted roots and denies creation if that parent cannot be canonicalized."
- "With the write guard enabled and its authoritative allowed-file scope empty, FileSafe denies the write even in advisory mode."
- "If an active write guard finds that the target has drifted at the pre-dispatch or pre-rename check, the file stays untouched even when audit storage is unavailable. With the Project denial producer admitted and adopted, authentic source custody and all append checks passing, the guard records filesafe.path_denied."
- "For planless app work, request-local allowed-file declarations come from that task and its admitted chat or granted roots. FileGuard retains no mutable allowed_files list for use by the next request."
- "On an application write denied for path drift, an application producer still awaiting owner adoption emits no filesafe.path_denied EventRecord."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: worktree_aware_write_scope_canonicalization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0071
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Q11/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- Worktree-aware write scope
- working_directory
- worktree path
- project root
- canonicalize()
- GuardError::SymlinkResolution
- allowed_files
- FileGuard does not store request-scoped allowlists
- request metadata
negative_constraints:
- Worktree write-scope checks must not fall back to unresolved aliases.
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N6/Q11/N21 reversal: current behavior is the replacement canonical_text; superseded source remains
  lineage only. Superseded clause: Worktree-aware write scope resolves plan paths relative to working_directory,
  canonicalizes fail-closed with GuardError::SymlinkResolution, compares against normalized allowed_files from
  request metadata, and does not store request-scoped allowlists inside FileGuard.'
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-131 - Worktree Cleanup And Evidence Schema Coordination

```yaml
plan_unit_id: F2-131
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Worktree cleanup coordination keeps write-scope violations from preventing cleanup, requires
  cleanup to respect write-scope allowed files, and treats schema and evidence promises as
  enforceable only when machine-readable evidence or wiring contracts represent the same guard,
  gate, or wiring outcome.
gui_related: false
gui_classification_reason: >-
  This unit defines backend worktree cleanup and evidence-contract coordination.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A write-scope violation during a run does not stop worktree cleanup."
- "Cleanup still respects the write-scope allowed files."
- "A schema or evidence promise counts as enforceable only where the machine-readable contract represents the same guard, gate or wiring outcome."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: worktree_cleanup_and_evidence_schema_coordination
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0071"
preserved_exact_tokens:
- "Worktree Cleanup Coordination"
- "write-scope violations should not prevent worktree cleanup"
- "MiscPlan cleanup"
- "cleanup_after_execution"
- "Plans/evidence.schema.json"
- "/evidence.schema.json"
- "wiring-evidence"
- "/schema"
- "/evidence"
- "machine-readable contract"
negative_constraints:
- "Schema and evidence promises are enforceable only when the machine-readable contract can represent the same guard, gate, or wiring outcome."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-132 - FinalGUISpec Authority And Advanced Card Placement

```yaml
plan_unit_id: F2-132
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FinalGUISpec is the canonical GUI authority for FileSafe placement: FileSafe is not a separate
  tab and lives under Settings > Advanced as a collapsible card titled FileSafe Guards alongside
  MCP Configuration, Tool permissions, and Other advanced settings.
gui_related: true
gui_classification_reason: >-
  This unit defines canonical GUI placement for FileSafe controls.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: finalguispec_authority_and_advanced_card_placement
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072"
- "Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/records/design_atoms.jsonl:11"
- "Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/records/decisions.jsonl:9"
- "Plans/ledgers/v2/pldg-20260613-001-cleanup-fable-audit/source_shards/section-a-conflicting-canon.md:18"
preserved_exact_tokens:
- "Plans/FinalGUISpec.md §7.4"
- "§7.16"
- "Config view has 8 tabs: Tiers, Branching, Verification, Memory, Budgets, Advanced, Interview, YAML"
- "not a separate tab"
- "Settings > Advanced"
- "collapsible card"
- "\"FileSafe Guards\""
- "MCP Configuration"
- "Tool permissions"
- "Other (experimental, cleanup, etc.)"
negative_constraints:
- "FileSafe is not a separate tab."
compatibility_only_notes: []
stale_retired_dispositions:
- "The legacy 8-tab Config list is retired compatibility/source-lineage only; FileSafe lives under Settings > Advanced."
owner_boundary_notes:
- "Plans/FinalGUISpec.md owns GUI placement; FileSafe.md aligns with that spec."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-133 - FileSafe Advanced Card Controls And Tooltip Keys

```yaml
plan_unit_id: F2-133
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The FileSafe Advanced card presents three independent enforcement controls, destructive override
  request flow with warning styling and auth/audit receipt fields, approved command list controls,
  optional pattern and event-log controls, existing widget reuse, and stable tooltip keys for
  bash_guard, file_guard, security_filter, override, and approved commands.
gui_related: true
gui_classification_reason: >-
  This unit defines GUI controls, widget reuse, and tooltip keys.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "The GUI cannot present destructive override as a simple sufficient toggle."
- "Override UI collects or references auth realm, operator identity, reason, scope, expiry, audit event, and receipt."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_advanced_card_controls_and_tooltip_keys
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072"
preserved_exact_tokens:
- "bash_guard"
- "file_guard"
- "security_filter"
- "\"Request destructive override\""
- "filesafe.approvedCommands"
- "toggler"
- "help_tooltip(tooltip_key, tooltip_variant, theme, scaled)"
- "styled_button"
- "filesafe.bash_guard"
- "filesafe.file_guard"
- "filesafe.security_filter"
- "filesafe.override"
- "filesafe.approved_commands"
- "docs/gui-widget-catalog.md"
- "danger/warning variant"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This unit preserves visual/control requirements; F2-134 preserves config struct shape."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-134 - FileSafe Config Struct Preservation

```yaml
plan_unit_id: F2-134
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'GuiConfig.filesafe: FileSafeConfig with BashGuardConfig, FileGuardConfig, SecurityFilterConfig
  and approved_commands: Vec<String> remains the effective run-config view. Its values come from the single
  Settings resolver for exact Computer/Project/chat/run context, with declared more_careful safety ordering
  and separately owned additive patterns; it is not a single-file authority or independent writer.'
gui_related: false
gui_classification_reason: This unit defines config schema preservation rather than GUI layout.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The FileSafe run-config view is resolved by the single Settings resolver for the exact Computer, Project, chat and run context."
- "GuiConfig.filesafe is not a single-file authority and not an independent writer."
- "BashGuardConfig, FileGuardConfig, SecurityFilterConfig and approved_commands make up the FileSafeConfig view the run uses."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: filesafe_config_struct_preservation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S7
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- 'GuiConfig.filesafe: FileSafeConfig'
- BashGuardConfig
- FileGuardConfig
- SecurityFilterConfig
- 'approved_commands: Vec<String>'
- Config struct (unchanged)
- §2.4
- §5.2
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 S3/S7: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The FileSafe GUI config struct remains GuiConfig.filesafe: FileSafeConfig with BashGuardConfig,
  FileGuardConfig, SecurityFilterConfig, and approved_commands: Vec<String> as defined in earlier config sections.'
owner_boundary_notes:
- Config schema/runtime bridge boundary; not visual layout.
owner_hints:
- Plans/FileSafe.md
```

### F2-135 - Assistant Chat YOLO Approval And Terminal Block Output

```yaml
plan_unit_id: F2-135
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Assistant Chat shows a persistent warning chip when YOLO is enabled and FileSafe guards are active, renders blocked
  commands as inline approval cards with orange border and actions to approve once or approve and add to list,
  auto-dismisses after 60 seconds, logs blocked commands, and shows terminal blocked output in red with the FileSafe
  prefix. Amended 2026-12-01 (DL-2612). When No guards is active, the composer toolbar and active run header show `[!] No guards` on a tinted warning surface with icon and label. On hover or focus show `Safety guards are off for this run. Safe points and logs are still on. Click to change mode.` Selecting it opens the mode picker.
  Amended 2026-10-09 (DL-181, DL-184): the terminal's blocked line is shown for a command an agent sent that FileSafe
  refused, so it never reached the shell; it is drawn in the active terminal scheme's red under the contrast floor
  (`Plans/FinalGUISpec.md#F3-642`), not a fixed RED, and keeps the prefix. The approval card's orange left border is a
  coloured side border, which DL-184 bans (`Plans/DRY_Rules.md#DR-069`): the card shows its state with a tinted
  surface and a text label instead.
gui_related: true
gui_classification_reason: >-
  This unit defines Assistant Chat and terminal user-visible blocked-command behavior.
split_recommended: false
depends_on:
- DL-181
- DL-184
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The blocked line in the terminal is drawn in the active terminal scheme's red under the contrast floor, not as a fixed RED, and keeps the FileSafe prefix."
- "The blocked terminal line appears only for a command the agent sent that FileSafe refused, so that the command never reached the shell."
- "The approval card shows its state with a tinted surface and a text label instead of a coloured side border."
- "A persistent warning chip appears while YOLO is enabled and FileSafe guards are active, and a blocked command becomes an inline card offering approve once or approve and add to list."
- "An approval card left unanswered auto-dismisses after 60 seconds, and the blocked command it carried is skipped."
- "With No guards active, the composer toolbar and active run header show [!] No guards on a tinted warning surface with an icon and label. Hover or focus shows “Safety guards are off for this run. Safe points and logs are still on. Click to change mode.” and selecting the indicator opens the mode picker."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: assistant_chat_yolo_approval_and_terminal_block_output
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072"
preserved_exact_tokens:
- "\"[!] YOLO active -- FileSafe guards still apply.\""
- "Orange left border"
- "monospace"
- "\"Approve once\""
- "\"Approve & add to list\""
- "60 seconds"
- "\"Timed out -- command skipped.\""
- "RED"
- "\"[BLOCKED] Blocked by FileSafe\""
- "FinalGUISpec §7.16"
- "FileSafe event log"
negative_constraints: []
compatibility_only_notes:
- "The tokens Orange left border and RED are retired lineage since 2026-10-09 (DL-184, DL-181); the exact strings of the card, its actions and the blocked prefix stand."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-181, DL-184): the terminal blocked line uses the scheme's red, and the approval card drops its orange side border for a tinted surface and text label."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-136 - Dashboard Status And FileSafe Message Flow

```yaml
plan_unit_id: F2-136
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Dashboard/chat show resolved FileSafe status with the existing Settings > Advanced > FileSafe
  route. Guard edits, strict mode and approved-list changes use the Settings owner transaction
  at an explicit admitted level, with current revisions, origin feedback and Undo; no Settings toggle
  relaxes sensitive-file checks for interviews (F2-129). Destructive overrides remain
  Permissions-authenticated operator grants. Event-log viewing consumes the existing inspector; no per-tab/global
  save path creates a second writer.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
split_recommended: false
depends_on:
- PS-144
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Dashboard and chat show the resolved FileSafe status with the existing Settings > Advanced > FileSafe route."
- "A guard edit, strict-mode change or approved-list change goes through the Settings owner transaction at an explicit admitted level, with current revisions, origin feedback and Undo."
- "A destructive override stays a Permissions-authenticated operator grant."
- "No per-tab or global save path creates a second writer of FileSafe state."
- "The FileSafe Settings route has no control that relaxes sensitive-file checks for interviews."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: dashboard_status_and_filesafe_message_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S4/S7/S16
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- '"FileSafe: 3/3 guards active"'
- Settings > Advanced > FileSafe
- FileSafeBashGuardToggled(bool)
- FileSafeAllowDestructiveToggled(bool)
- FileSafeFileGuardToggled(bool)
- FileSafeFileGuardStrictToggled(bool)
- FileSafeSecurityFilterToggled(bool)
- FileSafeAllowSensitiveDuringInterviewToggled(bool)
- FileSafeRemoveApprovedCommand(usize)
- FileSafeAddApprovedCommandClicked
- FileSafeAddApprovedCommand(String)
- FileSafeViewEventLog
- Save Changes per tab or global
negative_constraints: []
compatibility_only_notes:
- "The token FileSafeAllowSensitiveDuringInterviewToggled(bool) is retired lineage since 2026-12-01 (CEN1, DL-2608); no Settings toggle relaxes sensitive-file checks for interviews, and the token list needs the owner's migration note."
stale_retired_dispositions:
- 'Amended 2026-10-31 (DL-270): event-log viewing, including the FileSafeViewEventLog message in this unit''s
  tokens, opens the log and audit inspector (F3-148) filtered to FileSafe events, backed by seglog; a row will
  open the record inspector (F3-666) once its own production wiring row lands (SP-339). No JSONL file is its
  source.'
- '2026-11-03 S3/S4/S7/S16: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The dashboard may show compact FileSafe status linked to Settings > Advanced > FileSafe,
  and FileSafe-related UI messages update guard toggles, destructive override, strict mode, interview allowance,
  approved command removal/addition, event-log viewing, and config persistence with other Advanced tab changes.'
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-137 - GUI Config To PuppetMasterConfig Runtime Wiring

```yaml
plan_unit_id: F2-137
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe settings and approved commands must flow from GuiConfig into PuppetMasterConfig and
  BaseRunner initialization using the WorktreeGitImprovement Option B build-run-config-from-GUI
  pattern so command blocklist whitelist behavior is applied at runtime.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime config wiring rather than visual UI.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: gui_config_to_puppetmasterconfig_runtime_wiring
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0072"
preserved_exact_tokens:
- "Config Wiring (Critical)"
- "PuppetMasterConfig"
- "Option B -- Build run config from GUI"
- "Plans/WorktreeGitImprovement.md §5.2"
- "BaseRunner"
- "approved_commands"
- "GuiConfig"
- "orchestrator start"
- "command blocklist whitelist"
negative_constraints:
- "FileSafe settings and approved_commands must not remain GUI-only."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Follows WorktreeGitImprovement Option B runtime config bridge."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-138 - Verification Gate Tagging And Gate Override Config

```yaml
plan_unit_id: F2-138
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Verification-gate operations must be tagged before BaseRunner guard checks so gate-specific
  ScopedOverridePolicy grants can be evaluated for legitimate QA and security-audit work without
  weakening normal execution or bypassing FileSafe auth, scope, expiry, event, and receipt
  requirements.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Verification_gate operation type alone never authorizes destructive or sensitive access."
- "Gate overrides emit filesafe.destructive_override_requested, granted or denied, and carry receipt refs."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: verification_gate_tagging_and_gate_override_config
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0073"
preserved_exact_tokens:
- "run_verification_gate()"
- "ExecutionRequest"
- "BaseRunner"
- "GateOverrideConfig"
- "ScopedOverridePolicy"
- "qa_destructive_override_policy"
- "security_audit_sensitive_access_policy"
- "migrate:fresh"
- ".env"
negative_constraints:
- "Do not model gate overrides as default-true booleans."
compatibility_only_notes:
- "The old allow_destructive_during_qa and allow_sensitive_during_security_audit boolean names are retired source-lineage only."
stale_retired_dispositions: []
owner_boundary_notes:
- "Operation metadata aligns with the env-var tagging model standardized in earlier FileSafe PlanUnits."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-139 - Gate Evidence And GATE-010 FileSafe Detail Arrays

```yaml
plan_unit_id: F2-139
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe blocks during verification gates are gate evidence and GateReport inputs, and GATE-010
  route-aware FileSafe checks must use named machine-readable detail arrays aligned with GATE-011
  and GATE-012 instead of text-heavy freeform details.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When a verification-gate operation is blocked by FileSafe, that block supplies gate evidence and input to the GateReport."
- "In the route-aware FileSafe check for gate 010, findings about stale revalidation or deprecated aliases appear in named machine-readable detail arrays aligned with gates 011 and 012."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: gate_evidence_and_gate-010_filesafe_detail_arrays
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0073"
preserved_exact_tokens:
- "Gate Evidence Integration"
- "GateReport"
- "GATE-010"
- "allowed_action_ids[]"
- "/degraded"
- "route-payload mismatch"
- "alias/deprecation findings"
- "GATE-011"
- "GATE-012"
- "details"
negative_constraints:
- "GATE-010 FileSafe verification details must not fall back to text-heavy freeform details."
compatibility_only_notes: []
stale_retired_dispositions:
- "Route-aware FileSafe checks preserve stale or /degraded revalidation and alias/deprecation findings as verification inputs."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-140 - Seglog Canonical FileSafe State

```yaml
plan_unit_id: F2-140
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe history is canonical in seglog; snapshots, dashboards, diagnostic mirrors, and
  filesafe-events.jsonl are derived or rebuildable projections and must not become a competing
  owner store.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafe history is canonical in seglog, and the always-on filesafe-events.jsonl mirror that DL-270 retires is absent, so snapshots, dashboards and diagnostic mirrors stay rebuildable projections."
- "No derived projection becomes a competing owner store for FileSafe state."
- "FileSafe JSON output appears only after an explicit pm export request, and no projector writes such a mirror continuously or takes an owner role for FileSafe state."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: seglog_canonical_filesafe_state
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0074"
preserved_exact_tokens:
- "seglog"
- "filesafe-events.jsonl"
- "rebuildable mirror"
- "not as an owner store"
- "State snapshots"
- "dashboards"
- "diagnostic mirrors"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "Amended 2026-10-31 (DL-270): per SP-339 filesafe-events.jsonl is retired and is no longer a derived projection. Seglog is the only FileSafe history; JSON output is an on-request pm export."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md"
- "FileSafe event history ownership remains with canonical seglog."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-141 - Persistent Guard Config State And Safe Defaults

```yaml
plan_unit_id: F2-141
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Guard own values persist at the declared Everywhere/Computer/Project Settings writer and are
  resolved once for the immutable run snapshot. GuiConfig and puppet-master.yaml survive only as an effective
  in-memory/compatibility import-export view, never a second live store. Absent own values fall through; safe
  defaults keep guards enabled. Computer-owned additive patterns and host paths do not travel as portable Everywhere
  values.
gui_related: false
gui_classification_reason: This unit defines runtime, policy, integration, or governance behavior rather than
  visual presentation.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Guard own values persist at the declared Everywhere, Computer or Project Settings writer and are resolved once into the immutable run snapshot."
- "GuiConfig and puppet-master.yaml survive only as an effective in-memory or compatibility import-export view, never a second live store."
- "Computer-owned additive patterns and host paths are not carried as portable Everywhere values."
- "An absent own value falls through, and the safe default keeps the guards enabled."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: persistent_guard_config_state_and_safe_defaults
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0074
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S7
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
preserved_exact_tokens:
- GuiConfig
- puppet-master.yaml
- persist across sessions
- guards enabled by default
- Default values remain safe
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 S3/S7: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: Guard configuration persists as part of GuiConfig serialized through puppet-master.yaml,
  with safe defaults that keep guards enabled across sessions.'
owner_boundary_notes:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md'
owner_hints:
- Plans/FileSafe.md
```

### F2-142 - Write Scope Plan Metadata Request Context

```yaml
plan_unit_id: F2-142
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Allowed-file declarations come from finalized canonical request context, resolve relative to
  explicit working_directory on the actual Host/Environment, and compare canonical paths within the admitted
  worktree/Project or application chat/granted roots. Planless app work derives declarations from its task
  and roots; it does not fabricate current-plan metadata or reuse a Project root. Realpath/nearest-parent create
  handling, fail-closed empty input, TOCTOU recheck and request-local allowlists remain. No mutable allowed_files
  state is stored in FileGuard.
gui_related: false
gui_classification_reason: This unit defines runtime, policy, integration, or governance behavior rather than
  visual presentation.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An allowed-file list for a request comes from the finalized canonical request context rather than from live plan state."
- "A declaration's canonical path is compared only inside the admitted worktree, Project or application chat and granted roots."
- "A create target that does not exist yet is handled by realpath or nearest-parent handling, with a TOCTOU recheck before the write."
- "An allowlist stays request-local, and no mutable allowed_files state sits in FileGuard."
- "An empty authoritative allowed-file input fails closed, so no path under the admitted root is left writable from that empty scope."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: write_scope_plan_metadata_request_context
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0074
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Q11/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- allowed-files list
- BaseRunner
- canonical request context
- canonical real paths
- active worktree
- project root
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-03 N6/Q11/N21 reversal: current behavior is the replacement canonical_text; superseded source remains
  lineage only. Superseded clause: Write-scope checks get the current plan allowed-files metadata through canonical
  request context and compare only canonical real paths rooted in the active worktree or project root.'
owner_boundary_notes:
- 'ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md'
owner_hints:
- Plans/FileSafe.md
```

### F2-143 - Cleanup And Write Scope Allowlist Coordination

```yaml
plan_unit_id: F2-143
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Cleanup and write scope are complementary: write scope blocks during execution, cleanup removes
  untracked files after execution, and write-scope allowed files must be included in the cleanup
  allowlist.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Write scope blocks during execution, and cleanup removes untracked files after execution."
- "Every write-scope allowed file also appears in the cleanup allowlist, so cleanup never removes a file the run was allowed to write."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: cleanup_and_write_scope_allowlist_coordination
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0075"
preserved_exact_tokens:
- "prepare_working_directory"
- "cleanup_after_execution"
- "git clean"
- "allowlist"
- "DURING execution"
- "AFTER execution"
- "Write-scope allowed files"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-144 - Cleanup Sensitive File Protection

```yaml
plan_unit_id: F2-144
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Cleanup must never delete sensitive files, even when untracked, and security-filter patterns
  must be added to cleanup allowlists to prevent credential deletion.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "During an admitted workspace cleanup of untracked files, an untracked sensitive file is outside the set cleanup may delete and remains on disk."
- "Inspecting the cleanup allowlist finds the security-filter patterns that protect sensitive files from deletion."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: cleanup_sensitive_file_protection
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0075"
preserved_exact_tokens:
- "Security Filter vs Cleanup"
- "NEVER delete sensitive files"
- "untracked"
- "Security filter patterns"
- "cleanup allowlist"
- "credentials"
negative_constraints:
- "Cleanup must never delete sensitive files even if they are untracked."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-145 - ExecutionRequest Operation Metadata Gap Closure

```yaml
plan_unit_id: F2-145
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Operation classification uses ExecutionRequest env_vars with PUPPET_MASTER_OPERATION_TYPE fixed
  values normal, verification_gate, and interview so guards can distinguish operation context
  without adding new request fields.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "For a request with no explicit operation tag, FileSafe uses normal. For a request tagged interview it reads interview from ExecutionRequest.env_vars without a separate tags field."
- "Classifying a request as verification_gate permits consideration of gate-specific guard loosening. A normal or interview classification supplies no such permission by itself."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: executionrequest_operation_metadata_gap_closure
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0077"
preserved_exact_tokens:
- "ExecutionRequest.env_vars[\"PUPPET_MASTER_OPERATION_TYPE\"]"
- "normal"
- "verification_gate"
- "interview"
- "ContractRef: EnvVar:PUPPET_MASTER_OPERATION_TYPE"
negative_constraints:
- "FileSafe operation tagging must not require a new ExecutionRequest metadata field."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-146 - Plan Metadata Access Gap Closure

```yaml
plan_unit_id: F2-146
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Allowed-file declarations come from finalized canonical request context, resolve relative to
  explicit working_directory on the actual Host/Environment, and compare canonical paths within the admitted
  worktree/Project or application chat/granted roots. Planless app work derives declarations from its task
  and roots; it does not fabricate current-plan metadata or reuse a Project root. Realpath/nearest-parent create
  handling, fail-closed empty input, TOCTOU recheck and request-local allowlists remain. No mutable allowed_files
  state is stored in FileGuard.
gui_related: false
gui_classification_reason: This unit defines runtime, policy, integration, or governance behavior rather than
  visual presentation.
split_recommended: false
depends_on:
- F2-213
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A write scope that needs the current plan's allowed files takes them from the finalized canonical request context."
- "An empty allowed-file input fails closed instead of granting a scope."
- "A planless app task derives its allowed-file declarations from its task and roots rather than from plan metadata."
- "No mutable allowed_files state is held in FileGuard."
- "A create or replacement target that moves between its first canonicalization and the effect is caught at the TOCTOU recheck, so the drifted path is denied instead of written."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: plan_metadata_access_gap_closure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0078
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Q11/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- Write scope needs current plan's allowed files list
- BaseRunner
- ExecutionRequest
- context files
negative_constraints: []
compatibility_only_notes:
- The source phrase “via ExecutionRequest or context files” is preserved as lineage and reconciled with the
  canonical request-context/env-var model.
stale_retired_dispositions:
- '2026-11-03 N6/Q11/N21 reversal: current behavior is the replacement canonical_text; superseded source remains
  lineage only. Superseded clause: BaseRunner must receive current-plan allowed-file metadata for write-scope
  enforcement, preserving the legacy source wording that metadata may travel via ExecutionRequest or context
  files while standardizing on canonical request context and env/request wiring.'
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
```

### F2-147 - Config Wiring Gap Closure

```yaml
plan_unit_id: F2-147
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe GUI settings must be wired into orchestrator runtime configuration using Option B,
  building run config from GUI at orchestrator start so GUI choices apply at runtime.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: config_wiring_gap_closure
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0079"
preserved_exact_tokens:
- "FileSafe config in GUI"
- "orchestrator config"
- "Option B config wiring"
- "build run config from GUI at orchestrator start"
- "Plans/WorktreeGitImprovement.md §5.2"
negative_constraints:
- "FileSafe settings from GUI must not be ignored at runtime."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-148 - Worktree Path Resolution Resolved Contract

```yaml
plan_unit_id: F2-148
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Write-scope path checks normalize candidates relative to working_directory, resolve realpath
  before scope checks, deny on canonicalization failure, and compare against the real worktree
  root instead of a symlink alias.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A candidate path is normalized relative to working_directory and its realpath is resolved before the scope check runs."
- "A canonicalization failure denies access rather than permitting an unresolved path."
- "The scope comparison uses the real worktree root and not a symlink alias."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: worktree_path_resolution_resolved_contract
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0080"
preserved_exact_tokens:
- "working_directory"
- "realpath()"
- "deny access"
- "real worktree root"
- "symlink alias"
negative_constraints:
- "Canonicalization failure must deny access rather than permit an unresolved path."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/WorktreeGitImprovement.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-149 - Interview Operation Detection Gap Closure

```yaml
plan_unit_id: F2-149
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  All interview operations must be explicitly tagged in ExecutionRequest so a per-read
  SensitiveReadApproval during research operations is tied to the interview that asked (F2-129),
  with no stored security-filter relaxation.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An interview operation carries the explicit interview classification in ExecutionRequest.env_vars."
- "A research operation's per-read SensitiveReadApproval is tied to the interview that asked for it and leaves no stored security-filter relaxation."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: interview_operation_detection_gap_closure
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0081"
preserved_exact_tokens:
- "interview operations"
- "ExecutionRequest"
- "relaxed security filter"
- "research operations"
- "check tag in guards"
negative_constraints: []
compatibility_only_notes:
- "The tokens relaxed security filter and check tag in guards are retired lineage since 2026-12-01 (CEN1, DL-2608); interviews use per-read SensitiveReadApproval (F2-129) rather than a relaxed security filter or a tag check that relaxes guards, and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-150 - FileSafe Event Correlation Gap Closure

```yaml
plan_unit_id: F2-150
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe events must correlate with execution context by integrating with the existing event
  logging system or by adding FileSafe events to gate reports rather than staying isolated.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe event is correlated with its execution context, either through the existing event logging system or by being carried in gate reports."
- "A FileSafe event kept only in a FileSafe log of its own does not satisfy the correlation requirement."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_event_correlation_gap_closure
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0082"
preserved_exact_tokens:
- "FileSafe events logged separately"
- "execution context"
- "existing event logging system"
- "gate reports"
- "FileSafe violations"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-151 - Documentation False Positive Mitigation

```yaml
plan_unit_id: F2-151
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe prompt/content checks must mitigate false positives from documentation and comments by
  checking prompt context, distinguishing code blocks from markdown, allowing explicit override,
  and logging blocks for refinement.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A destructive command inside a code block is told apart from the surrounding markdown before it counts as a block."
- "A false positive from documentation or a comment is mitigated by checking prompt context, and the block is logged for pattern refinement."
- "An explicit override is available for a block that turns out to be a documentation false positive."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: documentation_false_positive_mitigation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0084"
preserved_exact_tokens:
- "destructive commands in documentation or comments"
- "code block vs markdown"
- "environment variable"
- "Log all blocks"
- "pattern refinement"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-152 - Guard Pattern Matching Performance Mitigation

```yaml
plan_unit_id: F2-152
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Pattern matching on commands must avoid unnecessary latency by compiling regex patterns once,
  using Rust regex, benchmarking hot paths, and considering async guard checks when needed.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: guard_pattern_matching_performance_mitigation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0085"
preserved_exact_tokens:
- "Compile regex patterns once"
- "Rust's `regex` crate"
- "Benchmark"
- "hot paths"
- "async guard checks"
- "latency"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-153 - Plan File List Completeness Mitigation

```yaml
plan_unit_id: F2-153
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Write-scope enforcement must account for incomplete plan file lists through bounded wildcard or
  directory permissions, clear error messages with scoped override instructions, and advisory-mode
  reporting that never permits writes when the authoritative allowlist is missing or empty.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "Warn-only/advisory behavior applies only after a non-empty authoritative allowlist exists."
- "Missing or empty allowlists block writes regardless of strict_mode."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: plan_file_list_completeness_mitigation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0086"
preserved_exact_tokens:
- "wildcard patterns"
- "directory-level permissions"
- "clear error messages"
- "override instructions"
- "advisory mode"
negative_constraints:
- "Warn-only mode must not permit writes when the authoritative allowlist is missing or empty."
compatibility_only_notes:
- "Warn-only mode wording is preserved as source-lineage only; active canon uses advisory reporting after safe enforcement input exists."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-154 - Multi Platform Prompt Parsing Risk

```yaml
plan_unit_id: F2-154
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Prompt content checking must handle provider/platform format differences through
  platform-specific parsers, fallback matching, provider tests, and documented platform behavior.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: multi_platform_prompt_parsing_risk
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0087"
preserved_exact_tokens:
- "Platform-specific prompt parsers"
- "Fallback to simple pattern matching"
- "Test across all providers"
- "Document platform-specific behavior"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-155 - Guard Initialization Failure Compatibility Disposition

```yaml
plan_unit_id: F2-155
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The legacy graceful-degradation proposal is retained only as compatibility lineage; canonical
  FileSafe behavior must not silently disable guards on initialization failure and Doctor checks
  validate initialization health.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A guard initialization failure does not silently disable FileSafe or widen its authority."
- "A Doctor check validates guard initialization health."
- "The graceful-degradation proposal survives only as compatibility lineage, not as canonical behaviour."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: guard_initialization_failure_compatibility_disposition
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0088"
preserved_exact_tokens:
- "Graceful degradation"
- "disable guard on init failure"
- "log warning"
- "BashGuard::disabled()"
- "Doctor check validates guard initialization"
negative_constraints:
- "Guard initialization failure must not silently disable FileSafe or widen authority."
compatibility_only_notes:
- "BashGuard::disabled() and graceful degradation are preserved as source-lineage only, not as final fail-open policy."
stale_retired_dispositions:
- "This span conflicts with later fail-closed canon and is retained as retired compatibility guidance."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-156 - FileSafe Doctor Initialization Check

```yaml
plan_unit_id: F2-156
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Doctor checks include FileSafe initialization health by verifying pattern file readability,
  regex compilation, guard initialization, and configuration validity.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_doctor_initialization_check
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0090"
preserved_exact_tokens:
- "src/doctor/checks/"
- "DRY:FN:check_filesafe"
- "pattern file exists and is readable"
- "patterns compile as valid regex"
- "guards initialize without errors"
- "config is valid"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-157 - GateReport FileSafe Violations Payload

```yaml
plan_unit_id: F2-157
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  GateReport can carry FileSafe violations using filesafe_violations entries that record guard
  type, violation type, details, timestamp, and whether an override was applied.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When a GateReport includes a FileSafe violation, its filesafe_violations entry exposes guard_type, violation_type, details and timestamp as separate fields."
- "For a recorded FileSafe violation, the allowed Boolean reports whether an override was applied."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: gatereport_filesafe_violations_payload
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0091"
preserved_exact_tokens:
- "filesafe_violations: Vec<FileSafeViolation>"
- "guard_type"
- "violation_type"
- "details"
- "timestamp"
- "allowed"
- "destructive_command"
- "file_not_in_plan"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-158 - FileSafe Metrics Dashboard Projection

```yaml
plan_unit_id: F2-158
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  GUI status and overview projections may show FileSafe blocked-command counts, guard-type totals,
  common violations, override usage, and an event timeline derived from canonical FileSafe events.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_metrics_dashboard_projection
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0092"
preserved_exact_tokens:
- "FileSafe metrics dashboard"
- "GUI status/overview"
- "Count of blocked commands"
- "Most common violations"
- "Override usage statistics"
- "FileSafe event timeline"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "The dashboard is a derived projection over canonical FileSafe event state."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-159 - Plan Generation File List Validation

```yaml
plan_unit_id: F2-159
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Interview and planning phases should generate write-scope file lists, validate completeness
  before execution, and expose Doctor validation for plan file lists.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An interview or planning phase generates the write-scope file list, and its completeness is validated before execution."
- "A Doctor check reports on the plan file lists."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: plan_generation_file_list_validation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0093"
preserved_exact_tokens:
- "Interview/planning phases"
- "generate file lists for write scope"
- "Validate file lists"
- "before execution"
- "Doctor check validates plan file lists"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-160 - Runtime Profile FileSafe Config Profiles

```yaml
plan_unit_id: F2-160
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe strictness varies by runtime profile through FileSafeProfileSet profiles
  plan_read_only, standard_execution, debug_investigation, delegated_child, and
  maintenance_recovery, selected from run mode, operation class, and capabilities rather than
  deprecated tier names.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "FileSafeProfileSet carries plan_read_only, standard_execution, debug_investigation, delegated_child and maintenance_recovery, and the runtime profile decides FileSafe strictness."
- "The profile is selected from run mode, operation class and capabilities rather than deprecated tier names."
- "maintenance_recovery stays reserved for restore, cleanup and recovery flows and does not broaden into general execution."
- "Profile selection does not depend on legacy Phase/Task/Subtask/Iteration naming."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_profile_filesafe_config_profiles
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0094"
preserved_exact_tokens:
- "FileSafeProfileSet"
- "plan_read_only"
- "standard_execution"
- "debug_investigation"
- "delegated_child"
- "maintenance_recovery"
- "runtime profile"
- "Phase/Task/Subtask/Iteration"
negative_constraints:
- "maintenance_recovery is reserved for restore/cleanup/recovery flows and must not silently broaden into general execution."
- "Profile selection MUST NOT depend on legacy Phase/Task/Subtask/Iteration naming."
compatibility_only_notes:
- "Profile selection derives from effective run mode, operation class, and target capabilities. It MUST NOT depend on legacy Phase/Task/Subtask/Iteration naming."
stale_retired_dispositions:
- "Allow different guard strictness by runtime profile, not by deprecated tier names."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Executor_Protocol.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-161 - Launch Path Env Var Checklist

```yaml
plan_unit_id: F2-161
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Every launch path that constructs an ExecutionRequest populates PUPPET_MASTER_OPERATION_TYPE and
  PUPPET_MASTER_ALLOWED_FILES before BaseRunner executes, and FileSafe does not require new
  ExecutionRequest fields.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Every launch path that builds an ExecutionRequest fills PUPPET_MASTER_OPERATION_TYPE and PUPPET_MASTER_ALLOWED_FILES before BaseRunner executes."
- "FileSafe adds no new ExecutionRequest field for this checklist item."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: launch_path_env_var_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0095"
preserved_exact_tokens:
- "PUPPET_MASTER_OPERATION_TYPE"
- "PUPPET_MASTER_ALLOWED_FILES"
- "ExecutionRequest"
- "BaseRunner"
- "FileSafe does not require new `ExecutionRequest` fields"
negative_constraints:
- "FileSafe must not add new ExecutionRequest fields for this checklist item."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "This checklist is a resolved implementation map and does not reopen design questions."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-162 - BaseRunner Denial And Helper Checklist

```yaml
plan_unit_id: F2-162
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  BaseRunner owns FileSafe guard initialization, rendered-command validation, write-scope checks,
  security-filter checks, helper functions, and canonical blocked outcomes before managed spawn
  paths execute.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe denial in BaseRunner yields a canonical blocked outcome and does not silently downgrade to a best-effort retry path."
- "BaseRunner owns the guard initialization, the rendered-command validation, the write-scope checks and the security-filter checks, all before a managed spawn path executes."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: baserunner_denial_and_helper_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0095"
preserved_exact_tokens:
- "BaseRunner"
- "full rendered-command validation"
- "write-scope checks"
- "security-filter checks"
- "is_verification_gate_operation"
- "is_interview_operation"
- "extract_file_paths_from_request"
- "canonical blocked outcome"
negative_constraints:
- "FileSafe denial in BaseRunner must not silently downgrade to a best-effort retry path."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-163 - Orchestrator Interview Integration Checklist

```yaml
plan_unit_id: F2-163
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Orchestrator verification-gate operations tag operation type, pass allowed-file metadata, and report
  FileSafe violations, while interview-owned operations tag interview context explicitly and approve
  sensitive reads one read at a time via SensitiveReadApproval (F2-129), with no stored relaxation
  configuration.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A verification gate tags the operation type, passes the allowed-file metadata and reports FileSafe violations."
- "An interview-owned operation tags its interview context explicitly and admits each sensitive read through its own SensitiveReadApproval, without stored relaxation configuration."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: orchestrator_interview_integration_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0095"
preserved_exact_tokens:
- "verification-gate operations"
- "allowed-file metadata"
- "FileSafe violations"
- "interview-owned operations"
- "explicit configuration"
- "scoped to the interview flow"
negative_constraints: []
compatibility_only_notes:
- "The tokens explicit configuration and scoped to the interview flow are retired lineage since 2026-12-01 (CEN1, DL-2608); interview sensitive reads use per-read SensitiveReadApproval (F2-129) rather than stored relaxation configuration, and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/Permissions_System.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-164 - Worktree Guard Checklist TODO Retirement

```yaml
plan_unit_id: F2-164
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Worktree guard behavior is already locked by owner canon: normalize relative to
  working_directory, canonicalize fail-closed, compare real root, reject unresolved aliases, and
  treat real-root/unresolved-alias TODOs as retired.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A worktree guard path is normalized relative to working_directory, canonicalized fail-closed, compared against the real root, and an unresolved alias is rejected."
- "Checklist prose presents real-worktree-root comparison and unresolved-alias rejection as settled, not as open TODOs."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: worktree_guard_checklist_todo_retirement
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0095"
preserved_exact_tokens:
- "working_directory"
- "fail-closed"
- "real worktree root"
- "symlink alias"
- "unresolved-path aliases"
- "TODO / TODOs"
negative_constraints:
- "Checklist prose must not present real-worktree-root comparison or unresolved-alias rejection as open TODOs."
compatibility_only_notes: []
stale_retired_dispositions:
- "The stale TODOs for real-worktree-root comparison and unresolved-alias rejection are already-resolved owner canon."
owner_boundary_notes:
- "ContractRef: ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-165 - GUI Config And Derived Event Projection Checklist

```yaml
plan_unit_id: F2-165
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  GuiConfig carries FileSafe config, the Config surface owns controls, orchestrator startup
  consumes the config without a second path, FileSafe UI messages are projections, and event-log
  viewers derive from seglog.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: gui_config_and_derived_event_projection_checklist
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0095"
preserved_exact_tokens:
- "GuiConfig"
- "Config surface"
- "FileSafe controls"
- "orchestrator startup"
- "UI messages"
- "event-log viewer"
- "seglog remains the canonical event source"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md"
- "FileSafe-related UI messages remain projections over canonical runtime/FileSafe state."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-166 - Phase 1 Core Guards Non Executable Sequence

```yaml
plan_unit_id: F2-166
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The implementation-order section preserves a non-executable sequencing guide for core guard
  modules, pattern loading, prompt checks, write scope, security filter, config persistence,
  BaseRunner integration, env vars, platform runners, event logging, pattern files, and unit
  tests.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: implementation_sequence_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: phase_1_core_guards_non_executable_sequence
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0097"
preserved_exact_tokens:
- "Phase 1 -- Core guards"
- "src/filesafe/"
- "BashGuard"
- "check_prompt"
- "SecurityFilter"
- "GuiConfig"
- "BaseRunner"
- "PUPPET_MASTER_OPERATION_TYPE"
- "FileSafeEvent"
- "config/destructive-commands.txt"
- "Unit tests"
negative_constraints:
- "The implementation-order sequence is not a WorkNode, NodeSeed, executable queue, final node manifest, or production build task."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-167 - Phase 2 Config Wiring And Advanced GUI Sequence

```yaml
plan_unit_id: F2-167
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The implementation-order section preserves a non-executable guide for wiring GuiConfig.filesafe
  into PuppetMasterConfig.filesafe and exposing the Settings Advanced FileSafe Guards controls
  with persistence.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: implementation_sequence_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: phase_2_config_wiring_and_advanced_gui_sequence
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0097"
preserved_exact_tokens:
- "Phase 2 -- Config wiring and GUI"
- "GuiConfig::filesafe"
- "PuppetMasterConfig::filesafe"
- "Advanced tab"
- "FileSafe Guards"
- "toggles"
- "warning override"
- "approved commands"
- "tooltips"
- "Persist approved_commands"
negative_constraints:
- "This sequence is planning guidance only and must not become an executable build queue."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-168 - Phase 3 Assistant Chat YOLO Recovery Sequence

```yaml
plan_unit_id: F2-168
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The implementation-order section preserves non-executable Assistant Chat and YOLO recovery
  guidance for warning chips, inline approval cards, terminal blocked output, timeouts, logging,
  and optional dashboard status.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: implementation_sequence_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: phase_3_assistant_chat_yolo_recovery_sequence
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0097"
preserved_exact_tokens:
- "Phase 3 -- Assistant Chat and YOLO"
- "warning chip"
- "YOLO active -- FileSafe guards still apply"
- "orange border"
- "Approve once"
- "Approve & add to list"
- "60s timeout"
- "[BLOCKED] Blocked by FileSafe"
- "Dashboard FileSafe status card"
negative_constraints:
- "This sequence is planning guidance only and must not become an executable build queue."
compatibility_only_notes:
- "The tokens orange border and \"YOLO active -- FileSafe guards still apply\" are retired lineage since 2026-10-09 (DL-184, F2-135); the card's tinted surface and text label, the actions and the blocked prefix stand, and the chip carries its [!] mark and full stop as F2-135 freezes them."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-169 - Prompt Pipeline Context Follow Up Boundary

```yaml
plan_unit_id: F2-169
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Prompt Pipeline owns context compiler, delta context, cache, handoff schemas, compaction marker,
  and skill bundling; FileSafe participates only through compiled-prompt checks and event logging
  integration.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: owner_boundary_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: prompt_pipeline_context_follow_up_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0097"
preserved_exact_tokens:
- "Phase 4 -- Prompt Pipeline-owned context compilation follow-up"
- "context compiler"
- "delta context"
- "cache"
- "handoff schemas"
- "compaction marker"
- "skill bundling"
- "Plans/Prompt_Pipeline.md"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Prompt_Pipeline.md owns context compilation follow-up behavior."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-170 - Implementation Risks Summary

```yaml
plan_unit_id: F2-170
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The implementation-order risk summary preserves plan metadata, resolved worktree path,
  OC-FILE-201/202 symlink-scope, and false-positive mitigation notes without reopening resolved
  owner canon.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: implementation_sequence_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: implementation_risks_summary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0097"
preserved_exact_tokens:
- "Risks and mitigations"
- "get_allowed_files_for_current_subtask"
- "§11.1.1"
- "§11.1.3"
- "OC-FILE-201/202"
- "False positives"
- "Log all blocks"
negative_constraints:
- "Risk notes must not reopen resolved owner canon."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-171 - FileSafe Blocked Outcome Taxonomy

```yaml
plan_unit_id: F2-171
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  A FileSafe block integrates with the shared runtime blocked taxonomy as blocked_reason_code =
  filesafe_blocked, is not an execution failure, and is not auto-retryable.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe block reports blocked_reason_code = filesafe_blocked on the shared runtime blocked taxonomy."
- "A FileSafe block is not an execution failure and is not auto-retryable."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_blocked_outcome_taxonomy
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0099"
preserved_exact_tokens:
- "blocked_reason_code = filesafe_blocked"
- "not an execution failure"
- "not auto-retryable"
- "shared runtime blocked taxonomy"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-172 - Recovery Payload Field Canon

```yaml
plan_unit_id: F2-172
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe blocked-state payloads use canonical blocked fields including blocked_reason_code,
  ordered allowed_action_ids, blocked_sequence, preserved_local_work, requires_safe_point_restore,
  prerequisites, failure_class, timeout_class and wait_state_class where the block justifies them,
  and detail_ref, while deprecated allowed_actions and blocked_reason fields must not appear.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe blocked-state payload carries blocked_reason_code, ordered allowed_action_ids, blocked_sequence, preserved_local_work and the prerequisites needed for recovery. The payload can omit detail_ref and requires_safe_point_restore when those optional fields do not apply."
- "A new canonical schema carries neither allowed_actions nor blocked_reason."
- "FileSafe blocked-state payloads carry failure_class, timeout_class and wait_state_class only when the origin of the block or its known wait justifies the corresponding field."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: recovery_payload_field_canon
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0100"
preserved_exact_tokens:
- "blocked_reason_code"
- "allowed_action_ids[]"
- "blocked_sequence"
- "preserved_local_work"
- "preserved-local-work"
- "prerequisite metadata"
- "detail_ref?"
- "allowed_actions[]"
- "blocked_reason"
negative_constraints:
- "Deprecated field names such as allowed_actions[] and blocked_reason must not appear in new canonical schemas."
compatibility_only_notes:
- "The exact legacy spelling preserved-local-work is retired field-name lineage. The canonical field is preserved_local_work."
stale_retired_dispositions:
- "Deprecated blocked payload field names are retired for canonical FileSafe schemas."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-173 - Recovery Command Normalization And UI Projection

```yaml
plan_unit_id: F2-173
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Runtime and UI recovery surfaces expose exact recovery options, normalize graph-local labels to
  cmd.runtime command families, and keep UI_Command_Catalog as a projection over canonical
  FileSafe recovery payloads.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: recovery_command_normalization_and_ui_projection
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0100"
preserved_exact_tokens:
- "tool.denied"
- "cmd.runtime"
- "cmd.runtime.*"
- "Retry/Replan/Reopen/Approve/Deny"
- "UI_Command_Catalog.md"
- "Approve once"
- "Approve & add to list"
- "Cancel"
negative_constraints:
- "UI_Command_Catalog copy must not contradict runtime action IDs or allowed-action ordering."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "UI_Command_Catalog is a projection over canonical FileSafe recovery payloads."
owner_hints:
- "Plans/FileSafe.md"
```

### F2-174 - Account Pressure Recovery State Preservation

```yaml
plan_unit_id: F2-174
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe recovery preserves durable switch and account-pressure state including
  threshold_preemptive_switch, no eligible backup, confidence/source, soft or hard switching,
  no-backup-account, policy-disallowed, and role/account interactions.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A recovery leaves the durable switch state intact, including threshold_preemptive_switch."
- "The preserved account-pressure state records whether an eligible backup existed, the confidence and its source, and the no-backup-account or policy-disallowed case."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: account_pressure_recovery_state_preservation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0100"
preserved_exact_tokens:
- "threshold_preemptive_switch"
- "no eligible backup"
- "confidence `/source`"
- "soft vs hard switching"
- "no-backup-account"
- "policy-disallowed"
- "role/account interactions"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-175 - Nonblocking Pressure And Bulk Recovery Preview Constraints

```yaml
plan_unit_id: F2-175
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Non-blocking pressure remains advisory until it changes execution authority, and bulk recovery
  actions require exact target previews rather than a generic confirmation.
gui_related: true
gui_classification_reason: >-
  This unit governs user-visible FileSafe UI or projection behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "While non-blocking pressure remains advisory and has not changed execution authority, the run's execution is not blocked by it."
- "A bulk recovery action shows an exact target preview, and no bulk action shares one generic confirm."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: nonblocking_pressure_and_bulk_recovery_preview_constraints
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0100"
preserved_exact_tokens:
- "warning banner"
- "optional toast"
- "quiet period"
- "retry-many-node"
- "graph-patch-multiple-scope"
- "approve-many-HITL"
- "cleanup /remove"
- "/worktrees"
- "generic confirm"
negative_constraints:
- "Bulk recovery actions must not share one generic confirm."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-176 - Runtime Recovery Event Analytics Payload

```yaml
plan_unit_id: F2-176
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe analytics and recovery use the selected closed schemas. The v2 denial payloads require
  schema_version, operation_id, scope, ts, guard_type, denial_code, project_id (nullable per scope),
  and execution_context. CV-550 requires command_preview and normalized_command_identity and carries
  pattern_matched when a command matched a pattern. CV-555 requires path_preview, path_kind and
  operation. Both may carry run_id?, worktree_id?, and ordered allowed_action_ids[]? per schema and
  guard recovery eligibility. CV-554 owns the separate guard-initialization diagnostic payload.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "In an emitted filesafe.command_denied v2 record, command_preview describes the denied command, normalized_command_identity identifies the checked segment, denial_code records the denial and ts gives the event time. A command that matched a pattern has pattern_matched."
- "For a FileSafe blocked episode, the runtime recovery surface uses the order of the episode’s allowed_action_ids when presenting available actions. When the guard allows no recovery, the surface says so explicitly."
- "An emitted FileSafe v2 path-denial record carries path_preview, path_kind and operation with schema_version, operation_id, scope, ts, guard_type, denial_code, project_id and execution_context. Its project_id is null for application scope."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_recovery_event_analytics_payload
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0101"
preserved_exact_tokens:
- "guard_type"
- "pattern_id"
- "pattern name"
- "timestamp"
- "command_or_path_summary"
- "recovery_allowed"
- "allowed_action_ids[]"
negative_constraints: []
compatibility_only_notes:
- "The tokens pattern_id, pattern name, timestamp, command_or_path_summary and recovery_allowed are retired from this minimum-field list since DL-2301, DL-2305 and DL-2306 registered the payload rows, where `ts` is the registered time field; guard_type and allowed_action_ids[] stand, and section 6's FileSafeEvent field `timestamp` (F2-056) is unchanged."
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-177 - Pre Execution FileSafe Block Safe Point Non Consumption

```yaml
plan_unit_id: F2-177
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  A FileSafe block that occurs before execution does not consume a mutation safe point and does
  not require rollback.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime, policy, integration, or governance behavior rather than visual
  presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe block that occurs before execution consumes no mutation safe point."
- "Such a pre-execution block needs no rollback."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: pre_execution_filesafe_block_safe_point_non_consumption
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0102"
preserved_exact_tokens:
- "pre-execution FileSafe block"
- "mutation safe point"
- "does not require rollback"
- "Safe-point interaction"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-178 - Runtime Blocked Outcome Acceptance Criteria

```yaml
plan_unit_id: F2-178
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe runtime integration is accepted only when blocks appear as blocked outcomes with
  explicit reason codes, are not auto-retried, present exact allowed actions when
  recovery-capable, and preserve analytics usability.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe block appears as a blocked outcome with an explicit reason code rather than as a plain failure."
- "A FileSafe block is not auto-retried."
- "Where the block is recovery-capable, the outcome presents the exact allowed actions."
- "A guard block recorded on the main execution path appears in the FileSafe history that analytics, dashboards and gate reports consume from the canonical event stream."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_blocked_outcome_acceptance_criteria
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0103"
preserved_exact_tokens:
- "blocked outcomes"
- "explicit reason codes"
- "not auto-retried"
- "exact allowed actions"
- "FileSafe analytics data remains usable after runtime integration"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-179 - FileSafe Denials As Blocked Outcomes

```yaml
plan_unit_id: F2-179
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe denials that stop execution classify as blocked_reason_code = filesafe_blocked blocked
  outcomes rather than generic execution failures, preserving completed local work when safe and
  emitting allowed recovery actions such as inspect denial, change policy, or rerun.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe denial that stops execution classifies as a blocked outcome with blocked_reason_code = filesafe_blocked, not a generic execution failure."
- "The blocked outcome preserves completed local work where that is safe."
- "The blocked outcome emits the recovery actions its own episode allows, such as inspect denial, change policy or rerun, and where local changes happened before the block finalized it exposes requires_safe_point_restore with restore_safe_point_then_retry as the only rerun path."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_denials_as_blocked_outcomes
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0104"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0105"
preserved_exact_tokens:
- "FileSafe Blocked Outcome Alignment Addendum (2026-03-09)"
- "blocked outcomes"
- "not generic execution failures"
- "blocked_reason_code = filesafe_blocked"
- "preserve completed local work"
- "inspect denial"
- "change policy"
- "rerun"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-180 - Policy Safe Point Restore Before Retry

```yaml
plan_unit_id: F2-180
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  When policy requires a workspace rollback before retry, FileSafe must require safe-point restore
  before retry and must not silently convert the denial into a retryable transient error.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When policy requires a workspace rollback before retry, the retry happens only after a safe-point restore."
- "The denial is not converted silently into a retryable transient error."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: policy_safe_point_restore_before_retry
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0105"
preserved_exact_tokens:
- "require safe-point restore before retry"
- "workspace must be rolled back to a known baseline"
- "retryable transient error"
negative_constraints:
- "FileSafe must not silently convert a denial into a retryable transient error."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-181 - Runtime Blocked Restore Override Mapping Scope

```yaml
plan_unit_id: F2-181
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The FileSafe runtime blocked and restore override consolidation addendum defines FileSafe action
  mapping and persistence for blocked runtime episodes.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A runtime-facing FileSafe block takes its action mapping from the consolidation addendum: canonical blocked_reason_code plus ordered allowed_action_ids, and safely offered local recovery may map to approve_once, filesafe_add_rule or open_filesafe_settings."
- "The action mapping of a blocked runtime episode is persisted in the canonical blocked payload fields blocked_reason_code = filesafe_blocked, allowed_action_ids, preserved_local_work, requires_safe_point_restore and detail_ref."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: runtime_blocked_restore_override_mapping_scope
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0106"
preserved_exact_tokens:
- "FileSafe Runtime Blocked and Restore Override Consolidation Addendum (2026-03-09)"
- "fileSafe Action Mapping and Persistence"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-182 - Canonical FileSafe Blocked Payload Fields

```yaml
plan_unit_id: F2-182
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe blocked payloads must use the canonical blocked payload fields blocked_reason_code =
  filesafe_blocked, allowed_action_ids, blocked_sequence, preserved_local_work,
  requires_safe_point_restore, prerequisite metadata, and detail_ref, plus optional
  failure_class, timeout_class and wait_state_class where the block's origin or known wait
  justifies them.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe blocked payload carries blocked_reason_code = filesafe_blocked, allowed_action_ids, blocked_sequence, preserved_local_work and recovery prerequisite metadata. It carries detail_ref only where the optional detail reference applies."
- "When a FileSafe blocked payload supplies requires_safe_point_restore, its value states whether recovery needs a safe-point restore."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: canonical_filesafe_blocked_payload_fields
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0107"
preserved_exact_tokens:
- "blocked_reason_code = filesafe_blocked"
- "allowed_action_ids[]"
- "preserved_local_work"
- "requires_safe_point_restore?"
- "detail_ref?"
- "canonical blocked payload"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-183 - Shared Action IDs And Local Affordance Labels

```yaml
plan_unit_id: F2-183
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Shared runtime action IDs remain the canonical recovery families, while labels such as Approve
  and add to allowlist and Edit and retry are FileSafe-local affordances unless the global action
  enum adopts them.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: shared_action_ids_and_local_affordance_labels
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0108"
preserved_exact_tokens:
- "Shared runtime action IDs"
- "canonical recovery families"
- "Approve and add to allowlist"
- "Edit and retry"
- "FileSafe-local affordances"
- "global action enum"
negative_constraints:
- "FileSafe-local affordance labels are not new shared runtime action IDs unless the global action enum explicitly adopts them."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-184 - FileSafe Blocked Action Mapping And Retired Field Names

```yaml
plan_unit_id: F2-184
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Runtime-facing FileSafe blocks use canonical blocked_reason_code plus ordered allowed_action_ids
  and may map safely offered local recovery to approve_once, filesafe_add_rule, and
  open_filesafe_settings while retiring recovery_options and allowed_actions as shared fields.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A runtime-facing FileSafe block carries blocked_reason_code and the ordered allowed_action_ids."
- "A safely offered local recovery may map to approve_once, filesafe_add_rule or open_filesafe_settings."
- "recovery_options and allowed_actions are retired as shared runtime fields."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: filesafe_blocked_action_mapping_and_retired_field_names
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0108"
preserved_exact_tokens:
- "runtime-facing FileSafe blocks"
- "ordered `allowed_action_ids[]`"
- "approve_once"
- "filesafe_add_rule"
- "open_filesafe_settings"
- "recovery_options[]"
- "allowed_actions[]"
negative_constraints:
- "recovery_options[] and allowed_actions[] are not canonical shared runtime fields."
compatibility_only_notes: []
stale_retired_dispositions:
- "recovery_options[] and allowed_actions[] are retired/noncanonical for shared runtime payloads."
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-185 - Child Run And Rerun Identity Preservation

```yaml
plan_unit_id: F2-185
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Child runs blocked by FileSafe remain child runs with canonical lineage and status history, and
  rerun or restore behavior preserves canonical child, run, and worktree identities.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A child run blocked by FileSafe stays a child run with canonical lineage and its status history."
- "A rerun or restore preserves the canonical child, run and worktree identities."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: child_run_and_rerun_identity_preservation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0108"
preserved_exact_tokens:
- "child runs blocked by FileSafe"
- "canonical lineage"
- "status history"
- "canonical child/run/worktree identities"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-186 - Restore Override Rerun Path

```yaml
plan_unit_id: F2-186
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  filesafe_blocked is not retryable by default; if local changes happened before the block
  finalized, the projection exposes preserved_local_work and requires_safe_point_restore, and the
  only legal rerun path is restore_safe_point_then_retry.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A filesafe_blocked outcome is not retryable by default."
- "Where local changes happened before the block finalized, the projection exposes preserved_local_work and requires_safe_point_restore."
- "When requires_safe_point_restore is true, restore_safe_point_then_retry is the only legal rerun path."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: restore_override_rerun_path
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0109"
preserved_exact_tokens:
- "filesafe_blocked"
- "not retryable by default"
- "preserved_local_work = true"
- "requires_safe_point_restore = true"
- "restore_safe_point_then_retry"
negative_constraints:
- "When requires_safe_point_restore is true, restore_safe_point_then_retry is the only legal rerun path."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileSafe.md"
```

### F2-187 - Persistent Runtime Episode And Handoff Reconstruction

```yaml
plan_unit_id: F2-187
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  A FileSafe block remains a persistent blocked runtime episode until resolved or superseded, does
  not define alternate child continuity or memory behavior, and uses canonical handoff
  reconstruction for rerun or restore after denial.
gui_related: false
gui_classification_reason: >-
  This unit defines runtime blocked-state, recovery, persistence, or migration behavior rather
  than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F2-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A FileSafe block stays a persistent blocked runtime episode until it is resolved or superseded."
- "FileSafe defines no alternate child continuity and no alternate memory behaviour."
- "A rerun or restore after a denial goes through canonical handoff reconstruction."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filesafe_drift
reasoning_tier: standard
context_scope: filesafe_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: persistent_runtime_episode_and_handoff_reconstruction
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0110"
preserved_exact_tokens:
- "persistent blocked runtime episode"
- "resolved or superseded"
- "alternate child continuity"
- "alternate memory behavior"
- "canonical handoff reconstruction"
negative_constraints:
- "FileSafe does not define alternate child continuity or alternate memory behavior."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md"
owner_hints:
- "Plans/FileSafe.md"
```

### F2-001 - FileSafe Retired Source-Preserving Bridge

```yaml
plan_unit_id: F2-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  F2-001 is retained only as migration-lineage compatibility disposition for the retired FileSafe
  source-preserving bridge. Product coverage has been atomized into F2-002 through F2-187, and
  F2-001 must not re-own FileSafe product spans or use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: >-
  This retired bridge records migration lineage only; the old bridge span mentions GUI tokens, but
  product GUI coverage is owned by fine-grained FileSafe PlanUnits.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "F2-001 no longer uses source_preserving_planunit compile mode."
- "FileSafe-S0001 through FileSafe-S0110 remain covered by F2-002 through F2-187 or structural dispositions in coverage_map."
- "F2-001 maps only to retired bridge lineage FileSafe-S0113."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- "Plans/FileSafe.md"
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileSafe-S0113"
preserved_exact_tokens:
- "F2-001"
- "source_preserving_planunit"
- "source_preserving_bridge_retired"
- "Owner / Consumer Map"
- "PlanUnits"
- "Migration Coverage"
- "FileSafe-S0113"
negative_constraints:
- "F2-001 must not re-own FileSafe-S0001 through FileSafe-S0110 product coverage."
- "F2-001 must not use node_compile_hint.mode=source_preserving_planunit."
- "Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this retired bridge."
compatibility_only_notes:
- "F2-001 remains only as a retired source-preserving bridge audit record for migration lineage."
- "The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode."
stale_retired_dispositions:
- "The broad source-preserving bridge has been retired after Phase 2B batch 064."
owner_boundary_notes:
- "F2-002 through F2-187 own FileSafe product coverage for FileSafe-S0001 through FileSafe-S0110."
- "FileSafe-S0111, FileSafe-S0112, and FileSafe-S0114 are structural/coverage dispositions, not product coverage owned by F2-001."
owner_hints:
- "Plans/FileSafe.md"
```

## Migration Coverage

Original hash: `285a73955e3375657f111ef892fc805af9511994cf79f1ab9bd74ddc5697299d`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

Phase 2B batch 056 atomized or structurally dispositioned `FileSafe-S0001` through `FileSafe-S0014` into `F2-002` through `F2-026`. Phase 2B batch 057 atomized `FileSafe-S0015` through `FileSafe-S0016` into `F2-027` through `F2-034`. Phase 2B batch 058 atomized or structurally dispositioned `FileSafe-S0017` through `FileSafe-S0022` into `F2-035` through `F2-049`. Phase 2B batch 059 atomized or structurally dispositioned `FileSafe-S0023` through `FileSafe-S0040` into `F2-050` through `F2-070`. Phase 2B batch 060 atomized or structurally dispositioned `FileSafe-S0041` through `FileSafe-S0049` into `F2-071` through `F2-097`. Phase 2B batch 061 atomized or structurally dispositioned `FileSafe-S0050` through `FileSafe-S0064` into `F2-098` through `F2-120`. Phase 2B batch 062 atomized or structurally dispositioned `FileSafe-S0065` through `FileSafe-S0072` into `F2-121` through `F2-137`. Phase 2B batch 063 atomized or structurally dispositioned `FileSafe-S0073` through `FileSafe-S0102` into `F2-138` through `F2-177`. Phase 2B batch 064 atomized or structurally dispositioned `FileSafe-S0103` through `FileSafe-S0114` into `F2-178` through `F2-187` plus retired bridge lineage `F2-001`. `F2-001` no longer uses source-preserving compile mode, and `Plans/FileSafe.md` has no remaining source-preserving product coverage. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, or executable build tasks.

## Ledger Compile Addendum - pldg-20260614-002

### F2-188 - Shared Mutation Session Guard Inputs

```yaml
plan_unit_id: F2-188
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Shared mutation sessions retain every existing actor/source/file/target/version/dirty/watch/trust/conflict/result/rollback
  field and add a discriminated application-or-Project scope. App mutation binds null project_id, actual thread/run/Computer/Host/Environment,
  working root and recorded absolute file identity; Project work retains exact Project/package/seam/lane/worktree
  when present. Admission snapshots and pre-write safe points are required before mutation; conversion never
  relabels an old session or override as destination authority.
gui_related: false
gui_classification_reason: FileSafe mutation guard inputs are filesystem/runtime safety contracts, not visual
  presentation.
depends_on:
- CV-281
- F2-213
unblocks: []
acceptance_criteria:
- User, agent, preview, and FileManager edits share one mutation-session guard model.
- Mutation sessions capture mutation_id, operation type, base and resulting version/digest, trust, degraded,
  offline/cache, watcher, LSP/index, permission, conflict, artifact/evidence, and rollback inputs.
- FileManager actions cannot bypass FileSafe guard inputs.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: mutation_safety_boundary_drift
reasoning_tier: high
context_scope: filesafe_shared_mutation_session
implementation_surfaces:
- Plans/FileSafe.md
- Plans/FileManager.md
- Plans/GitHub_Integration.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: filesafe_mutation_session_guard
  create_worknodes: false
source_lineage:
- pldg-20260614-002-part-3-fable-cleanup:atom-0082
- pldg-20260614-002-part-3-fable-cleanup:atom-0083
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/N25
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- FileSafe-adjacent mutation seams
- versioned mutation session contract
- user/agent/preview edits
- mutation_id
- actor/runtime_identity
- source_surface
- file identity/path
- base version/digest
- operation type
- preview/trust mode
- remote/offline/cache/LSP/watch state
- conflict policy
- resulting version/digest
- artifact/evidence refs
- rollback/recovery path
- remote cache/offline/LSP degraded states
- watcher behavior
- preview trust/fallback
negative_constraints:
- Do not let FileManager mutation actions bypass FileSafe mutation-session guard inputs.
- Do not treat preview edits or agent edits as separate safety models.
- Do not omit artifact/evidence refs or resulting version/digest from mutation-session guard outcomes.
owner_hints:
- Plans/FileSafe.md
- Plans/FileManager.md
- Plans/FinalGUISpec.md
- Plans/GitHub_Integration.md
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### F2-189 - Safe Point And Rollback Policy For WorkNode Execution

```yaml
plan_unit_id: F2-189
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Mutation-capable WorkNode attempts must create or verify a safe point before risky execution, support restore_safe_point_then_retry where required, and record rollback_available in source-control and execution receipts. FileSafe owns the file mutation, safe-point, restore, rollback, evidence, and dirty-state guard inputs consumed by Executor after WorkNode requests are accepted. PlanCompile may reference safe-point requirements in request metadata but does not create safe points or mutate source control.
  Safe-point receipts preserve safe_point_id as the canonical safe-point identity for rollback and retry evidence.
gui_related: false
gui_classification_reason: Safe-point and rollback guard inputs are filesystem/runtime safety contracts.
depends_on: [F2-188, W-072]
unblocks: [EP-100, EP-103, POA-048]
acceptance_criteria:
  - Mutation-capable attempts create or verify a safe point before risky execution.
  - restore_safe_point_then_retry is available where policy requires rollback before retry.
  - Receipts record rollback availability and safe-point identity.
  - PlanCompile does not create safe points or mutate source control.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future safe_point_receipt validation
risk_class: unrecoverable_mutation
reasoning_tier: high
context_scope: worknode_safe_point_rollback
implementation_surfaces: [Plans/FileSafe.md, Plans/Executor_Protocol.md, Plans/WorktreeGitImprovement.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: safe_point_rollback_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0035
  - pldg-20260617-001-plans-to-code-handoff:atom-0037
  - pldg-20260617-001-plans-to-code-handoff:dec-0015
preserved_exact_tokens:
  - "safe_point_id"
  - "restore_safe_point_then_retry"
  - "rollback_available"
  - "source-control execution contract"
  - "safe points"
  - "rollback"
negative_constraints:
  - Do not let PlanCompile create source-control safe points.
owner_hints:
  - Plans/FileSafe.md
  - Plans/Executor_Protocol.md
  - Plans/WorktreeGitImprovement.md
```

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### F2-190 - Planning Source-Control Safety, Non-Git Coverage, And Dirty-State Preservation

```yaml
plan_unit_id: F2-190
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'PRD Builder preserves original uploaded artifacts byte-for-byte with stable source IDs, hashes, MIME/type metadata, and extraction status before semantic processing. Project context supports greenfield, existing local project, existing Git repository, remote SSH project, and fork or external upstream contexts, with explicit repository and host facts. After the user selects or provides a project, Planning Wizard may automatically inspect local or remote paths, repository presence, current branch, remotes, status, file tree, package managers, frameworks, configuration, architecture signals, and test commands without mutation. Planning Wizard records repository context and may perform explicitly authorized project setup, but implementation worktree allocation, mutation preparation, and execution safe points belong to Executor provisioning after Plan Compile. A non-Git project may remain non-Git; FileSafe provides safe-point
  and rollback coverage, while mutating work is serialized unless a future non-Git workspace-isolation adapter provides proven concurrent write isolation. Existing uncommitted user changes are preserved and inventoried; Puppet Master must not silently commit, stash, discard, reset, overwrite, or mingle with them and must create evidence-backed isolation or block unsafe mutation. For an SSH project, discovery, FileSafe, Git, worktrees, commands, testing, path authority, safe points, and execution occur on the remote host through the authorized adapter, with no silent local fallback. Plan Compile and Executor provisioning must compare live repository and environment state against the approved snapshot and route stale facts through bounded re-analysis or recompile rather than executing against invalid assumptions. Testing-tool installation and configuration writes use FileSafe/source-control safe points, bounded write surfaces, receipts, revalidation,
  and rollback so discovery cannot damage the user''s project or environment.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Planning Wizard can inspect a non-Git Project without initializing Git or changing files, and inspects an SSH Project through its authorized remote adapter. In an authorized Git Project setup, the Wizard records repository context and creates no implementation worktree or execution safe point."
- "Plan Compile and Executor provisioning each compare live repository and environment facts with the approved snapshot and route stale facts to bounded re-analysis or recompile. If a proposed mutation could mingle with uncommitted changes, PM inventories and preserves them and isolates the mutation with evidence or blocks it."
- "In a non-Git Project without proven concurrent write isolation, two otherwise admitted mutating tasks perform their mutations serially."
- "Before semantic processing, the PRD Builder’s stored original matches the uploaded bytes and has its stable source ID, hash, MIME/type metadata and extraction status."
- "For an authorized testing-tool configuration write and its rollback, provisioning takes a FileSafe or source-control safe point before the write. The change stays within the declared write surface, with the change, receipt, revalidation and rollback documented for that operation."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/FileSafe.md
- Plans/PRD_Builder.md
- Plans/Project_Output_Artifacts.md
- Plans/Planning_Wizard.md
- Plans/GitHub_Integration.md
- Plans/WorktreeGitImprovement.md
- Plans/Executor_Protocol.md
- Plans/Permissions_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0030
- pldg-20260618-001-prd-planning-wizard:atom-0044
- pldg-20260618-001-prd-planning-wizard:atom-0067
- pldg-20260618-001-prd-planning-wizard:atom-0071
- pldg-20260618-001-prd-planning-wizard:atom-0073
- pldg-20260618-001-prd-planning-wizard:atom-0074
- pldg-20260618-001-prd-planning-wizard:atom-0075
- pldg-20260618-001-prd-planning-wizard:atom-0078
- pldg-20260618-001-prd-planning-wizard:atom-0088
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/02-prd-builder.md#SRC-PRD
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
source_atom_ids:
- atom-0030
- atom-0044
- atom-0067
- atom-0071
- atom-0073
- atom-0074
- atom-0075
- atom-0078
- atom-0088
decision_refs:
- dec-0009
- dec-0014
- dec-0015
- dec-0017
correction_refs: []
preserved_exact_tokens:
- byte-for-byte
- source IDs
- hashes
- greenfield
- existing local project
- existing Git repository
- remote SSH
- fork or external upstream
- read-only project discovery
- git status
- current branch
- Executor provisioning
- implementation worktree
- non-Git
- FileSafe
- serialized mutations
- dirty repository
- uncommitted user changes
- remote host
- no silent local fallback
- revalidate
- stale facts
- safe point
- rollback
negative_constraints:
- Do not create implementation worktrees or execution safe points as an implicit Planning Wizard side effect.
- Do not force Git adoption merely to use Puppet Master.
- Never silently commit, stash, discard, reset, or overwrite user changes.
- Do not run against an unrelated local copy when remote context is active.
owner_hints:
- Plans/PRD_Builder.md
- Plans/Project_Output_Artifacts.md
- Plans/FileSafe.md
- Plans/Planning_Wizard.md
- Plans/GitHub_Integration.md
- Plans/WorktreeGitImprovement.md
- Plans/Executor_Protocol.md
- Plans/Permissions_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Automated_Testing_System.md
```

## Ledger Compile Addendum - pldg-20260622-001-fff

### F2-191 - Discovery FileSafe No-Leak Indexing And Result Guards

```yaml
plan_unit_id: F2-191
unit_type: constraint
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe rules apply before and during DiscoveryService indexing and querying. FileSafe, ignore rules, secret exclusions, symlink policy, root/home scan guardrails, project/worktree boundaries, and remote/SSH authorized-root boundaries filter candidates before scoring or produce an equivalent no-leak guarantee. Denied or hidden_by_policy candidates are not success-shaped ranked results and must not leak blocked filenames, blocked counts, rank gaps, matched ranges, display paths, fallback diagnostics, health messages, or rank explanations. candidate_count is visible post-policy only, and selected_result_ids are opaque/redaction-profiled identifiers rather than raw unauthorized paths.
gui_related: false
gui_classification_reason: This is FileSafe policy and no-leak filtering, not direct GUI presentation.
depends_on: [F2-188, F2-190, SP-217]
unblocks: [PS-118, ATS-011, RAP-031]
acceptance_criteria:
  - Policy-hidden paths cannot influence visible rank gaps, counts, summaries, or diagnostics.
  - Root/home and symlink guardrails apply before discovery indexing and query ranking.
  - Remote/SSH manifest entries are FileSafe-gated before dispatch and before local indexing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: filesafe_no_leak
reasoning_tier: high
context_scope: discovery_policy_filtering
implementation_surfaces: [Plans/FileSafe.md, future DiscoveryService policy filter]
node_compile_hint: {mode: filesafe_no_leak_guard, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0039
  - pldg-20260622-001-fff:atom-0057
  - pldg-20260622-001-fff:atom-0069
  - pldg-20260622-001-fff:atom-0082
  - pldg-20260622-001-fff:atom-0083
  - pldg-20260622-001-fff:atom-0090
  - pldg-20260622-001-fff:atom-0091
  - pldg-20260622-001-fff:state/precision_contract.json#visibility_and_redaction_policy
source_atom_ids: [atom-0039, atom-0057, atom-0069, atom-0082, atom-0083, atom-0090, atom-0091]
preserved_exact_tokens: ["filter before scoring", "candidate_count", "visible post-policy count only", "selected_result_ids", "opaque", "redaction_profile", "hidden_by_policy", "rank gaps", "matched_ranges", "display_path", "diagnostics"]
negative_constraints:
  - Do not leak blocked filenames through GUI rows, summaries, receipts, rank gaps, or diagnostics.
  - Do not expose raw selected paths to unauthorized consumers through selected_result_ids.
  - Do not run remote manifest discovery outside authorized remote project roots.
owner_hints: [Plans/FileSafe.md, Plans/Permissions_System.md, Plans/Runtime_Artifacts_Panel.md, Plans/FinalGUISpec.md]
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### F2-192 - Vision Bridge Image Source Safety

```yaml
plan_unit_id: F2-192
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Vision sources remain attachments, selected artifacts/screenshots, FileSafe-allowed Project
  files and explicitly admitted application files, clipboard and recent OS screenshots. Explicit ingestion,
  source labels, deterministic precedence, ambiguous-source choice, sensitivity/redaction and provider disclosure
  remain. Computer use adds no hidden Desktop/Downloads scan, protected-auth access, screenshot retention or
  FileSafe bypass; PS-121 and PS-145 govern each actual target and transmission.
gui_related: true
gui_classification_reason: Approval, scope, provenance or action feedback is visible on the owning GUI surface.
depends_on:
- PS-121
- PS-145
- F2-213
unblocks:
- ACD-425
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build
  tasks are created by this compile.
- "A project-file image source is one FileSafe allows, and no FileSafe or artifact permission is bypassed when resolving project images."
- "Computer use adds no hidden Desktop or Downloads scan, no protected-auth access, no screenshot retention and no FileSafe bypass."
- "An ambiguous recent-screenshot choice goes to a user-visible selection or rests on clear recency evidence."
- "A screenshot sent to another provider passes the sensitivity and redaction policy and names the disclosure destination first."
- "A redaction claim carries the recorded redaction and omission metadata."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: image_source_policy_bypass
reasoning_tier: high
context_scope: vision_image_sources_filesafe
implementation_surfaces:
- Plans/FileSafe.md
- future image source resolver
node_compile_hint:
  mode: vision_image_source_safety
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0075
- pldg-20260626-001-feature-name:atom-0082
- pldg-20260626-001-feature-name:atom-0085
- Plans/Runtime_Artifacts_Panel.md
- Plans/Prompt_Pipeline.md
- chat:vision-bridge-defaults-answer
- external:github.com/alfaoz/opencode-see-image@cde1615f6dfc9039c58da6813112ee53391b5b49
- chat:vision-pressure-test-request
- chat:vision-pressure-test-defaults-answer
- Plans/FileSafe.md
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/N10
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
source_atom_ids:
- atom-0075
- atom-0082
- atom-0085
decision_refs:
- dec-0014
- dec-0015
- dec-0016
- dec-0017
preserved_exact_tokens:
- chat attachments
- runtime artifacts
- screenshots
- project files
- clipboard
- recent OS screenshots
- FileSafe
- 3. not deferred
- current-turn attachment
- selected artifact
- project file allowed by FileSafe
- clipboard image
- recent OS screenshot picker
- ambiguous
- hidden Desktop/Downloads scraping
- 'yes'
- sensitivity/redaction policy
- disclosure destination
- explicit user override
- redaction/omission details
- derived artifact manifest
- secrets
negative_constraints:
- Do not defer clipboard or recent OS screenshot support out of MVP.
- Do not scrape arbitrary Desktop/Downloads/recent screenshot locations as a hidden default without PM-owned
  permission and ingestion rules.
- Do not bypass FileSafe or artifact access policy when resolving project images.
- Do not inline raw screenshots into prompts when artifact refs plus bounded summaries are required.
- Do not scrape arbitrary Desktop/Downloads/recent screenshot locations as a hidden default.
- Do not choose among ambiguous recent screenshots without user-visible selection or clear recency evidence.
- Do not bypass FileSafe or artifact permissions for project-file image sources.
- Do not silently send sensitive screenshots or images to another provider without policy evaluation.
- Do not claim redaction happened without recording redaction/omission metadata.
- Do not expose secret material in manifests, receipts, GUI previews, or exports.
owner_hints:
- Plans/Runtime_Artifacts_Panel.md
- Plans/Project_Output_Artifacts.md
- Plans/FileSafe.md
- Plans/Prompt_Pipeline.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Permissions_System.md
```

## Ledger Compile Addendum - pldg-20260629-001-feature-name

This addendum compiles Free Models upstream side-effect safety into FileSafe ownership. It does not create WorkNodes, NodeSeeds, executable queues, generated governance artifacts, or implementation files.

### F2-193 - Free Models Upstream Side Effect And Adapter Guard Boundary

```yaml
plan_unit_id: F2-193
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe gates any Free Models imported or generated adapter behavior that could execute commands, write files/configs, install endpoints, run local daemons/proxies, self-update, write credentials, mutate third-party tool config, or otherwise produce host side effects. Pre-activation validation must prove the adapter is PM-owned declarative material or emit blocked/quarantined evidence before activation.
gui_related: false
gui_classification_reason: Defines host/file/config side-effect guards, not GUI presentation.
depends_on: []
unblocks: []
acceptance_criteria:
  - Upstream executable commands, local proxies, endpoint installers, telemetry hooks, credential writers, self-update logic, and arbitrary config writers are blocked unless a future explicit plan reopens them.
  - Generated adapters cannot activate until FileSafe-relevant side effects are classified and validated.
  - Blocked/quarantined outcomes preserve source/ref/hash and redacted evidence for Advanced/Support diagnostics.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models adapter side-effect blocking fixtures
  - FileSafe generated-adapter quarantine fixtures
risk_class: unsafe_host_side_effect
reasoning_tier: high
context_scope: free_models_filesafe_adapter_boundary
implementation_surfaces:
  - Plans/FileSafe.md
  - Plans/Permissions_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Models_System.md
node_compile_hint:
  mode: free_models_filesafe_guard_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_temp_checkout_inspection_20260629.json
source_atom_ids: [atom-0019, atom-0033, atom-0060, atom-0063, atom-0064, atom-0196, atom-0200, atom-0277, atom-0278]
preserved_exact_tokens:
  - "no Docker"
  - "native"
  - "local daemon"
  - "local proxies"
  - "telemetry hooks"
  - "credential writers"
  - "endpoint installers"
  - "self-update logic"
  - "arbitrary config writers"
negative_constraints:
  - Do not run Free Models through Docker as the PM feature implementation.
  - Do not inherit the upstream local daemon as PM's execution model without PM-native adaptation.
  - Do not execute arbitrary upstream commands/scripts, local proxies, telemetry hooks, credential writers, endpoint installers, self-update logic, or arbitrary config writers.
owner_hints:
  - Plans/FileSafe.md
  - Plans/Permissions_System.md
  - Plans/Contracts_V0.md
```

## Ledger Compile Addendum - pldg-20260630-001-feature-intake

This addendum compiles containerized-host FileSafe mount, exec, filesystem, secret, and side-effect boundaries. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### F2-194 - Containerized Host FileSafe Mount Exec And Side-Effect Guards

```yaml
plan_unit_id: F2-194
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe gates containerized-host mounts, env files, secret refs, docker.sock exposure, bind mounts, runtime file
  access, command/custom secret extractors, terminal-like actions, bounded exec, remote sync, SSH tunnel behavior, and
  external side effects. Host profiles carry FileSafe-visible mount_policy, filesafe_scope_ref, secret_ref_policy,
  redaction_profile, and cleanup policy before use. Container exec, Kubernetes exec, remote shell, file controls,
  service controls, local API endpoints, and Coasts-style terminal/file/service controls cannot bypass PM's command,
  permission, FileSafe, Executor/Tools, transcript, receipt, and cleanup contracts.
gui_related: false
gui_classification_reason: File, mount, secret, exec, and side-effect guards are backend safety behavior, not GUI presentation.
depends_on: [CV-303, CV-304]
unblocks: [CRAU-091, EP-109, T-166, ATS-019]
acceptance_criteria:
  - Host profiles and host operations expose FileSafe scope before mounts, env refs, secrets, docker.sock, bind mounts, remote sync, or exec are allowed.
  - Container-local endpoints, terminal sessions, file controls, and service controls cannot bypass PM permission/FileSafe/receipt paths.
  - Secret-bearing stdin, stdout, env files, registry credentials, command extractor output, and diagnostics are redacted or blocked according to policy.
  - Remote or uncertain cleanup outcomes retain evidence and blocked/indeterminate state instead of assuming success.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future containerized host FileSafe scope fixtures
  - future docker.sock and bind-mount denial fixtures
risk_class: containerized_host_filesafe_bypass
reasoning_tier: high
context_scope: containerized_host_filesafe_guards
implementation_surfaces:
  - Plans/FileSafe.md
  - future host FileSafe policy
node_compile_hint:
  mode: containerized_host_filesafe_mount_exec_guards
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0018
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0019
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0023
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0024
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0034
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0038
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0044
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0050
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0053
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0064
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0067
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0069
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0073
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0074
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0081
source_atom_ids: [atom-0018, atom-0019, atom-0023, atom-0024, atom-0034, atom-0038, atom-0044, atom-0050, atom-0053, atom-0064, atom-0067, atom-0069, atom-0073, atom-0074, atom-0081]
decision_refs: [dec-0008, dec-0017, dec-0020]
preserved_exact_tokens:
  - "FileSafe scope"
  - "filesafe_scope_ref"
  - "scoped worktree/file mounts"
  - "docker.sock"
  - "bind mounts"
  - "command/custom secret extractors"
  - "Keychain"
  - "ssh -L"
  - "ssh -R"
  - "rsync"
  - "mutagen"
  - "terminal sessions"
  - "file controls"
  - "service controls"
  - "container exec"
negative_constraints:
  - Do not let container exec bypass Executor/Permissions/FileSafe when PM execution is in scope.
  - Do not expose terminal/file/service controls outside PM's command, permission, receipt, and FileSafe model.
  - Do not copy Coasts local API, terminal, or file controls blindly.
  - Do not expose raw Docker/Kubernetes secrets in records, prompts, GUI, receipts, exports, or diagnostics.
  - Do not allow unscoped mounts, docker.sock access, secret extractors, or remote side effects through hidden defaults.
owner_hints:
  - Plans/FileSafe.md
  - Plans/Permissions_System.md
  - Plans/Contracts_V0.md
  - Plans/Executor_Protocol.md
  - Plans/Tools.md
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### F2-195 - P1-SECURITY-CREDENTIAL-LOGGING

```yaml
plan_unit_id: F2-195
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  P1-SECURITY-CREDENTIAL-LOGGING (P1) is compiled as canonical Puppet Master intent for Credential and sensitive
  output redaction timing: Add RedactionSettlement stage before UI/render/persistence for tool/terminal/model outputs;
  keep secure raw vault only when required for replay with explicit policy. The preserved PM gap/delta is: Need a
  redaction-time ordering contract: raw tool output must not hit UI/transcript before redaction policy has a chance to
  apply, unless explicitly marked sensitive/raw local-only. The observed external-repo signal remains source-lineage
  evidence: Agent Zero security issue raises credential leakage concerns; Codex issue list has PostToolUse
  redaction-before-transcript-rendering problem; Cline PRs add credential lifecycle debug logging.
  Amended 2026-10-09 (DL-181, DL-182): for the terminal, the RedactionSettlement stage applies to what leaves the live
  screen: agent reads, chat previews and command cards, tool results, diagnostic bundles and logs. It never rewrites
  the live terminal grid a person sees, which would break full-screen programs and cursor addressing. The saved
  scrollback is this unit's raw local-only case: it keeps what the screen showed so a restored terminal looks as it
  did (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-181`), and it qualifies only because it stays on this
  machine and is excluded from backups, exports and sync (`Plans/storage-plan.md#SP-332`). Anything read out of it
  (an agent read, a preview, a card, a bundle or a log) passes RedactionSettlement like the live screen.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
- DL-181
unblocks: []
acceptance_criteria:
- Secret fixture in tool output is redacted before GUI transcript render.
- Privilege metadata logs actor/target/realm/transport without command secrets.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
- "Amended 2026-10-09 (DL-181): a secret fixture printed in a live terminal is redacted in agent reads, chat previews, tool results, diagnostic bundles and logs, while the live grid and the local saved scrollback show it as the program printed it."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Secret fixture in tool output is redacted before GUI transcript render.
- Privilege metadata logs actor/target/realm/transport without command secrets.
risk_class: p1_provider_capability_and_metadata_hardening
reasoning_tier: standard
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/storage-plan.md
node_compile_hint:
  mode: p1_security_credential_logging
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0019
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0019
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0015/P1-SECURITY-CREDENTIAL-LOGGING@line=15
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0015/P1-SECURITY-CREDENTIAL-LOGGING
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_external_repo_action_backlog_2026-07-03.jsonl:15
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:833-1329
source_atom_ids:
- atom-0019
external_atom_id: extrepo-20260703-0015
source_row_id: P1-SECURITY-CREDENTIAL-LOGGING
priority: P1
finding_family: Credential and sensitive output redaction timing
source_repos:
- agent0ai/agent-zero
- cline/cline
- openai/codex
target_docs:
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/storage-plan.md
owner_hints:
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/storage-plan.md
preserved_exact_tokens:
- extrepo-20260703-0015
- P1-SECURITY-CREDENTIAL-LOGGING
- P1
- Credential and sensitive output redaction timing
- agent0ai/agent-zero
- cline/cline
- openai/codex
negative_constraints:
- "Do not rewrite the live terminal grid before render (DL-181)."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-181, DL-182): terminal redaction applies to what leaves the live screen, not to the live grid or to the saved scrollback, which is this unit's raw local-only case because it never leaves this machine (SP-332)."
observed_signal: Agent Zero security issue raises credential leakage concerns; Codex issue list has PostToolUse redaction-before-transcript-rendering problem; Cline PRs add credential lifecycle debug logging.
pm_current_coverage: PM has FileSafe and privileged session metadata minimization.
pm_gap_or_delta: 'Need a redaction-time ordering contract: raw tool output must not hit UI/transcript before redaction policy has a chance to apply, unless explicitly marked sensitive/raw local-only.'
proposal_or_recommendation: Add RedactionSettlement stage before UI/render/persistence for tool/terminal/model outputs; keep secure raw vault only when required for replay with explicit policy.
compile_disposition: create_new_planunit
```

### F2-196 - P1-TRACE-REDACTION-BEFORE-WRITE

```yaml
plan_unit_id: F2-196
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  P1-TRACE-REDACTION-BEFORE-WRITE (P1) is compiled as canonical Puppet Master intent for Trace/debug log redaction before persistence: Imported external-repo finding extrepo-20260703-0033 / P1-TRACE-REDACTION-BEFORE-WRITE (P1). The preserved PM gap/delta is: Add invariant that full prompts, requests, provider payloads, WebSocket frames, and tool raw outputs cannot hit trace/debug logs before redaction/bounding unless explicit encrypted local debug capture is enabled. The observed external-repo signal remains source-lineage evidence: Codex 0.142.5 fixed full Responses WebSocket request payloads being written to trace logs.
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Trace log search cannot find full prompt/tool payload under default config
- Raw debug capture has opt-in, expiry, encryption, and export warnings
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Trace log search cannot find full prompt/tool payload under default config
- Raw debug capture has opt-in, expiry, encryption, and export warnings
risk_class: p1_memory_history_logging_hardening
reasoning_tier: standard
context_scope: memory_history_logging
implementation_surfaces:
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/storage-plan.md
- Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: p1_trace_redaction_before_write
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0037
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0037
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0033/P1-TRACE-REDACTION-BEFORE-WRITE@line=33
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0033/P1-TRACE-REDACTION-BEFORE-WRITE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_second_pass_delta_backlog_2026-07-03.jsonl:13
source_atom_ids:
- atom-0037
external_atom_id: extrepo-20260703-0033
source_row_id: P1-TRACE-REDACTION-BEFORE-WRITE
priority: P1
finding_family: Trace/debug log redaction before persistence
source_repos:
- openai/codex
target_docs:
- Plans/Permissions_System.md
- Plans/storage-plan.md
- Plans/Runtime_Artifacts_Panel.md
owner_hints:
- Plans/Permissions_System.md
- Plans/storage-plan.md
- Plans/Runtime_Artifacts_Panel.md
preserved_exact_tokens:
- extrepo-20260703-0033
- P1-TRACE-REDACTION-BEFORE-WRITE
- P1
- Trace/debug log redaction before persistence
- openai/codex
negative_constraints: []
observed_signal: Codex 0.142.5 fixed full Responses WebSocket request payloads being written to trace logs.
pm_current_coverage: Permissions requires provider exposure scrub and persisted/export/screenshot redaction profiles.
pm_gap_or_delta: Add invariant that full prompts, requests, provider payloads, WebSocket frames, and tool raw outputs cannot hit trace/debug logs before redaction/bounding unless explicit encrypted local debug capture is enabled.
compile_disposition: create_new_planunit
```

### F2-197 - P0-LOG-REDACTION-BEFORE-WRITE

```yaml
plan_unit_id: F2-197
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  P0-LOG-REDACTION-BEFORE-WRITE (P0) is compiled as canonical Puppet Master intent for Logging, traces, diagnostics, and privacy: Add ObservabilityEnvelope and TracePersistencePolicy: sensitivity classification before persistence, bounded per-run log quotas, log sampling levels, per-character terminal log suppression, OTLP export adapter as optional, support-bundle redaction, and trace-to-usage correlation IDs. The preserved PM gap/delta is: Observability needs a redaction-before-write and log-volume contract shared by provider traces, WebSockets/SSE, terminal streams, subagents, tools, MCP, memory, and support bundles. The observed external-repo signal remains source-lineage evidence: Codex issues show raw logs with paths/env/account/token-like data, heavy idle I/O, and stale helper processes; Pi exposes OpenTelemetry hooks; OpenCode supports Helicone/monitoring headers; Warp issue logs show per-character terminal event floods.
  The pre-write redaction requirement and the provider request and WebSocket payload check below apply to standard trace writes.
  F2-196 governs the separate encrypted local debug capture.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Raw provider requests/WS payloads are scrubbed before disk.
- Terminal huge-output fixture cannot create unbounded per-character logs.
- Support bundle validator rejects secrets/env/token-like fields.
- Usage/cost/log traces join by attempt_id without exposing hidden content.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Raw provider requests/WS payloads are scrubbed before disk.
- Terminal huge-output fixture cannot create unbounded per-character logs.
- Support bundle validator rejects secrets/env/token-like fields.
- Usage/cost/log traces join by attempt_id without exposing hidden content.
risk_class: p0_memory_history_logging_hardening
reasoning_tier: high
context_scope: memory_history_logging
implementation_surfaces:
- Plans/FileSafe.md
- Plans/storage-plan.md
- Plans/usage-feature.md
- Plans/FinalGUISpec.md
- Plans/Executor_Protocol.md
- Plans/Provider_OpenCode.md
node_compile_hint:
  mode: p0_log_redaction_before_write
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0066
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0066
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0062/P0-LOG-REDACTION-BEFORE-WRITE@line=62
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0062/P0-LOG-REDACTION-BEFORE-WRITE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:8
source_atom_ids:
- atom-0066
external_atom_id: extrepo-20260703-0062
source_row_id: P0-LOG-REDACTION-BEFORE-WRITE
priority: P0
finding_family: Logging, traces, diagnostics, and privacy
source_repos:
- Codex
- OpenCode
- Warp
- Pi
- Agent Zero
target_docs:
- Plans/storage-plan.md
- Plans/usage-feature.md
- Plans/FinalGUISpec.md
- Plans/Executor_Protocol.md
- Plans/Provider_OpenCode.md
owner_hints:
- Plans/storage-plan.md
- Plans/usage-feature.md
- Plans/FinalGUISpec.md
- Plans/Executor_Protocol.md
- Plans/Provider_OpenCode.md
preserved_exact_tokens:
- extrepo-20260703-0062
- P0-LOG-REDACTION-BEFORE-WRITE
- P0
- Logging, traces, diagnostics, and privacy
- Codex
- OpenCode
- Warp
- Pi
- Agent Zero
negative_constraints: []
observed_signal: Codex issues show raw logs with paths/env/account/token-like data, heavy idle I/O, and stale helper processes; Pi exposes OpenTelemetry hooks; OpenCode supports Helicone/monitoring headers; Warp issue logs show per-character terminal event floods.
pm_current_coverage: PM has seglog, usage records, provider/usage join fields, terminal persistence, and runtime artifact identity.
pm_gap_or_delta: Observability needs a redaction-before-write and log-volume contract shared by provider traces, WebSockets/SSE, terminal streams, subagents, tools, MCP, memory, and support bundles.
proposal_or_recommendation: 'Add ObservabilityEnvelope and TracePersistencePolicy: sensitivity classification before persistence, bounded per-run log quotas, log sampling levels, per-character terminal log suppression, OTLP export adapter as optional, support-bundle redaction, and trace-to-usage correlation IDs.'
compile_disposition: create_new_planunit
```

### F2-198 - filesystem_boundary_regressions

```yaml
plan_unit_id: F2-198
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  filesystem_boundary_regressions (P1) is compiled as canonical Puppet Master intent for filesystem_boundary_regressions: Add external path/symlink regression suite The preserved PM gap/delta is: Need exhaustive fixtures across read/bash/grep/glob/edit and child contexts The observed external-repo signal remains source-lineage evidence: OpenCode Plan-mode outside-project read/symlink/search bug family
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Permission/FileSafe test matrix
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Permission/FileSafe test matrix
risk_class: p1_security_release_supply_chain_hardening
reasoning_tier: standard
context_scope: security_release_supply_chain
implementation_surfaces:
- Plans/FileSafe.md
- Plans/Permissions_System.md
- Plans/Tools.md
node_compile_hint:
  mode: filesystem_boundary_regressions
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0113
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0113
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0109/filesystem_boundary_regressions@line=109
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0109/filesystem_boundary_regressions
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:11
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0113
external_atom_id: extrepo-20260703-0109
source_row_id: filesystem_boundary_regressions
priority: P1
finding_family: filesystem_boundary_regressions
target_docs:
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Tools.md
owner_hints:
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Tools.md
preserved_exact_tokens:
- extrepo-20260703-0109
- filesystem_boundary_regressions
- P1
negative_constraints: []
observed_signal: OpenCode Plan-mode outside-project read/symlink/search bug family
pm_current_coverage: Path normalization/symlink fail-closed/external_directory guard strong
pm_gap_or_delta: Need exhaustive fixtures across read/bash/grep/glob/edit and child contexts
proposal_or_recommendation: Add external path/symlink regression suite
compile_disposition: create_new_planunit
```

### F2-199 - FileSafe Fail Closed Security Repair

```yaml
plan_unit_id: F2-199
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe fail-closed security canon requires BashGuard, FileGuard, and SecurityFilter
  initialization failures to block guarded execution with typed diagnostics; approved commands to
  match only exact normalized command identities; missing or empty command/path allowlists and
  missing destructive baselines to block regardless of strict_mode; destructive override requests
  to require authenticated operator grant, auth realm, identity, reason, scope, expiry, audit
  events, and receipt; prompt/free-text extraction to remain advisory only; realpath/case-fold/
  symlink checks to cover non-existent create targets and TOCTOU rechecks; and retired
  fail-open/prefix snippets to be fenced as noncanonical source-lineage.
gui_related: false
gui_classification_reason: This unit defines FileSafe security behavior and validator coverage rather than visual presentation.
depends_on: [F2-024, F2-028, F2-030, F2-031, F2-032, F2-040, F2-041, F2-052, F2-074, F2-101, F2-114, F2-115, F2-116, CV-312]
unblocks: []
acceptance_criteria:
  - Guard initialization failure emits filesafe.guard_init_failed and blocks command/file execution.
  - Missing or empty allowlists and missing baselines block regardless of strict_mode.
  - Approved command git status rejects git status && rm -rf /.
  - Destructive override requires authenticated operator identity, auth realm, reason, scope, expiry, audit event, and receipt.
  - Retired BashGuard::disabled(), SecurityFilter::disabled(), prefix-match, and starts_with snippets cannot be copied as implementation guidance.
  - Prompt/free-text command and path extraction is advisory and never the sole Layer-1 enforcement boundary.
  - Non-existent create targets and pre-dispatch/pre-rename rechecks enforce realpath/case-fold/symlink scope and emit filesafe.path_denied on TOCTOU drift.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-filesafe-security-policy
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: filesafe_fail_closed_security_regression
reasoning_tier: high
context_scope: filesafe_fail_closed_security_repair
implementation_surfaces:
  - Plans/FileSafe.md
  - Plans/Contracts_V0.md
  - Plans/Permissions_System.md
  - Plans/Tools.md
  - scripts/pm-plans-verify.py
node_compile_hint:
  mode: filesafe_fail_closed_security_repair
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl:10
source_atom_ids: []
priority: P0
finding_family: filesafe_fail_open_and_allowlist_security
preserved_exact_tokens:
  - "fable-20260706-p0-filesafe-fail-open-and-allowlist-security"
  - "`filesafe.guard_init_failed`"
  - "`filesafe.command_denied`"
  - "`filesafe.path_denied`"
  - "`PUPPET_MASTER_ALLOW_DESTRUCTIVE`"
  - "`approved_command_identity_mismatch`"
  - "`path_toc_tou_recheck_failed`"
negative_constraints:
  - Do not use disabled guard fallback for initialization failure.
  - Do not use prefix, substring, starts_with, shell-fragment, or chained-command expansion matching for approved_commands.
  - Do not let strict_mode=false permit writes when the authoritative allowlist is missing or empty.
  - Do not treat PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 as sufficient destructive override authority.
  - Do not use prompt/free-text extraction as the sole Layer-1 enforcement boundary.
owner_hints:
  - Plans/FileSafe.md
  - Plans/Contracts_V0.md
  - Plans/Permissions_System.md
```

## Case L Exact-Restore Repair Addendum - 2026-07-17

This addendum adopts approved Case L Bundle F decisions `PD-RSP-01` through `PD-RSP-09` only for FileSafe-owned mechanics and its recovery-hold trigger. Storage key/schema/retention/maintenance authority, Contracts enums/events, Worktree baseline effects, Executor attempt admission, Assistant Chat conversation/restore-point lifecycle, and UI command registration remain with their canonical owners. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, production build tasks, generated shards/evidence, or governance-seal artifacts.

### F2-200 - Canonical Restore Manifest, Custody, And Alias Consumption

```yaml
plan_unit_id: F2-200
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  FileSafe restore equality is the SHA-256 of a versioned canonical JSON manifest covering the
  declared repository/worktree/SCM/index and tracked, untracked, explicitly mutation-scoped
  ignored, content, symlink, Git-mode, executable, and supported portable metadata boundary.
  Snapshot manifests and blobs are content-addressed below the storage-owner-resolved root outside
  the worktree; remote-project custody stays on the authorized remote host. FileSafe writes only
  the canonical sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id} identity and consumes legacy
  safe_point.sp:{...} and safe_point:<safe_point_id> forms only through deterministic storage-owned
  migration/lookup resolution.
gui_related: false
gui_classification_reason: This unit defines backend snapshot integrity, equality, custody, and compatibility lookup.
depends_on: [F2-074, F2-081, F2-082, F2-189]
unblocks: [F2-201, F2-202, F2-204]
acceptance_criteria:
  - Canonical manifest serialization and SHA-256, not git status or mtime, decides restore equality.
  - Tracked, staged, unstaged, untracked, explicitly scoped ignored, symlink, executable, and submodule fixtures include or exclude exactly the declared boundary.
  - Unsupported entry types fail safe-point creation before mutation, and symlink targets are not followed as content.
  - Snapshot bodies remain off-worktree and out of routine events, redb values, logs, and exports; persisted records carry refs and hashes.
  - Remote restore never falls back to unrelated local snapshot custody.
  - New writes use only the canonical sp: key; zero or ambiguous compatibility lookup fails closed.
validation_surfaces:
  - RSP-SCOPE-001
  - RSP-INTEGRITY-001
  - RSP-INTEGRITY-002
  - RSP-KEY-001
risk_class: restore_manifest_or_custody_drift
reasoning_tier: high
context_scope: filesafe_restore_manifest_custody_and_alias_consumption
implementation_surfaces: [Plans/FileSafe.md, Plans/storage-plan.md, Plans/storage_value_registry.json, Plans/Contracts_V0.md]
node_compile_hint: {mode: filesafe_restore_manifest_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Case L finding L-024
  - Case L approved decisions PD-RSP-02, PD-RSP-03, and PD-RSP-05
preserved_exact_tokens:
  - "sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}"
  - "safe_point.sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}"
  - "safe_point:<safe_point_id>"
  - "snapshots/manifests/<sha256>.json"
  - "snapshots/blobs/<sha256>"
  - "SHA-256"
negative_constraints:
  - Do not use git status, mtime, or path count as the equality authority.
  - Do not keep snapshot bodies in the worktree or silently move remote custody local.
  - Do not write a new compatibility alias as a primary safe-point key.
stale_retired_dispositions:
  - "Amended 2026-10-31 (DL-270): blob bodies live in the SP-337 payload store; the one-file layout snapshots/blobs/<sha256> is retired. Restore equality stays the SHA-256 of the canonical manifest. Remote custody on the authorized host is unchanged."
owner_hints: [Plans/FileSafe.md]
```

### F2-201 - Exact-Replace Restore Journal And Verified Rollback

```yaml
plan_unit_id: F2-201
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Safe-point restore is exact replacement, not merge. FileSafe acquires the named-worktree mutation
  lease, verifies the target before mutation, creates and verifies an off-worktree rollback
  snapshot, durably prepares a deterministic operation journal, applies each path through
  expected-before CAS and same-directory staging/rename/parent durability, verifies full target
  equality, and on failure rolls back through the same discipline. It promises logical transaction
  atomicity while the worktree is fenced, not a portable whole-tree atomic rename.
gui_related: false
gui_classification_reason: This unit defines backend exact-replace application and rollback mechanics.
depends_on: [F2-075, F2-076, F2-077, F2-078, F2-079, F2-200, F2-203]
unblocks: [F2-202, F2-204]
acceptance_criteria:
  - Target manifest/blob/scope/SCM verification completes before target-path mutation.
  - Rollback refs, digests, and every ordered operation are durable in prepared state before the first mutation.
  - Each operation accepts only expected-before or target state; a third state is not overwritten.
  - Deletions use journaled tombstone/rollback custody rather than unjournaled unlink.
  - restored_clean is impossible without full target equality, and restore_failed is impossible without full rollback equality.
validation_surfaces:
  - RSP-ATOMIC-001
  - RSP-ATOMIC-002
  - RSP-ATOMIC-003
  - RSP-EQUAL-001
  - RSP-INTEGRITY-003
risk_class: partial_or_untruthful_restore
reasoning_tier: high
context_scope: filesafe_exact_replace_restore_transaction
implementation_surfaces: [Plans/FileSafe.md, Plans/storage-plan.md, Plans/Contracts_V0.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: filesafe_exact_replace_restore, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Case L finding L-006
  - Case L approved decision PD-RSP-01
preserved_exact_tokens:
  - "prepared"
  - "applying"
  - "verifying_target"
  - "committed"
  - "rolling_back"
  - "verifying_rollback"
  - "rolled_back"
  - "recovery_required"
  - "logical transaction atomicity"
negative_constraints:
  - Do not implement safe-point restore as merge or best-effort sequential rewrite.
  - Do not claim a portable whole-worktree atomic rename.
  - Do not overwrite a concurrent third state during apply or rollback.
owner_hints: [Plans/FileSafe.md]
```

### F2-202 - Restart Reconciliation And Truthful Restore Outcomes

```yaml
plan_unit_id: F2-202
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Before ordinary dispatch or janitor cleanup, FileSafe reconciles nonterminal restore journals:
  exact target equality finalizes restored_clean, exact rollback equality finalizes restore_failed,
  expected-before/target-only path state may resume idempotently, and every third, corrupt, missing,
  or unavailable state becomes restore_recovery_required with the mutation fence retained.
  restore_refused is pre-mutation only, restore_skipped requires preflight equality and zero path
  mutations, and exact safe-point or Chat-revert operations never emit restored_with_conflicts.
gui_related: false
gui_classification_reason: This unit defines backend crash convergence and outcome-producer truth.
depends_on: [F2-201]
unblocks: []
acceptance_criteria:
  - Kill after every operation boundary converges to proven target, proven rollback, or fenced recovery-required.
  - restore_refused leaves the admission state unchanged and occurs before target mutation.
  - restore_skipped performs zero target mutations.
  - restore_failed is emitted only when final state equals the recorded admission manifest.
  - Missing and corrupt snapshots remain distinct; neither is flattened into restore_failed.
  - Compatibility filesafe.snapshot_restore remains a wrapper over the Contracts-owned safe_point.restored family.
validation_surfaces:
  - RSP-ATOMIC-001
  - RSP-ATOMIC-002
  - RSP-ATOMIC-003
  - RSP-EQUAL-001
  - RSP-INTEGRITY-001
  - RSP-INTEGRITY-002
  - RSP-INTEGRITY-003
risk_class: restore_outcome_or_restart_drift
reasoning_tier: high
context_scope: filesafe_restore_restart_and_truthful_outcomes
implementation_surfaces: [Plans/FileSafe.md, Plans/Contracts_V0.md, Plans/storage-plan.md]
node_compile_hint: {mode: filesafe_restore_restart_reconciliation, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Case L findings L-006 and L-024
  - Case L approved decision PD-RSP-04
preserved_exact_tokens:
  - "restored_clean"
  - "restored_with_conflicts"
  - "restore_failed"
  - "restore_skipped"
  - "restore_refused"
  - "restore_recovery_required"
  - "snapshot_missing"
  - "snapshot_corrupt"
negative_constraints:
  - Do not report original state preserved unless rollback equality is proven.
  - Do not emit restored_clean without target equality.
  - Do not emit restored_with_conflicts from exact safe-point or Chat-revert restore.
owner_hints: [Plans/FileSafe.md]
```

### F2-203 - Recovery Hold Trigger And Cleanup Exclusion

```yaml
plan_unit_id: F2-203
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Before restore_safe_point_then_retry becomes the only legal action, FileSafe requires durable
  publication of the blocked episode, canonical safe-point refs, snapshot/blob refs, and blocked
  recovery hold as one storage-defined unit. Active attempts, unresolved restore-required blocks,
  nonterminal restore transactions, preserved runs, and legal holds protect every recovery
  dependency. FileSafe requests release only after resolved, superseded_with_verified_successor,
  or explicit abandoned_by_user and never owns a competing TTL, janitor, compaction, or legal-hold
  policy.
gui_related: false
gui_classification_reason: This unit defines backend recovery-anchor trigger and cleanup exclusion.
depends_on: [F2-077, F2-186, F2-187, F2-189, F2-200]
unblocks: [F2-201]
acceptance_criteria:
  - An unresolved blocked episode cannot be published without durable refs protecting its safe-point record, manifest, blobs, and worktree.
  - A blocked episode older than the storage retention window survives cleanup while any hold remains.
  - Final verified hold release permits only later storage-owned cleanup under the approved retention policy.
  - Missing/corrupt legacy snapshot material produces recovery-unavailable, preserves local work, and does not falsely resolve the episode.
  - Age, process exit, archival, worktree unbinding, and ordinary completion do not release the last legal recovery path.
validation_surfaces:
  - RSP-RETENTION-001
  - RSP-RETENTION-002
  - RSP-RETENTION-003
  - ANCHOR-005-atomic-publish
risk_class: cleanup_deletes_only_legal_recovery_path
reasoning_tier: high
context_scope: filesafe_recovery_hold_trigger
implementation_surfaces: [Plans/FileSafe.md, Plans/storage-plan.md, Plans/Contracts_V0.md]
node_compile_hint: {mode: filesafe_recovery_hold_trigger, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Case L finding L-010
  - Case L approved decision PD-RSP-06
  - Case L approved decisions PD-L010-01 through PD-L010-03
preserved_exact_tokens:
  - "restore_safe_point_then_retry"
  - "resolved"
  - "superseded_with_verified_successor"
  - "abandoned_by_user"
  - "recovery_unavailable"
negative_constraints:
  - Do not let FileSafe invent retention numbers, legal-hold authority, or compaction policy.
  - Do not release the last recovery anchor merely because the run aged, exited, archived, or lost snapshot material.
owner_hints: [Plans/FileSafe.md]
```

### F2-204 - Chat Revert FileSafe Transaction Parity

```yaml
plan_unit_id: F2-204
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Whole-turn Chat revert keeps the existing exact-replace manifest/journal/CAS/equality/rollback/restart/remote-custody/recovery-hold
  protocol for Project and application turns. It uses the turn's recorded canonical absolute identities plus
  original Host/Environment/root scope, never current cwd or a guessed main root, and does not partly restore
  a multi-file turn or rewind conversation. Conversion creates a destination mapping/fresh authority under
  F2-213; an old outside-root mutation never becomes a destination Project restore target.
gui_related: false
gui_classification_reason: This unit defines backend FileSafe mechanics consumed by a Chat command.
depends_on:
- F2-200
- F2-201
- F2-202
- F2-203
- F2-213
unblocks: []
acceptance_criteria:
- A multi-file turn is restored as one complete manifest scope or rolled back/recovery-required as one transaction.
- Failure or kill after file N of M cannot report partial success.
- Recorded canonical absolute identities are used; current working_directory cannot retarget the restore.
- No eligible mutating turn creates no FileSafe transaction and changes no file, worktree, queue, or transcript.
- Chat revert never emits restored_with_conflicts and never changes conversation history.
validation_surfaces:
- RSP-CHAT-001
- RSP-ATOMIC-001
- RSP-ATOMIC-002
- RSP-ATOMIC-003
risk_class: chat_revert_partial_or_weaker_restore
reasoning_tier: high
context_scope: filesafe_chat_revert_transaction_parity
implementation_surfaces:
- Plans/FileSafe.md
- Plans/assistant-chat-design.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
node_compile_hint:
  mode: filesafe_chat_revert_parity
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Case L finding L-006
- Case L approved decision PD-RSP-09
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/N25
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- cmd.chat.revert
- no_eligible_mutating_turn
- whole-turn mutation manifest
- working_directory
negative_constraints:
- Do not make Chat revert a conversation rewind, merge, or partial per-file success path.
- Do not let FileSafe select the assistant turn or own conversation restore-point lifecycle.
owner_hints:
- Plans/FileSafe.md
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime FileSafe rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-e8baa3796f5c29cdb66f46eb`: `RedactionSettlement` fields are `settlement_id`, `source_ref`, `redaction_profile_id`, `decision`, `redacted_artifact_ref?`, `blocked_reason_code?`, and `created_at_utc`. `ObservabilityEnvelope` fields are `envelope_id`, `trace_id`, `event_refs[]`, `sampling_policy_id`, `quota_class`, `redaction_settlement_id`, and `created_at_utc`. `TracePersistencePolicy` fields are `policy_id`, `sample_rate`, `max_bytes_per_trace`, `retention_days`, `redaction_required`, and `export_allowed`.

### Trace persistence limits and sampling rule (2026-11-25)

This completes `sfk-e8baa3796f5c29cdb66f46eb` for the "bounded per-run log quotas" and "log sampling levels" of F2-197. For standard disk-bound logs and traces, the write path runs (1) sensitivity classification, (2) `RedactionSettlement` (F2-195), (3) severity and sampling filter, (4) quota check, and (5) write. When a step drops an event, the later steps skip it. Disk bytes are counted after redaction, as the serialized record written.

**F2-196 local raw debug capture.** After sensitivity classification, FileSafe may write raw payloads covered by F2-196 to a separate local capture only with explicit user opt-in and an unexpired capture. FileSafe encrypts the payload before writing it and applies the capture's expiry to local retention. This write path is outside `TracePersistencePolicy` and `ObservabilityEnvelope`. Raw capture bytes stay out of standard logs and traces, diagnostic and support bundles, and OTLP export. Any request to export the capture itself must warn the user that it contains unredacted data before export.

**`RedactionSettlement` and `ObservabilityEnvelope` fields.** Both records are closed. These tables type the 2026-07-08 field lists above; `ObservabilityEnvelope` also carries `run_id`, `quota_owner_kind` and `quota_owner_id`, which per-run quota accounting needs. `identity_id` and `non_secret_ref` use the like-named definitions in `Plans/source_control_contracts.schema.json`. All timestamps are RFC 3339 UTC strings. All fields are required unless their presence rule says otherwise.

| `RedactionSettlement` field | Type and presence rule |
| --- | --- |
| `settlement_id` | `identity_id`; identifies this exact pre-write decision |
| `source_ref` | `non_secret_ref`; opaque identity of the classified source, never a raw payload or local path |
| `redaction_profile_id` | `identity_id`; exact redaction profile applied |
| `decision` | Closed enum `clean` (content can be written as classified), `redacted` (write the redacted artifact), `blocked` (write no content; count one dropped event) |
| `redacted_artifact_ref` | `non_secret_ref`; present only for `redacted`, names only the sanitized output to be written |
| `blocked_reason_code` | Non-empty string; present only for `blocked`, carrying the redaction owner's reason code and no raw text |
| `created_at_utc` | UTC timestamp of settlement |

| `ObservabilityEnvelope` field | Type and presence rule |
| --- | --- |
| `envelope_id`, `trace_id` | `identity_id`; exact envelope and trace |
| `run_id` | Required `identity_id` or `null`. The value is the owning run id for run-owned events and `null` for terminal diagnostic logs or user-requested terminal diagnostic bundles that belong to no run (`Plans/Section15_MVP_Promoted_Features_Spec.md` SMPFS-076) |
| `quota_owner_kind` | Closed enum `run`, `terminal_session`, `diagnostic_bundle`. A non-null `run_id` requires `run`. A null `run_id` requires `terminal_session` for a session's diagnostic logs or `diagnostic_bundle` for a user-requested terminal diagnostic bundle |
| `quota_owner_id` | `identity_id`; equals `run_id` for `run`, `terminal_session_id` for `terminal_session`, and the bundle request id for `diagnostic_bundle` |
| `event_refs[]` | Non-empty ordered array of unique `non_secret_ref`; references only events covered by this settlement and admitted by filtering and quotas, never discarded content |
| `sampling_policy_id` | `identity_id`; identifies the `TracePersistencePolicy.policy_id` in force when the envelope was created |
| `quota_class` | Closed enum `provider_trace`, `stream` (WebSocket/SSE), `terminal`, `subagent`, `tool`, `mcp`, `memory`, `support_bundle`; all classes share the same per-run total |
| `redaction_settlement_id` | `identity_id`; resolves to the exact `clean` or `redacted` settlement for every event named by the envelope |
| `created_at_utc` | UTC timestamp of envelope creation |

**Quota owner.** Per-run accounting is kept per quota owner. Wherever the quota class, limits, overflow, quota marker and acceptance rules of this section say "run" or "per-run", they mean the envelope's quota owner: its run, or for a runless envelope its terminal session or diagnostic bundle request. `max_bytes_per_run` caps each quota owner. A `terminal_session` owner's quota and diagnostic summary settle when the session closes, and a `diagnostic_bundle` owner's when the bundle is written. The "run's log view" for a runless owner is that terminal tab's diagnostics (SMPFS-076).

**`TracePersistencePolicy` fields and limits.** DL-2602 confirms the defaults of 8 MiB per trace and 256 MiB per run.

| Field | Type | Allowed values | Default |
| --- | --- | --- | --- |
| `policy_id` | `identity_id` | non-empty | — |
| `sampling_level` | enum | `errors`, `standard`, `debug` | `standard` |
| `sample_rate` | number | 0.0 to 1.0 inclusive | 1.0 |
| `max_bytes_per_trace` | integer bytes | 1 MiB to 64 MiB | 8 MiB |
| `max_bytes_per_run` | integer bytes | 16 MiB to 1 GiB, and at least `max_bytes_per_trace` | 256 MiB |
| `terminal_coalesce_ms` | integer ms | 16 to 1000 | 100 |
| `retention_days` | integer days | at least 1 | the retention class `Plans/storage-plan.md` assigns to the log family; this policy references it and never overrides it |
| `redaction_required` | boolean | always `true` for standard trace persistence | `true` |
| `export_allowed` | boolean | `true` only when the user enables the optional OTLP export adapter | `false` |

**Sampling levels.** Event severities are `error`, `warn`, `info`, `debug`, `trace`. `errors` persists `error` and `warn`; `standard` adds `info`; `debug` adds `debug` and `trace`, subject to `sample_rate`. `sample_rate` applies only to `debug` and `trace` events and only at level `debug`. The sampling decision is per trace and applies uniformly to all eligible events: its `debug`/`trace` events persist when the first 8 bytes of `sha256(trace_id)`, read as an unsigned big-endian integer and divided by 2^64, are less than `sample_rate`. `error` and `warn` events, and the join events usage needs (attempt start, attempt end, and each usage record carrying `attempt_id`), are never sampled out at any level.

**Terminal diagnostic severity.** At the trace write boundary, including when writing a terminal diagnostic bundle under SMPFS-076, FileSafe maps `TerminalDiagnosticsEnvelope.severity` from the terminal record wire contract in `Plans/Section15_MVP_Promoted_Features_Spec.md`. `info` maps to `info`, `warning` to `warn`, `error` to `error`, and `critical` to `error`. After redaction, FileSafe uses the mapped trace severity for filtering, sampling and reserve eligibility. The serialized terminal record retains its source `severity` and wire shape.

**Terminal streams.** Terminal output is persisted as chunks, never per character: bytes are coalesced and a chunk is written when `terminal_coalesce_ms` has passed since the chunk opened or it reaches 64 KiB, whichever is first.

**Overflow.** Before each write, check whether its serialized redacted bytes would exceed either cap. After crossing the base limit for the trace or the run, only `error`, `warn` and usage join events can use that scope's reserve of 10% of its limit (rounded down to whole bytes). The write must fit both applicable caps, including any available reserve. The writer counts each quota-rejected event once per run even if both caps refuse it. `dropped_bytes` counts the size of those serialized redacted records. A blocked redaction contributes one `dropped_events` and zero `dropped_bytes` because it yields no safe serialized record. Filtering and sampling exclusions are outside these counts. A new run starts with fresh quotas.

**Quota marker.** The trace writer owns one bounded diagnostic summary per exact quota owner (`quota_owner_kind`, `quota_owner_id`). On the first quota refusal it sets one `quota_exceeded` marker on that summary, with `scope: trace | run`, `limit_bytes` and `trace_id` only when `scope=trace`. If both limits refuse the same write, record the run limit. The writer maintains `dropped_events` and `dropped_bytes` as monotonic, saturating unsigned 64-bit totals and publishes the final totals at run settlement. The marker and totals occupy one mutable redacted projection value, at most 1 KiB per run, accounted separately from the trace-event budget. Storage-plan §2.3.1 registration for that diagnostic value is required before durable publication. The projection is not an `EventRecord`; it never rewrites seglog or persists one event per drop. Live accounting stays with the trace writer, and overflow never pauses, fails or slows the run. The run's log view shows "Log limit reached; N events not saved" while the counts are available and shows the limit without a number if the summary cannot be verified.

**Acceptance.** (1) With defaults, fill 32 traces in one run to 8 MiB each of serialized redacted records, with zero drops. Submit a 64 KiB `warn` record to one of those traces. It writes using both reserves and leaves zero drops and no `quota_exceeded` marker. Submit a 32 KiB `info` record to the same trace that passes the severity filter and is outside the usage join set. Both caps refuse it. The run summary now contains exactly one `quota_exceeded` marker with `scope = run` and shows `dropped_events = 1` and `dropped_bytes = 32768`. Then submit a 1 MiB `error` record to the same trace. It fits the run reserve and exceeds the trace reserve. The same marker remains, the two refused records are absent from disk, and the final totals are `dropped_events = 2` and `dropped_bytes = 1081344`. All three submitted sizes are serialized redacted byte sizes. (2) The same `trace_id` and `sample_rate` give the same keep or drop decision on every run and machine. (3) At level `errors`, no `info`, `debug` or `trace` event is on disk, and every admitted usage record still joins by `attempt_id`. (4) A terminal emitting one character per millisecond for 10 s writes at most 10 s / `terminal_coalesce_ms` + 1 chunks. (5) An event whose settlement is `blocked` is never on disk and appears in the dropped count. (6) A terminal session and a user-requested diagnostic bundle outside any run both write envelopes with `run_id = null`. Session diagnostics use `quota_owner_kind = terminal_session` and the `terminal_session_id` as `quota_owner_id`. Bundle writes use `quota_owner_kind = diagnostic_bundle` and the bundle request id as `quota_owner_id`. The same caps, reserve and single marker apply independently to each owner. (7) A run-owned envelope carries a non-null `run_id`, `quota_owner_kind = run` and `quota_owner_id = run_id`. An envelope with a missing `run_id` or a mismatched quota owner fails validation. (8) At a terminal bundle write at level `errors`, `warning` and `critical` records pass the filter and are eligible to write using reserve when their bytes fit both applicable caps. Their serialized `severity` values remain `warning` and `critical`, respectively.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
## FABLE Remaining Action Plan Repair Notes (2026-07-08)

This owner note closes or dispositions non-runtime rows from `Plans/.audits/fable-20260706/fable_remaining_action_plan.jsonl` that route to this file. It is product prose/spec hygiene only: it creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

- `registry_line 133` (explicitly_deferred; source line 578; `sfk-e8baa3796f5c29cdb66f46eb`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [HIGH] L13510-13589,13664-13754 (F2-195/197): RedactionSettlement and ObservabilityEnvelope/TracePersistencePolicy proposed with zero data contract, hook point, quota, or sampling algorithm FIX: define concrete schema/limits or mark as requiring a follow-up design doc.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_END -->


## Known-37 corruption evidence and recovery-unavailable owner completion

Status: `STATICALLY_MATERIALIZED`; filesystem, recovery, and crash behavior is `NOT_EXECUTABLE_UNDER_THIS_TRANSACTION`.

For `restore_point.corrupt`, FileSafe attests immutable, non-secret evidence refs, lowercase SHA-256, referenced-material hashes and lengths, and content-scope results. Referenced material fields are exactly `context_provenance_refs | attachment_refs | citation_refs`. Evidence carries refs/hashes/lengths, never record bodies, snapshot bytes, raw local paths, credentials, or secrets. Missing record/material is not corruption. Indeterminate I/O remains unknown/quarantined.

For `safe_point.recovery_unavailable`, FileSafe owns the five exact reasons `snapshot_missing | snapshot_corrupt | snapshot_scope_unsupported | snapshot_identity_stale | snapshot_unanchored`, proves `preserved_local_work=true`, and preserves the anchor, worktree ownership, refs, fences, and holds until durable release. The event/action order is owner-issued and cannot be reconstructed by a GUI.

`cmd.runtime.locate_and_verify_recovery` accepts only a FileSafe-normalized non-secret `recovery_source_ref`, exact current episode/anchor/snapshot/reason/attempt identity, and current permission/storage access. FileSafe verifies safe-point/run/node/attempt/worktree identity, snapshot scope, manifest/content hashes, and then transfers the material into owner custody. Only a committed `applied|replayed` result with verified refs/hash/evidence and a committed receipt releases as `resolved`.

`cmd.runtime.abandon_recovery` requires durable actor-bound confirmation `abandon_recovery_and_preserve_local_work` and acknowledgement of preserved work. It releases only the recovery anchor as `abandoned_by_user`; `cleanup_performed=false`. It never aliases `abort_run`, deletes snapshots/work, detaches a worktree, or decides GoalRun terminal state. Age, exit, archive, completion, pressure, compaction, or cleanup never releases the anchor.

## Cozy Shelves Panel Reconciliation Addendum - 2026-07-27

This addendum closes FileSafe-owned gaps exposed by the Cozy Shelves left-rail concept review: it records one proposed delete-behavior decision awaiting user ratification, binds the File Manager rail panel as a blocked-episode display consumer, and dispositions two stale env-var override bullets against the P0 fail-closed security resolution. `Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html` and `Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html` remain illustrative source-lineage only: no HTML, CSS, color values, demo data, or class names from those files may enter spec or implementation. No existing PlanUnit, preserved_exact_tokens list, canonical_text, or retired bridge is edited; supersession is expressed only through the new units below. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F2-205 - Trash-First File Manager Delete Decision

```yaml
plan_unit_id: F2-205
unit_type: decision
status: accepted
ratification_note: "Ratified by Jared 2026-07-27 (dec-2026-07-27-cozy-shelves-decision-ratifications). Trash-first delete is canon; command/wiring registration for trash restore/empty follows in a later catalog wave."
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Ratified decision (2026-07-27): File Manager Delete defaults to an
  OS-trash-backed soft delete with an undo toast; Shift+Delete performs permanent deletion and
  stays behind the existing fail-closed destructive confirm; when trash placement is impossible
  (cross-filesystem move, remote/SSH root, unsupported volume) the UI says so explicitly and
  offers permanent deletion only, never a silent fallback to permanent deletion under the
  soft-delete label. This decision layers presentation policy over, and must satisfy, the
  journaled-tombstone restore contract: deletion inside a FileSafe transaction continues to use
  the transaction-owned same-directory tombstone/rollback path of sections 11.1.2a and 11.1.2b
  rather than an unjournaled unlink, and any reversibility claim (undo toast, restore affordance)
  is valid only where the restore path satisfies that contract. OS-trash custody and FileSafe
  tombstone custody are distinct: the undo toast must not present OS-trash recovery as
  FileSafe-journaled restore. Override authority is unchanged by this decision; the P0
  fail-closed security resolution (2026-07-07) remains binding.
gui_related: true
gui_classification_reason: Delete defaults, undo toast, and trash-impossible disclosure are user-visible File Manager behavior.
depends_on: [F2-188]
unblocks: []
acceptance_criteria:
  - Default Delete moves targets to OS trash and shows an undo toast; Shift+Delete is permanent behind the fail-closed confirm.
  - When trash is impossible the UI discloses why and offers permanent deletion only; no silent permanent fallback.
  - Journaled FileSafe deletions keep the same-directory tombstone/rollback path; no unjournaled unlink.
  - Reversibility claims are made only where the restore path satisfies the 11.1.2a/11.1.2b contract; OS-trash recovery is never presented as journaled restore.
  - No enforcement, allowlist, or override authority is weakened by this decision.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - RSP-ATOMIC-001
  - Future trash-first delete, undo-toast, and trash-impossible disclosure tests.
risk_class: filesafe_delete_reversibility_overclaim
reasoning_tier: high
context_scope: filesafe_trash_first_delete_decision
implementation_surfaces: [Plans/FileSafe.md, Plans/FileManager.md, future File Manager panel]
node_compile_hint: {mode: filesafe_trash_first_delete, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Cozy Shelves panel review 2026-07-27 (decision proposed, not yet user-ratified)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
  - Plans/FileSafe.md:1524
preserved_exact_tokens:
  - "tombstone"
  - "concurrent_edit_conflict"
negative_constraints:
  - Do not treat this unit as accepted canon before explicit user ratification.
  - Do not claim reversibility that the journaled-tombstone restore contract cannot honor.
  - Do not let trash-first defaults weaken the fail-closed destructive confirm or override authority.
compatibility_only_notes:
  - "Slint compatibility: undo toast and disclosure copy render as opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, precomputed color math; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
owner_boundary_notes:
  - "Plans/FileManager.md owns the Delete affordance surface; this unit owns the safety, custody, and reversibility-claim semantics."
owner_hints: [Plans/FileSafe.md, Plans/FileManager.md]
```

### F2-206 - File Manager Rail Blocked-Episode Consumption

```yaml
plan_unit_id: F2-206
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  The File Manager rail panel MAY render derived FileSafe blocked episodes with
  blocked_reason_code = filesafe_blocked in its visible scope as blocked-with-reason rows.
  Carry ordered allowed_action_ids[] as supplied by the canonical blocked projection. This extends
  the blocked-state attention-routing surface list (Dashboard, Orchestrator, chat-thread) with
  the File Manager panel as a display and consumption surface only: the Settings > Advanced
  FileSafe card remains the sole control surface per F2-121 and F2-132; the panel derives
  episodes from the canonical seglog stream or derived projections per F2-055 and F2-140, never
  a filesafe-only mirror; the panel must not invent, reorder, or filter allowed actions, must
  not offer enforcement-reducing controls, and must not leak blocked names or counts beyond what
  the episode payload discloses.
gui_related: true
gui_classification_reason: Blocked-with-reason rows in the File Manager panel are user-visible behavior.
depends_on: [F2-055, F2-121]
unblocks: []
acceptance_criteria:
  - Derived FileSafe episodes render with blocked_reason_code = filesafe_blocked and carry ordered allowed_action_ids[] as supplied by the canonical blocked projection.
  - The panel is display-only; enforcement-state controls remain in the Settings FileSafe card.
  - Episode data comes from the canonical stream or derived projections, never a filesafe-only mirror.
  - The panel discloses nothing beyond the episode payload; no leaked blocked names or counts.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future File Manager blocked-episode rendering and no-leak tests.
risk_class: filesafe_blocked_surface_drift
reasoning_tier: standard
context_scope: filesafe_rail_blocked_episode_consumption
implementation_surfaces: [Plans/FileSafe.md, Plans/FileManager.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: filesafe_rail_blocked_consumption, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - user decision 2026-07-27 (Cozy Shelves panel review; implementation base = c2 concept files patched in place)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
preserved_exact_tokens:
  - "filesafe.blocked"
  - "filesafe.path_denied"
  - "blocked_reason_code"
  - "allowed_action_ids[]"
negative_constraints:
  - Do not make the rail panel an enforcement or configuration surface for FileSafe.
  - Do not invent, reorder, or filter allowed actions outside the canonical payload ordering.
compatibility_only_notes:
  - "Slint compatibility: blocked rows render as opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, precomputed color math; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
  - "filesafe.blocked is retired source wording for the derived filesafe_blocked episode, while filesafe.path_denied is a registered source event family."
owner_boundary_notes:
  - "Plans/FinalGUISpec.md owns rail placement and the shared expander/blocked presentation chrome; this unit owns which FileSafe episodes the panel may consume and under what fidelity constraints."
owner_hints: [Plans/FileSafe.md, Plans/FileManager.md, Plans/FinalGUISpec.md]
```

### F2-207 - Env-Var Override Mitigation Bullets Stale Disposition

```yaml
plan_unit_id: F2-207
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: The two preserved mitigation bullets reading Allow override via environment variable remain
  retired source-lineage under the P0 resolution. PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is only a request signal.
  Operator overrides require auth realm/operator/reason/scope/expiry plus exact Project/run/worktree binding
  or the explicit application thread/run/Computer/recorded-root union in F2-213, with the historical security event/receipt contract and exact payloads for Project overrides,
  and a durable scope-bound owner receipt for application overrides. App filesafe.* EventRecords have no
  registered edition and remain missing_event_registration/non-emitting until separate Event Authority
  admission and complete owner adoption. Missing durable receipt custody fails closed. A verified PS-147 build-grant action uses its separate exact grant/ownership evidence, never an
  environment-variable override. Historical override payloads remain immutable.
gui_related: false
gui_classification_reason: This unit dispositions stale mitigation prose; it defines no visible behavior.
depends_on:
- F2-213
- PS-147
unblocks: []
acceptance_criteria:
- The two env-var override bullets are read as retired/noncanonical lineage; the P0 fail-closed resolution
  remains the live canon.
- No implementation treats an environment variable as sufficient override authority.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by
  this PlanUnit.
validation_surfaces:
- scripts/pm-plan-index.py
- scripts/pm-plans-verify.py
risk_class: filesafe_fail_open_regression
reasoning_tier: standard
context_scope: filesafe_stale_override_disposition
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: filesafe_stale_override_disposition
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/FileSafe.md:1995
- Plans/FileSafe.md:2610
- Plans/FileSafe.md P0 fail-closed security resolution (2026-07-07), lines 102-116
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Isnt orchestrator
  going to need a lot of permissions to fully build an entire platform from plans that the planning wizard
  makes? Its hands off from the human in that process so I would think so."'
preserved_exact_tokens:
- PUPPET_MASTER_ALLOW_DESTRUCTIVE
negative_constraints:
- Do not edit the preserved section 12.2 or 15.10 prose; supersession lives in this unit.
- Do not cite the retired bullets as behavior authority in new spec or implementation text.
compatibility_only_notes: []
owner_boundary_notes: []
owner_hints:
- Plans/FileSafe.md
stale_retired_dispositions:
- '2026-11-03 N6/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The mitigation bullets reading "Allow override via environment variable" in section
  12.2 False Positives (Plans/FileSafe.md:1995) and section 15.10 Potential Issues, Issue 1 (Plans/FileSafe.md:2610)
  are stale source-lineage superseded by the P0 fail-closed security resolution (2026-07-07): PUPPET_MASTER_ALLOW_DESTRUCTIVE=1
  is a request signal only and is never sufficient authority by itself; a destructive override requires an
  authenticated operator grant with auth realm, operator identity, reason, scope, duration/expiry, project/run/worktree
  binding, and an emitted security event and receipt. Per the P0 section''s fencing requirement, those two
  bullets must be read as retired/noncanonical and are not implementation guidance. This successor unit records
  the disposition without editing preserved prose.'
```

## Shared runtime immutable-dispatch binding (2026-08-13)

For mutation-capable provider work, FileSafe evaluates the exact mutation evidence
derived from the same immutable finalized provider-request bytes, attachment
manifest bytes/hash/ref, route, effective account, Host/Environment, operation,
attempt, run/node lineage, existing Packet Admission decision, host-local
resource admission, and
generation set consumed by `ProviderDispatchAdmissionService`. The provider
receipt stores refs to existing FileSafe receipts; this addendum creates no
`FileSafeGuardReceipt`, packet receipt, immutable-intent family, or peer FileSafe
authority.

FileSafe and dispatch admission remain independent and compose by intersection.
FileSafe approval cannot issue a provider permit, and a permit cannot authorize a
path or mutation. Any post-gate byte, attachment, route, account, target, policy,
permission, topology, or mutation-evidence change invalidates the dispatch receipt
and requires FileSafe reevaluation wherever the mutation evidence changed. Raw
file contents, raw provider request bytes, secrets, credentials, and protected
`AuthBrowserSession` material are never copied into shared-runtime records.

### F2-208 - Provider Dispatch Independent FileSafe Co-Binding

```yaml
plan_unit_id: F2-208
unit_type: security_contract
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: >-
  Mutation-capable provider dispatch is independently co-bound to existing
  FileSafe receipt refs over the exact finalized mutation evidence; dispatch
  admission cannot replace FileSafe, FileSafe cannot issue a permit, and any
  relevant post-gate change invalidates the dispatch evidence before network send.
gui_related: false
depends_on: [F2-199, CV-325, PS-134, SIR-009]
unblocks: []
acceptance_criteria:
  - Mutation-capable ProviderDispatchAdmissionReceipt values carry at least one existing FileSafe receipt ref.
  - FileSafe receipts and the dispatch receipt bind the same finalized request hash and exact mutation-affecting identities by reference.
  - Any relevant byte, attachment, route, account, target, policy, permission, topology, or mutation-evidence change invalidates prior dispatch evidence.
  - The structured attachment manifest has an exact hash and artifact ref and is never embedded as raw attachment bytes.
  - No new FileSafe receipt family or shared replacement for FileSafe authority is introduced.
validation_surfaces:
  - future immutable-byte/FileSafe co-binding fixtures
  - future post-gate mutation and no-bypass negative fixtures
risk_class: filesafe_provider_dispatch_bypass
reasoning_tier: high
context_scope: provider_dispatch_filesafe_cobinding
implementation_surfaces: [Plans/FileSafe.md, Plans/shared_runtime_contracts.schema.json]
node_compile_hint: {mode: provider_dispatch_filesafe_cobinding, create_worknodes: false, create_nodeseeds: false}
negative_constraints:
  - Do not mint FileSafeGuardReceipt, PacketAdmissionReceipt, or ImmutableDispatchIntent.
  - Do not embed raw bytes, paths, secrets, or file contents in shared-runtime records.
owner_hints: [Plans/FileSafe.md]
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/03_PROVIDER_CONTEXT_TOOLS_RECOVERY_AND_COMPACTION.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/07_SERVER_WSL_CONTAINER_RESOURCE_AND_SECURITY.md
  - 'Plans/runtime_integration_disposition.json#items[PRM-012]'
```

### F2-209 - Protected Auth Browser File And Artifact Denial

```yaml
plan_unit_id: F2-209
unit_type: security_constraint
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Protected AuthBrowserSession cannot be the source or target of save, export, storage/profile copy, screenshot, recording, artifact, attachment, Chat ingestion, DOM/PageRepresentation, console, network, download/upload automation, clipboard automation, or filesystem mutation. FileSafe rejects protected_auth before path or mutation evaluation and records only redacted denial/lifecycle evidence.
gui_related: false
depends_on: [F2-208, SMPFS-143]
unblocks: []
acceptance_criteria:
  - Every filesystem, attachment, artifact, capture, storage/profile, and Chat path requires an ordinary browser subject.
  - Protected-session rejection occurs before target/path expansion and leaks no URL, title, content, selector, credential, or local path.
  - A permission, approval, lease, provider receipt, or ordinary-browser grant cannot override this structural denial.
validation_surfaces: [protected AuthBrowser FileSafe negative fixtures]
risk_class: protected_auth_browser_filesystem_escape
reasoning_tier: high
context_scope: protected_authbrowser_filesafe
implementation_surfaces: [Plans/FileSafe.md, Plans/protected_auth_browser_contracts.schema.json]
node_compile_hint: {mode: protected_authbrowser_filesafe_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md
negative_constraints: [Do not let any ordinary approval override protected_auth denial., Do not evaluate or disclose protected paths/content.]
```

## Working Notebook Capture Redaction Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. FileSafe sensitivity checks gate Working Notebook capture exactly like every other persistence path: source access, secret redaction, and artifact sensitivity are checked before note capture/ingestion and again on later retrieval. Secrets, credential material, and protected browser contents are excluded from note bodies; large raw material (logs, diffs, recordings, DOM, document bodies) is linked as identity-native artifact references under the runtime-artifact owner instead of being embedded, and a revoked or expired artifact is not rehydrated through a note. Import and preview paths treat imported note content as lower-trust data under source restrictions.

```yaml
plan_unit_id: F2-210
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: FileSafe sensitivity and secret redaction run before Working Notebook capture/ingestion and on later retrieval. Secrets and protected browser content are excluded from note bodies; large raw material is linked as artifact references rather than embedded; revoked or expired artifacts are not rehydrated through notes; and imported note content stays lower-trust data under source restrictions.
gui_related: false
gui_classification_reason: Redaction gates are security behavior, not GUI work.
depends_on: [F2-209, WN-006]
unblocks: []
acceptance_criteria:
  - Secrets/protected browser contents never persist in note bodies or envelopes.
  - A revoked artifact is not rehydrated through a note.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: secret_persistence
reasoning_tier: high
context_scope: filesafe_security
implementation_surfaces: [Plans/FileSafe.md, Plans/Working_Notebook.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: security_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-T03
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A12
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A46
preserved_exact_tokens: ["secret scrubbing", "artifact references", "lower-trust data"]
negative_constraints:
  - Do not embed raw logs, DOM, documents, recordings, or diffs in note bodies.
  - Do not rehydrate revoked artifacts through notes.
owner_hints: [Plans/FileSafe.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Working_Notebook.md, ContractName:Plans/Runtime_Artifacts_Panel.md

## Jujutsu D5 Owner Requirements (2026-09-11)

These accepted requirements consume the native owner in `Plans/Jujutsu_Integration.md` and the shared Source Control boundary; planning acceptance is not runtime or readiness evidence.

### F2-211 - Native History Mutation And Inspection Safety Consumers

```yaml
plan_unit_id: F2-211
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: All accepted Jujutsu history and workspace operations consume existing FileSafe path/Host identity,
  protected metadata, mutation lease, recoverable pre-write state, currentness and authorization boundaries. Native
  operation semantics stay Jujutsu-owned; FileSafe safe-point exact replacement stays its existing distinct restore
  contract. A browse or preview grant cannot authorize apply, repair, maintenance, transport or operation reversal.
gui_related: false
gui_classification_reason: Defines safety, persistence, or verification behavior rather than visual presentation.
depends_on:
- F2-209
- JJI-008
unblocks: []
acceptance_criteria:
- Revalidate exact repository/workspace/Host identity, operation heads and expected revision at effect admission;
  stale previews, ambiguous identities, unavailable recovery material or failed safe-point persistence fail closed
  before modifying the target.
- Group undo proves the actual applied members and recovery target, including partial failure, rather than promising
  atomic native batch undo. Redo invalidation and reverse-selected-operation effects are checked against current
  native state; unsupported root/merge targets are rejected under exact-version qualification, overlapping later
  work exposes conflicts, and neither action aliases exact whole-state restore.
- 'Rewrite preview creation is separately admitted effectful work: native preview can write objects or permit external
  effects and is not a read-only dry run or backup alignment mechanism. Confine creation to explicitly managed isolated
  material with authorized effect scope, lifecycle and cleanup; later apply obtains a fresh authorization/currentness
  decision and cannot publish an unpublished preview implicitly.'
- Read-only or earlier-state browsing does not write original working-copy or native metadata through snapshot,
  migration, reconciliation or index rebuild. Adoption/repair is explicit and cannot silently rewrite stable workspace
  identity; hide/unhide cannot remove data or grant write authority.
- Explicit history maintenance preserves retained-history and backup closure/GC fencing, discloses recovery loss
  and follows destructive authorization. Growth diagnosis never starts automatic pruning.
- Guided convergence, duplicate, merge, absorption, back-out, structured hunk selection and drag/keyboard history
  edits use the same native effect admission; preview/selection alone does not bypass protected repository metadata
  or authorize unbounded mutation.
validation_surfaces:
- future focused F2-211 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_filesafe
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d001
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
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d031
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d043
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/FileSafe.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

### F2-212 - Operation Diagnostic And Completion Boundaries

```yaml
plan_unit_id: F2-212
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: Operation diagnostic export, technical command views and structured descriptions consume existing
  redacted receipts and FileSafe sensitivity policy. Explicit export scopes only permitted diagnostics and never
  exposes protected authentication, secret bytes, credential-bearing arguments, unsafe configuration or private
  content by treating raw native output as safe. Backup history-index rebuild and missing-data completion retain
  separate isolated verification and current authorization boundaries.
gui_related: false
gui_classification_reason: Defines safety, persistence, or verification behavior rather than visual presentation.
depends_on:
- F2-209
- BRS-021
- BRS-022
unblocks: []
acceptance_criteria:
- Apply sanitization before durable storage, indexing, display, copy or export. Free-text descriptions, user marker
  text and command arguments remain untrusted data; receipt refs cannot rehydrate excluded secrets or protected
  browser content.
- Diagnostic export requires explicit scope and authorized destination; command-log inspection or diagnostic export
  never executes commands or adds transport authorization.
- BRS-021 rebuild cannot write to the original active repository. BRS-022 completion validates destination/path/Host
  and current source/remote identity, permits no automatic restored-secret or remote reuse and never treats fetch
  success as verified closure.
validation_surfaces:
- future focused F2-212 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_filesafe
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d002
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d006
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d034
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d035
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d037
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d038
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/FileSafe.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-043, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Source_Control_System.md


## Restore-point created consumer boundary

`restore_point.created` creation, native completion custody and supported historical completion reads are owned by Assistant Chat ACD-465 and Storage SP-281. FileSafe is not its producer or consumer and receives no new projector/checkpoint identity. The optional `safe_point_id` remains lineage only: creation, commit reconciliation and replay do not restore files, acquire a FileSafe restore transaction or turn the affected conversation-record custody fence into a project-wide filesystem/runtime fence. FileSafe's separate corruption-evidence and runtime safe-point contracts remain owner-defined.

ContractRef: ContractName:Plans/assistant-chat-design.md#restore-point-created-native-and-historical-consumers, ContractName:Plans/storage-plan.md#restore-point-created-consumer-checkpoint-contract, DecisionID:DL-045

### F2-213 - Layered Guard Policy And Application Working-Root Safety

```yaml
plan_unit_id: F2-213
unit_type: requirement
status: accepted
owner_doc: Plans/FileSafe.md
canonical_text: 'One Settings resolver supplies the existing FileSafe switch and declared guard policy for
  exact Everywhere/Computer/Project/chat/run context; computer-specific paths/patterns have their Computer
  home and execution Host/Environment. Computer own On defeats Project Off under the declared safety order.
  GuiConfig.filesafe and puppet-master.yaml are effective run/compatibility views, not another live writer.
  Approved command identities remain exact normalized whole segments. Path-independent approved commands may
  have Everywhere home with declared Project additions; host/path-dependent entries are Computer/Project only,
  and agent-mode skips create no durable entry. Bundled sensitive protection and additive Computer plus Project
  patterns compose without removing required exclusions. Old two-file loader/config-save examples are compatibility
  illustrations, not authority to omit the Computer layer or persist a second store.


  FileSafe''s root is the actual admitted work context. Project work keeps its real Project/worktree roots;
  app chat/Goal/Crew/Assistant Plan/scheduled work has project_id=null and real thread/run/Computer/Host/Environment
  plus chat-folder/granted-root identity. PUPPET_MASTER_ALLOWED_FILES derives from the finalized task/context
  within those roots for planless work, never invented plan metadata. Resolve relative paths against explicit
  working_directory, canonicalize real paths and nearest existing parents for creates, share case-sensitive
  detection/cache per actual Host/root, fail closed on missing roots/empty authoritative scope and recheck
  TOCTOU before effect. The FileSafe-on home-read exception in PS-145 is read-only; Project folders, PM private
  data, secrets/sign-in roots, browser profiles, mail and password stores remain excluded. No hidden Desktop/Downloads
  scan or cleaning of home/broad mounts follows.


  Every mutation uses the same complete mutation-session inputs, scope-aware pre-write safe point, optimistic
  currentness and exact restore journal/equality protocol. Record immutable canonical absolute file identity,
  root, Host/Environment, source scope and permission snapshot; restoration never reinterprets through current
  cwd, visible Project or guessed main root. Root, integrity, storage-writer and recovery holds remain independent
  of permission approval. The application DestructiveOverrideScope is a discriminated union requiring null
  project_id, thread/run, owning Computer/Host/Environment and exact recorded roots/paths; the original Project
  variant still requires its real Project and applicable run/worktree. Both require authenticated operator/reason/expiry.
  The original Project variant retains its historical security event/receipt contract and exact payloads;
  the application variant requires a durable scope-bound owner override receipt. Every filesafe.* family is registered for application_or_project with an application payload version
  selected by CV-366 (DL-2301 through DL-2307), so app emission uses the registered application edition
  and a missing-registration refusal applies only when that exact current registration is absent.
  Registration supplies no producer adoption: each surface still requires its own owner adoption before
  it emits. Missing durable receipt custody blocks the override before effect. PUPPET_MASTER_ALLOW_DESTRUCTIVE=1 is only a request signal and is never sufficient
  authority.


  With guards active, destructive command patterns remain active, including the embedded degraded baseline. Structured Y1 force-with-lease
  and PS-147 verified grant-created-resource actions may satisfy the exact authenticated exception after every
  guard; regex matching alone cannot deny all approved Y1 actions or authorize a broader shell segment. It
  never turns --force, broad prune, an unowned object, a lost lease, missing safe-point material or a protected
  target into an allow. A build grant cannot disable FileSafe. Accepted No guards suspends the destructive-command, sensitive-file and write-root guards for that YOLO run. Jail, pre-write safe points, scans, actual-diff reconciliation, receipts, logs and independent permissions still apply.


  N25 conversion issues destination roots/permission/override evidence and re-derives allowed files after
  copy/check/cutover. Original sessions, grants and absolute identities stay historical; outside/unpicked
  file mutations remain listed and do not become Project restore targets. The same recovery hold, scope quotas,
  remote custody, backup/retention and atomic rollback apply. An app source hold is not cleared by conversion
  or Undo, and retained canonical permission/Goal/Plan/Crew/schedule evidence outlives the chat Undo window
  under its owner policy. No new FileSafe switch, event authority or restore engine is introduced.


  ACD-508/510 app root admission retains normalized identity, symlink/reparse and nearest-existing-parent checks before
  reads, mutations or restoration; listed FileSafe-on home reads are never a write grant. Actual Project writes
  use their authorized chat/conversion or a separately admitted real FileSafe/attachment owner target, never
  an outside-chat raw write or an external-directory yes. Clean workspace requires one exact admitted directory
  and refuses home, broad mounts and escapes. Pure conversation/internal planning may have no admitted root
  and null cwd; that state never launches a process, creates a probe or widens the allowed-file set. CV-365/366
  and SP-353 select fresh destination permission/source evidence; source safe points, destructive overrides,
  approvals and grants remain historical. N27 Resume/Cancel/requested Undo uses the same exact conversion
  preview/admission, retains Keep both and unsaved-file guards, and cannot clear source/destination holds
  or delete changed work, remote repositories/branches or backups. Goal/Plan/Crew/schedule and canonical permission
  evidence retain independent owner holds after the seven-day/new-work chat Undo limit.'
gui_related: false
gui_classification_reason: Defines permission, scope, admission and recovery policy consumed by UI owners.
depends_on:
- PS-144
- PS-145
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- Planless app writes within actual roots create the same pre-write evidence and restore exactly by recorded
  identity.
- Guarded runs refuse read-only roots, symlink escapes, excluded paths, empty allowed scope and missing baselines.
  Accepted No guards still refuses jail escapes and missing recovery material.
- With guards active, Y1 exact authorized branch/lease can pass while other force/prune/delete commands retain blocks or exact
  grant requirements.
- Layer edits persist only at the sole admitted writer; case cache never aliases equal paths on different
  Hosts.
- Conversion/Undo never transplants overrides or clears root/integrity/recovery holds.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plan-index.py
risk_class: authority_scope_and_target_drift
reasoning_tier: high
context_scope: project_refresh_permissions_and_automation
implementation_surfaces:
- Plans/FileSafe.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards S3/S7/S16; N6/N24/N25; Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs
  to absolutely be able to git push and publish."'
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards approval envelope
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "I approve the outstanding
  questions with their recommended settings."'
- 'source_ref:chat:lane-D-phase-1-instruction; Jared: "The other risky actions still ask, unless they fall
  inside an approved build grant over things the build itself created."'
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-D03
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-D01
- source_ref:projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-D01
preserved_exact_tokens:
- GuiConfig.filesafe
- puppet-master.yaml
- PUPPET_MASTER_ALLOWED_FILES
- DestructiveOverrideScope
- PUPPET_MASTER_ALLOW_DESTRUCTIVE=1
- force-with-lease
- project_id=null
- N25
- Keep both
negative_constraints:
- No environment-variable-only override, empty-scope fail-open or prefix/substring command allow.
- No second FileSafe switch, config writer, safe-point owner or restoration algorithm.
- Acceptance of this specification creates no native handler, active EventRecord producer, WorkNode, NodeSeed,
  executable queue, production build task, readiness certification or governance seal.
owner_hints:
- Plans/FileSafe.md
```

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/storage-plan.md#SP-353
