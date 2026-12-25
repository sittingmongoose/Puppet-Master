# GUI Testing Tools & Framework Options -- Implementation Plan


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.

## Plan Document Status

**This is a PLAN DOCUMENT ONLY** -- No code changes have been made. This document describes:

- Extending the interviewer flow to discover and offer GUI/testing tools (existing and custom)
- Supporting headless GUI testing and full debug logs for non-web projects
- Integrating chosen tools into test strategy and execution plans so agents perform deeper, framework-appropriate testing

Implementation must follow the **DRY Method** (AGENTS.md): reuse-first, single source of truth for tool/framework data, tagging of reusable items. **Rollout:** All items in this plan (including Doctor platform versions, MCP Doctor check, and catalog version) are in scope for a single implementation; no phased rollout.

## Rewrite alignment (2026-02-21)
This plan remains authoritative for *what* tool discovery/testing support must exist, but implementation should align with `Plans/rewrite-tie-in-memo.md`:

- tool discovery, permissions, and validation live in the **central tool registry + policy engine** (not per-provider special cases)
- tool execution results normalize into the **unified event model** and store through seglog -> projections (redb/Tantivy)
- tool latency and errors from the unified event model feed analytics scan jobs and dashboard rollups
  - Amended 2026-10-31 (DL-270): tool latency and errors update redb rollups at event time (SP-341, UF-108); dashboards and widgets read those rollups and never scan raw events. Deeper analysis reads the Parquet archive through on-demand, read-only DuckDB.
- UI wiring details should be re-expressed in Slint (not Iced) without changing feature semantics
- auth policy remains subscription-first, with Gemini API key as the explicit `key-exception` where the selected provider entry supports it; stale-canon one-provider `mixed-account` Gemini wording and Gemini CLI (`gemini_cli`) active-provider wording are retired in favor of Gemini Direct (`gemini`, key-only/API-key-backed) plus Antigravity CLI as the active Google-owned CLI-runtime route, with requested/effective auth/account identity kept consistent with the shared provider runtime
- for this task, deliverables remain **Plans-folder documentation updates for the Slint rebuild**; no legacy Iced runtime wiring is required

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD

### Route, view-state, and automation-default alignment
Tooling summaries must not let shell view commands become target identity owners. `cmd.source_control.switch_subview` is a `/view-state` command for Source Control subview selection; repo, worktree, and `/worktree/compare` target identity stays in the route/open contract and its runtime object envelope. Stored `resume_url` fields in storage-plan and storage-plan.md remain valid resumability hints, but last-opened-view convenience state inside `project_state:v1:{project_id}`, project_state, and project_id must not become operational truth.

Open-resolution and route focus are GUI consumer behavior. `Project_Output_Artifacts`, `Project_Output_Artifacts.md`, Plans/Section15_MVP_Promoted_Features_Spec.md, /Section15_MVP_Promoted_Features_Spec.md, Plans/Tools.md, /Tools.md, Plans/newtools.md, /newtools.md, Plans/Orchestrator_Page.md, /Orchestrator_Page.md, and `/action` references remain adjacent owner or consumer docs; newtools summarizes only that concern-specific records, GUI open affordances, and `/open-resolution` focus must resolve through the shared object/surface route rather than through local tool prose.

Automation defaults are automation-first. `regular`, `visual_mode`, `visual_mode = auto`, Run_Modes, Run_Modes.md, optional HITL, and manual confirmations must map into one coherent mode policy where local visual runs are allowed but do not defeat the automation-first posture or `/HTE-by-default` migration rule. Surface rows should prefer one strong primary line, compact status chips, `/icons`, expandable `/detail`, deep-link pivots, canonical `/surface` target identity, and secondary `/sub-selection` focus rather than overloading the primary command.
## DRY Method Compliance

**CRITICAL:** All code in this plan MUST follow DRY principles.
ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7

### DRY Requirements

1. **Platform Data -- ALWAYS use platform_specs:**
   - ❌ **NEVER** hardcode platform CLI commands, binary names, models, auth, or capabilities
   - ✅ **ALWAYS** use `platform_specs::` functions (e.g., `platform_specs::cli_binary_names()`, `platform_specs::supports_effort()`)
   ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7

2. **Subagent Names -- ALWAYS use subagent_registry:**
   - ❌ **NEVER** hardcode subagent names in match statements or mappings
   - ✅ **ALWAYS** use `subagent_registry::` functions (e.g., `subagent_registry::is_valid_subagent_name()`)
   - ✅ **ALWAYS** reference `DRY:DATA:subagent_registry` from orchestrator plan as the single source of truth
   ContractRef: Primitive:DRYRules, ContractName:Plans/orchestrator-subagent-integration.md

3. **Tool/Framework Data -- Single Source of Truth:**
   - ✅ **ALWAYS** use `DRY:DATA:gui_tool_catalog` as the single source of truth for tool/framework data
   - ❌ **NEVER** hardcode tool names, installation paths, or framework-specific behavior
   ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7

4. **Tag All Reusable Items:**
   - ✅ Tag reusable functions: `// DRY:FN:<name> -- Description`
   - ✅ Tag reusable data structures: `// DRY:DATA:<name> -- Description`
   - ✅ Tag reusable widgets: `// DRY:WIDGET:<name> -- Description`
   - ✅ Tag reusable helpers: `// DRY:HELPER:<name> -- Description`

5. **Widget Reuse:**
   - ✅ **ALWAYS** check `docs/gui-widget-catalog.md` before creating new UI
   - ✅ **ALWAYS** use existing widgets from `src/widgets/`
   - ✅ If bespoke UI is required, add `// UI-DRY-EXCEPTION: <reason>`

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Relationship to Other Plans](#2-relationship-to-other-plans)
3. [Problem Statement](#3-problem-statement)
4. [Goals](#4-goals)
5. [Design Overview](#5-design-overview)
6. [Framework & Tool Discovery (DRY)](#6-framework--tool-discovery-dry)
7. [Interviewer Flow Changes](#7-interviewer-flow-changes)
8. [MCP Support and GUI Settings](#8-mcp-support-and-gui-settings) (8.1 GUI, 8.2 per-platform + discovery table, 8.3 provider transport/auth taxonomy)
9. [Custom Headless GUI Tool](#9-custom-headless-gui-tool)
10. [Integration with Test Strategy & Plans](#10-integration-with-test-strategy--plans)
11. [Implementation Checklist](#11-implementation-checklist)
12. [Gaps, Risks, and DRY Notes](#12-gaps-risks-and-dry-notes)
13. [Evidence-in-Chat Contract and Flow](#13-evidence-in-chat-contract-and-flow-research-evidence-media-chat)
14. [Live Visualization Execution Architecture](#14-live-visualization-execution-architecture-research-live-visualization)
    - [14.5 Mobile Testing Stacks](#145-mobile-testing-stacks-research-mobile-testing-stacks)
    - [14.6 Preview, Build, Docker, and Actions Contracts](#146-preview-build-docker-and-actions-contracts)
    - [14.7 Docker runtime + DockerHub contract](#147-docker-runtime--dockerhub-contract)
    - [14.8 GitHub Actions settings + generation contract](#148-github-actions-settings--generation-contract)
    - [14.9 Automation migration contract](#149-automation-migration-contract-iced-era-tool-to-slint-era-tooling)
    - [14.10 Doctor and preflight matrix](#1410-doctor-and-preflight-matrix)
15. [References](#15-references)

---

## 1. Executive Summary

Today, the interviewer can generate web-test requirements and wire them into the test strategy so agents run E2E tests. For **web-based GUIs**, Puppet Master's Browser Program and policy-gated Expert Browser Program are the only PM-native web browser automation and testing paths. A user Project may independently run its own browser test runner only as a generic external Project command/process; any ingested Test Capture or artifact refs require explicit external-Project attribution and confer no PM browser authority. Many projects use native or framework-specific GUIs (e.g. Iced, Dioxus, Qt, Electron, Tauri). For those:

- There may be **existing tools** (e.g. Dioxus hot reload + web preview, Iced headless runner, framework-specific test utilities) that the interviewer should **discover and offer**.
- When no suitable tool exists, the interviewer should offer to **plan or build a custom headless GUI tool** that allows headless navigation and produces a **full debug log** after tests, so agents can run smoke tests and interpret results.

This plan adds:

1. **Discovery:** During the interview (especially Architecture and Testing phases), detect GUI stack and search a **single source of truth** for framework-specific tools (existing tools, docs, hot reload, headless options).
2. **User choice:** Present options to the user (use existing tools, plan to build custom tool, or both).
3. **Plan and test strategy:** Write into the generated plans/PRD and test strategy: get existing tools (if chosen), and/or plan to build the custom tool; then integrate tool usage into testing instructions so agents use them during execution.

Result: **More thorough and deeper testing** across web and non-web projects, with agents using the right tools per framework and a consistent path for custom headless + debug logging when needed.

**Success criteria (how we know the plan succeeded):** (1) When a non-web GUI framework is detected, the interview offers framework tools and the custom headless option from the catalog. (2) User choices are persisted and drive test strategy and PRD/plan content (tasks + instructions). (3) Agents receive test strategy that includes framework tools and/or custom headless instructions and evidence paths. (4) When the user chose custom headless, a Doctor check can verify the tool exists and runs (conditional on that choice). (5) MCP (e.g. Context7) is configurable for all supported providers via GUI and applied at run time. (6) Existing Browser Program test-strategy behavior remains unchanged when no new options are selected (no regression), and no external Project runner is promoted into a PM browser path.

---

## 2. Relationship to Other Plans

This plan extends the **interview** and **test strategy**; it does not replace them. New options (framework tools, custom headless) are **interview config** that must be wired like existing options and must align with orchestrator, Worktree, and cleanup behavior.

| Plan | How newtools fits |
|------|-------------------|
| **Plans/interview-subagent-integration.md** | **Phase 8 (Testing & Verification)** already uses qa-expert and test-automator. newtools adds **tool discovery and selection** inside that phase (GUI stack detection, catalog lookup, user options). New fields (`selected_framework_tools`, `plan_custom_headless_tool`, etc.) are **interview config** and must be wired into `InterviewOrchestratorConfig`, set from `gui_config.interview` in `app.rs`, and used at completion when generating test strategy and PRD. Phase 5 document generation is extended so test strategy and plans include Browser Program, framework-tool, and custom-headless instructions. |
| **Plans/orchestrator-subagent-integration.md** | **Interview config wiring:** Any new interview setting follows the same three-step checklist as in "Interviewer Enhancements and Config Wiring" and "Avoiding Built but Not Wired": add to execution config type, set at construction from `gui_config.interview`, use in interview runtime. **Test strategy** is already loaded and merged into node criteria by the orchestrator; newtools ensures the **new** tool instructions and debug-log paths are part of that merged context so agents see them. Evidence paths (e.g. `.puppet-master/evidence/`) stay as-is; custom headless tool writes evidence in the same style. |
| **Plans/WorktreeGitImprovement.md** | **Config:** New interview toggles live in the Interview tab and `gui_config.interview`; they are persisted and included in the **same Option B run-config build** as other GUI settings (no separate config file). **Worktrees:** When agents run in a worktree, the custom headless tool's evidence path follows the same policy (e.g. `.puppet-master/evidence/` under the workspace used for the run); no change to worktree creation/merge/cleanup. |
| **Plans/MiscPlan.md** | **Cleanup:** `.puppet-master/evidence/` is allowlisted; headless tool evidence is never removed by prepare/cleanup. **Interview output:** Test strategy and interview outputs stay under `.puppet-master/interview/`; newtools only extends **content** (framework tools, custom headless). **run_with_cleanup:** Interview and start_chain continue to use `run_with_cleanup`; newtools does not add new call sites. |

---

## 3. Problem Statement

- The interviewer does not yet consistently surface the PM-native Browser Program and Expert Browser Program alongside framework-specific tools for native GUIs.
- **Native/framework GUIs** (Rust/Iced, Dioxus, Qt, Flutter, etc.) have no standardized path in the interview: no discovery of framework-specific tools (e.g. Dioxus devtools, Iced headless runner), and no option to plan or build a project-specific headless tool with full debug output.
- Without a chosen tool or plan, agents cannot reliably run **smoke tests** or **GUI-level verification** on non-web projects, and testing remains shallow.

---

## 4. Goals

- **Discover existing tools:** Interviewer consults a single source of truth (e.g. a catalog or module) mapping GUI frameworks to existing tools (official or community: hot reload, web preview, headless runners, test harnesses).
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7
- **Offer options to the user:** Present: use existing tools only, plan/build custom headless tool only, or both. User choice is stored and drives what gets written into execution plans and test strategy.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation
- **Custom headless tool option:** When chosen, execution plans MUST include: build (or adopt) a project-specific tool that supports headless GUI navigation and emits a **full debug log** after runs so agents can verify behavior and debug failures.
  ContractRef: SchemaID:evidence.schema.json, ContractName:AGENTS.md
- **Integrate into testing:** Selected tools (existing and/or custom) MUST be reflected in test strategy (e.g. test-strategy.md, test-strategy.json) and in PRD/execution plan language so **agents use the tools** during iterations for smoke and deeper GUI tests.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading
- **DRY:** One place for framework→tool data; reuse existing interview phase flow, test strategy generator, and prompt/context loading.
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:Plans/interview-subagent-integration.md#dry-compliance

---

## 5. Design Overview

- **Where it happens:** Interview flow, primarily **Architecture & Technology** (to detect GUI stack) and **Testing & Verification** (to choose tools and coverage). Optionally use **Product/UX** phase for GUI type (web vs native).
- **Data flow:**
  1. During or after Architecture (and optionally UX), derive **GUI type** and **framework** (e.g. web, Iced, Dioxus, Qt, Flutter, Tauri, Electron).
  2. **Lookup** framework in a **single source of truth** (see §6) to get: existing tools (with names, install/setup, capabilities), and whether a custom headless tool is typically needed.
  3. In Testing phase (or a dedicated "GUI testing tools" step), **present options** to the user: existing tools, custom headless tool plan, or both.
  4. **Persist** user choices in interview state and config (e.g. `use_browser_program`, `use_framework_tools`, `plan_custom_headless_tool`, `selected_framework_tools`).
     ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring
  5. On interview completion, **write into plans/PRD and test strategy:**
     - Tasks to **obtain/set up** existing tools when selected.
     - Tasks to **plan or build** the custom headless tool when selected (with requirement: headless navigation + full debug log after test runs).
     - **Testing instructions** that tell agents to use Browser Program or policy-gated Expert Browser Program for PM-native web testing, selected framework tools, and/or the custom tool for smoke and GUI tests; reference debug log location and format where applicable. A user Project's independent browser suite remains a generic external Project command/process with explicit artifact attribution.

---

## 6. Framework & Tool Discovery (DRY)

### 6.1 Single source of truth

Introduce a **single source of truth** for "GUI framework → available tools" so the interviewer (and any future automation) does not hardcode or duplicate this data.

- **Location (required):** `puppet-master-rs/src/interview/gui_tool_catalog.rs` per §12.5 "Catalog location". Tag as `// DRY:DATA:GuiToolCatalog`.
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2
- **Runtime‑mutable `GuiToolCatalog` (Resolved):**
  - `GuiToolCatalog` is composed of:
    1. **Base catalog** shipped with Puppet Master (curated defaults; DRY:DATA in code).
    2. **User overlay catalog** persisted in app settings (**non‑secret**; redb settings store) and editable via UI; export/import as JSON.
       - Amended 2026-10-31 (DL-270): the overlay is a canonical redb family under SP-340: one entry per stable ID, each at most 16 KiB, stored in the canonical redb file with a per-family disk budget. Export/import as JSON stays an on-request export (SP-339), not a live mirror.
  - Merge precedence: **overlay wins** by stable IDs (`framework_id`, `tool_id`).
  - Research-populated entries are written to the **overlay** (never to the base catalog).
  ContractRef: Primitive:DRYRules, PolicyRule:Decision_Policy.md§2, PolicyRule:no_secrets_in_storage
- **Content:** A catalog (e.g. struct + const data or table) that for each supported framework (or `web` for Browser Program and Expert Browser Program) provides:
  - **Framework ID** (e.g. `web`, `iced`, `dioxus`, `qt`, `flutter`, `tauri`, `electron`).
  - **Display name** and optional **detection hints** (e.g. Cargo.toml crate name, package.json deps).
  - **Existing tools:** list of entries, each with: name, description, install/setup summary, capabilities (e.g. "hot reload", "web preview", "headless test", "real-time dev UI"), and optional doc URL.
  - **Custom headless default:** whether to suggest "plan/build custom headless tool" by default for this framework (e.g. true for Iced when no headless runner is in the project; false for `web` because Browser Program is the PM-native web test path).

**Examples to seed the catalog:**

| Framework | Existing tools (examples) | Custom headless suggestion |
|-----------|---------------------------|----------------------------|
| web       | Browser Program; Expert Browser Program when policy permits | No (Browser Program is the PM-native web test path) |
| dioxus    | Dioxus devtools (web preview, hot reload, hot patching) | Optional (if more than preview needed) |
| iced      | In-repo headless_runner (tiny-skia), GUI automation action catalog | Yes, if not already in project |
| qt        | Qt Test, Squish, etc. (research and list) | Often |
| flutter   | Flutter driver, integration_test | Optional |
| tauri     | WebDriver + front-end; Tauri test utils | Optional |
| electron  | Project-native Electron test utilities or independently managed external Project runners | Optional |

Catalog MUST be **extensible** (add new frameworks/tools without changing interviewer flow logic). Implementation MUST provide **DRY:FN** helpers for "lookup by framework", "list tools for framework", "should suggest custom headless for framework".
ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2

### 6.2 Research as input only (no research-only outcome)

Research (Context7 MCP, web search) may be used to **inform** the catalog or the build plan, but MUST NOT be presented as a standalone research-only outcome. Options:
ContractRef: PolicyRule:Decision_Policy.md§4, Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7

- **Catalog population:** When the base+overlay `GuiToolCatalog` has no or sparse data for a framework, research can **add or extend overlay entries** (validated) so the catalog remains the single source of truth and future runs see the data. The user is shown **catalog-backed options** (including newly added entries), not a separate research-only result.
- **Build plan input:** When the user chooses plan/build custom headless GUI tool for an unknown or sparse-catalog framework, research can **inform the design** of that tool. The deliverable is always the **plan to build the full-featured tool** (see §9); research only feeds that plan.

Implementation MUST NOT offer a research-only mode where the interview concludes with only researched links and no concrete tool choice or build plan. For unknown frameworks, the user still gets: catalog options (if research populated the catalog) and/or the option to plan/build the full-featured custom headless tool, with research used only to improve that plan.
ContractRef: PolicyRule:Decision_Policy.md§4

### 6.3 MCP and tool invocation

Some **existing tools** in the catalog (or used during research) rely on **MCP** (Model Context Protocol), e.g. Context7 for documentation lookup or other non-browser tool integrations. PM browser automation is not exposed through MCP. For selected tools to be callable when agents run:
ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#platform-capability-manager

- **All platforms:** MCP-backed tools MUST be supported and configurable for **all supported providers** (Cursor, Claude Code, OpenCode, Codex, GitHub Copilot, Gemini). Canonical MCP configuration lives in Puppet Master; per-platform files are **derived adapters only** where a platform requires them (see §8.2). Implementation MUST ensure that when the user selects a catalog tool that uses MCP, Puppet Master can **set up and verify** that the tool is available and callable for the node's platform.
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#platform-capability-manager, Gate:GATE-005
- **Setup and verification:** Implementation MUST provide a way to configure MCP servers (including API keys where required) and to verify that tools are callable (e.g. Doctor check or pre-run check per §11 checklist item **Doctor (MCP)**). Implementation MUST document or implement how MCP config (including Context7 API key and enable/disable state) is passed into the runner or agent environment so that platform CLIs see the correct MCP servers when executing.
  ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005
- **Catalog metadata:** In the GUI tool catalog (§6.1), implementation MUST tag non-browser tools that require MCP (via `requires_mcp: bool` and `mcp_servers: Vec<String>` fields per §12.6.2 structured handoff) so the UI can show requirements (e.g. "Requires Context7 MCP"). When such a tool is selected, the run config or prompt builder MUST ensure the corresponding MCP settings are enabled and configured. Browser Program and Expert Browser Program never route through MCP.
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:Plans/orchestrator-subagent-integration.md#platform-capability-manager

---

## 7. Interviewer Flow Changes

### 7.1 GUI stack detection

- **Inputs:** Architecture phase output (tech stack, dependencies), optionally UX phase (web vs native vs both). Use existing feature_detector / technology_matrix if available.
- **Output:** One or more **GUI framework IDs** (e.g. `["web"]`, `["iced"]`, `["dioxus","web"]` for Dioxus+web).
- **Storage:** Add to interview state (e.g. `detected_gui_frameworks: Vec<String>`). Use this for the rest of the flow.

### 7.2 Testing phase: tool discovery and user options

- After (or as part of) the **Testing & Verification** phase:
  1. **Lookup** detected GUI frameworks in the **GuiToolCatalog** (§6). If catalog is sparse for a framework, research may run to **populate or extend the catalog** (§6.2); the user is never shown a research-only result.
  2. **Build options:**
     - **Browser Program** (when `web` is in detected frameworks): the PM-native web test path. Offer **Expert Browser Program** only when its policy gates and target needs apply.
     - **Framework tools:** For each detected non-web framework, list existing tools from the catalog; allow user to select which to use (e.g. "Dioxus devtools", "Iced headless runner if present").
     - **Custom headless tool:** Checkbox or option: "plan/build a custom headless GUI tool for the target project (headless navigation + full debug log for agent smoke tests)". Default can come from catalog ("custom headless default" per framework).
  3. **Persist** choices in interview config/state (e.g. `use_browser_program`, `selected_framework_tools: Vec<FrameworkToolChoice>`, `plan_custom_headless_tool: bool`). Ensure these are wired into `InterviewOrchestratorConfig` and used at completion when generating test strategy and plans (§10). At interview completion, write the Doctor-readable projection into project config: `tools.custom_headless` is written when `plan_custom_headless_tool == true` and removed when `plan_custom_headless_tool == false`.

### 7.3 UI for tool selection

- Reuse existing widgets per **DRY** (`docs/gui-widget-catalog.md`, `src/widgets/`). Use toggles, checkboxes, or multi-select for:
  - Browser Program and, when policy permits, Expert Browser Program for web testing.
  - Per-framework list of existing tools (select one or more).
  - "plan/build custom headless GUI tool" toggle.
- Tooltips or short help: explain that existing tools come from the catalog; custom tool is full-featured (headless runner, action catalog, full evidence) like Puppet Master's automation. No new one-off UI patterns; tag new reusable widgets with `// DRY:WIDGET:...`. Follow existing accessibility and widget patterns (selectable labels, keyboard navigation, screen reader considerations per `docs/gui-widget-catalog.md`).
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:docs/gui-widget-catalog.md

---

## 8. MCP Support and GUI Settings

This section is a consumer guide only. `Plans/MCP_Integration.md` is the current MCP SSOT.

ContractRef: ContractName:Plans/MCP_Integration.md, ContractName:Plans/FinalGUISpec.md

### 8.1 Owner document

- `Plans/MCP_Integration.md` is live canon now; it is not future-tense planned work
- naming, availability, credential binding, config schema, and supported flows defer to that owner

### 8.2 GUI/settings alignment

This GUI/settings alignment section mirrors the linked owner contract and stays aligned with it.

ContractRef: Plans/Tools.md#11.1 Provider classes, defaults, and fallback disclosure, Plans/Tools.md#12. Web tool routing algorithm, Plans/MCP_Integration.md#2. Requested versus effective availability, Plans/MCP_Integration.md#7. Effective tool availability and GUI surfacing

Core rules:
- Legacy `#8.2 GUI/settings alignment` references normalize to this section, with owner-routing back to `Plans/Tools.md` for provider stack, Firecrawl, and web-routing canon.
- This section supplies GUI and Settings consumer guidance for `Plans/newtools.md` §8. The **Provider capability matrix** and **Web tool routing algorithm** headings in `Plans/Tools.md` own provider capability and web routing. `Plans/MCP_Integration.md` owns MCP.
- global provider stack is user-changeable in Settings.
- per-operation priority reordering is NOT MVP.
- global MVP provider priority is not immutable product policy.
- row-level health/error disclosure and last-failure messaging remain visible in Settings.
- availability plus support-tier visibility in Settings and availability plus support-tier visibility in `/web help/autocomplete` remain mirrored here.
- MCP availability vocabulary points back to `Plans/MCP_Integration.md`.
- `/retire` for this consumer section means stale PM/OpenCode terminology residue is rewritten into PM-native web tool / MCP framing, with repaired owner references to `Plans/Tools.md` and `Plans/MCP_Integration.md`; OpenCode remains reference/provenance only.

Fields:
- authenticated | expired | not_authenticated
- working | not_configured | needs_auth | untrusted_folder | unhealthy | unsupported | external_not_managed
- LoggedIn | LoggedOut | AuthExpired | AuthFailed
- {server_slug}_{tool_name}

Labels and values:
- GUI/settings alignment
- requested availability
- effective availability
- credential binding

Rules:
- Provider ID
- `firecrawl`
- Display name
- `Firecrawl`
- Default priority
- below Exa, Tavily; above DDG (user-adjustable)
- Default state
- disabled (requires API key or self-hosted URL)
### 8.2.1 Cited-search landing

This cited-search and search-provider note is non-normative consumer guidance.

ContractRef: Plans/Tools.md#11.1 Provider classes, defaults, and fallback disclosure, Plans/Tools.md#12. Web tool routing algorithm, Plans/MCP_Integration.md#2. Requested versus effective availability, Plans/Section15_MVP_Promoted_Features_Spec.md#3.18 Built-in Browser and Click-to-Context

Required note:
- cited-search wording does not replace provider capability, routing, provenance, or billing canon owned elsewhere.
- Legacy cited-search references, including the heading alias `### 8.2.1 Cited-search and search-provider note`, the `§8.2.1 cited web search` shorthand, and the `cited web search contract`, resolve to this now-written Cited-search landing; these aliases are cross-reference compatibility only, not active search-provider canon.
- The MCP SSOT cross-reference and research session variant cross-reference remain consumer pointers to their owners, not local `newtools.md` canon.
- MCP/web-tooling (`/web-tooling`) guidance in this section is consumer alignment only; owner canon remains `Plans/Tools.md` and `Plans/MCP_Integration.md`.
- See Plans/newtools.md §8 for full list.
- Plans/MCP_Integration.md is live canon now; it is not future-tense planned work.
- Legacy TOC and ENTIRELY MISSING audit wording resolves to this now-written landing; keep that phrase as retired gap history, not active product canon.
- this section is non-normative consumer guidance, not the owner landing for search-provider canon.
- GUI/settings guidance for web-tool providers uses PM product language first: user-facing activity stays `Searching Web`, `Reading Site`, and `Site Reader`, while backend/provider names stay in support, routing, and recovery details.
- Exa-style search may expose a hosted/free-tier path that does not require an API key by default; an optional user API key belongs in global user settings, and rate-limit/fails or 429 states should show user-facing recovery guidance and fallback to another enabled provider before stopping.
- Agent web-search expectations are search, then read top results before answering; PM must not degrade LLM/web-research flows into search-only or instant-answer behavior by default.
- DuckDuckGo/DDG is not treated as a first-party-style full web-search provider unless an official/public full-search API is available; practical DDG wrappers or scraping-based adapters are fallback/compatibility options, not the primary provider contract.
- Site Reader v1 includes full browser interaction capability, not just passive structured reading.
### 8.3 Research session variant reference

Research-session behavior references the shared `research_session` contract in `Plans/Section15_MVP_Promoted_Features_Spec.md`; MCP settings do not redefine it.
## 9. Custom Headless GUI Tool

When the user chooses **"plan/build custom headless GUI tool"**:

### 9.1 Requirement: full-featured (like Puppet Master's automation)


The custom headless GUI tool must be **fully featured**, not minimal. Use **Puppet Master's** automation as the reference (`src/automation/`: headless runner, action catalog, evidence layout). The tool must provide:

- **Headless execution:** Runs without display (CI-friendly); uses software rendering or framework-specific headless mode (e.g. Iced tiny-skia, or framework's own headless API).
- **Action catalog:** A defined set of actions or scenarios so that smoke and regression flows can be scripted and repeated. Not a one-off script -- a reusable catalog the agent can extend and run.
  ContractRef: ContractName:AGENTS.md-action-catalog
  - **Full evidence output:** After each run, the tool MUST produce the **same depth of debug information** as Puppet Master's GUI automation: **Timeline** (e.g. `timeline.jsonl`), **Summary** (e.g. `summary.md`), **Artifacts** (screenshots or state dumps per step), and the canonical manifest described in **§13**. **Consistent paths:** Evidence under `.puppet-master/evidence/gui-automation/<run_id>/`. Optional: **ephemeral workspace clone** as in Puppet Master's headless runner.
  ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, ContractName:AGENTS.md-evidence

### 9.2 What gets written into plans


- **If get existing tool** (e.g. Iced headless runner already in repo that meets §9.1): Plan steps to **ensure the tool is available** (install/setup), document how to run it and where evidence is written, and reference it in test strategy.
- **If build custom:** Plan steps to **design and implement** a **full-featured** project-specific automation that meets §9.1 (headless runner, action catalog, full evidence: timeline, summary, artifacts). Prefer adopting or wrapping an existing runner (e.g. Iced headless_runner) when the project uses that stack. No minimal smoke harness -- the deliverable is a tool that matches the capability and evidence depth of Puppet Master's automation.
  ContractRef: SchemaID:evidence.schema.json, ContractName:AGENTS.md
- **If both:** Plan to use existing tools where they fit, and add or extend the custom tool for full coverage and evidence.

### 9.3 Reuse of existing automation (Puppet Master reference implementation)

Puppet Master's **headless runner** and **action catalog** in `src/automation/` (AGENTS.md) are the **reference implementation**. For **Iced projects**, the plan should reference reusing or porting that pattern. For other frameworks, the plan describes building or adopting a system that meets the **same contract**: action catalog, timeline + summary + artifacts, standard evidence paths.
ContractRef: ContractName:AGENTS.md, SchemaID:evidence.schema.json

---

## 10. Integration with Test Strategy & Plans

### 10.1 Test strategy (test-strategy.md, test-strategy.json)

- **Extend** test strategy outputs (`test-strategy.md` + `.puppet-master/interview/test-strategy.json`, schema `Plans/test_strategy.schema.json`) to include:
  - **Framework tools:** List of selected framework tool IDs and how they are used (e.g. "Run Dioxus devtools for live preview; use for manual smoke checks" or "Run Iced headless runner with action set X").
  - **Custom headless tool:** When selected, a dedicated section or items that state: "Use the project's headless GUI tool for smoke tests; read evidence at `.puppet-master/evidence/gui-automation/<run_id>/` (timeline, summary, manifest, artifacts) after each run."
  ContractRef: SchemaID:pm.test_strategy.schema.v1, PolicyRule:Decision_Policy.md§2
- **Test types:** Add or reuse test types such as `browser_program`, `headless_gui`, and `framework_tool`, so verification commands and criteria can reference the PM-native browser path, "run headless tool", or "run framework tool X" without a compatibility namespace.
- **DRY:** Extend `test_strategy_generator` and `TestItem` (or equivalent) so that new options are generated from the **same** interview state (selected_framework_tools, plan_custom_headless_tool); no duplicate logic in views vs generator.

### 10.2 PRD / execution plans

- **Tasks in the PRD (or execution plan):**
  - "Obtain/set up &lt;existing tool&gt;" when the user selected that tool.
  - "Plan and implement custom headless GUI tool (headless navigation + full debug log)" when the user selected custom tool.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, SchemaID:evidence.schema.json
- **Acceptance criteria** for testing nodes MUST reference: run Browser Program or policy-gated Expert Browser Program when web testing applies, run selected framework tools, and run the custom headless tool plus debug-log checks when selected. Prompt builder already loads test strategy; implementation MUST ensure new instructions and paths are included in context so **agents use the tools** during iterations.
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading, SchemaID:evidence.schema.json

### 10.3 Prompt and context

- **Prompt builder** already includes test strategy (§5.2 in interview plan, `load_interview_outputs`). Implementation MUST ensure new content (framework tools, custom headless, debug log path) is present in the excerpt so agents see when and how to use each tool and where to find the debug log.
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading, ContractName:Plans/interview-subagent-integration.md#dry-compliance

---

## 11. Implementation Checklist

- [ ] **6.1** Add `gui_tool_catalog` module (or equivalent) as single source of truth; implement lookup by framework, list tools, "custom headless default" per framework; tag tools that require MCP. Tag `// DRY:DATA:GuiToolCatalog` and helpers `// DRY:FN:...`.
- [ ] **6.2** Define research as input-only: catalog population and/or build-plan input; no research-only user outcome.
- [ ] **6.3** MCP and tool invocation: ensure MCP is configurable and verifiable for all supported providers; document or implement how MCP config (enablement) and secrets (env/credential store) are applied at run start; tag catalog tools that require MCP; wire MCP config into runner/agent so selected tools are callable.
- [ ] **7.1** Add GUI stack detection (from Architecture/UX or feature_detector); store `detected_gui_frameworks` in interview state.
- [ ] **7.2** In Testing phase, call catalog (and optional research to populate catalog); build options (Browser Program, policy-gated Expert Browser Program, framework tools, custom headless); persist user choices in interview config/state and wire into `InterviewOrchestratorConfig`.
- [ ] **7.3** Add UI for tool selection using existing widgets; tag new widgets; run `scripts/generate-widget-catalog.sh` and `scripts/check-widget-reuse.sh` after changes.
- [ ] **8.1** MCP settings in GUI: add **Settings → Advanced → MCP Configuration**; Context7 enabled by default; manage key via OS credential store; toggle to turn Context7 off; wire to GuiConfig and Option B run-config.
- [ ] **8.2** Per-platform MCP: implement central MCP registry + derived adapter config for `CliBridge` providers; `DirectApi` providers use the central tool registry (no provider-side MCP config files). Context7 key is resolved via env/credential store and injected in-memory. See §8.2 and provider transport/auth taxonomy (§8.3).
- [ ] **9** Document custom headless tool as **full-featured** (headless runner, action catalog, full evidence per §9.1); document how plans reference existing automation (e.g. Iced headless runner) vs building new.
- [ ] **10.1** Extend test strategy generator and schema for framework tools and custom headless; add test types and verification commands as needed.
- [ ] **10.2** Ensure PRD/plan generation includes tasks for get existing tools and plan/build custom tool when selected.
- [ ] **10.3** Ensure prompt builder includes new test strategy content (paths, instructions) so agents use the tools.
- [ ] **Doctor** Add a Doctor check that verifies the headless tool exists and runs when `plan_custom_headless_tool` was true (in scope for this plan). Resolve how Doctor discovers that the project planned a custom headless tool (§12.6).
- [ ] **Doctor (platform versions)** Add a Doctor check or small platform config report that records the CLI version per platform (e.g. `agent --version`, `codex --version`) when Doctor runs, so support and debugging can correlate behavior with specific versions.
- [ ] **Doctor (MCP)** Add a Doctor check that verifies configured MCP servers (e.g. Context7) are reachable or can list tools, per selected platform; complements the headless-tool check.
- [ ] **Catalog version / last-updated** Expose base catalog version + overlay `last_updated` so agents or docs can reference "catalog as of date X" when debugging tool availability.
- [ ] **DRY** All framework/tool data from catalog only; no hardcoded tool lists in views or prompts. Pre-completion: run AGENTS.md Pre-Completion Verification Checklist.
- [ ] **Gaps §12.6** Address additional gaps before or during implementation: Doctor input, test strategy schema duplication, MCP injection timing/cwd, Context7 key storage, catalog detection hints (e.g. Iced), Browser Program/test-strategy wiring, verification command convention.

---

## 12. Gaps, Risks, and DRY Notes

### 12.1 Catalog maintenance

- The catalog will need periodic updates as frameworks and tools evolve. Prefer a single file or module so maintainers know where to add entries. For unknown frameworks, the user still gets the option to plan/build the **full-featured** custom headless tool (§9); research may populate the catalog or inform that build plan, but there is no research-only outcome.

### 12.2 Custom tool scope

- Building a custom headless GUI tool is a substantial task. The plan frames it as **full-featured** from the start (headless runner, action catalog, full evidence: timeline, summary, artifacts), using Puppet Master's automation as the reference. Prefer adopting or wrapping an existing runner (e.g. Iced headless_runner from Puppet Master) when the project uses that stack; for other frameworks, the plan describes building or adopting an analogous **full-featured** system with the same contract. Do not frame the deliverable as a minimal smoke harness -- the goal is a tool that matches the capability and evidence depth of Puppet Master's automation.
ContractRef: ContractName:AGENTS.md, SchemaID:evidence.schema.json

### 12.3 DRY and AGENTS.md

- **Widgets:** Use `docs/gui-widget-catalog.md` and `src/widgets/` for any new interview UI; tag with `// DRY:WIDGET:...`.
- **Data:** All "framework → tools" and "should suggest custom headless" data lives in `GuiToolCatalog` (or equivalent); no duplication in phase prompts or views.
- **Test strategy:** Extend existing `test_strategy_generator` and types; do not duplicate "what tools to use" in multiple places.
- **Pre-completion:** Before marking tasks done: `cargo check`, `cargo test`, DRY checks, no hardcoded tool lists, scope respected.

### 12.4 Consistency with other plans

- **Interview plan** (`Plans/interview-subagent-integration.md`): Testing phase already uses qa-expert and test-automator; add "tool discovery and selection" as part of that phase; config wiring for new options follows "Interviewer Enhancements and Config Wiring" in orchestrator plan.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-8-testing, ContractName:Plans/orchestrator-subagent-integration.md#config-wiring
- **Orchestrator plan** (`Plans/orchestrator-subagent-integration.md`): Test strategy is already loaded and merged into node criteria; ensure new tool instructions and debug log paths are part of that merged context.
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading

### 12.5 Gaps, issues, and improvements (implementation notes)

The following gaps, ambiguities, and improvements should be resolved during implementation or in a follow-up plan update.

**GUI stack detection vs existing modules**

- The plan says "Use existing feature_detector / technology_matrix if available." In the codebase, `feature_detector` detects **features** (e.g. auth, API, payment) from interview text, not GUI frameworks. `technology_matrix` extracts technology entries (Language, Framework, etc.) from Architecture phase decisions and Q&A. GUI framework detection (web, iced, dioxus, etc.) is **not** currently provided. Implementation MUST add a dedicated **GUI framework detection** step: scan Architecture/UX output and/or project files using catalog detection hints (§6.1), OR extend `TechnologyExtractor` with GUI-framework patterns and derive `detected_gui_frameworks` from the technology matrix. The chosen approach MUST be documented in implementation evidence.
  ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§2

**Where do "get existing tools" and "plan/build custom tool" tasks live?**

- The plan says "Tasks in the PRD" for obtaining tools and building the custom headless tool. The PRD is produced by the **start_chain** (from requirements), not directly by the interview. Implementation MUST inject these tasks via one of: (1) acceptance criteria or new subtasks in the Testing phase when the PRD is generated (preferred: amend PRD generator to read `selected_framework_tools` and `plan_custom_headless_tool` from interview config and emit corresponding tasks), (2) as content in the requirements document the interview writes so the PRD generator includes them (fallback if PRD generator cannot read interview config), or (3) as a separate execution plan file (e.g. `.puppet-master/interview/gui-testing-plan.md`) that the orchestrator or agents MUST read (only if PRD cannot be amended). The chosen approach MUST be documented in implementation evidence and MUST NOT leave tasks unwired.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§4

**Interview state and config persistence**

- `InterviewState` (in `interview/state.rs`) has no `detected_gui_frameworks` field. `InterviewGuiConfig` / `InterviewOrchestratorConfig` do not yet have the new fields. Implementation MUST add `detected_gui_frameworks: Vec<String>` to `InterviewState`, add `selected_framework_tools: Vec<FrameworkToolChoice>` and `plan_custom_headless_tool: bool` to `InterviewGuiConfig` and `InterviewOrchestratorConfig`; wire them in `app.rs` (set from GUI config when building run config) and in the interview completion path (read when generating test strategy and PRD/execution plans).
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, SchemaID:evidence.schema.json, Gate:GATE-005

**Test strategy JSON schema and backward compatibility**

- The consumer of test-strategy.json is `NodeTree::load_test_strategy` in `core/node_tree.rs` (schema: `Plans/test_strategy.schema.json`). Implementation MUST extend additively: allow new `testType` values (e.g. `headless_gui`, `framework_tool`) and, if structured tool metadata is needed, add optional fields to `TestItem` and to the loader. Backward compatibility is REQUIRED: the loader MUST tolerate missing `headless_gui`/`framework_tool` items and optional tool metadata in existing test-strategy.json files (no migration of old files required; new fields are additive only).
  ContractRef: SchemaID:pm.test_strategy.schema.v1, Gate:GATE-001, PolicyRule:Decision_Policy.md§2

**Verification command for custom headless tool**

- Test items have a literal `verification_command`. For "run headless tool" the exact command is project-specific. The test strategy generator MUST emit a **deterministic convention-based command** when the project follows the documented naming convention (e.g. `cargo run --bin headless_runner` for Rust projects with a `headless_runner` binary; `npm run test:headless` when `package.json` defines it), OR mark the item as **EXAMPLE-only** with an explicit criterion-based instruction (e.g. criterion: "Run the project's headless GUI tool per test-strategy.md; verify evidence exists at `.puppet-master/evidence/gui-automation/timeline.jsonl`", verification_command: "# EXAMPLE: cargo run --bin custom_headless_tool -- --scenario=smoke"). The EXAMPLE marker signals to agents that the command is not executable as-is and must be adapted per project structure.
  ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§4

**GuiToolCatalog persistence (Resolved — runtime-mutable overlay):**
- Base catalog is code-shipped defaults.
- Overlay catalog is stored in app settings (non-secret) and is editable + import/exportable.
- Overlay overrides base entries by stable IDs; overlay entries carry `source` + `last_updated`.
- All catalog update operations must pass structured validation (no duplicates, stable IDs, required fields present).
ContractRef: Primitive:DRYRules, Gate:GATE-009, PolicyRule:Decision_Policy.md§2

**Catalog location**

- Catalog MUST live in **interview** module (`src/interview/gui_tool_catalog.rs`) per PolicyRule:Decision_Policy.md§2 (no scope expansion). Automation stays focused on running tests; interview owns "what tools to offer." If automation later needs to branch by framework, it MUST depend on interview or a shared config layer (no duplication).
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2

**Evidence path and STATE_FILES**

- Implementation MUST document the standard evidence path `.puppet-master/evidence/gui-automation/` in STATE_FILES.md when implementing so the target project's agents and the prompt builder have a single reference. The path MUST be added to the cleanup allowlist so evidence is never removed by prepare/cleanup.
  ContractRef: ContractName:STATE_FILES.md, ContractName:Plans/MiscPlan.md#cleanup, SchemaID:evidence.schema.json

**Doctor check**

- Implementation MUST add a Doctor check that verifies the headless tool exists and runs when `plan_custom_headless_tool` was true (in scope for this plan; see checklist item **Doctor** in §11). The check MUST be conditional: run only when the project planned a custom headless tool (see "Doctor check input" for detection contract).
  ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005

**YAML and config field names**

- Implementation MUST use consistent names for new interview fields in GUI config, YAML config, and `InterviewOrchestratorConfig`: `detected_gui_frameworks`, `selected_framework_tools`, `plan_custom_headless_tool`. These MUST be serialized in the same config shape used by Option B run-config build so GUI, YAML, and runtime see identical values.
  ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, ContractName:Plans/WorktreeGitImprovement.md#option-b-run-config

### 12.6 Additional gaps, issues, and improvements

**Doctor check input (how Doctor knows "plan_custom_headless_tool" was true)**

- Doctor runs with `CheckRegistry` and receives working directory and selected platforms; it has no direct access to `gui_config.interview` or interview state.

**Custom Headless Tool Detection Contract (Resolved):**

Detection is deterministic and has explicit ownership:
1. **Writer (interview completion path):** After Testing phase choices are finalized, the interview completion pipeline writes `.puppet-master/config.json`:
   - If `plan_custom_headless_tool == true`, write `tools.custom_headless` as either a string path or object `{ "path": "...", "args": [...] }`.
   - If `plan_custom_headless_tool == false`, remove `tools.custom_headless`.
2. **Reader (Doctor):** Doctor checks for `tools.custom_headless` key in the project's `.puppet-master/config.json`.
3. If key exists:
   - Value must be a string (path to executable) or an object `{ "path": "...", "args": [...] }`.
   - Validate: file exists and is executable (`fs::metadata` + permission check).
   - If valid: register the tool in the tool registry with ToolID `CustomHeadlessTool`.
   - If invalid (file missing, not executable): log warning `tool.custom_headless.invalid`, skip registration, continue.
4. If key does not exist: skip (not an error). Under DL-436 / SMPFS-326, prepare `tool.custom_headless.skipped` for the first readiness check finding this setting absent for the Project. Earlier configured runs leave the chance unused; issuance never resets on configuration edits/removal/re-addition. Same-ID restore preserves issuance, uncertain old backups suppress a duplicate, and clone/import gets a fresh chance only with a separate new saved Project ID. Later checks still save their ordinary check result. Persistence remains gated on admission.
5. **Evidence:** Doctor check emits a seglog event (`doctor.custom_headless.checked`) recording the detection outcome. This event serves as the implementation evidence.

  ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:STATE_FILES.md, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2

**Test strategy schema duplication**

**Test strategy artifact schema (Resolved):**
- The machine-readable artifact is `.puppet-master/interview/test-strategy.json` with top-level fields `project`, `generatedAt`, `coverageLevel`, `items[]`.
- Canonical JSON Schema lives in `Plans/test_strategy.schema.json` (`SchemaID:pm.test_strategy.schema.v1`).
- Interview writes it; Orchestrator reads it; newtools extends it additively (new `testType` values + optional tool metadata fields).
  ContractRef: SchemaID:pm.test_strategy.schema.v1, Gate:GATE-001, PolicyRule:Decision_Policy.md§2

**MCP config injection timing and cwd**

- `CliBridge` platform CLIs (Cursor/Claude Code) are spawned with a working directory (project or worktree). Derived MCP adapter config (no secrets) MUST be present in the actual spawn cwd (preferred) or a user-level location before the CLI starts. Implementation MUST document: (1) whether adapter generation happens once at run-config build time (project root) OR at spawn-time generation for the actual cwd used by the platform runner, AND (2) how worktrees are handled so adapters are visible when project-local files are required. Preferred per PolicyRule:Decision_Policy.md§2 and Plans/WorktreeGitImprovement.md: generate adapters at spawn-time into the actual run directory (cwd) so worktree runs get correct MCP config; long-lived user/profile config may also be maintained where the provider supports it, but the central registry remains authoritative. `DirectApi` providers do not use provider-side MCP config files.
  ContractRef: ContractName:Plans/WorktreeGitImprovement.md, PolicyRule:Decision_Policy.md§2, SchemaID:evidence.schema.json

**API Key Storage (Resolved - credential store, with the backup envelope as its one exception):**
- Secrets (tokens/passwords/API keys) MUST NOT be written to:
  - seglog, redb, Tantivy, YAML config, `.puppet-master/config.json`, logs, evidence bundles, or state files.
- Allowed persistence: OS credential store only, apart from the separately opted-in whole-server backup envelope BRS-003 defines (DL-2609).
- Resolution precedence:
  1. Environment variables (CI/headless)
  2. OS credential store SecretId (interactive desktop)
- Config stores only non-secret enablement + preference fields; UI shows “Key stored/missing”, never the value.
ContractRef: Invariant:INV-002, PolicyRule:no_secrets_in_storage, ContractName:Plans/Architecture_Invariants.md#INV-002

**Catalog detection hints and Iced**

- The catalog table suggests "detection hints (e.g. Cargo.toml crate name, package.json deps)." For Iced, Puppet Master's in-repo headless runner lives in `src/automation/` and is not a crate name; detection may need to scan for `headless_runner` or automation modules, or for a known path. Implementation MUST define detection rules per framework in the catalog so the interviewer reliably sets `detected_gui_frameworks`. For Iced, preferred detection: check `Cargo.toml` for `iced` dependency OR scan for `src/automation/headless_runner` or `src/automation/action_catalog.rs` (Puppet Master's pattern). The detection rules MUST be documented in the catalog module and MUST NOT miss Iced when the project uses Puppet Master's automation pattern.
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:AGENTS.md, PolicyRule:Decision_Policy.md§2

**Browser Program and test strategy generator**

- `write_test_strategy` MUST be gated by PM-native Browser Program selection rather than a browser-vendor-specific generator field. `TestStrategyConfig` requires `include_browser_program`, `include_framework_tools`, and `plan_custom_headless_tool`. Extending test strategy for newtools requires: (1) pass the new interview flags (`selected_framework_tools`, `plan_custom_headless_tool`) into the completion path so `write_test_strategy` receives them, and (2) extend `TestStrategyConfig` and the generator so markdown and JSON include Browser Program, framework-tool, and custom-headless sections/items. Implementation MUST add these fields to `InterviewOrchestratorConfig` and wire them from `gui_config.interview` in `app.rs`.
  ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, SchemaID:evidence.schema.json, Gate:GATE-005

**Verification command and headless tool binary name**

- The plan specifies (§12.5 "Verification command for custom headless tool") that the test strategy generator MUST emit a deterministic convention-based command when the project follows the documented naming convention, OR mark the item as EXAMPLE-only. Implementation MUST document the convention (e.g. `cargo run --bin headless_runner` for Rust projects; `npm run test:headless` for Node projects) in AGENTS.md or STATE_FILES.md so both the generator and agents agree. When the convention is followed, the generator emits the stable command; when it is not, the generator emits an EXAMPLE marker plus a criterion-based instruction.
  ContractRef: ContractName:AGENTS.md, ContractName:STATE_FILES.md, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2, PolicyRule:Decision_Policy.md§4

**Version compatibility and platform churn**

- §8.2 notes that platforms change rapidly. Implementation MUST add a Doctor check or a small "platform config" report that records the CLI version per platform (e.g. `agent --version`, `codex --version`) when Doctor runs, so support and debugging can correlate behavior with specific versions. **In scope:** implement per checklist item **Doctor (platform versions)** in §11.
  ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005

**Backward compatibility for existing projects**

- Existing projects with test-strategy.md / test-strategy.json generated before newtools MUST continue to work: the loader in `node_tree` and the prompt builder MUST tolerate missing `headless_gui` / `framework_tool` items and optional tool metadata. No migration of old files is required; new fields are additive only. Implementation MUST verify backward compatibility via test cases or manual verification with a pre-newtools test-strategy.json file.
  ContractRef: SchemaID:evidence.schema.json, Gate:GATE-001, PolicyRule:Decision_Policy.md§2

**MCP Doctor check (in scope)**

- Implementation MUST add a dedicated Doctor check that verifies configured MCP servers (e.g. Context7) are reachable or can list tools, per selected platform; complements the headless-tool check. See checklist item **Doctor (MCP)** in §11.
  ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005

**Catalog version or last-updated (in scope)**

- Implementation MUST provide a base catalog version and overlay last-updated metadata (e.g. `CATALOG_VERSION` const for the base + per-entry `last_updated` in overlay) so agents or docs can reference "catalog as of date X" when debugging tool availability. See checklist item **Catalog version / last-updated** in §11.
  ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, SchemaID:evidence.schema.json

---

## 12.7 Crews and Subagent Communication Enhancements for Tool Discovery

Tool-discovery crews must follow the reconciled PM crew model rather than older message-board and memory-file assumptions.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-memory-subsystem.md

Rules:
- crew members remain PM child runs.
- crew communication occurs through an attributable crew board when crew mode is enabled.
- crew findings must be persisted through canonical event/storage structures, not `.puppet-master/memory/*` files.
- if crew coordination is unavailable, the system may degrade to independent child runs or a single child, but should disclose that it degraded.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-chat-design.md
## 12.8 Lifecycle and Quality Enhancements for Tool Discovery

Tool-discovery lifecycle and quality features must align with canonical child-run, crew, and blocked-state behavior.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

Rules:
- use canonical blocked payload fields and runtime taxonomy.
- use canonical child-run or crew events instead of active-agent side files.
- continuity for tool-discovery workers comes from handoff bundles and canonical state, not child-memory files.
- targeted reroute, replacement, or cancellation must preserve canonical lineage.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-memory-subsystem.md
## 13. Evidence-in-Chat Contract and Flow (research-evidence-media-chat)

This addendum defines how automation evidence should be captured and surfaced directly in chat (inline images, playable recordings/links, and structured metadata for test runs).

### 13.1 Evidence artifact contract (layout + schema + manifest)

**Canonical run layout (per run):**

```text
.puppet-master/evidence/gui-automation/<run_id>/
  manifest.json
  timeline.jsonl
  summary.md
  checks.json
  media/
    screenshots/
      step-001.png
      step-002.png
    recordings/
      run.webm
      run.mp4            # optional fallback transcode
    traces/
      trace.zip          # optional (framework/tool dependent)
    state/
      step-002-dom.html  # optional state dump
```

**Manifest contract (`manifest.json`):**
- `schema_id`, `run_id`, `scenario_id`, `started_at_utc`, `ended_at_utc`, `status`, `tool_name`, `tool_version`
- `timeline_path`, `summary_path`, `checks_path`
- `artifacts[]` list with stable IDs and media metadata:
  - `artifact_id`, `kind` (`screenshot|recording|trace|state|log`), `relative_path`, `mime_type`, `sha256`, `size_bytes`
  - optional render hints: `width`, `height`, `duration_ms`, `poster_path`
  - optional linking: `step_id`, `test_id`, `timeline_seq`, `created_at_utc`
- `chat_cards[]` (pre-ranked "top evidence") for fast rendering in chat:
  - `title`, `artifact_id`, `step_id`, `reason` (e.g., `assertion_failure`), `priority` (0-100)

**Timeline linkage (`timeline.jsonl`):** each event SHOULD reference `artifact_ids[]` so timeline, summary, and media are joinable without path guessing.

**Schema contract (Resolved):**
- `manifest.json` MUST validate against `Plans/gui_automation_manifest.schema.json` (`SchemaID:pm.gui_automation_manifest.schema.v1`).
- `Plans/evidence.schema.json` remains the evidence bundle schema and is **not** extended by this plan.
ContractRef: SchemaID:pm.gui_automation_manifest.schema.v1, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2

### 13.2 Chat rendering behavior + fallback behavior

**Preferred render order (per artifact):**
1. **Inline image card** for `image/*` screenshots/photos (PNG/JPEG/WebP) using markdown image syntax and alt text.[C5][C6]
2. **Inline video player** for `video/webm` or `video/mp4` when client supports it; include poster and controls.[C4]
3. **Playable link fallback** when inline video fails: show signed/local file link + metadata (`duration`, `size`, `sha256`).
4. **Download link fallback** for traces/zip/state dumps with short description.

**Rendering rules:**
- Always show a compact structured header before media:
  - `Run`, `Scenario`, `Status`, `Failed step`, `Timestamp`, `Tool version`.
- For failed tests, render **first failure screenshot + nearest recording segment** first.
- Limit inline payload size; prefer path/resource references over base64 in normal chat.
- If rendering fails, show deterministic fallback message:
  - `Media preview unavailable. Open artifact: <relative_path> (mime=<mime>, sha256=<hash>).`

**MCP-aware behavior:** if tool responses include MCP image/resource content, client can render directly from typed content (`type: image` or `type: resource`) with MIME-aware handling.[C3]

### 13.3 Tool-call and evidence-capture flow during test execution

**Flow (during automation):**
1. `gui_run_scenario` starts run, creates run folder, initializes `manifest.json` + `timeline.jsonl`.
2. For each action/step:
   - append `step.started` event
   - on checkpoint/failure, capture screenshot; append artifact + `step_id` linkage
   - if recording enabled, keep rolling capture and finalize on run end
   - append `step.passed|step.failed` with `artifact_ids[]`
3. On completion:
   - finalize recording through PM-owned crash-safe Test Capture lifecycle semantics
   - write `summary.md` and `checks.json`
   - optionally write a trace bundle (`trace.zip`) for failed/retried runs
   - finalize manifest status and "chat_cards" selections.
4. Chat adapter reads only `manifest.json` first, then lazily loads referenced artifacts.

**Interop note:** generic Test Capture producers keep attachment metadata (`contentType`, file path) aligned with the PM artifact contract so evidence remains portable across reporters. External Project artifacts retain explicit producer and Project-process attribution.

### 13.4 Validation / Doctor checks for evidence usability

Add **Doctor (Evidence Media)** checks:

1. **Layout check:** required files exist (`manifest.json`, `timeline.jsonl`, `summary.md`) for latest run.
2. **Manifest integrity:**
   - every `artifacts[].relative_path` exists
   - MIME is valid for extension
   - `sha256` matches on disk
   - `timeline` references resolve to declared `artifact_id`
3. **Renderability check:**
   - at least one `image/*` artifact for failed runs
   - if recording enabled, at least one playable `video/webm|video/mp4` artifact or explicit `recording_disabled_reason`
   - fallback link generation succeeds for non-inline artifacts
4. **Chat-card quality gate:** at least one `chat_cards` entry for failure, with non-empty `reason`.
5. **Output:** emit `doctor.evidence_media.checked` event with PASS/FAIL + actionable remediation. This result is check output associated with its evidence artifacts, not a separately persisted EventRecord family (DL-073); existing artifact retention is unchanged.

**Failure severity:**
- Missing manifest/timeline: **FAIL (block release/testing gate)**
- Missing media for failed run: **WARN** (unless policy requires mandatory video)
- Hash mismatch or broken paths: **FAIL**

---

## 14. Live Visualization Execution Architecture (research-live-visualization)

This section defines the deterministic architecture for **non-headless visual execution** so users can watch automation in real time across web, desktop, iOS, and Android while preserving the same evidence contract from §13.

### 14.1 End-to-end flow: tool selection → launch → interaction → evidence capture → chat display

**Unified orchestrator flow (all platforms):**
1. **Select provider/tool profile** from interview + detected stack:
   - `web.browser_program.visible`
   - `web.expert_browser_program.visible` when its policy gates apply
   - `desktop.appium.windows` / `desktop.appium.mac2`
   - `ios.appium.xcuitest.simulator` (optional `ios.xcode.preview`)
   - `android.appium.uiautomator2.emulator`
2. **Preflight checks** run (see §14.2). If any hard dependency fails, degrade per §14.3.
3. **Launch visible target** and emit `live.session.started` with:
   - `run_id`, `platform`, `provider`, `pid/session_id`, `display_target`, `artifact_root`
   - `browser_session_id?` and `session_class?` when the visible target is Browser Program
4. **Execute interactions** through the scenario/action catalog (same contract as headless; only backend driver differs).
5. **Capture evidence in parallel** (timeline + screenshots + optional recording/trace) into the shared runtime artifact pipeline.
6. **Stream progress to chat** with low-latency status cards:
   - current step, pass/fail, latest thumbnail, and open/focus hints for the live target
7. **Finalize run** with `manifest.json`, `summary.md`, `checks.json`, then emit `live.session.completed`.
8. **Render evidence in chat** using §13 media rules (inline image/video + deterministic fallback links).

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/assistant-chat-design.md

**Platform-specific launch contracts:**
- **Web apps:**
  - Browser Program is the PM-native visible browser execution and watchable-automation path. Expert Browser Program adds only policy-gated advanced PM-native actions.
  - BrowserRuntimeService, BrowserWorkspace, BrowserPage, PageGeneration, BrowserAction, and Test Capture are PM-owned contracts. Generic page, locator, action, assertion, wait, and route concepts create no third-party compatibility promise.
  - Existing user browser profiles and protected `AuthBrowserSession` are not attach targets for agents or tools. Authentication that requires protected interaction moves to the human-only flow and produces no DOM, screenshot, console, network, recording, or storage-state capture.
  - Evidence: screenshots, video, trace, and structured snapshot semantics map into the shared PM artifact contract with Browser Program lineage. A generic external Project command/process may contribute separately attributed Test Capture or artifact refs but gains no PM browser authority.
- **Desktop apps (native launch + visible state capture):**
  - Windows: Appium Windows Driver with `appium:app` (launch) or `appium:appTopLevelWindow` (attach existing window).
  - macOS: Appium `mac2` driver for native visible automation.
- **iOS (Xcode previews and/or simulator runs):**
  - Preview mode: Xcode previews for rapid visual iteration of UI states.
  - Automation mode: Appium XCUITest simulator session.
- **Android (emulator-driven runs):**
  - Launch emulator with deterministic AVD profile, then run UiAutomator2 session.
  - Optional direct emulator lifecycle via Android emulator CLI remains valid.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md

### 14.2 Runtime dependencies and environment checks

Add Doctor preflight categories:
- `doctor.live_visualization`
- `doctor.browser.runtime` for BrowserRuntimeService health required by visible Browser Program sessions

**Required checks (deterministic):**
- **Common**
  - Node/npm available where JS-based providers or MCP servers need them
  - writable evidence/runtime artifact path
  - display availability check (`DISPLAY`/Wayland on Linux, desktop session on macOS/Windows) unless the selected provider explicitly supports an alternative
- **Web / Browser Program**
  - PM-managed bundled browser runtime is present, healthy, and version-matched
  - PM browser startup path is healthy for the current desktop session
  - editor-tab browser host and detached browser host can both be validated under the same PM browser abstraction
  - packaging/update/install metadata declares how the selected bundled runtime is installed, updated, verified, cached, removed, and remediated
  - Installer evidence must distinguish current full `/offline` app packaging from "download browser runtime during install" orchestration: Windows `NSIS` copies `puppet-master.exe`, `macOS` `DMG` wraps the app binary/resources, and Linux `DEB`/`/RPM` packages the built binary, desktop entry, and icon until an explicit browser-runtime `/install` bundle policy replaces that baseline.
  - if PM uses `wef`/`cargo-wef`, the auto-downloaded CEF binary distribution is version-pinned and integrity-checked before PM advertises visible browser capability
  - package-size budget for the selected CEF runtime is recorded; roughly ~1 GB additions are surfaced as release/installer metadata rather than hidden Doctor surprises
  - upstream experimental status for a browser wrapper is captured as implementation risk and does not create user-facing experimental runtime toggles
  - target dev server or requested page origin is reachable when the run expects local web content
- **Desktop**
  - Appium server reachable
  - Windows mode: WinAppDriver present/reachable
  - macOS mode: `appium driver list --installed` includes `mac2`
- **iOS**
  - Xcode CLI tools installed, simulator runtime exists
  - Appium XCUITest driver installed; WebDriverAgent prerequisites pass
  - if preview mode is selected, Xcode previews capability is present
- **Android**
  - Android SDK + emulator + adb available
  - requested AVD exists and boots within timeout
  - UiAutomator2 driver installed; device/emulator visible to adb

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md

**Preflight output contract:** emit machine-readable failures as `{ code, severity, dependency, expected, observed, remediation }`.

PM browser runtime failures map to `runtime_unavailable` in requested/effective browser capability disclosure when a PM browser session is involved.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

### 14.3 Coexistence with headless mode (default/CI fallback policy)

Policy:
- **Default local policy:** `visual_mode = auto`
  - prefer visible mode when an interactive desktop session is available
  - fall back to headless if a required visible dependency is missing
- **CI default policy:** `visual_mode = headless` unless explicitly overridden
- **Manual override:**
  - `visual_mode = forced_visible` -> fail fast if visible prerequisites are missing
  - `visual_mode = forced_headless` -> skip all visible launch steps

ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Permissions_System.md

For browser-capable web runs:
- the visible path is Browser Program
- missing PM browser runtime prerequisites surface as `runtime_unavailable`
- forced-visible mode must fail fast rather than silently swapping to a different browser product model
- headless fallback remains valid for CI or explicitly headless flows, but it does not redefine the visible browser UX contract

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md

**Required run metadata fields:**
- `requested_visual_mode` (`auto|forced_visible|forced_headless`)
- `effective_visual_mode` (`visible|headless`)
- `fallback_reason` (nullable string enum such as `missing_display`, `runtime_unavailable`, `simulator_unavailable`, or `emulator_boot_timeout`)

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md

### 14.4 Deterministic additions required in this plan file

Implementation MUST include these concrete schema/config entries:

1. **`InterviewGuiConfig` + `InterviewOrchestratorConfig` fields**
   - `live_visualization_enabled: bool`
   - `visual_mode: "auto" | "forced_visible" | "forced_headless"`
   - `visual_targets: { web?: bool, desktop?: bool, ios?: "preview"|"simulator"|"both", android?: bool }`

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

2. **`GuiToolCatalog` capability flags**
   - `supports_visible_run`
   - `supports_attach_existing` only for non-browser targets whose owner contract permits attach
   - `supports_recording`
   - `requires_display_server`
   - `supports_browser_program_visible`
   - `supports_browser_program_focus_or_reopen`

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Runtime_Artifacts_Panel.md

3. **Test strategy schema extension (additive)**
   - `test_type` includes `visual_web`, `visual_desktop`, `visual_ios`, `visual_android`
   - optional `visual_launch_command`, `attach_command`, and `evidence_capture_mode`

ContractRef: SchemaID:pm.test_strategy.schema.v1, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

4. **Seglog events**
   - `live.session.started`
   - `live.step.updated`
   - `live.artifact.created`
   - `live.session.completed`
   - `live.session.degraded`
   - visible browser runs additionally carry `browser_session_id?` and `session_class?` when the target is Browser Program

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md

5. **Doctor checks**
   - `doctor.live_visualization`
   - `doctor.live_visualization.evidence`
   - `doctor.browser.runtime`

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md

6. **Chat renderer contract**
   - `live_run_card` remains the live status card type
   - open/focus actions for PM browser runs resolve through `browser_session_id` when present rather than raw path guessing
   - artifact links resolve through manifest IDs only

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md

---

## 14.5 Mobile Testing Stacks (research-mobile-testing-stacks)

This section adds concrete, command-level defaults for iOS, Android, and Expo/React Native testing and preview workflows.

### 14.5.1 Practical comparison matrix

| Stack | Primary test frameworks | E2E/device testing | Live preview/emulator tooling | Artifact capture | Puppet Master integration strengths | Limits / caveats |
|---|---|---|---|---|---|---|
| **Swift / iOS** | XCTest (`XCTestCase`, assertions, `measure`) | XCUITest (native) + optional Appium XCUITest driver | SwiftUI `#Preview`, `@Previewable`, Xcode Canvas, iOS Simulator | XCTest attachments (project-side), simulator screenshots, Appium iOS screen recording | Best native signal quality; stable for app-internal assertions; easy simulator orchestration hooks | Needs macOS runners/Xcode; simulator orchestration is Apple-tooling specific |
| **Kotlin / Android** | Jetpack Compose testing (`createComposeRule`, semantics matchers) + Espresso instrumentation | UIAutomator / AndroidX instrumentation, optional Appium UiAutomator2 | Android Emulator + ADB; Compose preview/testing sync behavior | ADB/device screenshots & recordings, framework logs, CI artifacts | Strong for both view-level and device-level Android validation; good headless CI path | Fragmented stack (Compose vs View system); emulator/device matrix still needed |
| **Expo / React Native** | Jest/unit + framework-level integration tests | **Default:** Detox (gray-box, RN aware). **Fallbacks:** Maestro (flow-first) and Appium (cross-platform WebDriver) | Expo CLI (`expo start`, `expo run:ios`, `expo run:android`), simulator/emulator shortcuts (`i`/`a`) | Detox artifacts plugin (screenshots/video/logs), Maestro `takeScreenshot`, Appium screenshot/screen-record APIs | Highest reuse for RN teams; good dev-loop + CI parity; multiple E2E fallback choices | Detox setup can be strict; Expo managed/bare differences must be explicit in plans |

### 14.5.2 Recommended path + fallback per stack

1. **Swift/iOS**
   - **Default:** SwiftUI previews (`#Preview`, `@Previewable`) + XCTest/XCUITest on iOS Simulator.
   - **Fallback:** Appium XCUITest driver where cross-platform automation parity is required.

2. **Kotlin/Android**
   - **Default:** Compose UI tests + Espresso for instrumentation + targeted UIAutomator flows for system-level interactions.
   - **Fallback:** Appium UiAutomator2 for teams standardizing on WebDriver tooling.

3. **Expo/React Native**
   - **Default:** Expo CLI dev flow + Detox for E2E on simulator/emulator with artifacts enabled.
   - **Fallback:** Maestro for fast, declarative smoke flows; Appium for multi-platform automation parity.

### 14.5.3 Concrete workflow snippets to include in generated plans

#### A) Swift / iOS

```bash
# Preview/runtime iteration in Xcode (manual)
# Use #Preview and @Previewable in SwiftUI view files, then iterate in Canvas.

# Run unit/UI tests on simulator (CI or local)
xcodebuild test \
  -scheme MyApp \
  -destination 'platform=iOS Simulator,name=iPhone 16'

# Capture simulator screenshot artifact
xcrun simctl io booted screenshot .puppet-master/evidence/ios/sim.png
```

#### B) Kotlin / Android

```bash
# Run local JVM tests
./gradlew testDebugUnitTest

# Run instrumentation tests (Compose/Espresso/UIAutomator)
./gradlew connectedDebugAndroidTest

# Capture emulator artifacts
adb exec-out screencap -p > .puppet-master/evidence/android/screen.png
adb shell screenrecord /sdcard/test.mp4
adb pull /sdcard/test.mp4 .puppet-master/evidence/android/test.mp4
```

#### C) Expo / React Native

```bash
# Dev server + simulator/emulator loop
npx expo start      # then press i (iOS sim) or a (Android emulator)

# Native run commands (dev builds)
npx expo run:ios
npx expo run:android

# Detox (default E2E)
detox test -c ios.sim.debug
detox test -c android.emu.debug
```

```json
// detox.config.js artifact baseline
{
  "artifacts": {
    "rootDir": ".puppet-master/evidence/detox",
    "plugins": {
      "screenshot": { "enabled": true, "shouldTakeAutomaticSnapshots": true },
      "video": { "enabled": true },
      "log": { "enabled": true }
    }
  }
}
```

#### D) Fallback E2E snippets

```bash
# Maestro
maestro test flows/smoke.yaml

# Appium (driver-managed screenshots/recordings)
# Use session APIs or executeScript mobile commands in test runtime.
```

## 14.6 Preview, Build, Docker, and Actions Contracts

This section defines deterministic Slint-rebuild behavior for Preview/Build actions and their Docker/GitHub Actions integrations.

ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/FinalGUISpec.md#7.2, ContractName:Plans/Project_Output_Artifacts.md

### 14.6.1 Preview controls contract (Dashboard + Orchestrator)

**Required UX surfaces:**
- Dashboard Orchestrator Status card includes `PREVIEW`.
- Orchestrator Progress tab `widget.orchestrator_status` includes `Preview`.

**Deterministic behavior:**
1. Resolve preview target from selected stack and `visual_targets` in run config.
2. Launch one preview session per action press with generated `preview_session_id`.
3. Emit session events and evidence (`manifest.json`, `timeline.jsonl`, screenshot/video when available).
4. Show inline chat evidence card for latest preview state and media.
5. If media cannot be rendered inline, show deterministic fallback with clickable artifact path.

**Reserved UI command IDs (canonical):**
- `cmd.orchestrator.preview_open`
- `cmd.orchestrator.preview_stop`
- `cmd.orchestrator.open_preview_artifact`

ContractRef: UICommand:cmd.orchestrator.preview_open, UICommand:cmd.orchestrator.preview_stop, UICommand:cmd.orchestrator.open_preview_artifact, SchemaID:evidence.schema.json

### 14.6.2 Build controls and artifact reporting contract

**Required UX surfaces:**
- Dashboard Orchestrator Status card includes `BUILD`.
- Orchestrator Progress tab `widget.orchestrator_status` includes `Build`.

**Deterministic behavior:**
1. Build action resolves profile (`native`, `web`, `mobile`, `container`) from project stack + settings.
2. Build runs produce a normalized `build_result` payload with:
   - `build_id`
   - `build_profile`
   - `status`
   - `artifacts[]` (`path`, `kind`, `sha256`, `size_bytes`)
   - `logs_path`
3. GUI shows latest artifact list and "open path / copy path" action.
4. Chat shows concise build summary plus artifact links.

**Canonical output-path examples to preserve in docs/UI copy:**
- Linux installer outputs under `installer/linux/` (existing script contract).
- Multi-platform installer helper reports concrete installer paths per platform.

**Reserved UI command IDs (canonical):**
- `cmd.orchestrator.build_run`
- `cmd.orchestrator.open_build_artifact`

Both IDs are now registered in `Plans/UI_Command_Catalog.md` and wired in `Plans/Wiring_Matrix.production.json`; "reserved" above is historical, and those owners hold the command contracts (noted 2026-11-25).

ContractRef: UICommand:cmd.orchestrator.build_run, UICommand:cmd.orchestrator.open_build_artifact, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/UI_Command_Catalog.md

### 14.7 Docker runtime + DockerHub contract

Docker support is expressed through the Docker Manager surface.

Required Docker Manager contract coverage:
- containers, images, compose, registries, build/bake, Publish / Unraid, and project-focused Kubernetes
- Docker as default runtime mode, Podman as alternate runtime mode inside the same surface
- requested vs effective auth capability disclosure for Docker Hub
- protected missing-repository creation and publish-side-effect separation
- doctor/preflight scopes must differentiate build-only, `compose-run`, and publish workflows, and receipt/deep-link attribution must stay app-wide for Source Control, GitHub Actions, Docker Manager, and Orchestrator surfaces in worktree-heavy projects
- `Plans/Containers_Registry_and_Unraid.md` owns the `Preflight and approval ordering contract`, `Kubernetes enablement rules`, `Kubernetes doctor checks`, `Future-scope placeholders` for registry promotion, drift detection, access intelligence, and project-focused K8s deep linkage, and the `Event registration contract`; `Plans/Contracts_V0.md` remains the registration authority for Docker/Unraid events and Kubernetes event names.

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md

Doctor / preflight rules remain canonical here:
- `doctor.docker.engine`
- `doctor.docker.compose`
- `doctor.docker.buildx`
- `doctor.dockerhub.auth.capability`
- `doctor.dockerhub.repo.access`
- Kubernetes-specific runtime checks when Kubernetes subview actions are invoked

`doctor.registry.auth` is a deprecated alias for DockerHub-specific flows and MUST NOT remain the visible canonical term in surface docs.

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/storage-plan.md

Result payload minima remain authoritative here and must be reused by other docs:
- `docker_auth_result`
- `docker_publish_result`
- `unraid_template_result`

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md

### 14.8 GitHub Actions settings + generation contract

GitHub Actions generation and readiness must align with the live GitHub Actions surface.

Required Settings > Advanced coverage:
- workflow template selection
- trigger and matrix controls
- required-secrets readiness checklist
- preview/apply generation flow

Required GitHub Actions surface alignment:
- generated workflows are visible from the `Workflows` subview
- current-branch run behavior and workflow dispatch use the same repository and branch context
- admin readiness for secrets, variables, and environments reuses the same capability/auth model as the live GitHub Actions Settings subview
- `doctor.actions.workflow-ready` remains the canonical readiness gate for workflow generation/apply flows
- repository workflow files under `.github/workflows/` / `github/workflows/` are the runtime source of truth after preview `/save` or apply; `generated-workflow` and generated required-secrets `/configuration` lists are historical hints and must not override current repo `/worktree` workflow `YAML`, hosted `/variables/environments`, or `GitHub Actions > Current Branch` context
- repo-level Actions `/admin` operations create project-scoped `/receipt` records for secret `/update/delete`, variable `/update/delete`, environment `/update/delete/update-rules`, workflow pin `/unpin`, and readiness-check execution; receipts may `/link` a `run_id` through `github_api` evidence but never store secret values or reversible `value-derived` material

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/FinalGUISpec.md

### 14.9 Automation migration contract (Iced-era tool to Slint-era tooling)

The existing Iced automation implementation remains a reference pattern, while rewrite deliverables target Slint runtime semantics.

**Required migration boundaries:**
- Keep evidence schema compatibility (`manifest/timeline/media`) across automation backends.
- Introduce backend abstraction so preview/build automation can run with Slint UI surfaces.
- Keep headless and visible modes both supported in the new backend.
- Preserve doctor/preflight checks for automation dependencies and media capture capability.

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/FinalGUISpec.md#2, ContractName:Plans/Contracts_V0.md#EventRecord, SchemaID:evidence.schema.json

### 14.10 Doctor and preflight matrix

The Slint rebuild must expose deterministic readiness checks before Preview/Build/Docker/Actions flows execute.

| Check ID | Scope | Required signal | Failure behavior |
|---|---|---|---|
| `doctor.preview.visual-runtime` | preview | Display/runtime dependency available for selected mode (`visible` vs `headless`) | Block preview start; show explicit missing dependency and fallback option |
| `doctor.mobile.ios-simulator` | mobile iOS | Simulator toolchain reachable (`xcodebuild`, `simctl`) | Mark iOS preview/test path unavailable; suggest fallback target |
| `doctor.mobile.android-emulator` | mobile Android | Emulator/ADB reachable | Mark Android preview/test path unavailable; suggest fallback target |
| `doctor.docker.engine` | docker local | Docker daemon reachable and responsive | Block docker preview/build path; show remediation steps |
| `doctor.docker.compose` | docker local | Compose config resolves and service graph validates | Block compose launch; show config error details |
| `doctor.dockerhub.auth.capability` | docker publish | DockerHub auth validated into the requested effective capability set | Block publish; preserve local build results |
| `doctor.actions.workflow-ready` | GitHub Actions | Workflow template validates and required secrets are declared | Block workflow apply; show missing/invalid fields |
| `doctor.evidence.media` | evidence/chat | Manifest + media artifacts are readable and hash-valid | Keep run result, mark evidence degraded with explicit fallback message |
| `doctor.browser.runtime` | BrowserRuntimeService | PM-managed bundled CEF-class runtime is present, healthy, version-matched, and backed by packaging/update/install metadata; `wef`/`cargo-wef` auto-downloaded CEF cache passes integrity checks when that path is selected | Mark Browser Program sessions unavailable with `runtime_unavailable`; show remediation and keep source/native surfaces usable |
| `doctor.mcp.context7` | MCP / docs | Context7 enablement is on and a usable key resolves from env or credential store; server can list tools | Keep run usable, but mark Context7-backed tools unavailable and surface remediation |
| `doctor.mcp.provider-ready` | MCP / provider bridge | For each selected provider, MCP bridge/adapters are present and the configured server set exposes the expected tool names | Mark MCP-backed tools unavailable for that provider; do not silently advertise missing tools |
| `doctor.websearch.cited` | cited web search | `websearch_cited` result contract passes a dry-run/provider health check for the configured provider order | Keep run usable, but disable cited web search with explicit config/auth/timeout reason |
| `doctor.gui.custom-headless` | custom GUI tool | When `plan_custom_headless_tool = true`, configured tool path exists, is executable, and produces canonical evidence layout | Mark custom headless path unavailable and point to config/evidence contract remediation |
| `doctor.gui_tool_catalog.freshness` | framework tool catalog | Base catalog version plus overlay `last_updated` metadata are present and readable | Keep run usable, but warn that tool recommendations may be stale and show the recorded snapshot date |
| `doctor.media.ability` | one media ability | Chosen model, account, stored key, quota left and last verified state are read; no media is made | Show what is missing and offer the route's own Verify; keep other abilities usable |
| `doctor.bsd.advisor` | Back Seat Driver | The chosen advisor answers one short request within the time limit; `expensive_explicit` | Show the model and the reason; runs go on without advice |
| `doctor.web.ability` | one web ability | One small request is answered by a service of that ability, and the outcome names it; `expensive_explicit` | Name each service that refused and why; keep other abilities usable |
| `doctor.permissions.valid` | permission rules of one scope | No rule is broken, contradicting or never applying (`Plans/Permissions_System.md#PS-170`) | Name the rules and the one that decides now; change nothing |
| `doctor.update.readiness` | this computer | Update address answers, newest signature can be verified, and a version to go back to is stored | Name the missing part; download and install nothing |
| `doctor.backup.destination` | one backup destination | Destination answers, its sign-in is accepted, and the room left and the newest backup there are read; nothing is written | Name the destination and the step that failed, with the newest backup it is known to hold; other destinations stay usable |
| `doctor.backup.policy` | the backup schedule of this server | Whether automatic backups are on or off, the last and the next one, and how long backups are kept; off is a choice and no fault | Name a planned backup that did not run and why, and lead to its button; start none |
| `doctor.backup.snapshot` | the newest complete backup | Its time, whether it is complete, and when it was last verified | Say that there is none, that it is not complete, or that it was never verified, each as its own finding; verify and restore nothing |
| `doctor.backup.recovery_set` | the recovery kit | Whether the kit was saved and when it was last tested, from its public status; the kit and its key are never read | Say Never saved or Saved, never tested, and lead to the button for it |
| `doctor.notifications.destination` | one alert destination | Address and key are stored, the service answers, and at least one event goes there; no message is sent | Name the destination and what is missing, and offer its own Test, which does send a message |
| `doctor.persona.valid` | one Persona or one crew | The record is valid, every tool and skill it names exists, its text has no open placeholder and no secret, and a crew has at least two members that exist, none twice, and at most one lead | Name the Persona or crew and the field; change nothing and keep the others usable |
| `doctor.history.readable` | one part of History: activity, sessions, artifacts or keep-for rules | Its records can be read, each artifact that should exist has its content with the right hash, and each keep-for rule is valid | Name the part and how many entries are hit, and lead to Storage health; a place that cannot be reached is named as not reached, and what lies there does not count as lost; repair and delete nothing |
| `doctor.provider.service` | one AI service with its accounts | Its program is installed where it needs one, each account is signed in, models are listed, and one small request is answered by an account that is not at its limit; `expensive_explicit` | Name the account and the step: not installed, needs sign-in, at its limit until a time, or no answer; send no request with an account at its limit |
| `doctor.free_route.ready` | one free route | Its service is set up, it is still free, and one small request is answered; `expensive_explicit` | Show the one reason that MS-121 puts first; the route keeps its place and its switch |
| `doctor.server.reachable` | one server | cmd.server.test_connection passes, the project's files are where they are expected, and work can start there | Name the server and the step, and lead to its page; move no files and no work |
| `doctor.client.paired` | one paired device | Its pairing is valid and not over, its rights are read, and the time it was last seen is shown; nothing is sent to it | Say Not seen since that time, or Pairing is over with New code; a device that is only switched off is no fault |
| `doctor.skill.valid` | one skill | Its SKILL.md can be read, has a name and a description, and everything it needs is there and allowed | Name each missing need and lead to its page; Needs permission leads to Allow |
| `doctor.source_control.service` | one connected code service | cmd.integration.connection.test passes: the service answers, the account is valid and what it may do is read; push access is read and not tried | Name the service, the account and the missing right; other services stay usable. A service that is not connected is not checked |
| `doctor.source_control.tool` | one local tool, such as Git, Jujutsu or Git LFS | Its program is found on the computer where the project runs, its version is new enough, and it answers a command that only reads | Name the tool, the path and the version that is needed |
| `doctor.testing.setup` | the test setup of this project | Test and debug profiles can be read, the test runner is found, and the folder for proof can be written; no test is run | Name the profile, the runner or the folder |
| `doctor.testing.tools` | the build tools and test runners on one computer | Each tool that the test profiles of this project name is found on the computer where they run, and tells its version; no build and no test is run | Name each tool that is missing or too old, with the version that is needed; install nothing |
| `doctor.testing.debug_profile` | one debug profile | Its debugger is installed, its program and working folder exist, and every value it needs is set; the program is not started | Name the debugger, the path or the value; change nothing in the profile |
| `doctor.toolchain.language_server` | one language server | Its program is found, it answers the first message, and the open project has a file that shows where it starts; at a program that is still being typed, and without an open project, only the first two; the server is ended afterwards unless it ran before | Name the step and the path; offer to install nothing |
| `doctor.toolchain.formatter` | one formatter | Its program and its settings file are found, and it formats a small sample of its own; at a program that is still being typed, only that the program is found and answers; no file of the project is changed | Name the step, and show the message of the program |

ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:Plans/FinalGUISpec.md#74-settings-unified, ContractName:Plans/newtools.md#13-evidence-in-chat-contract-and-flow-research-evidence-media-chat, SchemaID:evidence.schema.json

### 14.10A Debug automation and diagnostic tooling

Tool discovery for Debug Mode must cover more than browser automation. The platform needs enough metadata to select reproduction, instrumentation, trace, and verification tooling automatically.

Debug target mapping rules:
- When the user points Debug Mode at an app or website, PM classifies the target as workspace-built (`/workspace`), browser/website, or black-box binary/app before choosing tooling. Workspace-built targets may combine temporary server/workspace instrumentation with the local collector; browser/website targets use Browser Program or policy-gated Expert Browser Program for repro automation and permitted console, network-summary, PageRepresentation, and screenshot evidence. For black-box targets or user-pasted artifacts where source instrumentation is unavailable, inputs are attach logs, DAP/session tooling, external captures, and attach-to-chat bundles.
- The Debug target registry records the selected target shape, including launch config, URL, attach PID for non-browser targets, BrowserSession, or imported evidence bundle; PM routes each registered target to the collector through log sink, Browser Program actions, DAP adapter, or manual attach intake as applicable.
- The grounded PM Debug core is **H + I + J + E + A**: H points PM at a target; I keeps debug inside the overlay/runtime architecture instead of creating a new runtime mode; J sends evidence through the existing runtime-artifact and seglog pipeline; E covers assistant/session inspection; and A allows temporary instrumentation in MVP only under an explicit instrumentation contract. MVP web/debug repro uses **Browser Program**; process/test/dev-server correlation uses `dev_session_id` and existing `output-problems-ports` linkage, including `/test/dev-server` loops. Classical DAP debugging remains a separate related adapter/surface rather than the primary web repro mode. Temporary instrumentation remains in MVP only when the instrumentation contract covers visibility, cleanup, rollback, failure handling, evidence routing, and failed-cleanup escalation.
- Research-grade adapters are explicit advanced options: DAP/session tools with debugger perturbation in the InspectCoder direction, and execution trace to LLM analysis in the snooper-style direction. They are useful evidence and remediation accelerators, but higher novelty and implementation risk keep them behind normal target-registry and policy checks.
- Browser/session automation defaults to an ephemeral automation profile/session. If a target requires authentication and no valid automation session exists, Debug moves to `attention_required` rather than silently reusing an unrelated user profile.
- PM browser automation has no external browser backend, attach bridge, MCP route, or compatibility surface. A user Project's independent browser test process remains generic external Project activity and cannot receive BrowserWorkspace, BrowserPage, BrowserControllerLease, or protected AuthBrowserSession authority.
- tool-emitted debug evidence enters chat only through a bounded, user-visible attach model. Ordinary browser capture remains explicit-user-attach, while active Debug investigations may attach agent/session traces and runtime bundles automatically or semi-automatically only when the visible debug-context rules allow it.

#### Enterprise host/trust policy, host declaration preflight, and governance denials

Debug, MCP, custom-plugin, networked-tool, `/shell/debugger`, and `/tunnel/browser` actions run through shared `/trust/proxy/governance` preflight before execution. Every `/custom/plugin/networked` tool profile declares contacted hosts and `/domains` before dispatch; if a run expands to an undeclared host, domain, proxy target, or remote authority, the action returns `blocked_preflight` rather than silently broadening the session permission. Governance denials preserve a machine-readable `deny-code` family for GitHub, registry, Kubernetes, and runtime host-policy checks, while the older permission-era source wording is lineage only. Host/trust decisions that are meant to survive restart must be explicit `/durable` permission or trust records, not inferred from a transient debug run.

#### Debug automation profile instrumentation scope

The Debug automation profile classifies temporary instrumentation scope as exactly `env_config_activation`, `ephemeral_tool_install`, `wrapper_launcher`, `temporary_source_patch`, and `debugger_or_profiler_attach`. Each scope records whether the change is temporary or durable, the expected cleanup path, the sensitive-runtime impact, and the recovery behavior if cleanup fails. `wrapper_launcher` and `debugger_or_profiler_attach` are stricter than read-only inspection because they can perturb process timing, credentials, environment, or attach permissions; `temporary_source_patch` requires a revert path before execution; `ephemeral_tool_install` requires an install location, provenance, and cleanup path before dispatch.

Required discovery outputs are:
- preferred local or remote dev/test runner
- browser automation stack and visibility mode support
- structured log and trace collectors
- source-map or symbolization support where relevant
- DAP adapter availability for the target language/runtime
- temporary instrumentation install / rollback path when framework-native tracing is missing
- target discovery / environment preparation capability that detects stack/runtime, prepares dev session, browser session, debugger attach, or imported bundle intake, and installs/activates tracers or debug tooling when required by the selected policy

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/GitHub_Integration.md

Selection order:
- project-native or repo-declared tooling first
- already-installed environment tooling second
- temporary, investigation-scoped tooling /install only when a cleanup path exists and policy allows it
- imported evidence bundles and manual attach remain fallback inputs, not the primary happy path
- escalation continues through non-invasive readback/capture, permitted non-invasive tracers or debugger attachments, temporary instrumentation patches only after lower tiers are insufficient, tentative durable fix, automated verification, and instrumentation removal; unresolved cleanup enters explicit cleanup-recovery before any new mutation-capable loop starts

ContractRef: ContractName:Plans/MiscPlan.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/assistant-chat-design.md

Additional doctor checks for Debug Mode:

| Check ID | Scope | Required signal | Failure behavior |
|---|---|---|---|
| `doctor.debug.browser-runtime` | web/debug | Browser runtime and visible automation path are available | keep Debug usable, but hide browser-target automation and explain fallback |
| `doctor.debug.dap-adapter` | debugger | Target DAP adapter or equivalent inspect bridge is reachable | keep investigation usable, but mark classical debugger attach unavailable |
| `doctor.debug.log-trace-pipeline` | evidence | Structured log or trace capture path is readable and bounded | keep run usable, but mark evidence degraded with explicit reason |
| `doctor.debug.instrumentation-scope` | instrumentation | Temporary instrumentation can be written and later removed within declared scope | block instrumentation step and fall back to non-invasive evidence capture |
| `doctor.debug.remote-host` | remote | Remote host satisfies required CLI / tracer / permission prerequisites for PM-managed debug actions | keep thread usable, but block remote debug execution and show remediation |

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

## 15. References

- **AGENTS.md:** DRY Method, widget catalog, platform_specs, Pre-Completion Verification Checklist; headless rendering (tiny-skia), automation (headless runner, action catalog); Context7 MCP; platform CLI commands.
- **Plans/interview-subagent-integration.md:** Interview phases (Testing & Verification), PM-native browser test strategy, Phase 5 document generation, DRY for interview code (§5.2).
- **Plans/orchestrator-subagent-integration.md:** Interview config wiring, test strategy loading in prompts; CLI-native subagent invocation and platform capability manager (§Strategy 4, Subagent Invoker).
- **puppet-master-rs/src/interview/test_strategy_generator.rs:** TestStrategyConfig, TestItem, write_test_strategy, test-strategy.md / test-strategy.json.
- **puppet-master-rs/src/core/prompt_builder.rs:** Load test strategy into iteration context.
- **puppet-master-rs/src/automation/:** Headless runner, action catalog, evidence (timeline, summary).
- **MCP / Context7:** Context7 API keys (https://context7.com/docs/howto/api-keys): Bearer token in `Authorization` header. Cursor CLI MCP (https://cursor.com/docs/cli/mcp); Claude Code MCP (https://code.claude.com/docs/en/mcp); Codex MCP (https://developers.openai.com/codex/mcp). Puppet Master owns MCP centrally per §8.2; `DirectApi` providers do not rely on provider-side MCP config files.
- **[C3] MCP typed content (image/resource) and tool outputs:** https://modelcontextprotocol.io/specification/2025-11-25/server/tools
- **[C4] HTML video with multi-source + fallback link:** https://github.com/mdn/content/blob/main/files/en-us/web/html/reference/elements/video/index.md
- **[C5] CommonMark image syntax (`![alt](url)`):** https://spec.commonmark.org/0.31.2/index
- **[C6] `img` alt/fallback behavior:** https://github.com/mdn/content/blob/main/files/en-us/web/html/reference/elements/img/index.md
- **[LV3] Context7 MCP - Appium desktop setup (`appium setup desktop`, `mac2`, screenshot API):** https://github.com/appium/appium/blob/master/packages/appium/docs/en/reference/api/webdriver.md
- **[LV4] Context7 MCP - Appium Windows driver (`app`, `appTopLevelWindow` attach):** https://github.com/appium/appium-windows-driver/blob/master/README.md
- **[LV5] Context7 MCP - Appium XCUITest simulator capability sets + screen recording:** https://appium.github.io/appium-xcuitest-driver/latest/reference/execute-methods
- **[LV6] Apple Developer - Xcode previews:** https://developer.apple.com/documentation/xcode/previewing-your-apps-interface-in-xcode
- **[LV7] Context7 MCP - Appium UiAutomator2 emulator capabilities + MediaProjection recording:** https://github.com/appium/appium-uiautomator2-driver/blob/master/README.md
- **[LV8] Android Developers - emulator command line:** https://developer.android.com/studio/run/emulator-commandline
- **[MOB1] Apple SwiftUI docs (`#Preview`, `@Previewable`, previews in Xcode):** https://developer.apple.com/documentation/SwiftUI/documentation/swiftui/preview%28_%3Abody%3A%29 ; https://developer.apple.com/documentation/swiftui/previewable%28%29 ; https://developer.apple.com/documentation/SwiftUI/documentation/swiftui/previews-in-xcode
- **[MOB2] XCTest basics and CLI selection (Context7: swift-corelibs-xctest):** https://context7.com/swiftlang/swift-corelibs-xctest/llms.txt ; https://github.com/swiftlang/swift-corelibs-xctest/blob/main/README.md
- **[MOB3] Appium XCUITest driver capabilities and WDA attach guidance:** https://appium.github.io/appium-xcuitest-driver/latest/reference/capabilities ; https://appium.github.io/appium-xcuitest-driver/latest/guides/attach-to-running-wda
- **[MOB4] Jetpack Compose testing (synchronization, semantics, APIs):** https://developer.android.com/develop/ui/compose/testing/synchronization ; https://developer.android.com/develop/ui/compose/testing/common-patterns ; https://developer.android.com/develop/ui/compose/testing/apis
- **[MOB5] Android testing samples (Espresso + UiAutomator):** https://github.com/android/testing-samples/blob/main/README.md
- **[MOB6] Expo dev/build workflows (`expo start`, `expo run:*`):** https://docs.expo.dev/develop/development-builds/use-development-builds ; https://docs.expo.dev/develop/development-builds/expo-go-to-dev-build ; https://docs.expo.dev/bare/using-expo-cli
- **[MOB7] Detox artifacts and simulator/emulator run configs:** https://github.com/wix/detox/blob/master/docs/config/artifacts.mdx ; https://github.com/wix/detox/blob/master/docs/guide/developing-while-writing-tests.md
- **[MOB8] Maestro cloud/CI + flow screenshot capture:** https://github.com/mobile-dev-inc/maestro-docs/blob/main/cli/cloud.md ; https://context7.com/mobile-dev-inc/maestro-docs/llms.txt
- **[MOB9] Appium screenshot/screen-record APIs and mobile execute commands:** https://github.com/appium/appium/blob/master/packages/appium/docs/zh/guides/migrating-2-to-3.md ; https://context7.com/appium/appium/llms.txt
- **[DOCKER1] Docker Build and Push Action (`build-push-action`):** https://github.com/docker/build-push-action
- **[DOCKER2] Docker Login Action (`login-action`):** https://github.com/docker/login-action
- **[DOCKER3] Docker Setup Buildx Action (`setup-buildx-action`):** https://github.com/docker/setup-buildx-action
- **[DOCKER4] Docker Scout Action (`scout-action`):** https://github.com/docker/scout-action
- **[DOCKER5] Docker CLI reference:** https://docs.docker.com/reference/cli/docker/
- **[DOCKER6] Docker VS Code extension (reference patterns only):** https://github.com/docker/vscode-extension

### 14.7A DockerHub browser auth, repository management, and Unraid publishing addendum
#### Validation and side-effect boundary matrix

This subsection is authoritative for Build vs Push vs Unraid follow-on behavior.

- `doctor.docker.engine`, `doctor.docker.compose`, `doctor.docker.buildx`, and `doctor.dockerhub.auth.capability` block local Docker build/publish entry points when failing.
- `doctor.dockerhub.repo.access` blocks remote image push when the selected namespace/repository cannot be read or created as required.
- `doctor.unraid.template-repo` does **not** block local Docker image push; it blocks only managed template-repo update / commit / push stages.
- `doctor.unraid.ca-profile` in `needs_review` state does **not** block local Docker image push; it blocks auto-push of the managed template repo and requires visible remediation.
- `push_policy = after_build` MUST dispatch `cmd.orchestrator.push_image` as a separate remote side-effect step after a successful local build result exists.
- Permission-guard or confirmation blocks MUST resolve to `*.blocked` outcomes, not `*.failed`, so runtime failure remains distinct from intentional non-execution.

#### Normative override for §14.7

This subsection is authoritative wherever §14.7 still reads like a PAT-only contract.

- Supported `requested_auth_mode` values are at least `browser` and `pat`.
- Validation MUST resolve requested auth into:
  - `effective_auth_provider_state`
  - `effective_capabilities[]`
  - validated account identity
  - degraded reason when capability is partial
- Namespace/repository discovery and repository creation MUST use the validated effective capability set; the app MUST NOT assume browser login or PAT implies full management access.
- If publish is requested and the target repository does not exist, repository creation MUST follow PS-146/147 authority with the actual namespace, repository, and privacy and a private default. In Regular, explicit confirmation is mandatory when exact-effect approval is absent. Admitted YOLO/autonomy behavior or an exact build grant uses the same creation writer with typed mode/grant authority, without another ordinary yes or a fabricated human confirmation. Capability, trust, FileSafe, secrets, currentness and unknown-effect reconciliation remain required.
- Successful publish produces `docker_publish_result`; successful follow-on XML generation / template repo update produces `unraid_template_result`.

#### Canonical doctor / preflight additions for DockerHub + Unraid

#### Canonical doctor ID and action-scope override

- `doctor.registry.auth` is deprecated for DockerHub-specific flows and MUST be treated as an alias of `doctor.dockerhub.auth.capability` only until old references are removed.
- Build-only actions require `doctor.docker.engine` and `doctor.docker.buildx`; they do not require `doctor.docker.compose` or runtime port-availability checks unless the selected build path depends on compose.
- Run/preview actions require `doctor.docker.compose` when compose is the selected runtime path and require port-availability checks only when a user-facing access URL is expected.
- Publish requires `doctor.dockerhub.auth.capability` and `doctor.dockerhub.repo.access`; publish MUST NOT fail solely because compose validation is irrelevant to the selected publish path.

| Check ID | Scope | Required signal | Failure behavior |
|---|---|---|---|
| `doctor.docker.buildx` | docker build | Buildx reachable and usable for the selected build path | Block container build/publish; show remediation |
| `doctor.dockerhub.auth.capability` | docker auth | Requested auth validates into effective capability set and account identity | Block repo browsing/creation/publish; show degraded reason |
| `doctor.dockerhub.repo.access` | docker publish | Selected namespace/repository can be read or created as required | Block publish; preserve local build result |
| `doctor.unraid.template-repo` | unraid managed publishing | Template repo path/remote/branch settings validate and working copy state is safe | Block managed follow-on push/update; keep local publish result |
| `doctor.unraid.ca-profile` | unraid maintainer metadata | `ca_profile.xml` exists or can be generated and any missing public metadata is surfaced as review-required | Allow local generation with warning; block auto-push while review is required |

#### Result payload minima

- `docker_auth_result` MUST include: `requested_auth_mode`, `effective_auth_provider_state`, `effective_capabilities[]`, `effective_account_identity`, `last_validation_timestamp`, `last_validation_host`, `degraded_reason?`
- `docker_publish_result` MUST include: `publish_result_id`, `registry_host`, `namespace`, `repository`, `tags[]`, `digests[]`, `platforms[]`, `sanitized_logs_path`
- `unraid_template_result` MUST include: `publish_result_id`, `template_xml_path`, `template_repo_id`, `maintainer_slug`, `commit_status`, `push_status`, `ca_profile_state`, `review_state`

`unraid_template_result.commit_status` enum:
- `not_attempted`
- `committed`
- `skipped_unrelated_changes`
- `failed`

`unraid_template_result.push_status` enum:
- `not_attempted`
- `skipped_auto_push_disabled`
- `push_in_progress`
- `completed`
- `failed`

`unraid_template_result.review_state` enum:
- `clean`
- `needs_review`

`unraid_template_result.ca_profile_state` enum:
- `existing_user_managed`
- `auto_generated_needs_review`
- `project_override_active`

This addendum expands §14.7 so Docker support is first-class rather than limited to basic runtime defaults.

**Normative separation of responsibilities:**
- Use Docker CLI / Buildx for local runtime, image build, login, and push execution.
- Use Docker Hub API only for namespace/repository discovery and repository creation when Puppet Master needs app-managed listing/creation behavior.
- Do not treat DockerHub as a storage location for Unraid XML.

**Expanded runtime/publish flow:**
1. Detect whether the active project is Docker-related.
2. Resolve `requested_auth_mode` and validate `effective_capabilities`.
3. Allow browser/device login or PAT-based auth, with PAT remaining the recommended explicit path.
4. If push is requested and the target repository is missing, evaluate PS-146/147 authority for creation, showing namespace, repository name, and privacy with a private default. Regular uses its mandatory confirmation dialog when exact-effect approval is absent; admitted YOLO/autonomy modes or an exact build grant use the same writer with typed authority and no fabricated human confirmation.
5. Build with `docker buildx build`.
6. Run containers for preview/testing when requested and surface user-facing access points when available.
7. Push to DockerHub using the selected namespace/repository/tag set.
8. After successful publish, generate/update Unraid XML by default unless the user disabled it.
9. If managed template-repo workflow is enabled, update the template repo, auto-commit by default, and expose a one-click push UI action while keeping auto-push disabled by default.

**Doctor/preflight additions required by this addendum:**
- `doctor.docker.buildx` — Buildx reachable and usable for the selected build path.
- `doctor.dockerhub.auth.capability` — requested auth validated into effective capability set.
- `doctor.dockerhub.repo.access` — selected namespace/repository can be read, selected, or created as required.
- `doctor.unraid.template-repo` — template repo configuration is valid when managed template publishing is enabled.
- `doctor.unraid.ca-profile` — `ca_profile.xml` exists or can be generated and is surfaced as needing review when auto-generated.

**Evidence/result contract additions:**
- `docker_auth_result` records requested mode, effective capability set, account identity, validation timestamp, and degraded reason if any.
- `docker_publish_result` records registry host, namespace, repository, pushed tags, digest(s), platform list, and sanitized logs path.
- `unraid_template_result` records XML output path, target template repo, maintainer folder, commit status, push status, and whether `ca_profile.xml` was auto-generated or user-edited.

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md, PolicyRule:no_secrets_in_storage, SchemaID:evidence.schema.json

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/newtools.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### N2-002 - Plan-Only GUI Testing Scope

```yaml
plan_unit_id: N2-002
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Plans/newtools.md is a plan document only for interviewer GUI/testing tool discovery, headless GUI testing/debug logs, and test strategy integration. The single rollout includes Doctor platform versions, MCP Doctor check, and catalog version coverage.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: plan_only_gui_testing_scope
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: plan_only_gui_testing_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0002
preserved_exact_tokens:
- PLAN DOCUMENT ONLY
- Doctor platform versions
- MCP Doctor check
- catalog version
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-003 - Rewrite Tool Registry And Event Alignment

```yaml
plan_unit_id: N2-003
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Tool discovery, permissions, validation, execution results, storage, latency, errors, analytics, and dashboard rollups align to the central tool registry, policy engine, unified event model, and seglog -> projections through redb/Tantivy.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An agent-usable tool attempt passes through the canonical policy engine for permission and validation before execution or rejection."
- "Per-tool count, latency and error in the executed-tool rollup derive from tool.invoked records already present in the seglog. A denied call without a tool.invoked record contributes no error to that rollup."
- "The Usage page can render the executed-tool rollup without scanning raw seglog events."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rewrite_tool_registry_event_alignment
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: rewrite_tool_registry_event_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0003
preserved_exact_tokens:
- central tool registry + policy engine
- unified event model
- seglog -> projections (redb/Tantivy)
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
```

### N2-004 - Slint Delivery And Provider Auth Alignment

```yaml
plan_unit_id: N2-004
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: UI wiring is Slint-era only, no legacy Iced runtime wiring is required. Subscription-first auth preserves Gemini Direct gemini, Antigravity CLI as the active Google-owned CLI-runtime route, key-exception semantics where supported, and gemini_cli only as retired/source-lineage vocabulary while retiring stale one-provider mixed-account Gemini wording.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: slint_provider_auth_alignment
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: slint_provider_auth_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0003
preserved_exact_tokens:
- Slint
- no legacy Iced runtime wiring
- Gemini Direct
- gemini
- Antigravity CLI
- Gemini CLI
- gemini_cli
- key-exception
- mixed-account
negative_constraints:
- Legacy Iced runtime wiring is not required for this task.
- Do not preserve Gemini CLI or gemini_cli as an active provider route.
compatibility_only_notes:
- Deliverables remain Plans-folder documentation updates for the Slint rebuild.
- Gemini CLI and gemini_cli are retained only as retired/source-lineage vocabulary.
stale_retired_dispositions:
- Stale one-provider mixed-account Gemini wording is retired in favor of Gemini Direct plus Antigravity CLI, with Gemini CLI active-provider wording retired.
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
```

### N2-005 - Route/View-State Target Identity Boundary

```yaml
plan_unit_id: N2-005
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: cmd.source_control.switch_subview remains a /view-state command. Repo, worktree, /worktree/compare, route/open target identity, and the runtime object envelope remain the operational target identity owners.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: route_view_state_target_identity_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: route_view_state_target_identity_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0004
preserved_exact_tokens:
- cmd.source_control.switch_subview
- /view-state
- /worktree/compare
- route/open contract
negative_constraints:
- Tooling summaries must not let shell view commands become target identity owners.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-006 - Open-Resolution And Automation Defaults

```yaml
plan_unit_id: N2-006
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Open-resolution focus resolves through shared object/surface routing. regular, visual_mode, visual_mode = auto, optional HITL, and /HTE-by-default remain one automation-first mode policy with compact status chips, icons, detail, deep-link pivots, surface identity, and sub-selection focus.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "regular, visual_mode, visual_mode = auto, optional HITL and /HTE-by-default all resolve from the single automation-first mode policy rather than from per-surface modes."
- "An open-resolution focus resolves through the shared object and surface routing, and the resolved target carries a surface identity and a sub-selection focus."
- "A local visual run keeps the automation-first posture instead of turning it off for the surface."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: open_resolution_automation_defaults
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: open_resolution_automation_defaults
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0004
preserved_exact_tokens:
- /open-resolution
- regular
- visual_mode
- visual_mode = auto
- /HTE-by-default
- /icons
- /detail
- /surface
- /sub-selection
negative_constraints:
- Local visual runs must not defeat the automation-first posture.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-007 - DRY Method Compliance Anchor

```yaml
plan_unit_id: N2-007
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: All implementation in this plan follows Primitive:DRYRules and Plans/DRY_Rules.md#7.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dry_method_compliance_anchor
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: dry_method_compliance_anchor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0005
preserved_exact_tokens:
- DRY Method Compliance
- Primitive:DRYRules
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### N2-008 - Platform And Subagent Registry DRY

```yaml
plan_unit_id: N2-008
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Implementation uses platform_specs:: and subagent_registry:: helpers and never hardcodes platform CLI commands, binary names, models, auth, capabilities, or subagent names.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: platform_subagent_registry_dry
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: platform_subagent_registry_dry
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0006
preserved_exact_tokens:
- 'platform_specs::'
- 'subagent_registry::'
- DRY:DATA:subagent_registry
negative_constraints:
- Never hardcode platform CLI commands, binary names, models, auth, capabilities, or subagent names.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/orchestrator-subagent-integration.md'
```

### N2-009 - GuiToolCatalog SSOT

```yaml
plan_unit_id: N2-009
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: DRY:DATA:gui_tool_catalog is the single source of truth for framework/tool data. Tool names, installation paths, and framework-specific behavior are not duplicated in views, prompts, or flow logic.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_tool_catalog_ssot
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_tool_catalog_ssot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0006
preserved_exact_tokens:
- DRY:DATA:gui_tool_catalog
- Tool/Framework Data -- Single Source of Truth
negative_constraints:
- Never hardcode tool names, installation paths, or framework-specific behavior.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### N2-010 - Reusable Tagging And Widget Reuse

```yaml
plan_unit_id: N2-010
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Reusable functions, data structures, widgets, and helpers are tagged. New interview UI checks docs/gui-widget-catalog.md, reuses src/widgets/, and requires UI-DRY-EXCEPTION for bespoke UI.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: reusable_tagging_widget_reuse
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: reusable_tagging_widget_reuse
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0006
preserved_exact_tokens:
- DRY:FN
- DRY:DATA
- DRY:WIDGET
- DRY:HELPER
- docs/gui-widget-catalog.md
- src/widgets/
- UI-DRY-EXCEPTION
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### N2-011 - Non-Web GUI Testing Summary

```yaml
plan_unit_id: N2-011
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Browser Program and policy-gated Expert Browser Program are the only PM-native web browser automation and testing paths. Native/framework GUIs such as Iced, Dioxus, Qt, Electron, and Tauri need discoverable existing tools or a custom headless GUI tool with full debug logs; independent user Project test runners remain generic external Project processes.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Web browser automation and testing run only through Browser Program or the policy-gated Expert Browser Program, with no third PM-native browser path."
- "A native or framework GUI such as Iced, Dioxus, Qt, Electron or Tauri is served by a discoverable existing tool or by a custom headless GUI tool that writes full debug logs."
- "An independent user Project test runner runs as a generic external Project process rather than as a PM GUI automation path."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: non_web_gui_testing_summary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: non_web_gui_testing_summary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0008
preserved_exact_tokens:
- Browser Program
- Expert Browser Program
- web-based GUIs
- Iced
- Dioxus
- Qt
- Electron
- Tauri
- full debug log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-012 - Interview Discovery Choice Flow

```yaml
plan_unit_id: N2-012
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The interview detects GUI stack, discovers existing framework tools, presents user choices for existing tools, custom headless tools, or both, and writes the selected choices into generated plans and test strategy.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_discovery_choice_flow
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_discovery_choice_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0008
preserved_exact_tokens:
- Discovery
- User choice
- Plan and test strategy
- existing tools
- custom headless
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-013 - Success Criteria And No Regression

```yaml
plan_unit_id: N2-013
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Success requires detected non-web GUI frameworks to offer catalog/custom options, persisted choices to drive strategy and PRD content, agents to receive evidence paths, Doctor to check custom headless when chosen, MCP to be configurable for non-browser integrations, and unselected flows to preserve Browser Program behavior without creating another PM browser path.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: success_criteria_no_regression
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: success_criteria_no_regression
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0008
preserved_exact_tokens:
- Success criteria
- Doctor
- MCP
- Existing Browser Program flow
- no regression
negative_constraints:
- Existing Browser Program and test-strategy behavior remain unchanged when no new options are selected.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-014 - Interview And Orchestrator Integration

```yaml
plan_unit_id: N2-014
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: newtools extends interview and test strategy without replacing them. New settings wire through InterviewOrchestratorConfig, gui_config.interview, interview completion, test strategy generation, and orchestrator-loaded node criteria.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_orchestrator_integration
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_orchestrator_integration
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0009
preserved_exact_tokens:
- InterviewOrchestratorConfig
- gui_config.interview
- test strategy
- node criteria
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md'
```

### N2-015 - Worktree Config Cleanup Boundary

```yaml
plan_unit_id: N2-015
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Interview toggles live in the Interview tab and gui_config.interview, use the same Option B run-config build, keep worktree evidence under the run workspace, preserve .puppet-master/evidence/ cleanup allowlisting, and add no run_with_cleanup call sites.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Interview toggles are stored in gui_config.interview, appear in the Interview tab, and build the run config through the same Option B run-config build."
- "Worktree evidence stays under the run workspace and .puppet-master/evidence/ keeps its cleanup allowlisting, so a cleanup pass leaves that evidence in place."
- "The change adds no run_with_cleanup call sites."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: worktree_config_cleanup_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: worktree_config_cleanup_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0009
preserved_exact_tokens:
- Option B run-config
- .puppet-master/evidence/
- run_with_cleanup
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/WorktreeGitImprovement.md'
- 'ContractRef: ContractName:Plans/MiscPlan.md'
```

### N2-016 - Non-Web GUI Testing Gap

```yaml
plan_unit_id: N2-016
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The current interviewer does not consistently expose Browser Program, Expert Browser Program, and framework-specific tools, leaving native/framework GUIs without reliable smoke tests or GUI-level verification.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: non_web_gui_testing_gap
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: non_web_gui_testing_gap
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0010
preserved_exact_tokens:
- Browser Program
- Expert Browser Program
- Native/framework GUIs
- smoke tests
- GUI-level verification
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-017 - Discovery And Choice Goals

```yaml
plan_unit_id: N2-017
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Goals preserve one-catalog discovery of framework tools and user options to select existing tools, custom headless tool planning/building, or both.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: discovery_choice_goals
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: discovery_choice_goals
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0011
preserved_exact_tokens:
- Discover existing tools
- Offer options to the user
- framework tools
- custom headless
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation'
```

### N2-018 - Custom Headless Evidence Goal

```yaml
plan_unit_id: N2-018
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: When chosen, execution plans include a project-specific tool that supports headless GUI navigation and emits a full debug log after runs so agents can verify behavior and debug failures.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: custom_headless_evidence_goal
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: custom_headless_evidence_goal
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0011
preserved_exact_tokens:
- Custom headless tool option
- headless GUI navigation
- full debug log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, ContractName:AGENTS.md'
```

### N2-019 - Testing And DRY Integration Goal

```yaml
plan_unit_id: N2-019
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Selected tools and custom headless instructions appear in test strategy, PRD/execution plan language, and agent instructions while framework/tool data stays in one catalog and existing interview, generator, and prompt/context flows are reused.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: testing_dry_integration_goal
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: testing_dry_integration_goal
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0011
preserved_exact_tokens:
- Integrate into testing
- DRY
- test strategy
- PRD
- agents use the tools
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading'
```

### N2-020 - Design Flow

```yaml
plan_unit_id: N2-020
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The design flow derives GUI type/framework, looks up available tools in the catalog, presents Testing-phase options, persists choices, and writes setup/build/testing instructions at interview completion.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: design_flow
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: design_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0012
preserved_exact_tokens:
- GUI type
- framework
- Lookup
- Testing phase
- Persist user choices
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring'
```

### N2-021 - Interview Persistence And Completion Outputs

```yaml
plan_unit_id: N2-021
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Interview state/config persists use_browser_program, use_framework_tools, plan_custom_headless_tool, and selected_framework_tools. Completion writes Browser Program instructions plus tasks for existing framework-tool setup, custom headless build/adoption, and debug-log evidence paths.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_persistence_completion_outputs
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_persistence_completion_outputs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0012
preserved_exact_tokens:
- use_browser_program
- use_framework_tools
- plan_custom_headless_tool
- selected_framework_tools
- debug log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-022 - Catalog Location And Base Data

```yaml
plan_unit_id: N2-022
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The required GuiToolCatalog location is puppet-master-rs/src/interview/gui_tool_catalog.rs and it is tagged as // DRY:DATA:GuiToolCatalog.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_location_base_data
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_location_base_data
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0014
preserved_exact_tokens:
- puppet-master-rs/src/interview/gui_tool_catalog.rs
- // DRY:DATA:GuiToolCatalog
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2'
```

### N2-023 - Runtime-Mutable Overlay

```yaml
plan_unit_id: N2-023
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: GuiToolCatalog combines a shipped base catalog with a non-secret redb settings overlay editable via UI and JSON import/export. Overlay wins by framework_id and tool_id, and research-populated entries are written to overlay only.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_mutable_catalog_overlay
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: runtime_mutable_catalog_overlay
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0014
preserved_exact_tokens:
- Base catalog
- User overlay catalog
- redb settings store
- export/import as JSON
- overlay wins
- framework_id
- tool_id
negative_constraints:
- Research-populated entries are written to the overlay, never to the base catalog.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, PolicyRule:Decision_Policy.md§2, PolicyRule:no_secrets_in_storage'
```

### N2-024 - Catalog Schema And Seed Entries

```yaml
plan_unit_id: N2-024
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Catalog content preserves framework IDs web, iced, dioxus, qt, flutter, tauri, electron, detection hints, existing tool entries, custom headless default, and the compatibility-only Spectron legacy seed row.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_schema_seed_entries
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_schema_seed_entries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0014
preserved_exact_tokens:
- web
- iced
- dioxus
- qt
- flutter
- tauri
- electron
- Spectron legacy
negative_constraints: []
compatibility_only_notes:
- Spectron legacy is retained as compatibility-only seed vocabulary.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-025 - Catalog Extensibility Helpers

```yaml
plan_unit_id: N2-025
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The catalog is extensible without changing interviewer flow logic and provides DRY helpers for lookup by framework, listing tools for a framework, and deciding whether to suggest custom headless.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_extensibility_helpers
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_extensibility_helpers
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0014
preserved_exact_tokens:
- lookup by framework
- list tools for framework
- should suggest custom headless
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2'
```

### N2-026 - Research Input-Only Constraint

```yaml
plan_unit_id: N2-026
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Context7 MCP and web search may inform catalog population or build plans but must not be presented as standalone research-only outcomes; unknown frameworks still get catalog-backed options and/or the full-featured custom-headless option.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: research_input_only_constraint
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: research_input_only_constraint
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0015
preserved_exact_tokens:
- Context7 MCP
- web search
- research-only outcome
negative_constraints:
- Research MUST NOT be presented as a standalone research-only outcome.
- Implementation MUST NOT offer a research-only mode where the interview concludes with only researched links and no concrete tool choice or build plan.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§4, Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### N2-027 - MCP All-Provider Boundary

```yaml
plan_unit_id: N2-027
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: MCP-backed tools are supported and configurable for Cursor, Claude Code, OpenCode, Codex, GitHub Copilot, and Gemini through Puppet Master owned configuration; per-platform files are derived adapters only where required.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_all_provider_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_all_provider_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0016
preserved_exact_tokens:
- Cursor
- Claude Code
- OpenCode
- Codex
- GitHub Copilot
- Gemini
- derived adapters
negative_constraints:
- Per-platform MCP files are derived adapters only, not canonical configuration owners.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-028 - MCP Setup And Verification

```yaml
plan_unit_id: N2-028
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Implementation configures and verifies MCP servers and API-key enablement so platform CLIs see selected tools at run time through config files, env vars, flags, or runtime adapters as appropriate.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_setup_verification
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_setup_verification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0016
preserved_exact_tokens:
- MCP
- API-key enablement
- config files
- env vars
- runtime adapters
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### N2-029 - MCP Catalog Metadata And UI Disclosure

```yaml
plan_unit_id: N2-029
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Catalog tools expose requires_mcp and mcp_servers so UI, run config, and prompt builder can disclose and enable required MCP servers when selected.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_catalog_metadata_ui_disclosure
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_catalog_metadata_ui_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0016
preserved_exact_tokens:
- requires_mcp
- mcp_servers
- UI
- run config
- prompt builder
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#platform-capability-manager'
```

### N2-030 - GUI Framework Detection State

```yaml
plan_unit_id: N2-030
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Architecture, UX, and project dependency inputs produce detected_gui_frameworks: Vec<String> for subsequent GUI testing tool flow.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_framework_detection_state
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_framework_detection_state
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0018
preserved_exact_tokens:
- 'detected_gui_frameworks: Vec<String>'
- Architecture
- UX
- feature_detector
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-031 - Testing-Phase Options

```yaml
plan_unit_id: N2-031
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Testing & Verification looks up detected GUI frameworks in GuiToolCatalog, optionally research-populates sparse catalog entries, and offers Browser Program, policy-gated Expert Browser Program, framework tools, and custom headless options. Independent user Project runners are generic external Project commands/processes, not PM browser options.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For a detected non-web GUI framework with catalog tools, Testing & Verification lists the existing tools from GuiToolCatalog. An unknown framework with no tools in the catalog still offers planning or building the full-featured custom headless tool."
- "For a detected web target, Expert Browser Program is offered only when its policy gates and the target's needs apply."
- "An independent user Project runner selected for testing is classified as a generic external Project command or process."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: testing_phase_options
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: testing_phase_options
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0019
preserved_exact_tokens:
- Testing & Verification
- GuiToolCatalog
- Browser Program
- Expert Browser Program
- Framework tools
- Custom headless tool
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-032 - Choice Persistence And Doctor Projection

```yaml
plan_unit_id: N2-032
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: selected_framework_tools and plan_custom_headless_tool persist in interview config/state, and completion writes or removes the Doctor-readable project config projection tools.custom_headless.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: choice_persistence_doctor_projection
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: choice_persistence_doctor_projection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0019
preserved_exact_tokens:
- selected_framework_tools
- plan_custom_headless_tool
- tools.custom_headless
- Doctor-readable projection
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-033 - Tool Selection UI Reuse

```yaml
plan_unit_id: N2-033
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The tool-selection UI reuses existing widgets and accessible toggles, checkboxes, or multi-select controls for Browser Program, policy-gated Expert Browser Program, per-framework existing tools, and the custom-headless option with tooltips and no one-off UI patterns.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The tool-selection UI builds its Browser Program, Expert Browser Program, per-framework tool and custom-headless controls from the existing widgets rather than from one-off UI patterns."
- "The Expert Browser Program control appears under its policy gate with a tooltip, beside the per-framework existing tools and the custom-headless option."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: tool_selection_ui_reuse
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: tool_selection_ui_reuse
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0020
preserved_exact_tokens:
- Browser Program
- Expert Browser Program
- multi-select
- custom headless GUI tool
- DRY:WIDGET
- keyboard navigation
- screen reader
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:docs/gui-widget-catalog.md'
```

### N2-034 - MCP Consumer Boundary

```yaml
plan_unit_id: N2-034
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Section 8 is consumer guidance only. Plans/MCP_Integration.md is the current MCP SSOT and owns naming, availability, credential binding, config schema, and supported flows.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_consumer_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_consumer_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0021
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0022
preserved_exact_tokens:
- MCP Support and GUI Settings
- Plans/MCP_Integration.md
- live canon now
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/MCP_Integration.md owns MCP naming, availability, credential binding, config schema, and supported flows.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MCP_Integration.md, ContractName:Plans/FinalGUISpec.md'
```

### N2-035 - GUI Settings Provider Availability Mirror

```yaml
plan_unit_id: N2-035
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: GUI/settings alignment mirrors Plans/Tools.md and Plans/MCP_Integration.md. The global provider stack is user-changeable, per-operation priority reordering is not MVP, global MVP provider priority is not immutable policy, and row-level health/error disclosure remains visible.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_settings_provider_availability_mirror
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_settings_provider_availability_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0023
preserved_exact_tokens:
- GUI/settings alignment
- global provider stack
- per-operation priority reordering is NOT MVP
- row-level health/error disclosure
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Tools.md owns provider stack, Firecrawl, and web-routing canon.
- Plans/MCP_Integration.md owns MCP availability vocabulary.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Plans/Tools.md#11.1 Provider classes, defaults, and fallback disclosure, Plans/Tools.md#12. Web tool routing algorithm, Plans/MCP_Integration.md#2. Requested versus effective availability, Plans/MCP_Integration.md#7. Effective tool availability and GUI surfacing'
```

### N2-036 - Firecrawl Defaults And Status Vocabulary

```yaml
plan_unit_id: N2-036
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Settings guidance preserves authenticated/expired/not_authenticated, working/not_configured/needs_auth/untrusted_folder/unhealthy/unsupported/external_not_managed, LoggedIn/LoggedOut/AuthExpired/AuthFailed, {server_slug}_{tool_name}, provider ID firecrawl, display Firecrawl, priority below Exa/Tavily and above DDG, and default disabled.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_status_vocabulary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: firecrawl_status_vocabulary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0023
preserved_exact_tokens:
- authenticated
- expired
- not_authenticated
- connected
- disabled
- needs_auth
- needs_client_registration
- failed
- LoggedIn
- LoggedOut
- AuthExpired
- AuthFailed
- '{server_slug}_{tool_name}'
- firecrawl
- Firecrawl
- Exa
- Tavily
- DDG
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-037 - Cited-Search Compatibility Boundary

```yaml
plan_unit_id: N2-037
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Cited-search wording is non-normative consumer guidance. Legacy aliases resolve here for cross-reference compatibility only and do not replace provider capability, routing, provenance, or billing canon.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: cited_search_compatibility_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: cited_search_compatibility_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0024
preserved_exact_tokens:
- cited-search
- cited web search contract
- Legacy TOC
- ENTIRELY MISSING
negative_constraints:
- Cited-search wording does not replace provider capability, routing, provenance, or billing canon.
compatibility_only_notes:
- Legacy cited-search aliases resolve to this landing for cross-reference compatibility only.
- Legacy TOC and ENTIRELY MISSING audit wording is retired gap history, not active product canon.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Plans/Tools.md#11.1 Provider classes, defaults, and fallback disclosure, Plans/Tools.md#12. Web tool routing algorithm, Plans/MCP_Integration.md#2. Requested versus effective availability, Plans/Section15_MVP_Promoted_Features_Spec.md#3.18 Built-in Browser and Click-to-Context'
```

### N2-038 - Web-Tool Search Behavior And Site Reader

```yaml
plan_unit_id: N2-038
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Web-tool consumer guidance preserves user-facing activities Searching Web, Reading Site, and Site Reader; hosted/free-tier Exa-style search; agent search-then-read expectations; DDG fallback/compatibility status; and Site Reader v1 full browser interaction.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: web_tool_search_site_reader
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: web_tool_search_site_reader
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0024
preserved_exact_tokens:
- Searching Web
- Reading Site
- Site Reader
- Exa
- DuckDuckGo/DDG
- Site Reader v1
negative_constraints:
- PM must not degrade LLM/web-research flows into search-only or instant-answer behavior by default.
- DuckDuckGo/DDG wrappers or scraping adapters are fallback/compatibility options, not the primary provider contract.
compatibility_only_notes:
- DDG wrappers or scraping-based adapters are fallback/compatibility options.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-039 - Research Session Variant Pointer

```yaml
plan_unit_id: N2-039
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Research-session behavior references the shared research_session contract in Plans/Section15_MVP_Promoted_Features_Spec.md; MCP settings do not redefine it.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: research_session_variant_pointer
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: research_session_variant_pointer
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0025
preserved_exact_tokens:
- research_session
- Plans/Section15_MVP_Promoted_Features_Spec.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Section15_MVP_Promoted_Features_Spec.md owns research_session behavior.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-040 - Headless Execution And Action Catalog

```yaml
plan_unit_id: N2-040
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Chosen custom headless GUI tools run without display in CI-friendly mode and provide a reusable action catalog or scenario set for smoke and regression flows rather than one-off scripts.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: headless_execution_action_catalog
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: headless_execution_action_catalog
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0026
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0027
preserved_exact_tokens:
- Headless execution
- CI-friendly
- Action catalog
- not a one-off script
negative_constraints:
- The custom headless GUI tool must not be a one-off script.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:AGENTS.md-action-catalog'
```

### N2-041 - Full Evidence Output

```yaml
plan_unit_id: N2-041
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Each custom headless run emits Timeline timeline.jsonl, Summary summary.md, artifacts such as screenshots or state dumps per step, the canonical manifest described in Section 13, and evidence under .puppet-master/evidence/gui-automation/<run_id>/.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The evidence bundle exported for a headless run contains that run's timeline.jsonl, its summary.md and the canonical manifest, while a live run holds its state as typed records rather than as a live file mirror."
- "Screenshots and state dumps captured per step appear as artifacts of the headless run."
- "The exported bundle's canonical manifest and its evidence sit under .puppet-master/evidence/gui-automation/<run_id>/."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: full_evidence_output
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: full_evidence_output
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0027
preserved_exact_tokens:
- Timeline
- timeline.jsonl
- Summary
- summary.md
- Artifacts
- screenshots
- state dumps
- .puppet-master/evidence/gui-automation/<run_id>/
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, ContractName:AGENTS.md-evidence'
```

### N2-042 - Plan Outputs For Existing Custom Both

```yaml
plan_unit_id: N2-042
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Generated plans document setup/use of selected existing tools, design and implementation of full-featured custom headless tools, or combined coverage using existing tools where they fit and custom tooling for full coverage and evidence.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: plan_outputs_existing_custom_both
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: plan_outputs_existing_custom_both
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0028
preserved_exact_tokens:
- If get existing tool
- If build custom
- If both
- full-featured
negative_constraints:
- Custom headless deliverables are not minimal smoke harnesses.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, ContractName:AGENTS.md'
```

### N2-043 - Puppet Master Automation Reference

```yaml
plan_unit_id: N2-043
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Puppet Master src/automation/ headless runner and action catalog are the reference implementation for Iced projects and analogous framework automation systems.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: puppet_master_automation_reference
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: puppet_master_automation_reference
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0029
preserved_exact_tokens:
- src/automation/
- headless runner
- action catalog
- Iced
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:AGENTS.md, SchemaID:evidence.schema.json'
```

### N2-044 - Test Strategy Tool Evidence Outputs

```yaml
plan_unit_id: N2-044
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: test-strategy.md and .puppet-master/interview/test-strategy.json include selected framework tool IDs, custom headless evidence instructions, debug-log paths, and usage notes for agents.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: test_strategy_tool_evidence_outputs
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: test_strategy_tool_evidence_outputs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0031
preserved_exact_tokens:
- test-strategy.md
- .puppet-master/interview/test-strategy.json
- selected framework tool IDs
- debug log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.test_strategy.schema.v1, PolicyRule:Decision_Policy.md§2'
```

### N2-045 - Test Types And DRY Generator

```yaml
plan_unit_id: N2-045
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Test strategy generation adds or reuses headless_gui and framework_tool test types through the same interview state and generator, without duplicating tool-selection logic in views and generators.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: test_types_dry_generator
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: test_types_dry_generator
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0031
preserved_exact_tokens:
- headless_gui
- framework_tool
- test_strategy_generator
- TestItem
negative_constraints:
- Do not duplicate what tools to use across views and generators.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-046 - PRD Execution Plan Tasks And Acceptance Criteria

```yaml
plan_unit_id: N2-046
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: PRD or execution plans include obtain/setup tasks for selected tools and custom-headless design/build tasks when selected. Acceptance criteria require Browser Program or policy-gated Expert Browser Program when web testing applies, selected framework tools, and custom-headless runs plus debug-log checks as applicable.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: prd_execution_acceptance_criteria
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: prd_execution_acceptance_criteria
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0032
preserved_exact_tokens:
- Obtain/set up
- Plan and implement custom headless GUI tool
- Acceptance criteria
- debug log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, SchemaID:evidence.schema.json'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading, SchemaID:evidence.schema.json'
```

### N2-047 - Prompt Context Injection

```yaml
plan_unit_id: N2-047
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Prompt builder includes framework tools, custom headless instructions, debug-log paths, and other new test strategy content in the loaded test strategy excerpt so agents know when and how to use each tool.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: prompt_context_injection
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: prompt_context_injection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0033
preserved_exact_tokens:
- Prompt builder
- load_interview_outputs
- debug log path
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading, ContractName:Plans/interview-subagent-integration.md#dry-compliance'
```

### N2-048 - In-Window Implementation Checklist Mirror

```yaml
plan_unit_id: N2-048
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Lines 386-400 of the implementation checklist mirror covered requirements for GuiToolCatalog, research input-only, MCP invocation, GUI stack detection, Testing-phase options, tool-selection UI, MCP settings, custom headless, test strategy, PRD/execution plans, prompt context, and the custom-headless Doctor check. This checklist mirror is not WorkNode or task-manifest creation.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, or evidence behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source lines 386-400 remain losslessly available for exact-text audit.
- The checklist items covered by this window remain represented as PlanUnit mirror coverage only.
- newtools-S0034 lines 401-408 are covered by N2-049 after Phase 2B batch 105.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: implementation_checklist_mirror_partial
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: implementation_checklist_mirror_partial
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0034
preserved_exact_tokens:
- Implementation Checklist
- '6.1'
- '6.2'
- '6.3'
- '7.1'
- '7.2'
- '7.3'
- '8.1'
- '8.2'
- '9'
- '10.1'
- '10.2'
- '10.3'
- Doctor
negative_constraints:
- This checklist mirror does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-049 - Residual Implementation Checklist Quality Gates

```yaml
plan_unit_id: N2-049
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Lines 401-405 of the implementation checklist require Doctor platform version reporting, an MCP Doctor check, catalog version/overlay last_updated, DRY-only catalog data with no hardcoded tool lists, and closure of the listed Section 12.6 gaps. This is checklist mirror coverage only and creates no WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: residual_checklist_quality_gates
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: residual_checklist_quality_gates
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0034
preserved_exact_tokens:
- Doctor (platform versions)
- Doctor (MCP)
- Catalog version / last-updated
- DRY
- Gaps §12.6
negative_constraints:
- This checklist mirror creates no WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-050 - Catalog Maintenance And Unknown Framework Fallback

```yaml
plan_unit_id: N2-050
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Tool catalog maintenance stays centralized in one file or module. Unknown frameworks still offer the option to plan/build the full-featured custom headless tool; research may populate the catalog or inform that plan, but there is no research-only user outcome.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_maintenance_unknown_framework_fallback
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_maintenance_unknown_framework_fallback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0036
preserved_exact_tokens:
- full-featured
- research-only outcome
negative_constraints:
- Unknown framework handling must not become a research-only outcome.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-051 - Full-Featured Custom Headless Tool Scope

```yaml
plan_unit_id: N2-051
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Custom headless GUI tools are substantial, full-featured systems with headless runner, action catalog, timeline, summary, and artifacts. Puppet Master automation is the reference for Iced; other frameworks need analogous evidence depth, and the deliverable must not be framed as a minimal smoke harness.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: full_featured_custom_headless_scope
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: full_featured_custom_headless_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0037
preserved_exact_tokens:
- full-featured
- headless runner
- action catalog
- timeline
- summary
- artifacts
- Iced
- minimal smoke harness
negative_constraints:
- Do not frame the deliverable as a minimal smoke harness.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:AGENTS.md, SchemaID:evidence.schema.json'
```

### N2-052 - Interview Widget Reuse

```yaml
plan_unit_id: N2-052
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: New interview UI uses docs/gui-widget-catalog.md and src/widgets/ and tags widgets with // DRY:WIDGET:... .
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_widget_reuse
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_widget_reuse
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0038
preserved_exact_tokens:
- docs/gui-widget-catalog.md
- src/widgets/
- // DRY:WIDGET
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-053 - Tool Data And Test Strategy DRY Gates

```yaml
plan_unit_id: N2-053
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Framework/tool data lives only in GuiToolCatalog or equivalent, test strategy behavior extends existing generator/types instead of duplicating tool-use rules, and pre-completion requires cargo check, cargo test, DRY checks, no hardcoded tool lists, and scope respected.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: tool_data_test_strategy_dry_gates
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: tool_data_test_strategy_dry_gates
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0038
preserved_exact_tokens:
- GuiToolCatalog
- test_strategy_generator
- cargo check
- cargo test
- no hardcoded tool lists
negative_constraints:
- Framework/tool data must not be hardcoded outside the catalog.
- Test strategy behavior must not duplicate tool-use rules across multiple places.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-054 - Interview Testing Phase Consistency

```yaml
plan_unit_id: N2-054
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The interview plan Testing phase already uses qa-expert and test-automator; newtools adds tool discovery and selection as part of that phase, with config wiring following orchestrator config wiring.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_testing_phase_consistency
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_testing_phase_consistency
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0039
preserved_exact_tokens:
- qa-expert
- test-automator
- tool discovery and selection
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-8-testing, ContractName:Plans/orchestrator-subagent-integration.md#config-wiring'
```

### N2-055 - Orchestrator Test Strategy Merge Consistency

```yaml
plan_unit_id: N2-055
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Orchestrator test strategy loading and node-criteria merging must include new tool instructions and debug-log paths in the merged context.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: orchestrator_test_strategy_merge_consistency
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: orchestrator_test_strategy_merge_consistency
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0039
preserved_exact_tokens:
- test strategy
- node criteria
- debug log paths
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#test-strategy-loading'
```

### N2-056 - GUI Framework Detection Gap

```yaml
plan_unit_id: N2-056
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Implementation must add a dedicated GUI framework detection step from Architecture/UX output, project files, or catalog detection hints, or extend TechnologyExtractor with GUI-framework patterns and derive detected_gui_frameworks; the chosen approach must be documented in implementation evidence.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_framework_detection_gap
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_framework_detection_gap
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- feature_detector
- technology_matrix
- TechnologyExtractor
- detected_gui_frameworks
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§2'
```

### N2-057 - PRD Tool Task Injection Path

```yaml
plan_unit_id: N2-057
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Tasks for obtaining selected tools and building custom headless tooling must be injected through the PRD generator, requirements document fallback, or separate .puppet-master/interview/gui-testing-plan.md only if PRD cannot be amended; the implementation must document the chosen path and must not leave tasks unwired.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: prd_tool_task_injection_path
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: prd_tool_task_injection_path
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- PRD generator
- .puppet-master/interview/gui-testing-plan.md
- tasks unwired
negative_constraints:
- Implementation must not leave tool setup or custom-headless tasks unwired.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§4'
```

### N2-058 - Interview State And Config Persistence

```yaml
plan_unit_id: N2-058
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'InterviewState gains detected_gui_frameworks: Vec<String>, while InterviewGuiConfig and InterviewOrchestratorConfig gain selected_framework_tools: Vec<FrameworkToolChoice> and plan_custom_headless_tool: bool; app.rs and interview completion wire those values into test strategy and PRD/execution-plan generation.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_state_config_persistence
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: interview_state_config_persistence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- InterviewState
- 'detected_gui_frameworks: Vec<String>'
- InterviewGuiConfig
- InterviewOrchestratorConfig
- 'selected_framework_tools: Vec<FrameworkToolChoice>'
- 'plan_custom_headless_tool: bool'
- app.rs
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, SchemaID:evidence.schema.json, Gate:GATE-005'
```

### N2-059 - Additive Test Strategy Schema Compatibility

```yaml
plan_unit_id: N2-059
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: NodeTree::load_test_strategy and Plans/test_strategy.schema.json extend additively for headless_gui, framework_tool, and optional tool metadata while preserving backward compatibility for existing files and requiring no migration of old files.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: additive_test_strategy_schema_compatibility
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: additive_test_strategy_schema_compatibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- NodeTree::load_test_strategy
- Plans/test_strategy.schema.json
- headless_gui
- framework_tool
- no migration of old files required
negative_constraints: []
compatibility_only_notes:
- Backward compatibility is required for existing test-strategy files.
- No migration of old files is required.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.test_strategy.schema.v1, Gate:GATE-001, PolicyRule:Decision_Policy.md§2'
```

### N2-060 - Custom Headless Verification Command Convention

```yaml
plan_unit_id: N2-060
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The test strategy generator emits a deterministic convention-based command when the project follows documented naming, or an EXAMPLE-only command with criterion-based instructions when the executable command is project-specific.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: custom_headless_verification_command_convention
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: custom_headless_verification_command_convention
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- verification_command
- cargo run --bin headless_runner
- npm run test:headless
- EXAMPLE-only
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, Gate:GATE-005, PolicyRule:Decision_Policy.md§4'
```

### N2-061 - Runtime-Mutable GuiToolCatalog Overlay

```yaml
plan_unit_id: N2-061
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The base catalog is code-shipped defaults; the overlay is stored in non-secret app settings, is editable/importable/exportable, overrides base entries by stable IDs, carries source and last_updated, and all updates pass structured validation.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_mutable_gui_tool_catalog_overlay
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: runtime_mutable_gui_tool_catalog_overlay
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- Resolved — runtime-mutable overlay
- stable IDs
- last_updated
- structured validation
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, Gate:GATE-009, PolicyRule:Decision_Policy.md§2'
```

### N2-062 - Catalog Module Ownership Boundary

```yaml
plan_unit_id: N2-062
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The catalog must live in src/interview/gui_tool_catalog.rs; automation stays focused on running tests, and any later framework branching depends on interview or shared config rather than duplicating catalog data.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_module_ownership_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_module_ownership_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- src/interview/gui_tool_catalog.rs
- interview owns what tools to offer
- automation runs tests
negative_constraints:
- Framework/tool catalog data must not be duplicated in automation.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Interview owns what tools to offer; automation remains focused on running tests.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, PolicyRule:Decision_Policy.md§2'
```

### N2-063 - GUI Automation Evidence Path State Files

```yaml
plan_unit_id: N2-063
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: .puppet-master/evidence/gui-automation/ must be documented in STATE_FILES.md and added to the cleanup allowlist so generated evidence is never removed by prepare/cleanup.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "STATE_FILES.md carries an entry for .puppet-master/evidence/gui-automation/."
- "The cleanup allowlist contains .puppet-master/evidence/gui-automation/, so prepare and cleanup never remove generated evidence."
- "A prepare or cleanup pass over a project holding gui-automation evidence leaves that evidence on disk."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_automation_evidence_path_state_files
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_automation_evidence_path_state_files
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- .puppet-master/evidence/gui-automation/
- STATE_FILES.md
- cleanup allowlist
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:STATE_FILES.md, ContractName:Plans/MiscPlan.md#cleanup, SchemaID:evidence.schema.json'
```

### N2-064 - Conditional Custom Headless Doctor Check

```yaml
plan_unit_id: N2-064
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor conditionally verifies that the custom headless tool exists and runs when plan_custom_headless_tool was true, using the Section 12.6 detection contract as input.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: conditional_custom_headless_doctor_check
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: conditional_custom_headless_doctor_check
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- Doctor check
- plan_custom_headless_tool
- detection contract
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005'
```

### N2-065 - Consistent Interview Config Field Names

```yaml
plan_unit_id: N2-065
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: GUI config, YAML config, and InterviewOrchestratorConfig use the same field names detected_gui_frameworks, selected_framework_tools, and plan_custom_headless_tool, serialized through the Option B run-config shape.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: consistent_interview_config_field_names
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: consistent_interview_config_field_names
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0040
preserved_exact_tokens:
- detected_gui_frameworks
- selected_framework_tools
- plan_custom_headless_tool
- Option B run-config
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, ContractName:Plans/WorktreeGitImprovement.md#option-b-run-config'
```

### N2-066 - Custom Headless Detection Contract

```yaml
plan_unit_id: N2-066
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Interview completion writes .puppet-master/config.json with tools.custom_headless only when plan_custom_headless_tool == true; Doctor reads that key, validates string/object shape and executable path, registers CustomHeadlessTool only when valid, warns and skips invalid values, skips cleanly when absent, and emits doctor.custom_headless.checked.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: custom_headless_detection_contract
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: custom_headless_detection_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- tools.custom_headless
- CustomHeadlessTool
- tool.custom_headless.invalid
- tool.custom_headless.skipped
- doctor.custom_headless.checked
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:STATE_FILES.md, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2'
```

### N2-067 - Test Strategy Artifact Schema Ownership

```yaml
plan_unit_id: N2-067
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: .puppet-master/interview/test-strategy.json has top-level project, generatedAt, coverageLevel, and items[]; Plans/test_strategy.schema.json remains canonical schema pm.test_strategy.schema.v1; interview writes it, orchestrator reads it, and newtools extends it additively.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: test_strategy_artifact_schema_ownership
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: test_strategy_artifact_schema_ownership
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- .puppet-master/interview/test-strategy.json
- project
- generatedAt
- coverageLevel
- items[]
- pm.test_strategy.schema.v1
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.test_strategy.schema.v1, Gate:GATE-001, PolicyRule:Decision_Policy.md§2'
```

### N2-068 - MCP Adapter Injection CWD Boundary

```yaml
plan_unit_id: N2-068
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: CliBridge provider MCP adapter config is derived from the central registry and generated before CLI start in the actual spawn cwd, preferably at spawn time so worktree runs see correct project-local files; DirectApi providers do not use provider-side MCP config files.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "CliBridge provider MCP adapter config exists in the actual spawn cwd before the CLI starts."
- "The adapter config is derived from the central registry and preferably generated at spawn time so a worktree run sees its own project-local files."
- "A DirectApi provider runs with no provider-side MCP config file."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_adapter_injection_cwd_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_adapter_injection_cwd_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- CliBridge
- actual spawn cwd
- worktree
- DirectApi
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The central MCP registry remains authoritative; provider-side files are derived adapters only.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/WorktreeGitImprovement.md, PolicyRule:Decision_Policy.md§2, SchemaID:evidence.schema.json'
```

### N2-069 - Ordinary API Key Custody in the OS Credential Store and BRS-003 Backup Exception

```yaml
plan_unit_id: N2-069
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Secrets must not be written to seglog, redb, Tantivy, YAML config, .puppet-master/config.json, logs, evidence bundles, or state files. Allowed persistence is OS credential store only, apart from the separately opted-in whole-server backup envelope BRS-003 defines (DL-2609), with environment variables first and credential-store SecretId second, and UI shows only key stored/missing.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "After a session that used a provider API key, no copy of the key appears in seglog, redb, Tantivy, YAML config, .puppet-master/config.json, logs, evidence bundles or state files."
- "Ordinary API-key lookup checks the configured environment source first and uses the OS credential store through SecretId second. A separately opted-in whole-server backup envelope is the only other permitted persistence."
- "The UI reports only key stored or key missing for an API key and shows no key material."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: credential_store_only_api_key_storage
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: credential_store_only_api_key_storage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- seglog
- redb
- Tantivy
- .puppet-master/config.json
- OS credential store
- SecretId
- Key stored/missing
negative_constraints:
- Secrets must not be written to seglog, redb, Tantivy, YAML config, .puppet-master/config.json, logs, evidence bundles, or state files.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Invariant:INV-002, PolicyRule:no_secrets_in_storage, ContractName:Plans/Architecture_Invariants.md#INV-002'
```

### N2-070 - Iced Catalog Detection Hints

```yaml
plan_unit_id: N2-070
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Catalog detection rules must reliably set detected_gui_frameworks; for Iced, preferred detection checks Cargo.toml for iced or scans for src/automation/headless_runner or src/automation/action_catalog.rs, and must not miss Puppet Master automation pattern.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: iced_catalog_detection_hints
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: iced_catalog_detection_hints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- Cargo.toml
- iced
- src/automation/headless_runner
- src/automation/action_catalog.rs
negative_constraints:
- Detection must not miss Iced when the Puppet Master automation pattern is present.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, ContractName:AGENTS.md, PolicyRule:Decision_Policy.md§2'
```

### N2-071 - Browser Program And Framework Tool Strategy Wiring

```yaml
plan_unit_id: N2-071
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: write_test_strategy, TestStrategyConfig, InterviewOrchestratorConfig, and app.rs must pass selected_framework_tools and plan_custom_headless_tool through interview completion so markdown and JSON include framework tools and custom headless sections/items.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: browser_program_framework_tool_strategy_wiring
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: browser_program_framework_tool_strategy_wiring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- write_test_strategy
- TestStrategyConfig
- InterviewOrchestratorConfig
- app.rs
- selected_framework_tools
- plan_custom_headless_tool
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/interview-subagent-integration.md#phase-5-document-generation, ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, SchemaID:evidence.schema.json, Gate:GATE-005'
```

### N2-072 - Headless Tool Binary Convention Documentation

```yaml
plan_unit_id: N2-072
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The generator and agents share documented command conventions in AGENTS.md or STATE_FILES.md, emitting stable commands when conventions are followed and EXAMPLE markers plus criterion-based instructions otherwise.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: headless_tool_binary_convention_documentation
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: headless_tool_binary_convention_documentation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- AGENTS.md
- STATE_FILES.md
- EXAMPLE
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:AGENTS.md, ContractName:STATE_FILES.md, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2, PolicyRule:Decision_Policy.md§4'
```

### N2-073 - Doctor Platform Version Report

```yaml
plan_unit_id: N2-073
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor or a small platform config report records CLI version per platform, such as agent --version or codex --version, so support can correlate behavior with platform churn.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: doctor_platform_version_report
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: doctor_platform_version_report
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- agent --version
- codex --version
- platform churn
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005'
```

### N2-074 - Existing Test Strategy Backward Compatibility

```yaml
plan_unit_id: N2-074
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Existing pre-newtools test-strategy.md and test-strategy.json continue to work; loader and prompt builder tolerate missing headless_gui and framework_tool items and optional tool metadata, with verification by tests or manual pre-newtools fixture.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: existing_test_strategy_backward_compatibility
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: existing_test_strategy_backward_compatibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- test-strategy.md
- test-strategy.json
- headless_gui
- framework_tool
negative_constraints: []
compatibility_only_notes:
- No migration of old files is required.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:evidence.schema.json, Gate:GATE-001, PolicyRule:Decision_Policy.md§2'
```

### N2-075 - MCP Doctor Reachability Check

```yaml
plan_unit_id: N2-075
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor verifies configured MCP servers such as Context7 are reachable or can list tools per selected platform, complementing the headless-tool check.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_doctor_reachability_check
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_doctor_reachability_check
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- Context7
- list tools
- headless-tool check
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, SchemaID:evidence.schema.json, Gate:GATE-005'
```

### N2-076 - Catalog Version And Overlay Metadata

```yaml
plan_unit_id: N2-076
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The catalog exposes a base CATALOG_VERSION and overlay last_updated metadata so agents and docs can reference catalog freshness while debugging tool availability.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: catalog_version_overlay_metadata
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: catalog_version_overlay_metadata
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0041
preserved_exact_tokens:
- CATALOG_VERSION
- last_updated
- catalog freshness
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7, SchemaID:evidence.schema.json'
```

### N2-077 - Tool Discovery Crew Communication Boundary

```yaml
plan_unit_id: N2-077
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Tool-discovery crews follow PM child-run behavior, communicate through an attributable crew board when enabled, persist findings through canonical event/storage structures rather than .puppet-master/memory/*, and disclose degradation to independent child runs or a single child when crew coordination is unavailable.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A tool-discovery crew writes its findings to the canonical event and storage structures and not to a .puppet-master/memory/* file."
- "Crew communication happens on an attributable crew board when the board is enabled."
- "When crew coordination is unavailable, the run discloses the degradation to independent child runs or to a single child."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: tool_discovery_crew_communication_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: tool_discovery_crew_communication_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0042
preserved_exact_tokens:
- crew board
- .puppet-master/memory/*
- child runs
negative_constraints:
- Crew findings must not be persisted through .puppet-master/memory/* files.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Crew findings are persisted through canonical event/storage structures.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-memory-subsystem.md'
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-chat-design.md'
```

### N2-078 - Tool Discovery Lifecycle Canon

```yaml
plan_unit_id: N2-078
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Tool-discovery lifecycle and quality features use canonical blocked payload fields, runtime taxonomy, child-run or crew events, handoff bundles, canonical state, and lineage-preserving reroute, replacement, or cancellation instead of active-agent or child-memory side files.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A tool-discovery reroute, replacement or cancellation keeps the lineage of the run it changes."
- "Tool-discovery blocked and quality state lives in the canonical blocked payload fields and the canonical state, not in active-agent or child-memory side files."
- "A tool-discovery handoff reports through the child-run or crew events and carries a handoff bundle."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: tool_discovery_lifecycle_canon
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: tool_discovery_lifecycle_canon
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0043
preserved_exact_tokens:
- blocked payload fields
- runtime taxonomy
- handoff bundles
- canonical lineage
negative_constraints:
- Tool discovery continuity must not depend on active-agent side files or child-memory files.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Canonical state and events own tool-discovery continuity.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md'
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-memory-subsystem.md'
```

Amended 2026-10-31 (DL-270): GUI-automation screenshots and traces are evidence-class (SP-343) and keep their exact captured bytes, so the manifest sha256 stays valid; no lossless-WebP transcode applies to them. Recordings use hardware AV1 or HEVC (WebM or MP4 containers) with a thumbnail named beside poster_path; the mp4 fallback is not a second codec path. All bytes live in the payload store (SP-337).

### N2-079 - GUI Automation Evidence Run Layout

```yaml
plan_unit_id: N2-079
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Each GUI automation run stores manifest.json, timeline.jsonl, summary.md, checks.json, screenshots, recordings, traces, and optional state dumps under .puppet-master/evidence/gui-automation/<run_id>/.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Amended 2026-10-31 (DL-270): the run folder is the evidence bundle exported for the run (an exported deliverable under SP-339), not a live state mirror. Run state is held as typed records; screenshots, recordings and traces are payload-store entries referenced by BLAKE3 id (SP-337), not one loose file each. manifest.json and timeline.jsonl are written when the bundle is exported."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_automation_evidence_run_layout
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_automation_evidence_run_layout
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0045
preserved_exact_tokens:
- manifest.json
- timeline.jsonl
- summary.md
- checks.json
- run.webm
- run.mp4
- trace.zip
- .puppet-master/evidence/gui-automation/<run_id>/
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-080 - Manifest Metadata And Chat Cards

```yaml
plan_unit_id: N2-080
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: manifest.json records run identity, timing, status, tool name/version, artifact paths, stable artifact metadata including hashes and render hints, optional step/test/timeline linkage, and pre-ranked chat_cards[] for fast chat rendering.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: manifest_metadata_chat_cards
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: manifest_metadata_chat_cards
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0045
preserved_exact_tokens:
- schema_id
- artifact_id
- mime_type
- sha256
- chat_cards[]
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-081 - Timeline Linkage And Manifest Schema Boundary

```yaml
plan_unit_id: N2-081
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: timeline.jsonl events should reference artifact_ids[]; manifest.json validates against Plans/gui_automation_manifest.schema.json with SchemaID:pm.gui_automation_manifest.schema.v1, and Plans/evidence.schema.json remains unextended by this plan.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: timeline_manifest_schema_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: timeline_manifest_schema_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0045
preserved_exact_tokens:
- artifact_ids[]
- Plans/gui_automation_manifest.schema.json
- SchemaID:pm.gui_automation_manifest.schema.v1
- Plans/evidence.schema.json
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/evidence.schema.json remains the evidence bundle schema and is not extended by this plan.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.gui_automation_manifest.schema.v1, SchemaID:evidence.schema.json, PolicyRule:Decision_Policy.md§2'
```

### N2-082 - Chat Evidence Media Render Order

```yaml
plan_unit_id: N2-082
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Chat renders evidence media in order: inline image card for image artifacts, inline video player for supported WebM/MP4 with poster and controls, playable link fallback for video failure, and download link fallback for traces, zips, and state dumps.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: chat_evidence_media_render_order
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: chat_evidence_media_render_order
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0046
preserved_exact_tokens:
- Inline image card
- Inline video player
- Playable link fallback
- Download link fallback
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-083 - Chat Rendering Rules And MCP Typed Content

```yaml
plan_unit_id: N2-083
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Chat evidence shows a compact structured header, prioritizes first failure screenshot plus nearest recording segment, avoids base64 in normal chat, uses deterministic preview fallback text, and may render MCP type: image or type: resource content with MIME-aware handling.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: chat_rendering_mcp_typed_content
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: chat_rendering_mcp_typed_content
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0046
preserved_exact_tokens:
- Media preview unavailable
- 'type: image'
- 'type: resource'
negative_constraints:
- Normal chat should prefer path/resource references over base64.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-084 - GUI Scenario Evidence Capture Lifecycle

```yaml
plan_unit_id: N2-084
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: gui_run_scenario creates the run folder, initializes manifest/timeline, records step start/pass/fail events with artifact linkage, captures screenshots and optional recordings/traces, writes summary/checks, finalizes chat_cards, and lets chat load artifacts lazily from the manifest.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "At the start of gui_run_scenario, manifest and timeline state are initialized as typed run records before the first step is recorded. The run folder, manifest.json and timeline.jsonl are produced on evidence bundle export."
- "For a scenario step that produces screenshot evidence and then fails, the timeline records its start followed by its failure, with the produced artifact IDs linked to the failed step."
- "Once the run's chat_cards are finalized, chat loads their referenced artifacts lazily from the manifest."
- "During a GUI run that captures a screenshot or recording, the evidence references a payload-store entry by BLAKE3 ID."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_scenario_evidence_capture_lifecycle
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_scenario_evidence_capture_lifecycle
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0047
preserved_exact_tokens:
- gui_run_scenario
- step.started
- step.passed|step.failed
- artifact_ids[]
- chat_cards
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-085 - Generic Test Capture Attachment Interop

```yaml
plan_unit_id: N2-085
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Generic Test Capture producers keep attachment metadata such as contentType and file path aligned with the PM artifact contract so evidence remains portable across reporters. Artifacts from a generic external Project command/process retain explicit producer and external-Project attribution and confer no PM browser authority.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Generic Test Capture attachment carries its contentType and its file path in the form the PM artifact contract uses."
- "An artifact produced by a generic external Project command keeps explicit producer and external-Project attribution and confers no PM browser authority."
- "Evidence whose attachment metadata follows the PM artifact contract stays portable across reporters."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: generic_test_capture_attachment_interop
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: generic_test_capture_attachment_interop
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0047
preserved_exact_tokens:
- Test Capture
- contentType
- report attachments
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-086 - Evidence Media Doctor Checks

```yaml
plan_unit_id: N2-086
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor Evidence Media checks validate required layout files, artifact path/hash/MIME integrity, timeline artifact references, renderability for failed runs, fallback link generation, chat-card quality, and emit doctor.evidence_media.checked with PASS/FAIL and remediation.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: evidence_media_doctor_checks
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: evidence_media_doctor_checks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0048
preserved_exact_tokens:
- doctor.evidence_media.checked
- chat_cards
- PASS/FAIL
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-087 - Evidence Media Failure Severity

```yaml
plan_unit_id: N2-087
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Evidence media failures classify missing manifest/timeline as FAIL, missing failed-run media as WARN unless policy requires mandatory video, and hash mismatch or broken paths as FAIL.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: evidence_media_failure_severity
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: evidence_media_failure_severity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0048
preserved_exact_tokens:
- FAIL
- WARN
- Hash mismatch
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-088 - Live Visualization Execution Scope

```yaml
plan_unit_id: N2-088
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Live visualization defines non-headless visual execution for web, desktop, iOS, and Android so users can watch automation in real time while preserving the Section 13 evidence contract.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_execution_scope
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_execution_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0049
preserved_exact_tokens:
- non-headless visual execution
- web
- desktop
- iOS
- Android
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-089 - Live Visualization Unified Orchestrator Flow

```yaml
plan_unit_id: N2-089
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Unified live visualization selects a provider/tool profile, runs preflight, launches a visible target, emits live.session.started, executes scenario actions, captures evidence in parallel, streams progress to chat, finalizes manifest/summary/checks, emits live.session.completed, and renders evidence using Section 13 media rules.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A live visualization session emits live.session.started before it executes scenario actions and emits live.session.completed after it finalizes the manifest, summary and checks."
- "Preflight runs before the visible target launches."
- "The session selects a provider and tool profile, then renders its evidence under the Section 13 media rules."
- "Evidence is captured in parallel with the scenario actions while progress streams to chat."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_unified_orchestrator_flow
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_unified_orchestrator_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0050
preserved_exact_tokens:
- live.session.started
- live.session.completed
- web.pm_browser.visible
- desktop.appium.windows
- ios.appium.xcuitest.simulator
- android.appium.uiautomator2.emulator
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/assistant-chat-design.md'
```

### N2-090 - Visible Web Browser Product Boundary

```yaml
plan_unit_id: N2-090
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Web live visualization uses only Browser Program or policy-gated Expert Browser Program over BrowserRuntimeService. BrowserWorkspace, BrowserPage, PageGeneration, BrowserAction, and Test Capture are PM-owned contracts; external Project artifacts may be ingested only with explicit attribution and confer no browser authority.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Web live visualization runs only through Browser Program or the policy-gated Expert Browser Program over BrowserRuntimeService."
- "An external Project artifact is ingested only with explicit attribution, and it confers no browser, profile or credential authority."
- "BrowserWorkspace, BrowserPage, PageGeneration, BrowserAction and Test Capture stay PM-owned contracts."
- "A user Project's independently managed Playwright suite is treated as a generic external Project command and not as a PM browser path."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visible_web_browser_product_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: visible_web_browser_product_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0050
preserved_exact_tokens:
- BrowserRuntimeService
- Browser Program
- Expert Browser Program
- BrowserWorkspace
- BrowserPage
- PageGeneration
- BrowserAction
- Test Capture
negative_constraints:
- Do not implement, expose, label, or imply a PM Playwright runtime, facade, compatibility layer, browser backend, attach bridge, package, port, MCP route, command, Doctor or Settings capability, or capture engine.
- Do not treat a user Project's independently managed Playwright suite, run only as a generic external Project command/process, as a PM browser path or ingest its Test Capture/artifact refs without explicit external-Project attribution.
- Do not grant a generic external Project command/process BrowserWorkspace, BrowserPage, BrowserControllerLease, AuthBrowserSession, profile, credential, or internal transport authority through artifact ingestion.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-091 - Native And Mobile Visible Providers

```yaml
plan_unit_id: N2-091
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Desktop automation uses Appium Windows Driver or mac2; iOS supports Xcode previews and Appium XCUITest simulator sessions; Android launches a deterministic emulator/AVD and runs UiAutomator2, with optional direct emulator lifecycle via Android emulator CLI.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: native_mobile_visible_providers
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: native_mobile_visible_providers
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0050
preserved_exact_tokens:
- Appium Windows Driver
- mac2
- Xcode previews
- XCUITest
- UiAutomator2
- Android emulator CLI
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-092 - Live Visualization Doctor Categories And Common Checks

```yaml
plan_unit_id: N2-092
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor preflight adds doctor.live_visualization and doctor.browser.runtime, and common checks cover Node/npm availability, writable evidence/runtime artifact path, and display availability unless the selected provider supports an alternative.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_doctor_common_checks
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_doctor_common_checks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0051
preserved_exact_tokens:
- doctor.live_visualization
- doctor.browser.runtime
- DISPLAY
- Wayland
- Node/npm
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-093 - PM Browser Runtime Preflight And Packaging Boundary

```yaml
plan_unit_id: N2-093
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: BrowserRuntimeService preflight verifies bundled runtime health/version, startup, editor-tab and detached hosts, packaging/update/install metadata, offline packaging distinction, optional wef/cargo-wef CEF integrity, package-size budget around 1 GB, experimental-status risk capture without user-facing experimental toggles, and target page reachability for Browser Program.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: pm_browser_runtime_packaging_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: pm_browser_runtime_packaging_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0051
preserved_exact_tokens:
- BrowserRuntimeService
- Browser Program
- wef
- cargo-wef
- CEF
- ~1 GB
- /offline
negative_constraints:
- Implementation risk for experimental browser wrappers must not create user-facing experimental runtime toggles.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-094 - Native And Mobile Preflight Dependencies

```yaml
plan_unit_id: N2-094
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Desktop, iOS, and Android preflight checks cover Appium server, WinAppDriver, installed mac2 driver, Xcode CLI tools, simulator runtime, XCUITest driver/WebDriverAgent prerequisites, Xcode previews capability when selected, Android SDK/emulator/adb, requested AVD boot, and UiAutomator2 device visibility.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or live visualization behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: native_mobile_preflight_dependencies
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: native_mobile_preflight_dependencies
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0051
preserved_exact_tokens:
- Appium server
- WinAppDriver
- mac2
- Xcode CLI tools
- WebDriverAgent
- Android SDK
- adb
- AVD
- UiAutomator2
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-095 - Preflight Failure Payload And Runtime Capability Mapping

```yaml
plan_unit_id: N2-095
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Preflight failures emit code, severity, dependency, expected, observed, and remediation fields; PM browser runtime failures map to runtime_unavailable in requested/effective browser capability disclosure when a PM browser session is involved.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: preflight_failure_payload_runtime_mapping
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: preflight_failure_payload_runtime_mapping
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0051
preserved_exact_tokens:
- code
- severity
- dependency
- expected
- observed
- remediation
- runtime_unavailable
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md'
```

### N2-096 - Visual Mode Fallback Policy

```yaml
plan_unit_id: N2-096
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Lines 790-800 define visual_mode policy: local default auto prefers visible mode with interactive desktop and falls back to headless on missing visible dependencies; CI defaults to headless; forced_visible fails fast on missing prerequisites; forced_headless skips visible launch steps. Lines 801-817 of newtools-S0052 are covered by N2-097 and N2-098 after Phase 2B batch 106.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visual_mode_fallback_policy
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: visual_mode_fallback_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0052
preserved_exact_tokens:
- visual_mode = auto
- visual_mode = headless
- visual_mode = forced_visible
- visual_mode = forced_headless
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- newtools-S0052 is split across N2-096, N2-097, and N2-098 after Phase 2B batch 106.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-097 - Browser-Capable Visible Run Contract

```yaml
plan_unit_id: N2-097
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Browser-capable web runs use Browser Program as the PM-native visible path. Missing BrowserRuntimeService prerequisites surface as runtime_unavailable; forced_visible fails fast rather than silently swapping to another browser product model; Browser Program headless operation remains valid for CI or explicitly headless flows but does not redefine the visible browser UX contract.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A forced_visible run whose BrowserRuntimeService prerequisites are missing fails fast instead of swapping to another browser product model."
- "Missing BrowserRuntimeService prerequisites surface as runtime_unavailable."
- "A Browser Program headless run stays valid for CI or an explicitly headless flow, and it does not redefine the visible browser UX contract."
- "A browser-capable web run takes Browser Program as its PM-native visible path."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: browser_visible_run_contract
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: browser_visible_run_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0052
preserved_exact_tokens:
- Browser Program
- BrowserRuntimeService
- runtime_unavailable
- forced_visible
- headless fallback
- visible browser UX contract
negative_constraints:
- forced_visible mode must fail fast rather than silently swapping to a different browser product model.
- Headless fallback must not redefine the visible browser UX contract.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/Permissions_System.md'
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-098 - Visual Mode Run Metadata

```yaml
plan_unit_id: N2-098
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Runs record requested_visual_mode, effective_visual_mode, and nullable fallback_reason so visual/headless behavior is auditable across auto, forced_visible, and forced_headless modes.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visual_mode_run_metadata
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: visual_mode_run_metadata
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0052
preserved_exact_tokens:
- requested_visual_mode
- auto|forced_visible|forced_headless
- effective_visual_mode
- visible|headless
- fallback_reason
- missing_display
- runtime_unavailable
- simulator_unavailable
- emulator_boot_timeout
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md'
```

### N2-099 - Live Visualization Config Fields

```yaml
plan_unit_id: N2-099
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Implementation MUST include InterviewGuiConfig and InterviewOrchestratorConfig fields live_visualization_enabled: bool, visual_mode: "auto" | "forced_visible" | "forced_headless", and visual_targets: { web?: bool, desktop?: bool, ios?: "preview"|"simulator"|"both", android?: bool }.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_config_fields
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_config_fields
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- Implementation MUST include
- InterviewGuiConfig
- InterviewOrchestratorConfig
- 'live_visualization_enabled: bool'
- 'visual_mode: "auto" | "forced_visible" | "forced_headless"'
- 'visual_targets: { web?: bool, desktop?: bool, ios?: "preview"|"simulator"|"both", android?: bool }'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md#config-wiring, ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md'
```

### N2-100 - GuiToolCatalog Capability Flags

```yaml
plan_unit_id: N2-100
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  GuiToolCatalog entries expose capability flags supports_visible_run, supports_attach_existing, supports_recording, requires_display_server, supports_pm_built_in_browser_visible, and supports_pm_browser_focus_or_reopen.
  Amended 2026-11-25 (C-FIX79 K3 r1): the source list this unit atomizes ("GuiToolCatalog capability flags" in the concrete schema/config entries) names the last two flags in the Browser Program vocabulary, and those names are canonical: supports_browser_program_visible (formerly supports_pm_built_in_browser_visible) and supports_browser_program_focus_or_reopen (formerly supports_pm_browser_focus_or_reopen). The former names are retired aliases kept for traceability and are not catalog fields.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_tool_catalog_capability_flags
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: gui_tool_catalog_capability_flags
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- GuiToolCatalog
- supports_visible_run
- supports_attach_existing
- supports_recording
- requires_display_server
- supports_pm_built_in_browser_visible
- supports_pm_browser_focus_or_reopen
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Retired aliases 2026-11-25: supports_pm_built_in_browser_visible -> supports_browser_program_visible; supports_pm_browser_focus_or_reopen -> supports_browser_program_focus_or_reopen (Browser Program vocabulary of the source list).'
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-101 - Additive Visual Test Strategy Schema

```yaml
plan_unit_id: N2-101
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The additive test strategy schema extension includes test_type values visual_web, visual_desktop, visual_ios, and visual_android, plus optional visual_launch_command, attach_command, and evidence_capture_mode fields.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visual_test_strategy_schema
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: visual_test_strategy_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- test_type
- visual_web
- visual_desktop
- visual_ios
- visual_android
- visual_launch_command
- attach_command
- evidence_capture_mode
negative_constraints: []
compatibility_only_notes:
- The schema extension is additive.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: SchemaID:pm.test_strategy.schema.v1, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md'
```

### N2-102 - Live Visualization Seglog Events

```yaml
plan_unit_id: N2-102
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Live visualization emits live.session.started, live.step.updated, live.artifact.created, live.session.completed, and live.session.degraded events; visible Browser Program targets additionally carry browser_session_id? and session_class? when available.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A live visualization run emits live.session.started when it launches the visible target, live.step.updated and live.artifact.created as its steps and artifacts change, and live.session.completed when it finalizes."
- "When a live visualization occurrence suffers an actual capability loss, including through prelaunch fallback, the run records live.session.degraded for that occurrence."
- "A live visualization run that keeps every capability it needs emits live.session.started through live.session.completed with no live.session.degraded event."
- "A visible Browser Program target carries browser_session_id and session_class on its live events when those values are available."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_seglog_events
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_seglog_events
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- live.session.started
- live.step.updated
- live.artifact.created
- live.session.completed
- live.session.degraded
- browser_session_id?
- session_class?
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-103 - Live Visualization Doctor Checks

```yaml
plan_unit_id: N2-103
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor coverage for live visualization preserves doctor.live_visualization, doctor.live_visualization.evidence, and doctor.browser.runtime checks.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: live_visualization_doctor_checks
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: live_visualization_doctor_checks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- doctor.live_visualization
- doctor.live_visualization.evidence
- doctor.browser.runtime
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-104 - Chat Renderer Live Run Contract

```yaml
plan_unit_id: N2-104
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The chat renderer keeps live_run_card as the live status card type; PM browser open/focus actions resolve through browser_session_id when present rather than raw path guessing; artifact links resolve through manifest IDs only.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: chat_renderer_live_run_contract
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: chat_renderer_live_run_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0053
preserved_exact_tokens:
- live_run_card
- browser_session_id
- raw path guessing
- manifest IDs only
negative_constraints:
- Open/focus actions for PM browser runs resolve through browser_session_id when present rather than raw path guessing.
- Artifact links resolve through manifest IDs only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md'
```

### N2-105 - Mobile Testing Stack Defaults Scope

```yaml
plan_unit_id: N2-105
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The Mobile Testing Stacks section adds concrete command-level defaults for iOS, Android, and Expo/React Native testing and preview workflows.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mobile_testing_stack_defaults_scope
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mobile_testing_stack_defaults_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0054
preserved_exact_tokens:
- 14.5 Mobile Testing Stacks
- research-mobile-testing-stacks
- iOS
- Android
- Expo/React Native
- testing and preview workflows
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-106 - Mobile Testing Comparison Matrix

```yaml
plan_unit_id: N2-106
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'The comparison matrix preserves Swift/iOS XCTest, XCUITest, SwiftUI #Preview, @Previewable, Xcode Canvas, and iOS Simulator; Kotlin/Android Jetpack Compose testing, createComposeRule, Espresso, UIAutomator, Appium UiAutomator2, Android Emulator, and ADB; and Expo/React Native Jest/unit, Detox default, Maestro/Appium fallbacks, Expo CLI, Detox artifacts, screenshots, video, and logs.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mobile_testing_comparison_matrix
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mobile_testing_comparison_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0055
preserved_exact_tokens:
- XCTest
- XCUITest
- '#Preview'
- '@Previewable'
- Xcode Canvas
- iOS Simulator
- Jetpack Compose testing
- createComposeRule
- Espresso
- UIAutomator
- Appium UiAutomator2
- Expo / React Native
- Detox
- Maestro
- Appium
- Detox artifacts plugin
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-107 - Mobile Stack Default And Fallback Paths

```yaml
plan_unit_id: N2-107
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Recommended mobile paths are SwiftUI previews plus XCTest/XCUITest on iOS Simulator with Appium XCUITest fallback; Compose UI tests plus Espresso and UIAutomator with Appium UiAutomator2 fallback; and Expo CLI plus Detox with Maestro/Appium fallbacks for Expo/React Native.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mobile_stack_default_fallback_paths
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mobile_stack_default_fallback_paths
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0056
preserved_exact_tokens:
- SwiftUI previews
- '#Preview'
- '@Previewable'
- XCTest/XCUITest
- Appium XCUITest driver
- Compose UI tests
- Espresso
- UIAutomator
- Appium UiAutomator2
- Expo CLI
- Detox
- Maestro
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-108 - Swift IOS Generated Plan Snippets

```yaml
plan_unit_id: N2-108
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Generated Swift/iOS plans preserve the manual Xcode preview loop using #Preview and @Previewable, xcodebuild test with -scheme MyApp and -destination platform=iOS Simulator,name=iPhone 16, and simulator screenshot capture to .puppet-master/evidence/ios/sim.png.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: swift_ios_generated_plan_snippets
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: swift_ios_generated_plan_snippets
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0058
preserved_exact_tokens:
- '#Preview'
- '@Previewable'
- xcodebuild test
- -scheme MyApp
- -destination 'platform=iOS Simulator,name=iPhone 16'
- xcrun simctl io booted screenshot .puppet-master/evidence/ios/sim.png
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-109 - Kotlin Android Generated Plan Snippets

```yaml
plan_unit_id: N2-109
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Generated Kotlin/Android plans preserve ./gradlew testDebugUnitTest, ./gradlew connectedDebugAndroidTest, adb exec-out screencap -p, adb shell screenrecord /sdcard/test.mp4, and adb pull /sdcard/test.mp4 .puppet-master/evidence/android/test.mp4.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: kotlin_android_generated_plan_snippets
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: kotlin_android_generated_plan_snippets
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0059
preserved_exact_tokens:
- ./gradlew testDebugUnitTest
- ./gradlew connectedDebugAndroidTest
- adb exec-out screencap -p
- .puppet-master/evidence/android/screen.png
- adb shell screenrecord /sdcard/test.mp4
- adb pull /sdcard/test.mp4 .puppet-master/evidence/android/test.mp4
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-110 - Expo React Native Generated Plan Commands

```yaml
plan_unit_id: N2-110
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Generated Expo/React Native plans preserve npx expo start with i/a simulator shortcuts, npx expo run:ios, npx expo run:android, detox test -c ios.sim.debug, and detox test -c android.emu.debug.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: expo_react_native_generated_plan_commands
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: expo_react_native_generated_plan_commands
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0060
preserved_exact_tokens:
- npx expo start
- press i
- a (Android emulator)
- npx expo run:ios
- npx expo run:android
- detox test -c ios.sim.debug
- detox test -c android.emu.debug
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-111 - Detox Artifact Config Baseline

```yaml
plan_unit_id: N2-111
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The Detox artifact baseline preserves detox.config.js with artifacts.rootDir .puppet-master/evidence/detox and enabled screenshot, video, and log plugins, including shouldTakeAutomaticSnapshots.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: detox_artifact_config_baseline
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: detox_artifact_config_baseline
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0060
preserved_exact_tokens:
- detox.config.js
- rootDir
- .puppet-master/evidence/detox
- screenshot
- shouldTakeAutomaticSnapshots
- video
- log
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-112 - Fallback E2E Snippets

```yaml
plan_unit_id: N2-112
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Fallback E2E snippets preserve maestro test flows/smoke.yaml and Appium driver-managed screenshots/recordings through session APIs or executeScript mobile commands in the test runtime.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: fallback_e2e_snippets
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: fallback_e2e_snippets
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0061
preserved_exact_tokens:
- maestro test flows/smoke.yaml
- Appium
- session APIs
- executeScript
- mobile commands
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-113 - Preview Build Docker Actions Scope

```yaml
plan_unit_id: N2-113
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Preview, Build, Docker, and Actions contracts define deterministic Slint-rebuild behavior for Preview/Build actions and their Docker/GitHub Actions integrations.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: preview_build_docker_actions_scope
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: preview_build_docker_actions_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0062
preserved_exact_tokens:
- 14.6 Preview, Build, Docker, and Actions Contracts
- Slint-rebuild
- Preview/Build actions
- Docker/GitHub Actions integrations
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/FinalGUISpec.md#7.2, ContractName:Plans/Project_Output_Artifacts.md'
```

### N2-114 - Preview UX And Session Behavior

```yaml
plan_unit_id: N2-114
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Preview controls require Dashboard Orchestrator Status to include PREVIEW and Orchestrator Progress widget.orchestrator_status to include Preview. Preview resolves from selected stack and visual_targets, launches one preview_session_id per action, emits manifest.json, timeline.jsonl, screenshots/video when available, and shows inline chat evidence or a deterministic clickable artifact fallback.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "While the Dashboard board engine has no admitted Orchestrator widget source, Home does not offer the old Orchestrator run-progress widget as a Preview entry point."
- "When cmd.orchestrator.preview_open launches a new preview for a resolved target, that action creates one preview_session_id. Revealing the existing live session emits no new start."
- "If an available Orchestrator preview media artifact cannot render inline, the chat evidence offers a clickable artifact path."
- "For an Orchestrator preview launch, the resolved target uses the selected stack and the run configuration’s visual_targets."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: preview_ux_session_behavior
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: preview_ux_session_behavior
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0063
preserved_exact_tokens:
- PREVIEW
- widget.orchestrator_status
- Preview
- visual_targets
- preview_session_id
- manifest.json
- timeline.jsonl
- screenshot/video
- clickable artifact path
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: UICommand:cmd.orchestrator.preview_open, UICommand:cmd.orchestrator.preview_stop, UICommand:cmd.orchestrator.open_preview_artifact, SchemaID:evidence.schema.json'
```

### N2-115 - Preview UI Command IDs

```yaml
plan_unit_id: N2-115
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Reserved canonical preview UI command IDs are cmd.orchestrator.preview_open, cmd.orchestrator.preview_stop, and cmd.orchestrator.open_preview_artifact.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: preview_ui_command_ids
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: preview_ui_command_ids
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0063
preserved_exact_tokens:
- cmd.orchestrator.preview_open
- cmd.orchestrator.preview_stop
- cmd.orchestrator.open_preview_artifact
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- These command IDs are canonical and reserved.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: UICommand:cmd.orchestrator.preview_open, UICommand:cmd.orchestrator.preview_stop, UICommand:cmd.orchestrator.open_preview_artifact, SchemaID:evidence.schema.json'
```

### N2-116 - Build Controls And Artifact UI

```yaml
plan_unit_id: N2-116
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Build controls require Dashboard Orchestrator Status to include BUILD and Orchestrator Progress widget.orchestrator_status to include Build. Build action resolves native, web, mobile, or container profile from project stack and settings; GUI shows latest artifact list with open path / copy path action; chat shows a concise build summary plus artifact links.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: build_controls_artifact_ui
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: build_controls_artifact_ui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0064
preserved_exact_tokens:
- BUILD
- widget.orchestrator_status
- Build
- native
- web
- mobile
- container
- open path / copy path
- artifact links
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: UICommand:cmd.orchestrator.build_run, UICommand:cmd.orchestrator.open_build_artifact, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/UI_Command_Catalog.md'
```

### N2-117 - Build Result Payload Minima

```yaml
plan_unit_id: N2-117
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Build runs produce a normalized build_result payload containing build_id, build_profile, status, artifacts[] with path, kind, sha256, and size_bytes, plus logs_path.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: build_result_payload_minima
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: build_result_payload_minima
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0064
preserved_exact_tokens:
- build_result
- build_id
- build_profile
- status
- artifacts[]
- path
- kind
- sha256
- size_bytes
- logs_path
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: UICommand:cmd.orchestrator.build_run, UICommand:cmd.orchestrator.open_build_artifact, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/UI_Command_Catalog.md'
```

### N2-118 - Build Output Examples And Commands

```yaml
plan_unit_id: N2-118
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Build output examples and commands preserve Linux installer outputs under installer/linux/, multi-platform installer helper concrete path reporting, and reserved canonical command IDs cmd.orchestrator.build_run and cmd.orchestrator.open_build_artifact.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: build_output_examples_commands
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: build_output_examples_commands
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0064
preserved_exact_tokens:
- installer/linux/
- Multi-platform installer helper
- cmd.orchestrator.build_run
- cmd.orchestrator.open_build_artifact
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- '2026-11-25: "reserved" is historical; cmd.orchestrator.build_run and cmd.orchestrator.open_build_artifact are registered in Plans/UI_Command_Catalog.md and wired in Plans/Wiring_Matrix.production.json, which own their contracts.'
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: UICommand:cmd.orchestrator.build_run, UICommand:cmd.orchestrator.open_build_artifact, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/UI_Command_Catalog.md'
```

### N2-119 - Docker Manager Runtime Auth Surface

```yaml
plan_unit_id: N2-119
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Docker support is expressed through the Docker Manager surface covering containers, images, compose, registries, build/bake, Publish / Unraid, and project-focused Kubernetes. Docker is the default runtime mode and Podman is an alternate runtime mode inside the same surface; requested vs effective auth capability disclosure, protected missing-repository creation, and publish-side-effect separation remain required.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Docker Manager registry operation reports the requested auth capability separately from the effective auth capability."
- "Approving an image push does not approve creating a missing DockerHub repository: the missing-repository creation stays a separate, explicit and visible effect naming its namespace, repository and privacy, with private as the default."
- "Creating a missing repository is a protected operation in the Docker Manager surface."
- "Docker is the default runtime mode and Podman an alternate runtime mode inside the same Docker Manager surface."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_manager_runtime_auth_surface
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_manager_runtime_auth_surface
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0065
preserved_exact_tokens:
- Docker Manager
- containers
- images
- compose
- registries
- build/bake
- Publish / Unraid
- project-focused Kubernetes
- Docker as default runtime mode
- Podman as alternate runtime mode
- requested vs effective auth capability disclosure
- protected missing-repository creation
- publish-side-effect separation
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Containers_Registry_and_Unraid.md owns the Preflight and approval ordering contract, Kubernetes enablement rules, Kubernetes doctor checks, Future-scope placeholders, project-focused K8s deep linkage, and the Event registration contract.
- Plans/Contracts_V0.md remains the registration authority for Docker/Unraid events and Kubernetes event names.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md'
```

### N2-120 - Docker Doctor Preflight And Deprecated Alias

```yaml
plan_unit_id: N2-120
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Docker doctor/preflight rules preserve doctor.docker.engine, doctor.docker.compose, doctor.docker.buildx, doctor.dockerhub.auth.capability, doctor.dockerhub.repo.access, and Kubernetes-specific runtime checks when Kubernetes subview actions are invoked. doctor.registry.auth is a deprecated alias for DockerHub-specific flows and MUST NOT remain the visible canonical term in surface docs.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_doctor_preflight_deprecated_alias
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_doctor_preflight_deprecated_alias
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0065
preserved_exact_tokens:
- doctor.docker.engine
- doctor.docker.compose
- doctor.docker.buildx
- doctor.dockerhub.auth.capability
- doctor.dockerhub.repo.access
- Kubernetes-specific runtime checks
- doctor.registry.auth
- deprecated alias
- MUST NOT remain the visible canonical term
negative_constraints:
- doctor.registry.auth is a deprecated alias for DockerHub-specific flows and MUST NOT remain the visible canonical term in surface docs.
compatibility_only_notes: []
stale_retired_dispositions:
- doctor.registry.auth is deprecated for DockerHub-specific flows.
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/storage-plan.md'
```

### N2-121 - Docker Result Payload Minima

```yaml
plan_unit_id: N2-121
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'Docker result payload minima remain authoritative and must be reused by other docs: docker_auth_result, docker_publish_result, and unraid_template_result.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_result_payload_minima
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_result_payload_minima
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0065
preserved_exact_tokens:
- docker_auth_result
- docker_publish_result
- unraid_template_result
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Result payload minima remain authoritative here and must be reused by other docs.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Runtime_Artifacts_Panel.md'
```

### N2-122 - GitHub Actions Settings Controls

```yaml
plan_unit_id: N2-122
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Settings > Advanced coverage for GitHub Actions includes workflow template selection, trigger and matrix controls, required-secrets readiness checklist, and preview/apply generation flow.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_actions_settings_controls
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: github_actions_settings_controls
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0066
preserved_exact_tokens:
- Settings > Advanced
- workflow template selection
- trigger and matrix controls
- required-secrets readiness checklist
- preview/apply generation flow
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/FinalGUISpec.md'
```

### N2-123 - GitHub Actions Surface Readiness Alignment

```yaml
plan_unit_id: N2-123
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Generated workflows are visible from the Workflows subview; current-branch run behavior and workflow dispatch use the same repository and branch context; admin readiness for secrets, variables, and environments reuses the live GitHub Actions Settings capability/auth model; doctor.actions.workflow-ready remains the canonical readiness gate.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_actions_surface_readiness_alignment
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: github_actions_surface_readiness_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0066
preserved_exact_tokens:
- Workflows
- current-branch
- workflow dispatch
- same repository and branch context
- secrets
- variables
- environments
- doctor.actions.workflow-ready
- canonical readiness gate
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/FinalGUISpec.md'
```

### N2-124 - GitHub Workflow Source Truth And Receipts

```yaml
plan_unit_id: N2-124
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Repository workflow files under .github/workflows/ / github/workflows/ are the runtime source of truth after preview /save or apply; generated-workflow and generated required-secrets /configuration lists are historical hints and must not override current repo /worktree workflow YAML, hosted /variables/environments, or GitHub Actions > Current Branch context. Repo-level Actions /admin operations create project-scoped /receipt records and may /link a run_id through github_api evidence but never store secret values or reversible value-derived material.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "After a preview /save or apply, the repository workflow files under .github/workflows/ are the runtime source of truth over a generated-workflow list."
- "A generated required-secrets /configuration list does not override the current repo workflow YAML, the hosted /variables/environments or the GitHub Actions > Current Branch context."
- "A repo-level Actions /admin operation creates a project-scoped /receipt record that may link a run_id through github_api evidence."
- "A /receipt record stores no secret value and no reversible value-derived material."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: github_workflow_source_truth_receipts
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: github_workflow_source_truth_receipts
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0066
preserved_exact_tokens:
- .github/workflows/
- github/workflows/
- /save
- generated-workflow
- /configuration
- /worktree
- YAML
- /variables/environments
- GitHub Actions > Current Branch
- /admin
- /receipt
- /link
- run_id
- github_api
- secret values
- value-derived
negative_constraints:
- generated-workflow and generated required-secrets /configuration lists must not override current repo /worktree workflow YAML, hosted /variables/environments, or GitHub Actions > Current Branch context.
- Receipts never store secret values or reversible value-derived material.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/FinalGUISpec.md'
```

### N2-125 - Iced To Slint Automation Migration Boundary

```yaml
plan_unit_id: N2-125
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The existing Iced automation implementation remains a reference pattern while rewrite deliverables target Slint runtime semantics. Migration preserves manifest/timeline/media evidence schema compatibility, introduces backend abstraction for Slint UI surfaces, supports both headless and visible modes, and preserves doctor/preflight checks for automation dependencies and media capture capability.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: iced_slint_automation_migration_boundary
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: iced_slint_automation_migration_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0067
preserved_exact_tokens:
- Iced automation implementation
- reference pattern
- Slint runtime semantics
- manifest/timeline/media
- backend abstraction
- headless
- visible
- doctor/preflight
negative_constraints: []
compatibility_only_notes:
- Keep evidence schema compatibility (manifest/timeline/media) across automation backends.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/FinalGUISpec.md#2, ContractName:Plans/Contracts_V0.md#EventRecord, SchemaID:evidence.schema.json'
```

### N2-126 - Core Preview Build Docker Actions Doctor Matrix

```yaml
plan_unit_id: N2-126
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The Doctor/preflight matrix preserves deterministic readiness checks before Preview/Build/Docker/Actions flows execute, including doctor.preview.visual-runtime, doctor.mobile.ios-simulator, doctor.mobile.android-emulator, doctor.docker.engine, doctor.docker.compose, doctor.dockerhub.auth.capability, doctor.actions.workflow-ready, and doctor.evidence.media with their block, degrade, remediation, and fallback behaviors.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Preview, Build, Docker or Actions flow runs its named doctor readiness checks before it executes."
- "When doctor.docker.engine fails, the local Docker build and publish entry points are blocked and the remediation steps are shown."
- "The doctor matrix carries the dockerhub auth capability check as doctor.dockerhub.auth.capability and the evidence media check as doctor.evidence.media."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: core_preview_build_docker_actions_doctor_matrix
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: core_preview_build_docker_actions_doctor_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0068
preserved_exact_tokens:
- doctor.preview.visual-runtime
- doctor.mobile.ios-simulator
- doctor.mobile.android-emulator
- doctor.docker.engine
- doctor.docker.compose
- doctor.dockerhub.auth.capability
- doctor.actions.workflow-ready
- doctor.evidence.media
- Block
- Keep run result
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:Plans/FinalGUISpec.md#74-settings-unified, ContractName:Plans/newtools.md#13-evidence-in-chat-contract-and-flow-research-evidence-media-chat, SchemaID:evidence.schema.json'
```

### N2-127 - Browser And Custom GUI Doctor Matrix

```yaml
plan_unit_id: N2-127
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Browser and custom GUI Doctor checks preserve doctor.browser.runtime for PM-managed bundled CEF-class runtime health, wef/cargo-wef CEF cache integrity, runtime_unavailable failure behavior, doctor.gui.custom-headless for plan_custom_headless_tool = true evidence layout, and doctor.gui_tool_catalog.freshness last_updated metadata warnings.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: browser_custom_gui_doctor_matrix
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: browser_custom_gui_doctor_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0068
preserved_exact_tokens:
- doctor.browser.runtime
- PM-managed bundled CEF-class runtime
- wef
- cargo-wef
- runtime_unavailable
- doctor.gui.custom-headless
- plan_custom_headless_tool = true
- doctor.gui_tool_catalog.freshness
- last_updated
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- doctor.gui_tool_catalog.freshness warns when catalog metadata may be stale.
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:Plans/FinalGUISpec.md#74-settings-unified, ContractName:Plans/newtools.md#13-evidence-in-chat-contract-and-flow-research-evidence-media-chat, SchemaID:evidence.schema.json'
```

### N2-128 - MCP And Cited Websearch Doctor Matrix

```yaml
plan_unit_id: N2-128
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: MCP and cited websearch Doctor checks preserve doctor.mcp.context7, doctor.mcp.provider-ready, doctor.websearch.cited, and websearch_cited dry-run/provider health behavior; missing tools are not silently advertised and unavailable cited search surfaces explicit config, auth, or timeout reasons.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: mcp_cited_websearch_doctor_matrix
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: mcp_cited_websearch_doctor_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0068
preserved_exact_tokens:
- doctor.mcp.context7
- doctor.mcp.provider-ready
- doctor.websearch.cited
- websearch_cited
- configured provider order
- do not silently advertise missing tools
negative_constraints:
- MCP-backed tools must not be silently advertised when missing.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md#72-manual-prune-clean-workspace-action, ContractName:Plans/FinalGUISpec.md#74-settings-unified, ContractName:Plans/newtools.md#13-evidence-in-chat-contract-and-flow-research-evidence-media-chat, SchemaID:evidence.schema.json'
```

### N2-129 - Debug Target Classification And Routing

```yaml
plan_unit_id: N2-129
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Debug Mode classifies targets as workspace-built /workspace, browser/website, or black-box binary/app before choosing tooling. The Debug target registry records launch config, URL, attach PID, browser session, or imported evidence bundle and routes each target to the collector through log sink, built-in browser session plus agent tools, DAP adapter, or manual attach intake.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_target_classification_routing
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_target_classification_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0069
preserved_exact_tokens:
- Debug Mode
- /workspace
- browser/website
- black-box binary/app
- Debug target registry
- launch config
- URL
- attach PID
- browser session
- imported evidence bundle
- collector
- DAP adapter
- manual attach intake
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-130 - Grounded PM Debug Core And Web Repro Path

```yaml
plan_unit_id: N2-130
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'The grounded PM Debug core is H + I + J + E + A: PM points at a target, stays inside the overlay/runtime architecture rather than creating a new runtime mode, sends evidence through runtime-artifact and seglog pipelines, supports assistant/session inspection, and allows MVP temporary instrumentation only under an explicit instrumentation contract. MVP web/debug repro uses Browser Program with dev_session_id and output-problems-ports linkage, including /test/dev-server loops; classical DAP remains a separate adapter/surface.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Debug Mode stays inside the overlay/runtime architecture and creates no new runtime mode."
- "MVP temporary instrumentation is allowed only under an explicit instrumentation contract."
- "Debug evidence goes through the runtime-artifact and seglog pipelines."
- "A web debug repro runs through Browser Program with dev_session_id and output-problems-ports linkage, while a classical DAP debugger stays a separate adapter."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: grounded_pm_debug_core_web_repro
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: grounded_pm_debug_core_web_repro
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0069
preserved_exact_tokens:
- H + I + J + E + A
- overlay/runtime architecture
- new runtime mode
- runtime-artifact
- seglog
- temporary instrumentation
- Browser Program
- dev_session_id
- output-problems-ports
- /test/dev-server
- Classical DAP
negative_constraints:
- Debug Mode must stay inside the overlay/runtime architecture instead of creating a new runtime mode.
- Classical DAP debugging remains a separate related adapter/surface rather than the primary web repro mode.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-131 - Debug Adapters Auth Session And Evidence Attach Constraints

```yaml
plan_unit_id: N2-131
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Research-grade non-browser adapters remain advanced options behind target-registry and policy checks. Browser Program uses an isolated ephemeral BrowserWorkspace; when authentication requires protected interaction, Debug moves to attention_required and hands control to a human-only protected AuthBrowserSession. Protected content and state never enter agent/tool/recorder/PageRepresentation/screenshot/console/network capture, and tool-emitted debug evidence enters chat only through bounded user-visible attach rules.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A research-grade non-browser adapter is offered only as an advanced option behind target-registry and policy checks."
- "When a target needs authentication that requires protected interaction, Debug moves to attention_required and hands control to a human-only protected AuthBrowserSession."
- "Protected content and state of a protected AuthBrowserSession appear in no agent, tool, recorder, PageRepresentation, screenshot, console or network capture."
- "A tool-emitted debug artifact reaches chat only through the bounded user-visible attach rules."
- "Browser Program runs in an isolated ephemeral BrowserWorkspace."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_adapters_auth_evidence_attach_constraints
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_adapters_auth_evidence_attach_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0069
preserved_exact_tokens:
- Research-grade adapters
- advanced options
- BrowserWorkspace
- AuthBrowserSession
- attention_required
- human-only
- protected session
- zero capture
- bounded, user-visible attach model
negative_constraints:
- If a target requires authentication and no valid automation session exists, Debug moves to attention_required rather than silently reusing an unrelated user profile.
- PM browser automation must not acquire a backend, attach bridge, MCP route, or compatibility surface.
- Protected AuthBrowserSession content, state, and controls must not be exposed to an agent, tool, recorder, PageRepresentation reader, screenshotter, console reader, or network observer.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-132 - Enterprise Host Trust Preflight

```yaml
plan_unit_id: N2-132
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Debug, MCP, custom-plugin, networked-tool, /shell/debugger, and /tunnel/browser actions run through shared /trust/proxy/governance preflight. Every /custom/plugin/networked tool profile declares contacted hosts and /domains before dispatch; undeclared hosts, domains, proxy targets, or remote authorities return blocked_preflight. Governance denials preserve deny-code families, and restart-persistent host/trust decisions must be explicit /durable permission or trust records rather than inferred from transient debug runs. The eight deny codes and their fixed blocked_family, blocked_reason_code and retry mapping onto the Permissions_System.md blocked-state payload are stated in this document's Shared Trust Proxy Deny Codes section.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An undeclared host, domain, proxy target or remote authority on a /custom/plugin/networked tool profile returns blocked_preflight before dispatch."
- "Debug, MCP, custom-plugin, networked-tool, /shell/debugger and /tunnel/browser actions run through the shared /trust/proxy/governance preflight."
- "A host or trust decision that survives restart is stored as an explicit /durable permission or trust record and never inferred from a transient debug run."
- "A governance denial keeps its deny-code family in the reported denial."
- "A governance denial reports blocked_family and blocked_reason_code from the fixed map of the eight deny codes, and a blocked_preflight action becomes retryable only once its named precondition is met, with the retry re-running the whole preflight."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: enterprise_host_trust_preflight
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: enterprise_host_trust_preflight
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0070
preserved_exact_tokens:
- /trust/proxy/governance
- /shell/debugger
- /tunnel/browser
- /custom/plugin/networked
- /domains
- blocked_preflight
- deny-code
- /durable
negative_constraints:
- Undeclared host, domain, proxy target, or remote authority expansion returns blocked_preflight rather than silently broadening session permission.
- Host/trust decisions that survive restart must be explicit /durable permission or trust records, not inferred from transient debug runs.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-133 - Debug Instrumentation Scope Taxonomy

```yaml
plan_unit_id: N2-133
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The Debug automation profile classifies temporary instrumentation scope exactly as env_config_activation, ephemeral_tool_install, wrapper_launcher, temporary_source_patch, and debugger_or_profiler_attach. Each scope records temporary/durable status, cleanup path, sensitive-runtime impact, and cleanup-failure recovery; wrapper_launcher and debugger_or_profiler_attach are stricter than read-only inspection, temporary_source_patch requires a revert path, and ephemeral_tool_install requires install location, provenance, and cleanup path before dispatch.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A temporary_source_patch carries a revert path before the patch executes."
- "wrapper_launcher and debugger_or_profiler_attach are classified as stricter than read-only inspection."
- "Each instrumentation scope records its temporary or durable status, its cleanup path, its sensitive-runtime impact and its cleanup-failure recovery."
- "An ephemeral_tool_install records its install location, provenance and cleanup path before dispatch."
- "An unresolved instrumentation cleanup enters cleanup-recovery before any new mutation-capable loop starts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_instrumentation_scope_taxonomy
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_instrumentation_scope_taxonomy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0071
preserved_exact_tokens:
- env_config_activation
- ephemeral_tool_install
- wrapper_launcher
- temporary_source_patch
- debugger_or_profiler_attach
- cleanup path
- sensitive-runtime impact
- revert path
- install location
- provenance
negative_constraints:
- temporary_source_patch requires a revert path before execution.
- ephemeral_tool_install requires an install location, provenance, and cleanup path before dispatch.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/GitHub_Integration.md'
```

### N2-134 - Debug Discovery Outputs

```yaml
plan_unit_id: N2-134
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Required Debug discovery outputs include preferred local or remote dev/test runner, browser automation stack and visibility mode support, structured log and trace collectors, source-map or symbolization support, DAP adapter availability, temporary instrumentation install/rollback path, and target discovery/environment preparation capability for dev session, browser session, debugger attach, imported bundle intake, and policy-selected tracing/debug tooling.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For an ephemeral_tool_install, Debug discovery identifies the instrumentation's install and rollback path, and dispatch requires its install location, provenance and cleanup path. The scope also records cleanup-failure recovery."
- "Debug discovery output names the preferred local or remote dev/test runner and the browser automation stack with the visibility modes that stack supports."
- "Debug discovery output reports DAP adapter availability and source-map or symbolization support for a debugger attach, and the structured log and trace collectors for the target."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_discovery_outputs
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_discovery_outputs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0071
preserved_exact_tokens:
- preferred local or remote dev/test runner
- browser automation stack and visibility mode support
- structured log and trace collectors
- source-map or symbolization support
- DAP adapter availability
- temporary instrumentation install / rollback path
- target discovery / environment preparation capability
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/GitHub_Integration.md'
```

### N2-135 - Debug Selection And Cleanup Escalation Order

```yaml
plan_unit_id: N2-135
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Debug selection order uses project-native or repo-declared tooling first, already-installed environment tooling second, temporary investigation-scoped tooling /install only when cleanup path and policy allow it, and imported evidence bundles/manual attach as fallback inputs. Escalation proceeds through non-invasive capture, permitted non-invasive tracers or debugger attachments, temporary instrumentation patches only after lower tiers are insufficient, tentative durable fix, automated verification, instrumentation removal, and cleanup-recovery before any new mutation-capable loop starts.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Debug selection takes project-native or repo-declared tooling first and already-installed environment tooling second."
- "A temporary investigation-scoped tooling /install happens only when a cleanup path exists and policy allows it."
- "Unresolved cleanup enters cleanup-recovery before any new mutation-capable loop starts."
- "A temporary instrumentation patch is applied only after the lower escalation tiers proved insufficient."
- "Imported evidence bundles and manual attach stay the fallback inputs of debug selection."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_selection_cleanup_escalation_order
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_selection_cleanup_escalation_order
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0071
preserved_exact_tokens:
- project-native or repo-declared tooling first
- already-installed environment tooling second
- temporary, investigation-scoped tooling /install
- cleanup path
- imported evidence bundles
- manual attach
- non-invasive readback/capture
- temporary instrumentation patches
- cleanup-recovery
- mutation-capable loop
negative_constraints:
- Temporary investigation-scoped tooling /install is allowed only when a cleanup path exists and policy allows it.
- Unresolved cleanup enters explicit cleanup-recovery before any new mutation-capable loop starts.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MiscPlan.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/assistant-chat-design.md'
```

### N2-136 - Debug Mode Doctor Checks

```yaml
plan_unit_id: N2-136
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Debug Mode doctor checks preserve doctor.debug.browser-runtime, doctor.debug.dap-adapter, doctor.debug.log-trace-pipeline, doctor.debug.instrumentation-scope, and doctor.debug.remote-host with their hide, degrade, block, fallback, and remediation behaviors.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_mode_doctor_checks
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: debug_mode_doctor_checks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0071
preserved_exact_tokens:
- doctor.debug.browser-runtime
- doctor.debug.dap-adapter
- doctor.debug.log-trace-pipeline
- doctor.debug.instrumentation-scope
- doctor.debug.remote-host
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md'
```

### N2-137 - Docker Unraid Side-Effect Gate Matrix

```yaml
plan_unit_id: N2-137
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'The Docker/Unraid validation matrix gates side effects by action scope: Docker engine, compose, buildx, and DockerHub auth block local Docker build/publish entry points when failing; dockerhub repo access blocks remote image push; Unraid template-repo and ca-profile checks block only managed template-repo follow-on stages or auto-push while preserving local Docker image push results and visible remediation.'
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A failing doctor.docker.engine check blocks the local Docker build and publish entry points."
- "A build-only action needs doctor.docker.engine and doctor.docker.buildx, and does not need doctor.docker.compose unless compose is the selected build path."
- "A publish needs doctor.dockerhub.auth.capability and doctor.dockerhub.repo.access, and does not fail solely because compose validation is irrelevant to the publish path."
- "A failing Unraid template-repo or ca-profile check blocks only the managed template-repo follow-on stage or auto-push and leaves the local Docker image push result intact with visible remediation."
- "A doctor.unraid.ca-profile in needs_review state does not block the local Docker image push."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_unraid_side_effect_gate_matrix
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_unraid_side_effect_gate_matrix
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0074
preserved_exact_tokens:
- doctor.docker.engine
- doctor.docker.compose
- doctor.docker.buildx
- doctor.dockerhub.auth.capability
- doctor.dockerhub.repo.access
- doctor.unraid.template-repo
- doctor.unraid.ca-profile
- needs_review
- local Docker image push
- auto-push
- visible remediation
negative_constraints:
- doctor.unraid.template-repo does not block local Docker image push.
- doctor.unraid.ca-profile in needs_review state does not block local Docker image push.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-138 - After-Build Push And Blocked Outcome Semantics

```yaml
plan_unit_id: N2-138
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: push_policy = after_build dispatches cmd.orchestrator.push_image as a separate remote side-effect step only after a successful local build result exists. Permission-guard or confirmation blocks resolve to *.blocked outcomes rather than *.failed so intentional non-execution remains distinct from runtime failure.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "push_policy = after_build dispatches cmd.orchestrator.push_image only after a successful local build result exists."
- "The image push is dispatched as its own remote side-effect step after the local build."
- "A permission-guard or confirmation block resolves the step to a *.blocked outcome rather than a *.failed outcome."
- "A denied after-build push resolves to a blocked outcome with blocked_step push_image, not a failed one, and preserves the local build result."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: after_build_push_blocked_outcome_semantics
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: after_build_push_blocked_outcome_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0074
preserved_exact_tokens:
- push_policy = after_build
- cmd.orchestrator.push_image
- separate remote side-effect step
- successful local build result
- '*.blocked'
- '*.failed'
negative_constraints:
- Permission-guard or confirmation blocks MUST resolve to *.blocked outcomes, not *.failed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-139 - DockerHub Auth Mode Resolution

```yaml
plan_unit_id: N2-139
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Where section 14.7 reads like a PAT-only contract, requested_auth_mode supports at least browser and pat. Validation MUST resolve requested auth into effective_auth_provider_state, effective_capabilities[], validated account identity, and degraded reason when capability is partial.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A DockerHub validation request with `requested_auth_mode` set to `browser` resolves to an `effective_auth_provider_state` and `effective_capabilities[]` for that mode, and the browser path is not read as a PAT-only contract."
- "A resolved capability set that covers only part of the requested DockerHub operation comes back with a degraded reason beside the validated account identity."
- "Repository discovery and creation use the validated effective capability set, and browser login or a PAT is not taken to imply full management access (N2-140)."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dockerhub_auth_mode_resolution
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: dockerhub_auth_mode_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0075
preserved_exact_tokens:
- requested_auth_mode
- browser
- pat
- Validation MUST resolve
- effective_auth_provider_state
- effective_capabilities[]
- validated account identity
- degraded reason
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-140 - Effective Capability Repository Creation Guard

```yaml
plan_unit_id: N2-140
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Namespace/repository discovery and repository creation MUST use the validated effective capability set; the app MUST NOT assume browser login or PAT implies full management access. If publish is requested and the target repository does not exist, repository creation follows PS-146/147 with the actual namespace, repository, and privacy and a private default. Regular requires explicit confirmation, mandatory when exact-effect approval is absent; admitted YOLO/autonomy behavior or an exact build grant invokes the same writer with typed authority, without another ordinary yes or a fabricated human confirmation. Capability, trust, FileSafe, secrets, currentness and unknown-effect reconciliation remain required.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Namespace and repository discovery and repository creation use the validated effective capability set, and a browser login or PAT is not read as full management access."
- "A requested publish whose target repository does not exist creates that repository only after its own admission under PS-146/147 for the exact target and effect, with the actual namespace, repository and privacy, private by default."
- "In Regular mode an absent exact-effect approval makes the repository-creation confirmation mandatory."
- "Admitted YOLO/autonomy behavior or an exact build grant invokes the same repository writer with typed authority and fabricates no human confirmation."
- "When a repository creation's outcome is unknown, the flow reconciles the original effect before retrying, so no second speculative create reaches the registry."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: effective_capability_repository_creation_guard
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: effective_capability_repository_creation_guard
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0075
preserved_exact_tokens:
- Namespace/repository discovery
- repository creation
- MUST use the validated effective capability set
- MUST NOT assume browser login or PAT implies full management access
- explicit confirmation
- namespace
- repository
- privacy
- mandatory
- YOLO/autonomy behavior
negative_constraints:
- The app MUST NOT assume browser login or PAT implies full management access.
- Repository creation requires PS-146/147 authority; Regular confirmation is mandatory when exact-effect approval is absent. Admitted YOLO/autonomy behavior or an exact build grant never fabricates human approval and retains capability, trust, FileSafe, secrets and currentness checks.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-141 - DockerHub Auth Alias Retirement

```yaml
plan_unit_id: N2-141
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: doctor.registry.auth is deprecated for DockerHub-specific flows and MUST be treated as an alias of doctor.dockerhub.auth.capability only until old references are removed.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dockerhub_auth_alias_retirement
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: dockerhub_auth_alias_retirement
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0077
preserved_exact_tokens:
- doctor.registry.auth
- deprecated
- doctor.dockerhub.auth.capability
- only until old references are removed
negative_constraints:
- doctor.registry.auth is deprecated for DockerHub-specific flows.
compatibility_only_notes: []
stale_retired_dispositions:
- doctor.registry.auth is deprecated for DockerHub-specific flows and is compatibility-only until old references are removed.
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-142 - Docker Action-Scope Preflight Rules

```yaml
plan_unit_id: N2-142
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Docker action-scope rules keep build-only actions limited to doctor.docker.engine and doctor.docker.buildx unless compose is selected; Run/preview actions require doctor.docker.compose when compose is the selected runtime path and port availability only when a user-facing access URL is expected; Publish requires doctor.dockerhub.auth.capability and doctor.dockerhub.repo.access and must not fail solely because compose validation is irrelevant.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A build-only Docker action requires only doctor.docker.engine and doctor.docker.buildx unless compose is selected."
- "A Run or preview action requires doctor.docker.compose when compose is the selected runtime path, and port availability only when a user-facing access URL is expected."
- "A Publish action requires doctor.dockerhub.auth.capability and doctor.dockerhub.repo.access and does not fail solely because compose validation is irrelevant."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_action_scope_preflight_rules
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_action_scope_preflight_rules
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0077
preserved_exact_tokens:
- Build-only actions
- doctor.docker.engine
- doctor.docker.buildx
- doctor.docker.compose
- Run/preview actions
- user-facing access URL
- Publish
- doctor.dockerhub.auth.capability
- doctor.dockerhub.repo.access
- MUST NOT fail solely because compose validation is irrelevant
negative_constraints:
- Publish MUST NOT fail solely because compose validation is irrelevant to the selected publish path.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-143 - DockerHub Unraid Doctor Table Rows

```yaml
plan_unit_id: N2-143
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Canonical DockerHub/Unraid Doctor rows preserve doctor.docker.buildx, doctor.dockerhub.auth.capability, doctor.dockerhub.repo.access, doctor.unraid.template-repo, and doctor.unraid.ca-profile with their required signals and block/warn/follow-on failure behaviors.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dockerhub_unraid_doctor_table_rows
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: dockerhub_unraid_doctor_table_rows
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0076
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0077
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- doctor.docker.buildx
- doctor.dockerhub.auth.capability
- doctor.dockerhub.repo.access
- doctor.unraid.template-repo
- doctor.unraid.ca-profile
- Block container build/publish
- Block repo browsing/creation/publish
- Block publish; preserve local build result
- Block managed follow-on push/update
- Allow local generation with warning
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- newtools-S0076 is a structural doctor/preflight heading; its concrete doctor rows are represented here.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-144 - Docker Auth Result Payload Minimum

```yaml
plan_unit_id: N2-144
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: docker_auth_result MUST include requested_auth_mode, effective_auth_provider_state, effective_capabilities[], effective_account_identity, last_validation_timestamp, last_validation_host, and degraded_reason?. Evidence/result contract additions record requested mode, effective capability set, account identity, validation timestamp, and degraded reason if any.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_auth_result_payload_minimum
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_auth_result_payload_minimum
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0075
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- docker_auth_result
- MUST include
- requested_auth_mode
- effective_auth_provider_state
- effective_capabilities[]
- effective_account_identity
- last_validation_timestamp
- last_validation_host
- degraded_reason?
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The payload token is introduced by the normative override and expanded in the Result payload minima section.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-145 - Docker Publish Result Payload Minimum

```yaml
plan_unit_id: N2-145
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: docker_publish_result MUST include publish_result_id, registry_host, namespace, repository, tags[], digests[], platforms[], and sanitized_logs_path. Evidence/result contract additions record registry host, namespace, repository, pushed tags, digest(s), platform list, and sanitized logs path.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_publish_result_payload_minimum
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_publish_result_payload_minimum
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0075
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- docker_publish_result
- publish_result_id
- registry_host
- namespace
- repository
- tags[]
- digests[]
- platforms[]
- sanitized_logs_path
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The payload token is introduced by the normative override and expanded in the Result payload minima section.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-146 - Unraid Template Result Payload And Enums

```yaml
plan_unit_id: N2-146
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: unraid_template_result MUST include publish_result_id, template_xml_path, template_repo_id, maintainer_slug, commit_status, push_status, ca_profile_state, and review_state. Its enums preserve commit_status values not_attempted, committed, skipped_unrelated_changes, failed; push_status values not_attempted, skipped_auto_push_disabled, push_in_progress, completed, failed; review_state values clean and needs_review, independent of a successful local commit; and ca_profile_state values existing_user_managed, auto_generated_needs_review, and project_override_active.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "`unraid_template_result` carries `publish_result_id`, `template_xml_path`, `template_repo_id`, `maintainer_slug`, `commit_status`, `push_status`, `ca_profile_state` and `review_state`."
- "The `review_state` enum holds `clean` and `needs_review` only, and the `ca_profile_state` enum holds `existing_user_managed`, `auto_generated_needs_review` and `project_override_active` only."
- "The commit_status enum is closed to not_attempted, committed, skipped_unrelated_changes and failed. The push_status enum is closed to not_attempted, skipped_auto_push_disabled, push_in_progress, completed and failed."
- "An Unraid template with a successful local commit can still report needs_review. While that review is required, auto-push remains blocked."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: unraid_template_result_payload_enums
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: unraid_template_result_payload_enums
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0075
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- unraid_template_result
- template_xml_path
- template_repo_id
- maintainer_slug
- commit_status
- push_status
- ca_profile_state
- review_state
- not_attempted
- committed
- skipped_review_required
- skipped_unrelated_changes
- failed
- skipped_auto_push_disabled
- push_in_progress
- completed
- clean
- needs_review
- existing_user_managed
- auto_generated_needs_review
- project_override_active
negative_constraints: []
compatibility_only_notes:
- "The token skipped_review_required is retired lineage since 2026-12-01 (CEN4, DL-2611); a template that needs review is recorded in the local copy and only the publish waits, and the token list needs the owner's migration note."
stale_retired_dispositions: []
owner_boundary_notes:
- The payload token is introduced by the normative override and expanded in the Result payload minima section.
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-147 - Docker CLI Buildx API Responsibility Split

```yaml
plan_unit_id: N2-147
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'DockerHub/Unraid responsibilities are separated: Docker CLI / Buildx performs local runtime, image build, login, and push execution; Docker Hub API is used only for namespace/repository discovery and repository creation when Puppet Master needs app-managed listing/creation behavior; DockerHub is not a storage location for Unraid XML.'
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_cli_buildx_api_responsibility_split
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_cli_buildx_api_responsibility_split
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- Docker CLI / Buildx
- local runtime
- image build
- login
- push execution
- Docker Hub API
- namespace/repository discovery
- repository creation
- Do not treat DockerHub as a storage location for Unraid XML
negative_constraints:
- Do not treat DockerHub as a storage location for Unraid XML.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-148 - Expanded DockerHub Auth Creation Flow

```yaml
plan_unit_id: N2-148
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Detect whether the active project is Docker-related, resolve requested_auth_mode, validate effective_capabilities, and allow browser/device login or PAT-based auth, with PAT remaining the recommended explicit path. Missing-repository creation follows PS-146/147, showing namespace, repository name, and privacy with a private default. Regular uses its mandatory confirmation dialog when exact-effect approval is absent; admitted YOLO/autonomy modes or an exact build grant invokes the same writer with typed authority, without another ordinary yes or a fabricated human confirmation. Capability, trust, FileSafe, secrets, currentness and unknown-effect reconciliation remain required.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Docker-assisted auth flow resolves requested_auth_mode, launches the selected browser or device login or PAT path, and uses the effective_capabilities that flow validated for namespace and repository management."
- "The DockerHub auth flow allows browser/device login and PAT-based auth, and it presents PAT as the recommended explicit path."
- "A missing repository is created as its own effect under PS-146/147 authority, showing its namespace, repository name and privacy, private by default."
- "In Regular mode the mandatory confirmation dialog appears when exact-effect approval is absent, while an admitted YOLO/autonomy mode or an exact build grant goes through the same writer with typed authority."
- "After a lost reply from the missing-repository create, the unknown remote outcome is reconciled before any retry and the creation is never repeated speculatively."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: expanded_dockerhub_auth_creation_flow
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: expanded_dockerhub_auth_creation_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- Detect whether the active project is Docker-related
- requested_auth_mode
- effective_capabilities
- browser/device login
- PAT-based auth
- PAT remaining the recommended explicit path
- mandatory confirmation dialog
- namespace
- repository name
- privacy
- YOLO/autonomy modes
negative_constraints:
- Missing-repository creation requires PS-146/147 authority; absent Regular approval asks, while admitted YOLO/autonomy modes or an exact build grant proceeds through the same writer without fabricated human approval. Capability, trust, FileSafe, secrets and currentness checks remain required.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-149 - Buildx Preview Push And Unraid Follow-On Flow

```yaml
plan_unit_id: N2-149
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: The expanded runtime/publish flow builds with docker buildx build, runs containers for preview/testing and surfaces user-facing access points when available, pushes to DockerHub using the selected namespace/repository/tag set, generates or updates Unraid XML by default unless disabled, and for managed template-repo workflows updates the repo, auto-commits by default, exposes a one-click push UI action, and keeps auto-push disabled by default.
gui_related: true
gui_classification_reason: The unit covers GUI/user-visible testing, settings, evidence, or surface behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The publish flow builds with docker buildx build, runs containers for preview and testing, and surfaces user-facing access points when available."
- "The flow pushes to DockerHub using the selected namespace, repository and tag set."
- "Unraid XML is generated or updated by default unless the user disabled it."
- "A managed template-repo workflow auto-commits by default, exposes the one-click push UI action, and keeps auto-push disabled by default."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: buildx_preview_push_unraid_follow_on_flow
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: buildx_preview_push_unraid_follow_on_flow
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- docker buildx build
- preview/testing
- user-facing access points
- Push to DockerHub
- namespace/repository/tag set
- generate/update Unraid XML by default unless the user disabled it
- managed template-repo workflow
- auto-commit by default
- one-click push UI action
- auto-push disabled by default
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/newtools.md
preserved_contractrefs: []
```

### N2-150 - Docker Unraid Evidence ContractRef Overlay

```yaml
plan_unit_id: N2-150
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Docker/Unraid evidence/result contract additions preserve docker_auth_result, docker_publish_result, and unraid_template_result summary semantics and retain the final ContractRef overlay to Plans/Containers_Registry_and_Unraid.md, Plans/FinalGUISpec.md, Plans/Orchestrator_Page.md, PolicyRule:no_secrets_in_storage, and SchemaID:evidence.schema.json.
gui_related: false
gui_classification_reason: The unit covers backend, policy, schema, compatibility, or owner-boundary behavior rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered requirement remains represented by a fine-grained PlanUnit instead of the residual source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_unraid_evidence_contractref_overlay
reasoning_tier: standard
context_scope: newtools_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: docker_unraid_evidence_contractref_overlay
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0078
preserved_exact_tokens:
- Evidence/result contract additions
- docker_auth_result
- docker_publish_result
- unraid_template_result
- PolicyRule:no_secrets_in_storage
- SchemaID:evidence.schema.json
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Containers_Registry_and_Unraid.md, FinalGUISpec, Orchestrator_Page, and evidence schema remain cross-doc consumers/authorities through the preserved ContractRef.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md, PolicyRule:no_secrets_in_storage, SchemaID:evidence.schema.json'
```

### N2-001 - GUI Testing Tools Retired Source-Preserving Bridge

```yaml
plan_unit_id: N2-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/newtools.md
canonical_text: N2-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 107 because newtools-S0001 through newtools-S0078 are covered by N2-002 through N2-150 or explicit structural, reference-only, retired, and migration-coverage dispositions. N2-001 no longer carries source_preserving_planunit compile mode and must not own product coverage.
gui_related: false
gui_classification_reason: The live unit is retired migration-lineage compatibility only; GUI-related source coverage is carried by fine-grained newtools PlanUnits and coverage_map proof.
split_recommended: false
depends_on:
- N2-002
- N2-003
- N2-004
- N2-005
- N2-006
- N2-007
- N2-008
- N2-009
- N2-010
- N2-011
- N2-012
- N2-013
- N2-014
- N2-015
- N2-016
- N2-017
- N2-018
- N2-019
- N2-020
- N2-021
- N2-022
- N2-023
- N2-024
- N2-025
- N2-026
- N2-027
- N2-028
- N2-029
- N2-030
- N2-031
- N2-032
- N2-033
- N2-034
- N2-035
- N2-036
- N2-037
- N2-038
- N2-039
- N2-040
- N2-041
- N2-042
- N2-043
- N2-044
- N2-045
- N2-046
- N2-047
- N2-048
- N2-049
- N2-050
- N2-051
- N2-052
- N2-053
- N2-054
- N2-055
- N2-056
- N2-057
- N2-058
- N2-059
- N2-060
- N2-061
- N2-062
- N2-063
- N2-064
- N2-065
- N2-066
- N2-067
- N2-068
- N2-069
- N2-070
- N2-071
- N2-072
- N2-073
- N2-074
- N2-075
- N2-076
- N2-077
- N2-078
- N2-079
- N2-080
- N2-081
- N2-082
- N2-083
- N2-084
- N2-085
- N2-086
- N2-087
- N2-088
- N2-089
- N2-090
- N2-091
- N2-092
- N2-093
- N2-094
- N2-095
- N2-096
- N2-097
- N2-098
- N2-099
- N2-100
- N2-101
- N2-102
- N2-103
- N2-104
- N2-105
- N2-106
- N2-107
- N2-108
- N2-109
- N2-110
- N2-111
- N2-112
- N2-113
- N2-114
- N2-115
- N2-116
- N2-117
- N2-118
- N2-119
- N2-120
- N2-121
- N2-122
- N2-123
- N2-124
- N2-125
- N2-126
- N2-127
- N2-128
- N2-129
- N2-130
- N2-131
- N2-132
- N2-133
- N2-134
- N2-135
- N2-136
- N2-137
- N2-138
- N2-139
- N2-140
- N2-141
- N2-142
- N2-143
- N2-144
- N2-145
- N2-146
- N2-147
- N2-148
- N2-149
- N2-150
unblocks: []
acceptance_criteria:
- N2-001 no longer uses node_compile_hint.mode source_preserving_planunit after Phase 2B batch 107.
- newtools-S0001 through newtools-S0078 product coverage is owned by N2-002 through N2-150 or explicit structural, reference-only, retired, and migration-coverage dispositions.
- N2-001 remains only to preserve migration lineage for the former source-preserving bridge.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0072
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:newtools-S0073
preserved_exact_tokens:
- N2-001
- GUI Testing Tools Residual Source-Preserving PlanUnit
- source_preserving_planunit
- source_preserving_bridge_retired
- 15. References
- 14.7A DockerHub browser auth, repository management, and Unraid publishing addendum
- Result payload minima
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
negative_constraints:
- N2-001 must not re-own newtools-S0001 through newtools-S0078 after Phase 2B batch 107.
- N2-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Retired bridge lineage must not be treated as implementation-ready product coverage.
- The retired bridge must not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes:
- N2-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former N2-001 residual source-preserving bridge is retired by Phase 2B batch 107.
owner_boundary_notes:
- N2-002 through N2-150 and explicit coverage dispositions own newtools product coverage after bridge retirement.
- newtools-S0072 is reference-only lineage/provenance coverage after bridge retirement.
- newtools-S0073 is a structural addendum heading after bridge retirement.
owner_hints:
- Plans/newtools.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
split_recommendation_reason: The former source-preserving bridge has been atomized or structurally/reference dispositioned and is now retired.
```

## Migration Coverage

Original hash: `e71a3c15b076255cc614c4ef56c333212e88f0cb72c6d02b58af24ebe454f904`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batches 104 through 107 atomized source spans `newtools-S0002` through `newtools-S0078` into fine-grained PlanUnits `N2-002` through `N2-150`, except for structural, reference-only, and migration-lineage dispositions. `newtools-S0001`, `newtools-S0007`, `newtools-S0013`, `newtools-S0017`, `newtools-S0030`, `newtools-S0035`, `newtools-S0057`, `newtools-S0072`, `newtools-S0073`, and `newtools-S0076` are structurally or reference-only dispositioned; `newtools-S0034` is fully covered by `N2-048` and `N2-049`; `newtools-S0052` is split across `N2-096`, `N2-097`, and `N2-098`. `N2-001` is retired to migration-lineage compatibility only and no longer uses `source_preserving_planunit` compile mode. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and they did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum is canonical newtools spec text for deferred non-runtime FABLE rows. It creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

### Framework And Tool Catalog Entry Schemas

Repairs row `sfk-88d1096d2627a98e841dc23e`.

`FrameworkEntry` fields: `framework_id`, `display_name`, `language_family`, `default_tool_ids[]`, `detection_patterns[]`, `install_strategy`, `support_state`, `owner_doc_ref`, and `schema_version`.

`ToolEntry` fields: `tool_id`, `display_name`, `framework_id?`, `command_ref?`, `capability_tags[]`, `default_enabled`, `support_classification`, `requires_credentials`, `health_check_id?`, `policy_refs[]`, and `schema_version`.

Field types (added 2026-11-25). These two records are the entry shapes of `GuiToolCatalog` (§6.1, N2-061); the §6.1 content list (description, install/setup summary, doc URL, custom headless default), the MCP tags of §6 (`requires_mcp`, `mcp_servers`), the overlay provenance of §6.1 persistence (`source`, `last_updated`), and N2-100's capability flags are fields of the same records, not a second shape. `?` marks an optional field; every other field is required.

`FrameworkEntry`:

| Field | Type | Values and rules |
|---|---|---|
| `framework_id` | string | Stable ID, `^[a-z][a-z0-9_-]{0,63}$` (for example `web`, `iced`, `dioxus`, `qt`, `flutter`, `tauri`, `electron`). |
| `display_name` | string | 1 to 128 characters. |
| `language_family` | string | Lowercase token (for example `rust`, `typescript`, `dart`, `cpp`). |
| `default_tool_ids[]` | array of string | Unique; each resolves to a `ToolEntry` in the merged catalog whose `framework_id` is this framework or absent. May be empty. |
| `detection_patterns[]` | array of `{ kind, value }` | `kind` is the closed enum `cargo_crate`, `npm_dependency`, `file_glob`, and `manifest_key`; `value` is a non-empty string. |
| `install_strategy` | enum | `pm_native` (PM ships the path, such as Browser Program for `web`), `project_dependency`, `user_toolchain`, or `build_custom_headless` (no existing tool; plan the §9 custom headless tool). |
| `custom_headless_default` | boolean | §6.1 "Custom headless default". |
| `support_state` | enum | `supported`, `degraded`, `experimental`, `unsupported`, or `retired`. The doctor check and debug target records of this addendum use the same enum. |
| `owner_doc_ref` | string | A `Plans/<doc>.md` path with an optional `#anchor`. |
| `source` | enum | `base`, `overlay`, or `research`. |
| `last_updated?` | RFC 3339 UTC string | Required when `source` is `overlay` or `research`. |
| `schema_version` | string | `1.0.0`. |

`ToolEntry`:

| Field | Type | Values and rules |
|---|---|---|
| `tool_id` | string | Stable ID, same pattern as `framework_id`. |
| `display_name` | string | 1 to 128 characters. |
| `description` | string | 1 to 1024 characters. |
| `framework_id?` | string | Absent for a framework-independent tool. |
| `command_ref?` | string | The tool's launch command reference. |
| `install_summary` | string | §6.1 install/setup summary; may be empty for `pm_native` tools. |
| `doc_url?` | string | Absolute `https` URL. |
| `capability_tags[]` | array of string | Unique lowercase tokens (for example `hot_reload`, `web_preview`, `headless_test`, `real_time_dev_ui`). |
| `capability_flags` | object | The six N2-100 booleans `supports_visible_run`, `supports_attach_existing`, `supports_recording`, `requires_display_server`, `supports_browser_program_visible`, and `supports_browser_program_focus_or_reopen`; each defaults to `false`. The last two are the canonical Browser Program names; N2-100's older `supports_pm_built_in_browser_visible` and `supports_pm_browser_focus_or_reopen` are their retired aliases and are not fields. |
| `default_enabled` | boolean | |
| `support_classification` | enum | `pm_native` (Browser Program and Expert Browser Program), `project_native` (an in-repo tool such as a headless runner), or `external_runner` (an independently managed external test tool). |
| `requires_mcp` | boolean | `false` for every `pm_native` tool; Browser Program never routes through MCP. |
| `mcp_servers[]` | array of string | Non-empty only when `requires_mcp` is `true`. |
| `requires_credentials` | boolean | The record never holds a secret; credentials resolve through the secret store at use time. |
| `health_check_id?` | string | A doctor check ID from the Doctor Check Registry below. |
| `policy_refs[]` | array of string | Permission or policy references; may be empty. |
| `source` | enum | `base`, `overlay`, or `research`. |
| `last_updated?` | RFC 3339 UTC string | Required when `source` is `overlay` or `research`. |
| `schema_version` | string | `1.0.0`. |

Validation rejects the whole catalog update when any record breaks a rule above, when an ID is duplicated within base or within overlay, or when a `default_tool_ids[]` entry does not resolve. Overlay wins over base by `framework_id` and `tool_id`; research writes only `source = research` overlay entries.

### Action Catalog And Scenario File Contract

Repairs row `sfk-4d4d2855408c239af5a00ef3`.

- Action catalog records use `action_id`, `display_name`, `scenario_file`, `trigger_kind`, `required_tool_ids[]`, `input_schema_ref`, `output_schema_ref?`, `permission_class`, `default_enabled`, and `owner_doc_ref`.
- Scenario files use JSON with top-level fields `scenario_id`, `schema_version`, `steps[]`, `fixtures[]?`, `expected_results[]`, and `cleanup[]?`.
- Step fields are `step_id`, `action_id`, `inputs`, `timeout_ms`, `retry_policy_ref?`, and `on_failure`.

### Doctor Check Registry

Repairs row `sfk-daa3fd5eb054bd8c6be82b8d`.

Canonical doctor check ids include `doctor.mcp.context7`, `doctor.registry.auth`, `doctor.dockerhub.auth.capability`, `doctor.docker.buildx`, `doctor.debug.launch_config`, `doctor.debug.browser_session`, and `doctor.debug.attach_pid`.

Each doctor check record fields: `check_id`, `owner_doc_ref`, `input_schema_ref?`, `success_state`, `failure_codes[]`, `remediation_action_ids[]`, `credential_scope?`, `network_required`, `cache_ttl_seconds`, and `support_state`.

### Preflight Failure Enums

Repairs row `sfk-8d03b002e270c0c2db010037`.

- `severity` values are `info`, `warning`, `blocked`, and `fatal`.
- `code` values are `dependency_missing`, `dependency_version_unsupported`, `credential_missing`, `permission_denied`, `network_unavailable`, `policy_blocked`, `host_unreachable`, `runtime_unavailable`, `schema_invalid`, and `unknown`.
- Preflight failure fields are `code`, `severity`, `dependency?`, `expected?`, `observed?`, `remediation`, `owner_doc_ref`, and `retryable`.

### Manifest Render Hints

Repairs row `sfk-181db601e331e0d9b1cd52c7`.

The `manifest.json` of N2-080 is the per-run GUI automation evidence manifest at `.puppet-master/evidence/gui-automation/<run_id>/manifest.json` (§13.1). Its schema is `Plans/gui_automation_manifest.schema.json` (`SchemaID:pm.gui_automation_manifest.schema.v1`), as N2-081 and §13.1 "Schema contract" state, and that schema is the field list's authority:

- Required top-level fields: `schema_id` (constant `pm.gui_automation_manifest.schema.v1`), `run_id`, `scenario_id`, `started_at_utc`, `ended_at_utc` (date-time), `status` (closed enum `PASS`, `FAIL`, `WARN`, `SKIPPED`), `tool_name`, `tool_version`, `timeline_path`, `summary_path`, `checks_path`, `browser_sessions[]`, and `artifacts[]`. Optional: `recording_disabled_reason` and `chat_cards[]`. No other top-level field is allowed.
- Each `artifacts[]` entry requires `artifact_id`, `kind` (closed enum `screenshot`, `recording`, `trace`, `state`, `log`, `browser_screenshot`, `browser_pdf`, `console`, `network`, `other`), `relative_path`, `mime_type`, `sha256` (64 lowercase hex), and `size_bytes` (integer ≥ 0). The browser kinds also require `redaction_status`.
- The render hints are the optional per-artifact fields `width`, `height`, `duration_ms` (integers ≥ 0) and `poster_path`; the linking fields are `step_id`, `test_id`, `timeline_seq`, and `created_at_utc`.
- Each `chat_cards[]` entry requires `title`, `artifact_id`, `reason`, and `priority` (integer 0 to 100), with optional `step_id`; every `artifact_id` it names must exist in `artifacts[]`.

A manifest that fails the schema is not rendered as evidence: §13.2's deterministic fallback message applies. A field added to the manifest is a schema change in that file, never prose here.

The earlier text of this subsection described a different record (`manifest_id`, `tool_ids[]`, `framework_ids[]`, and a `render_hints` object with `group_by`, `sort_order`, `compact_labels`, `show_health_badges`, `default_filter?`, `empty_state_copy_id?`) under the same file name. It was never the evidence manifest and is retired; the catalog's JSON export carries `FrameworkEntry` and `ToolEntry` records (above).

### Shared Trust Proxy Deny Codes

Repairs row `sfk-c5e20efd85f389d003c5cf07`.

Canonical deny-code families are `permission_denied`, `credential_missing`, `trust_proxy_unavailable`, `network_forbidden`, `policy_blocked`, `registry_auth_failed`, `capability_unverified`, and `unsafe_target`. These deny codes must map to the corresponding permission or preflight reason before a tool action can surface as retryable. The correspondence is fixed, and it uses the blocked-state payload of `Plans/Permissions_System.md` (section 2, Recovery-option payloads): `blocked_reason_code` takes a value from the Permissions vocabulary (`Plans/Permissions_System.md`, section 2 and `### Permission Snapshot Reason-Code Enums`), chosen by the fixed map below and never copied from the deny code (the Permissions value `network_forbidden`, which the map gives the deny code of the same spelling, is the one value both vocabularies spell alike), the check that raised it is `guard_name`, `executed` is `false`, and `blocked_family` is set as follows. The Permissions vocabulary does not grow for these codes: Permissions owns the blocked-state enum sets and forbids consumers to invent local enum families, and its nine values already name every cause these codes report. The deny code is tool-level detail: on a `tool.denied` event it is carried as the required free-string `denial_reason_code` of `Plans/permission_audit_payloads.schema.json#/$defs/tool_denied`, and in a blocked-state payload it is recovered from `blocked_reason_code` together with `guard_name`. `blocked_reason_code` is fixed per code: `permission_denied` → `approval_required`; `policy_blocked` → `policy_denied`; `network_forbidden` → `network_forbidden`; `credential_missing` → `secret_required`; `registry_auth_failed`, `trust_proxy_unavailable` and `capability_unverified` → `preflight_failed`; `unsafe_target` → `state_changed` when the target changed since the permission snapshot (the `state_changed_refresh_required` case below) and `preflight_failed` otherwise. `network_forbidden` is only the preflight finding that a target is undeclared (a host, domain, proxy target or remote authority missing from the tool profile); a declared target that a Permissions network rule or policy field (for example `network_access_policy = deny`) denies is `policy_blocked`, never `network_forbidden`. Only the two permission or policy denials, `permission_denied` and `policy_blocked`, emit `tool.denied`, because only they are the already specified policy/user-denial path that `Plans/Contracts_V0.md#CV-610` admits (it captures the original `denial_origin` and policy decision); its closed `blocked_reason_code` (`Plans/permission_audit_payloads.schema.json#/$defs/tool_denied`) is set as follows: `permission_denied` → `permission_denied`, or `user_declined` when the user declined an `ask`, or `headless_ask_denied` when a headless `ask` became deny; `policy_blocked` → `network_blocked_by_policy` when the denying rule or policy field is a network policy and `permission_denied` otherwise. `network_forbidden`, `credential_missing`, `trust_proxy_unavailable`, `registry_auth_failed`, `capability_unverified` and `unsafe_target` are preflight or governance blocks found before dispatch, not permission denials; they surface only as the blocked-state payload and never as `tool.denied` or a `failure_class`. `blocked_family` is set as follows. `permission_denied` → `blocked_approval` (the permission is missing, an `ask` was declined, or headless `ask` became deny). `policy_blocked` → `blocked_governance` when the denying check is one of the governance checks named in this document's shared trust/proxy/governance preflight rule (GitHub, registry, Kubernetes, runtime host policy), and `blocked_policy` when a Permissions rule or policy field (for example `network_access_policy = deny`) denies. `registry_auth_failed` and `trust_proxy_unavailable` → `blocked_governance`. `network_forbidden` (undeclared host, domain, proxy target or remote authority), `credential_missing`, `capability_unverified` and `unsafe_target` → `blocked_preflight`. Retry follows the family and nothing else: `blocked_approval` becomes retryable only through an approval action in `allowed_action_ids[]`, which creates a new permission snapshot; `blocked_preflight` becomes retryable when its named precondition is met (host declared in the tool profile, credential supplied, capability verified, target refreshed after `state_changed_refresh_required`) and the retry re-runs the whole preflight; `blocked_policy` and `blocked_governance` are never retried by the actor and become retryable only after the rule, policy field or governance source changes, which also creates a new permission snapshot. A deny code outside these eight, or one that reaches a consumer without its `blocked_family`, is refused as non-conforming and is never shown as retryable.

### Instrumentation Scope And Debug Target Storage

Repairs rows `sfk-d832771f93a3e3541cd1b774` and `sfk-18048251633869d004e48189`.

- Instrumentation scope records use storage key `instrumentation_scope.v1:{project_id}:{scope_id}` with fields `scope_id`, `project_id`, `target_ref`, `status`, `temporary`, `cleanup_path?`, `created_at_utc`, `expires_at_utc?`, and `owner_doc_ref`.
- Debug target registry records use storage key `debug_target.v1:{project_id}:{target_id}` with fields `target_id`, `target_kind`, `launch_config_ref?`, `url?`, `attach_pid?`, `browser_session_ref?`, `permission_snapshot_id?`, `last_verified_at_utc?`, and `support_state`.

### Split Recommendation Closure And Deprecated Registry Auth Constraint

Repairs rows `sfk-69876bef3b441cb17b89d231` and `sfk-db7708202eb32b69931bb737`.

- `split_recommended: true` on N2-096 through N2-140 is a planning-quality signal, not a buildability claim. A row may remain unsplit only when it has an explicit `split_deferred_reason`, `owner_doc_ref`, and `reopen_condition`.
- Every unit in that range that carries `split_recommended: true` stays unsplit on the row below (added 2026-11-25). `owner_doc_ref` is `Plans/newtools.md` for every row.

| Unit | `split_deferred_reason` | `reopen_condition` |
|---|---|---|
| N2-097 | Visible Browser Program path, `runtime_unavailable`, `forced_visible` fail-fast and headless validity are one admission decision; splitting them would let one part pass without the others. | A second visible browser product model is admitted, or `forced_visible` gains a fallback. |
| N2-098 | `requested_visual_mode`, `effective_visual_mode` and `fallback_reason` are one audit triple; none is meaningful alone. | A visual mode beyond `auto`, `forced_visible` and `forced_headless` is added. |
| N2-116 | BUILD status, profile resolution, artifact list and chat summary are one build-control surface with one owner. | Build controls move to a different owner surface, or a build profile beyond native, web, mobile and container is added. |
| N2-117 | `build_result` is one payload; its fields are not separately buildable. | `build_result` gains a second producer or a schema version beyond its first. |
| N2-118 | The two command IDs are no longer only reserved: both are registered in `Plans/UI_Command_Catalog.md` and wired in `Plans/Wiring_Matrix.production.json` (`catalog.orchestrator_build_run`, `catalog.orchestrator_open_build_artifact`), so their contracts live with those owners and N2-118 keeps only the reference to them beside the output-path examples. What is left in the unit is one build-output naming contract (where installer outputs land and which two commands run and open them), with nothing separately buildable to split off. | The installer output layout changes (a path other than `installer/linux/` or the per-platform helper report), either command ID is renamed or retired in `Plans/UI_Command_Catalog.md`, or newtools takes ownership of either command's payload or result contract instead of referencing it. |
| N2-137 | The Docker/Unraid matrix is one gating table keyed by action scope; splitting rows would separate a check from the side effect it gates. | A new action scope or validation check is added to the matrix. |
| N2-138 | `after_build` dispatch and the `*.blocked` versus `*.failed` outcome split are one push-step rule. | A `push_policy` value other than `after_build` is added. |
| N2-139 | `requested_auth_mode` and its resolution into effective state, capabilities, identity and degraded reason are one validation step. | An auth mode beyond `browser` and `pat` is admitted. |
| N2-140 | Capability-gated discovery and repository creation share one effective-capability set and one PS-146/147 writer. | PS-146/147 changes the repository-creation writer or its confirmation rule. |
- The canonical registry auth constraint is: `doctor.registry.auth` is deprecated for DockerHub auth; use `doctor.dockerhub.auth.capability` for DockerHub-specific capability checks. Any N2-120/N2-141 duplicate wording must normalize to that single sentence.


## Platform capability catalog and evaluation contract

Status: `STATICALLY_MATERIALIZED`; no runtime or validator execution is claimed.

Platform capability identity comes only from `Plans/platform_capability_catalog.json` and its closed schema. A `PlatformCapabilityRef` requires `ref_type=platform_capability_catalog_entry`, `catalog_id=pm.platform_capability_catalog`, `catalog_schema_version=1.0.0`, integer `catalog_revision>=1`, and one exact active `capability_id`. Aliases are migration-reader inputs only.

Evaluation freezes the active revision, validates evidence against the entry, rejects duplicate same-source disagreement, and selects `live_runtime_discovery`, then `provider_policy_snapshot`, then `static_platform_baseline`. Lower-precedence valid evidence remains provenance and cannot override. The v2 writer is `Plans/event_payload_platform_capability_evaluated.schema.json#`; the exact v1 object is reader-only at `#/$defs/platform_capability_evaluated_1_0_0_compatibility_reader`. Storage binding is `MIG-PLATFORM-CAPABILITY-EVALUATED-PAYLOAD-001@1.0.0`; unprovable migration quarantines without checkpoint advance.

## Remaining Runtime Doctor Ownership Addendum (2026-08-14)

### N2-151 - Doctor Registry Router And Probe Discipline

```yaml
plan_unit_id: N2-151
unit_type: owner_boundary
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor owns one registry and router for stable check IDs, bounded probe scheduling, freshness/cache policy, normalized findings, evidence refs, and remediation command routing. Domain owners retain probe truth and mutations; Doctor cannot become a second topology, sync, provider, browser, testing, source-control, security, governance, installation, or runtime lifecycle owner.
gui_related: true
gui_classification_reason: Doctor check state, freshness, evidence, severity, and remediation routing are presented to users.
depends_on: [SIR-003, SIR-004, SIR-007, PSB-001, SMPFS-143]
unblocks: []
acceptance_criteria:
  - ONB-018 routes Server identity, reachability, access, and claim health to their exact owners.
  - ONB-019 routes Vault, source, topology, environment, and Project Sync currentness without treating paths or transport as proof.
  - ONB-020 reports Shared Integration Runtime connection, domain sync, governor, lease, work, readiness, and recovery projections without owning them.
  - ONB-022 checks ordinary PM-native Browser Program and testing/capture capability while protected AuthBrowserSession exposes only redacted lifecycle/denial metadata and no PM Playwright capability.
  - ONB-023 routes source-control and worktree findings to their owners; ONB-024 routes permissions, FileSafe, secret, supply-chain, storage, migration, and governance findings without self-authorizing repair.
  - ONB-025 bounds probes by exact target, timeout, cache/currentness, resource admission, redaction, and no-side-effect policy; ONB-026 invokes only preregistered owner commands with preview/permission/disabled/recovery evidence.
validation_surfaces: [Doctor registry schema fixtures, owner-routing and protected-session negative fixtures]
risk_class: doctor_parallel_owner_or_probe_side_effect
reasoning_tier: high
context_scope: doctor_registry_and_router
implementation_surfaces: [Plans/newtools.md, Plans/Shared_Integration_Runtime.md, Plans/Project_Sync_and_Backbone.md]
node_compile_hint: {mode: doctor_registry_router_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-018
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-019
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-020
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-022
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-023
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-024
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-025
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-026
negative_constraints: [Do not let Doctor own domain truth., Do not perform unbounded or mutating probes., Do not expose protected authentication content., Do not invent remediation command IDs.]
```

## Doctor registry, router, and projection contract addendum (2026-08-31)

N2-151 remains the owner boundary. This addendum closes the typed registry/router/projection shape without turning Doctor into a second domain engine. `Plans/doctor_contracts.schema.json` is the machine contract and `Plans/doctor_contract_fixtures.json` contains positive and negative static examples. They do not register commands or prove a running check, renderer, migration, or remediation handler.

### Registry and check identity

Doctor owns exactly one `DoctorCheckDescriptor` registry. Every active row has a stable `check_id`, one `owner_doc_ref`, exact target kinds, request/result schema refs, bounded cost class, cache TTL, timeout, redaction profile, permission class, side-effect policy, applicability selector, remediation action IDs, and support state. A descriptor may compose owner evidence but cannot redefine it. `side_effect_policy` is `read_only` for Doctor probes; a mutating action is always an owner command reached through remediation routing. Check IDs are permanent identities; aliases are migration-read only and cannot produce two active rows.

Registration is fail-closed. Duplicate active IDs, missing owners, missing schemas, an unregistered remediation action, a mutating probe, an unbounded target selector, protected-auth access, or a secret-bearing result schema rejects the descriptor. A domain owner may mark a check unavailable or unsupported; Doctor shows that truth and does not synthesize healthy. SQLite detection is `blocked`, never a supported backend option.

### Scheduling, caching, and stale rejection

Opening Doctor reads bounded cached projections first. It does not probe every configured record. The router selects visible, configured, relevant, stale, user-requested, or prerequisite checks; coalesces equal owner/target requests; obtains RuntimeResourceGovernor admission; and exposes one owner `ObservableWork` record. Cost classes are `instant_cached`, `light_local`, `network_bounded`, or `expensive_explicit`. Only `instant_cached` may run at entry without a user gesture. `expensive_explicit` requires an exact target and explicit action.

Every request binds `doctor_request_id`, `check_id`, Project/Server/Host/Environment/route/object identities as applicable, descriptor revision, owner projection generation, cache generation, deadline, permission snapshot, actor, redaction profile, and idempotency key. Results carry the same identities plus observed generation, start/finish time, evidence refs, receipt refs, and an owner result ref. Older descriptor, target, owner, cache, or continuation generations cannot overwrite a newer projection. Timeout, disconnect, interruption, and cancellation preserve the last known result with stale/interrupted disclosure; they do not become `healthy`.

Low-resource mode reduces concurrency and schedules checks in waves without removing domains. Closing Doctor detaches the viewer and does not cancel owner work; reopening joins the existing `ObservableWork` and current projection. A Client switch, Server restart, route change, or reconnect resumes only through matching durable owner identity and currentness.

### Normalized finding projection

`DoctorFindingProjection` is the only Doctor-owned presentation record. It contains owner and target identity, `healthy|needs_attention|blocked|unknown|stale|interrupted`, severity/task impact, concise human reason, freshness age/confidence, optional-Off applicability, last known result, Details/Logs/Receipt refs, remediation route, check cost, evidence refs, and redaction state. `optional_off` is healthy when no active work requires the capability. `required_missing`, stale, unknown, blocked, interrupted, and security-critical states are never green.

Transport, endpoint/route, Server, Vault, Source Location, Execution Host/Environment, Project registry, Project Sync, provider installation, provider authentication, model-generation readiness, Usage freshness, Browser Program, testing/capture, plugins, Source Control/worktrees, containers, permissions/FileSafe/secrets, storage/migration, Plans, and resource pressure stay distinct. Provider Ready with Usage unknown is valid. Reachability is not trust, a matching path is not Project/Vault identity, and visible focus is not Named Plan authority. Protected AuthBrowserSession exposes only redacted lifecycle/denial metadata; no page, credential, cookie, DOM, screenshot, URL/code, or reusable session content enters Doctor.

Details, Logs, and Receipt hydrate lazily, remain byte/row bounded, and are redacted before persistence or rendering. Human labels lead; raw IDs/enums, ports, topology generations, fingerprints, package detail, and cryptographic information appear only in Technical Details when policy allows. Projection summaries use cached/fresh/stale/unknown truth and never fake percent, success, or completeness.

### Remediation and exact typed UI actions

Doctor may open, refresh, run a bounded check, reveal bounded evidence, or navigate to an owner. It never installs, signs in, repairs, moves, updates, restores, changes a route, runs Source Control mutations, alters storage, or authorizes governance. Every issue has one canonical `remediation_action_id`, owner command or typed route, exact return/focus/currentness context, permission/confirmation behavior, disabled reasons, and recovery evidence. A successful route is not successful remediation; Doctor updates only after a fresh owner result.

The exact owner-local UI action IDs are `ui.doctor.open`, `ui.doctor.refresh_visible`, `ui.doctor.run_check`, `ui.doctor.open_details`, `ui.doctor.open_logs`, `ui.doctor.open_receipt`, and `ui.doctor.open_remediation`. They are typed UI actions, not central command registrations. `ui.doctor.open_remediation` carries `check_id`, finding revision, owner route/action ID, exact target identity, return route, expected owner generation, and idempotency key. Central command/wiring owners must either map the typed action to one canonical command or record it as route-only; Doctor cannot mint a peer command.

Amended 2026-10-31 (DL-270): storage findings (budget pressure, fragmentation, reclaimable bytes) appear as read-only findings and route to the reclaim action (`cmd.storage.compaction.request`) on the page that `cmd.settings.open_storage_retention` opens (F3-457). Doctor itself never compacts or reclaims.

### Settings GUI projection, motion, and accessibility

Doctor is an ongoing full Settings destination, separate from Product Onboarding. Its canonical surface is a calm health overview with cached groups, one primary `Check now` action for the current scope, optional filters, and progressive disclosure into Details/Logs/Receipt. The surface is a projection of this registry; it does not own Settings geometry or domain operations. Normal entry must remain useful offline and under partial failure.

Group/row disclosure uses a `160 ms` expand/collapse and result refresh uses a `120 ms` opacity settle. A targeted check may show an immediate pending shell in the same frame, but the animation never blocks navigation or cancellation. Fresh-result replacement uses no movement. Reduced Motion changes state immediately with a focus/announcement update; low-resource mode removes decorative transitions. Slint implementation uses stable model IDs, narrow row updates, opacity, height/clipping, and bounded timelines only. Hidden/collapsed/off-screen groups stop decorative work and do not duplicate subscriptions.

Keyboard order is group, row, primary action, then disclosed actions. Every status has text plus icon; color is never the only signal. Freshness and reason are announced together. Focus stays on the invoked row when results arrive, returns to the originating row after remediation, and survives stale-result rejection. Long/localized labels wrap; virtualized lists retain accessible position/count and stable focus identity. `Escape` closes popup, then detail, then returns outward; Back restores filter, group expansion, scroll, and focus.

### Persistence and migration

Storage owns registry and projection bindings. Doctor persists descriptor revision refs, bounded normalized findings, cache generation, timestamps, redacted evidence/receipt refs, and remediation return context. It never persists raw probe output by default, credentials, secrets, auth URLs/codes, protected-browser data, broad paths, or domain mutations. Owner results remain with owner storage; Doctor keeps references and presentation fields only.

Legacy `doctor.registry.auth` is a compatibility alias only for the DockerHub-specific `doctor.dockerhub.auth.capability` rule already stated above. Migration validates aliases against one active descriptor, preserves descriptor revision plus finding owner/cache generation and currentness hash only when owner/target identity and schema version remain compatible, marks uncertain state stale without upgrading freshness, and quarantines collisions or secret-bearing legacy payloads. `pm.doctor.cache_migration_receipt.v1` is the one-time domain reconciliation record closed by `Plans/doctor_contracts.schema.json`; it MUST reference the sole terminal durable `pm.storage_value.migration_receipt.v1` receipt rather than acting as peer storage authority. It reports exact source, accepted, stale, dropped, and quarantined row counts; enumerates preserved accepted/stale descriptor and finding currentness rows; names every dropped and quarantined row with a reason; records alias resolutions; and fixes `owner_work_replayed=false`, `private_repair_performed=false`, and `migrated_cache_is_fresh_execution_evidence=false`. A migrated cache is never fresh execution evidence and migration never runs a private Doctor repair.

Acceptance includes registry schema validation; duplicate/alias/owner/schema/side-effect/secret negative cases; cached-first and targeted scheduling; dedupe/coalescing; timeout/cancel/reconnect; stale-generation rejection; optional-Off and Usage-unknown cases; all configured remote routes; protected-auth isolation; low-resource waves; lazy bounded evidence; remediation exact return; keyboard/focus/screen-reader behavior; six-width/ten-theme/Reduced Motion rendering; and proof that a routed action does not mark remediation complete. Failures remain failures and named residual risk remains visible.

### N2-152 - Doctor descriptor registry and bounded router

```yaml
plan_unit_id: N2-152
unit_type: owner_boundary
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor owns one versioned registry of stable read-only check descriptors and one bounded cached-first router with exact targets, cost classes, RuntimeResourceGovernor admission, ObservableWork, dedupe, freshness, generation fencing, redaction, and owner remediation routing; domain owners retain truth and every mutation.
gui_related: false
depends_on: [N2-151, SIR-003, SIR-004, SIR-007, PSB-001]
unblocks: []
acceptance_criteria:
  - Duplicate active IDs, missing owners/schemas, mutating probes, unbounded targets, protected-auth access, and unregistered remediation actions fail closed.
  - Cached entry does not trigger an exhaustive probe storm and stale results cannot overwrite newer owner state.
  - Closing Doctor detaches the viewer without cancelling owner work.
  - One-time registry/cache migration preserves descriptor/finding currentness, names every dropped or quarantined row, references the canonical storage migration receipt, and cannot replay owner work or perform private repair.
validation_surfaces: [Plans/doctor_contracts.schema.json, Plans/doctor_contract_fixtures.json, registry and scheduling negative fixtures]
risk_class: doctor_registry_collision_or_parallel_engine
reasoning_tier: high
context_scope: doctor_registry_router
implementation_surfaces: [Plans/newtools.md, Plans/doctor_contracts.schema.json]
node_compile_hint: {mode: doctor_registry_router_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_report:register-settings-onboarding.md#D-01-through-D-07"
negative_constraints: [Do not let Doctor own domain truth., Do not run mutating or unbounded probes., Do not expose protected authentication content.]
```

### N2-153 - Doctor finding projection and remediation return

```yaml
plan_unit_id: N2-153
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: Doctor projects normalized owner findings with explicit status, task impact, freshness/confidence, optional-Off applicability, bounded redacted evidence, and one exact owner remediation route; route success is not remediation success, stale or unknown never appears healthy, and exact return restores focus/currentness.
gui_related: true
gui_classification_reason: Defines the ongoing Settings Doctor destination, health rows, disclosure, motion, accessibility, and remediation navigation.
depends_on: [N2-152]
unblocks: [SSYS-014]
acceptance_criteria:
  - Provider readiness, Usage freshness, transport, topology, Project, Sync, Browser, testing, SCM, storage, security, Plans, and resources remain distinct projections.
  - Details, Logs, and Receipt are lazy, bounded, and redacted before persistence/rendering.
  - Reduced Motion, keyboard, focus return, stale rejection, and long/localized copy are deterministic.
  - Migration receipts keep migrated cache truth non-fresh and preserve exact accepted, stale, dropped, and quarantined counts.
validation_surfaces: [Plans/doctor_contracts.schema.json, Plans/doctor_contract_fixtures.json, remediation-return and protected-session fixtures]
risk_class: doctor_false_green_or_remediation_misattribution
reasoning_tier: high
context_scope: doctor_projection_and_remediation
implementation_surfaces: [Plans/newtools.md, Plans/doctor_contracts.schema.json]
node_compile_hint: {mode: doctor_projection_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_report:canon-settings-performance-onboarding.md#G-11"
negative_constraints: [Do not mark a route as successful remediation., Do not persist raw secrets or probe output., Do not make color the only status signal.]
owner_boundary_notes: [Doctor owns the normalized finding and remediation-return contract; Settings consumes that projection, so N2-153 must not depend back on SSYS-014.]
```

### N2-154 - Plugins System Doctor Descriptor Set

```yaml
plan_unit_id: N2-154
unit_type: integration_contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Doctor registers eight stable read-only Plugins System checks: doctor.plugin.manifest_resolution,
  doctor.plugin.conformance, doctor.plugin.containment, doctor.plugin.supply_chain,
  doctor.plugin.permission_update_review, doctor.plugin.runtime_bounds, doctor.plugin.rollback_health, and
  doctor.plugin.promoted_routine_freshness. Each descriptor consumes a cached bounded Plugins System projection,
  preserves exact plugin/package/target and generation identity, reports requested/effective/freshness/confidence
  separately, and routes one admitted cmd.agent_plugin.* action to the existing Settings K3 Plugins tab. Doctor never
  scans, installs, updates, enables, disables, reloads, removes, validates, reviews, rolls back, reads package bytes, or
  performs private plugin repair. Route success is not remediation success; an unavailable native handler remains
  handler_unavailable and an exact fresh owner result is required before normalized finding replacement.
gui_related: true
gui_classification_reason: The eight checks are visible Doctor rows with status, evidence, disabled reason, owner route, and exact return/focus behavior.
depends_on: [N2-152, N2-153, PLUG-067, PLUG-070, CS-071, WM-048]
unblocks: [SSYS-024, F3-525]
acceptance_criteria:
  - The descriptor registry contains each of the eight exact check IDs once with Plugins System as domain owner and no Doctor-private probe or mutation handler.
  - Manifest resolution, portable/target/agent conformance, containment, supply chain, complete permission/update review, runtime bounds, rollback health, and stale promoted-routine disposition remain separate findings.
  - Details, Logs, and Receipt remain explicit lazy bounded redacted projections; secret bytes, protected authentication content, sensitive paths, and raw package/runtime output are absent.
  - Owner routing opens code/toolchain with the Plugins tab and intended detail selected, while exact finding/target/generation/continuation/focus context is preserved for return.
  - handler_unavailable, stale, unknown, waiting-for-user, blocked, and needs-attention remain distinct and cannot be rendered Ready by route completion or browser fixture state.
validation_surfaces: [Plans/doctor_contracts.schema.json, Plans/doctor_contract_fixtures.json, Plans/plugin_contracts.schema.json, Plans/plugin_contract_fixtures.json]
risk_class: doctor_plugin_private_repair_or_false_green
reasoning_tier: high
context_scope: doctor_plugins_owner_projection
implementation_surfaces: [Plans/newtools.md, Plans/Plugins_System.md, Plans/Settings_System.md, future Doctor descriptor registry fixtures]
node_compile_hint: {mode: doctor_plugins_descriptor_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Plugins_System.md#PLUG-067
  - Plans/Plugins_System.md#PLUG-070
  - source_ref:chat:plugin-owner-projection-closure-2026-09-01
preserved_exact_tokens: [doctor.plugin.manifest_resolution, doctor.plugin.conformance, doctor.plugin.containment, doctor.plugin.supply_chain, doctor.plugin.permission_update_review, doctor.plugin.runtime_bounds, doctor.plugin.rollback_health, doctor.plugin.promoted_routine_freshness, handler_unavailable]
negative_constraints: [Do not let Doctor execute a Plugins System command or read raw package/runtime bytes., Do not infer remediation from navigation or stale fixture state., Do not expose protected-auth or secret content.]
owner_boundary_notes: [Doctor owns descriptor, normalized finding, bounded cache, and exact remediation return; Plugins System owns checks, truth, package/runtime bytes, commands, mutations, and receipts; Settings and Final GUI own presentation only.]
owner_hints: [Plans/newtools.md, Plans/Plugins_System.md, Plans/Settings_System.md, Plans/FinalGUISpec.md]
```

## Server command-gap Doctor action closure (2026-09-01)

Doctor remains a registry/router/projection owner, not the owner of every diagnostic domain. `Plans/doctor_contracts.schema.json` therefore owns one DRY `DoctorReportExportRequest|DoctorReportExportResult|DoctorReportExportCommandError|DoctorReportExportCommandAvailability|DoctorReportExportDisabledReason|DoctorReportExportPermissionDecision` family for the one genuine Doctor command, and the shared `doctor_action_request|doctor_action_result` pair for six typed local actions.

| Row / packet line | Disposition | Exact retained semantic |
|---|---|---|
| 42 / `machine/command_census.json:492` | reject `cmd.doctor.cancel` | Closing Doctor only detaches the viewer and must not cancel owner `ObservableWork`. Cancellation remains the exact semantic-owner action when that owner exposes it. No Doctor cancel command or handler is registered. |
| 43 / `machine/command_census.json:498` | `cmd.doctor.copy_diagnostics` -> `ui.doctor.copy_diagnostics` | Copy only the currently hydrated, bounded, redacted diagnostics projection. |
| 44 / `machine/command_census.json:504` | `cmd.doctor.export_report` -> `handlers::doctor_report::export_report` | Build one bounded, redacted report projection and export that exact artifact through the Doctor report contract; never reinterpret it as a Project FileManager copy-out request. |
| 45 / `machine/command_census.json:510` | `cmd.doctor.open` -> `ui.doctor.open` | Open the exact local Doctor surface/projection and restore typed return/focus context without unrelated owner work. |
| 46 / `machine/command_census.json:516` | `cmd.doctor.open_finding` -> `ui.doctor.open_details` | Open the exact current finding and preserve focus/currentness return context. |
| 47 / `machine/command_census.json:522` | `cmd.doctor.open_owner` -> `ui.doctor.open_remediation` | Navigate to the exact semantic-owner remediation and update only from a fresh owner result. |
| 48 / `machine/command_census.json:528` | `cmd.doctor.refresh` -> `ui.doctor.refresh_visible` | Refresh the bounded visible projection under cache, deadline, and resource-governor rules. |
| 49 / `machine/command_census.json:534` | reject `cmd.doctor.run_all` | An unbounded global sweep conflicts with cached-first, relevance-scoped, resource-governed scheduling. Use `ui.doctor.refresh_visible` or exact `ui.doctor.run_check`; no command or handler is registered. |
| 50 / `machine/command_census.json:540` | `cmd.doctor.run_check` -> `ui.doctor.run_check` | Run one exact bounded check through its domain owner and replace state only from a fresh owner result. |

The six `ui.doctor.*` rows have typed request/result records, but no Doctor semantic-domain handler and no domain EventRecord. A local controller may route `run_check` or `open_remediation` to an already-admitted exact semantic-owner operation; that owner result remains the only mutation/truth evidence. Local results are bounded and redacted, preserve exact currentness/focus/return context, and cannot claim owner success from navigation, focus, cache, or stale state.

The exact GUI consumers for the export and all six local actions are Settings > Doctor and Doctor finding/detail/return surfaces.

`cmd.doctor.export_report` has exactly one future handler, `handlers::doctor_report::export_report`, and remains `handler_unavailable` until central registration, schema binding, permission/FileSafe/export-destination policy, production wiring, and receipt-or-separately-admitted-event disposition are proved. Export uses `ObservableWork`, exact idempotency/currentness, bounded selection, mandatory redaction, exact artifact digest/readback, and exact return. Raw secrets, protected authentication content, unrestricted paths, stale hydrated projections, FileManager copy-out substitution, restart/race ambiguity, or unknown effects fail closed.

The packet source base for every line above is `PM_Server_First_Backbone_Delivery_Bundle_FINAL_WAN_MVP_2026-08-14/PM_Server_First_Backbone_Implementation_Packet_FINAL_WAN_MVP_2026-08-14.zip.contents/PM_Server_First_Backbone_Implementation_Packet_FINAL_WAN_MVP_2026-08-14/machine/command_census.json`; the schema preserves every complete `packet_source_ref`, rejection reason, and intended semantic byte-for-byte.

### N2-155 - Doctor Report Command, Local Actions, And Explicit Rejections

```yaml
plan_unit_id: N2-155
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Doctor owns one exact bounded redacted report-export command through one closed request/result/error/availability/
  disabled/permission family, six typed local projection/router actions, and explicit rejections for Doctor cancel and
  unbounded run-all. Export remains handler_unavailable until its sole native handler and complete central integration
  exist; local actions and rejected spellings create no Doctor semantic-domain handler or domain EventRecord.
gui_related: true
gui_classification_reason: Doctor open/details/copy/refresh/run/remediation/export availability, focus, blockers, and return behavior are user-visible.
depends_on: [N2-152, N2-153]
unblocks: []
acceptance_criteria:
  - The owner schema and fixtures cover exactly one command, six typed local actions, and two rejected rows from adjudication rows 42-50.
  - Export binds only handlers::doctor_report::export_report and remains handler_unavailable without exact native integration evidence.
  - Local actions have typed request/results, no Doctor semantic-domain handler, no domain EventRecord, bounded redaction, currentness, accessibility, and exact return.
  - cmd.doctor.cancel and cmd.doctor.run_all stay unregistered with their exact replacement/reason dispositions.
  - Permission/FileSafe, idempotency, restart/race, security/redaction, unknown-effect, and exact-return negatives fail closed.
validation_surfaces: [Plans/doctor_contracts.schema.json, Plans/doctor_contract_fixtures.json, focused Server owner-bundle-B validator]
risk_class: doctor_router_authority_or_unbounded_probe_sweep
reasoning_tier: high
context_scope: server_command_gap_doctor
implementation_surfaces: [Plans/newtools.md, Plans/doctor_contracts.schema.json, future Doctor report export native handler]
node_compile_hint: {mode: doctor_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:server-command-gap-adjudication:rows-42-50]
negative_constraints:
  - Do not cancel semantic-owner work by closing or detaching Doctor.
  - Do not admit an unbounded Doctor run-all sweep.
  - Do not interpret local routing/navigation or static fixture state as owner success.
```

## Forge/Backup/tsnet Doctor consumer addendum - 2026-09-01

N2-156 extends the one N2-151 registry/router. It creates no Backup or connector check engine, no Doctor-only repair
command, and no parallel health reducer. Older Serve/full-package/Tailscale-install checks are superseded only for the
PM-owned connector route; verified external host-Tailscale routes remain separately attributable observations.

### N2-156 - Backup and PM connector descriptor families

```yaml
plan_unit_id: N2-156
unit_type: integration_contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Doctor registers bounded read-only descriptor families for Backup destination, repository, immutable snapshot,
  RecoverySet public status, policy/source coverage, restore health, and the PM Remote Access connector. Backup findings
  keep access/auth/TLS/path/quota/throttle, lock/writer/last-complete, capture/integrity/drill/archive, protected
  attachment/kit confirmation, schedule/retention/hold/prune-preview, source/JJ closure, and restore-target/currentness
  axes independent. Connector findings replace package/Serve checks with binary/build/protocol/process/state/binding,
  control/auth, private endpoint, hosted-Funnel, PM product-protocol, server_id dedupe, and backup-classification axes.
  Every remediation is an exact owner route; Doctor never decrypts, unlocks, exports, prunes, restores, installs,
  authenticates, clears identity, or promotes a route/navigation result to owner success.
gui_related: true
gui_classification_reason: These descriptor families produce visible Doctor findings, freshness, evidence, disabled reasons, remediation routes, and exact return/focus behavior.
depends_on: [N2-151, N2-152, N2-153, BRS-012, BRS-013, BRS-014, BRS-015, BRS-016, RAS-015, SRV-013]
unblocks: []
acceptance_criteria:
  - Stable target kinds cover `backup_destination`, `backup_repository`, `backup_snapshot`, `backup_recovery_set`, `backup_policy`, `backup_source_coverage`, `backup_restore_target`, and `remote_access_connector` without copying Backup/Remote Access owner record enums or secret-bearing payloads.
  - Destination findings report access, auth, TLS/trust, path, quota, throttle, and observed capability independently. Repository findings report unlock-required without key access, writer/lock health, and the last committed scope-complete snapshot rather than the latest attempt.
  - Snapshot/source findings separate capture completeness, Git/JJ dependency closure, structural verification, full/sampled read verification, restore-drill freshness, and archive availability/cost state. One level never upgrades another.
  - RecoverySet findings expose only public identity/generation, protected attachment availability, and Recovery Kit confirmation; Recovery Key/Kit bytes, protected-submission contents, browser data, tokens/codes, clipboard/print content, and ordinary capture are forbidden.
  - Policy findings separate automatic-on/off, next/last occurrence, timezone/DST/catch-up, retention/holds, current preview/hash/lease, pending cleanup, and one-writer currentness. Doctor may route to read-only retention preview but never dispatch prune.
  - Restore findings report immutable selected target, mode, preview/currentness, recovery-safe state, source/JJ coverage, identity collision, and terminal owner receipt. Browse, retrieve, download, compare, export, and archive retrieval are not reported as restore execution.
  - Connector findings separately cover signed PM connector binary/build and Go/tsnet/IPC protocol compatibility; process/backoff; secure state readability and server_id binding; hosted Tailscale or Headscale control/auth; private endpoint/FQDN/certificate; PM web/API/WebSocket/stream test; hosted Funnel only when configured; product-protocol health; endpoint dedupe; and Backup exclusion classification.
  - Doctor proves the negative absence of a PM-required full Tailscale app/daemon/CLI, official sidecar/operator, TUN/NET_ADMIN/privileged networking, WSL/Project/runner node, or duplicate automatic node. The normal finding does not ask the user to install those components.
  - Headscale Funnel is inapplicable rather than unhealthy. A missing optional backup destination, disabled optional route, intentionally disabled WSL, or unconfigured Funnel does not degrade unrelated product health.
  - Remediation routes only to exact Backup or Remote Access owner actions. Protected unlock/key operations are never Doctor actions; connector identity reset is destructive, previewed, confirmed, generation-fenced, and unavailable without its owner command.
  - Cached, stale, migrated, static, or concept state is never called a fresh check. Close/detach leaves owner ObservableWork alive and re-entry rejoins it; fresh owner results alone replace findings.
  - "Amended 2026-10-31 (DL-270): backup repository and snapshot findings also project the last verified backup and what a restore from it would lose (its time and last event), read from the BRS-031 owner. Writer/lock health means repository-side locks only; a backup never holds PM's writer lock while copying (BRS-031)."
  - Doctor admits no semantic-domain EventRecord and no packet command family. Owner commands consumed from remediation stay handler_unavailable and event-silent with expected_event_types=[] until separately integrated and admitted.
validation_surfaces:
  - Plans/doctor_contracts.schema.json
  - Plans/doctor_contract_fixtures.json
  - Plans/backup_restore_system_contracts.schema.json
  - Plans/remote_access_system_contracts.schema.json
  - future optional-off/non-degradation and cached-as-fresh negatives
  - future Recovery Key/connector-secret leakage and mutation-attempt negatives
  - future connector hosted/Headscale/Funnel/dedupe/backup-classification fixtures
risk_class: doctor_secret_access_or_parallel_repair_authority
reasoning_tier: high
context_scope: doctor_backup_and_connector_descriptors
implementation_surfaces: [Plans/newtools.md, future Doctor descriptor registry and bounded projections]
node_compile_hint: {mode: doctor_cross_owner_descriptor_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4.2
  - scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_backup_reconciliation.md#doctor
  - scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_tsnet_reconciliation.md#doctor
  - packet:12_BACKUP_SETTINGS_ONBOARDING_DOCTOR.md#BGUI-004
  - packet:tsnet/04_GUI_ONBOARDING_DOCTOR_DELTAS.md#doctor
preserved_exact_tokens: [backup_destination, backup_repository, backup_snapshot, backup_recovery_set, backup_policy, backup_source_coverage, backup_restore_target, remote_access_connector, server_id, optional_off, handler_unavailable, "expected_event_types=[]"]
negative_constraints:
  - Do not decrypt, unlock, export, copy, print, rotate, reencrypt, prune, restore, install, authenticate, or clear owner state in Doctor.
  - Do not expose Recovery Key/Kit bytes, protected auth content, connector state/keys, credentials, reusable authorization URLs, private paths, or unbounded logs.
  - Do not treat missing optional capability as global degradation or Headscale's lack of Funnel as a failure.
  - Do not restore full-package, Serve-toggle, daemon, sidecar, TUN, WSL-node, or host-session-adoption checks for the PM connector.
  - Do not infer owner success from route completion, cached paint, focus, static fixtures, or concept state.
  - Do not claim runtime, native Slint, provider, security, backup, restore, connector, or readiness proof from this Plans-only descriptor contract.
owner_boundary_notes:
  - Doctor owns descriptor identity, bounded scheduling, normalized findings, and remediation return; Backup_Restore_System and Remote_Access_System own probes, state, mutations, commands, and receipts.
owner_hints: [Plans/newtools.md, Plans/Backup_Restore_System.md, Plans/Remote_Access_System.md, Plans/Server_System.md, Plans/Settings_System.md]
```


<a id="platform-capability-original-decision-authority"></a>
## Platform capability original decision authority

Status: `STATICALLY_MATERIALIZED`; native execution and production capability admission remain unproved.

N2-157 defines the original semantic producer binding `platform.capability_evaluation.v1` under DL-045 and the approved DL-048 lifetime. SP-290 owns its physical capture, original append custody adoption, passive read, backup and reference-aware cleanup. The existing Platform capability catalog and evaluation contract remains authoritative; this extension creates no capability identity, evaluation trigger, event-family admission or visual presentation contract.

PlatformCapabilityManager owns original platform evaluation, deterministic evidence precedence and frozen decision meaning. `platform.capability_evaluation.v1` accepts only an actual owner-held original request and its independently authenticated original application or run context. Storage identity, evaluation identity, occurrence, producer, actor, correlation, exact context and request subject are retained; matching caller fields, hashes or reference strings are not authority. Project evaluations join the actual original project/run/tier/thread; application context uses the admitted application contract. Account selection cannot derive scope.

Authenticate the complete active catalog revision and exact selected active entry, its execution class and allowed source routes. Freeze the revision and selected entry; no whole-catalog perpetual archive is introduced. Models retains provider-policy truth, concrete capability owners retain discovery truth and PlatformCapabilityManager retains static baseline truth. Doctor supplies routing and presentation only. Each supplied source fact must independently satisfy the original source owner's subject, kind/type/owner, complete enumeration, verification, freshness and no-secrets contract. Its observation cannot postdate the original occurrence. An origin seal alone cannot admit a semantically invalid original source. No numerical freshness window is added. Conflicting original source revisions require refusal by the original source owner.

Preserve required/preferred/not_requested meanings and v2 payload. Required/preferred without valid evidence fails closed. Not requested carries no evidence and uses the canonical not_evaluated/null/none result. Choose live_runtime_discovery, provider_policy_snapshot, static_platform_baseline in that order; lower valid evidence remains provenance and cannot override. Reject duplicate same-source evidence. The active catalog is empty: all production admission attempts currently refuse, and no Platform event is emitted. `platform.fixture_prospective_only` exists only in isolated test inputs and must not enter the catalog or be described as a production capability or trigger.

Freeze all producer-controlled EventRecord input before append. Sequence, observed time and persisted time remain Storage-owned and are absent from that input. Use the original scoped evaluation identity for retry; a changed request at the same key refuses. Original source controls may later be lawfully disposed under their own owners once authentic minimal decision custody survives. Retained reads must not reacquire old request/probe/catalog controls, rerun evaluation or claim current installation/health.

Retained completion distinguishes an already committed original-receipt retry from pending-to-committed completion and event-bearing passive reads as specified by SP-290. Receipt-only retry has no action authority or fresh read-through coverage, never extends DL-048 retention, and cannot recover a deleted decision row from shared append custody.

PlatformCapabilityManager also owns the five independent installed operation meanings in RSC-017's exact embedded package map: new pending capture, retained pending completion, retained committed retry, retained decision/event read and backup/cleanup custody. Release supplies actual selected/running package and original currentness authority; Storage supplies SP-290's authentic retained obligations and original publication guards. A support declaration grants no evaluation, permission, healthy-installation assertion or cleanup authority. Capture closure prevents a fresh durable evaluation, including `not_requested`, while authentic exact retained retries are classified before fresh evaluation and keep their original decision. Their disposed catalog/probe/provider owners are not reacquired. Missing/deleted custody is not a retained request.

Catalog revision supersession and entry `active|deprecated|retired` state remain PlatformCapabilityManager's existing catalog lifecycle. They do not withdraw a codec, rewrite an admitted decision, start retention, authorize deletion or select a package. New capture still needs a current active revision/entry and actual original source admission. Retained work preserves its original accepted revision/entry and evidence. No deprecation schedule, replacement capability, evaluation trigger or inactive-entry exception is added. The catalog remains empty and admits no production event.


## Platform capability consumer roles and frozen-context use

The existing `config, runner, UI, diagnostics` consumers of `platform.capability_evaluated` are not four new event projectors. Their event-bearing inspection uses exactly `storage.platform_capability_decision.read.v1` and its unchanged four-field `read_request` from `Plans/platform_capability_decision_contracts.schema.json`: actual Storage instance, exact scope, evaluation ID and original event ID. It returns the existing original decision and complete current source/read-through evidence with `action_authority=none`. SP-290's current generic source, selected event, original Storage assignments, original v2 full-value/first receipt and final disclosure guards all remain mandatory. No configuration write, provider capability installation, feature enablement, reevaluation, probe, Doctor-health assertion or execution follows from that reader. Non-mutating config/runner inspection and UI/diagnostics presentation use the same role; their projection is transient and they own no family checkpoint or durable event-replay effect.

Original run-context consumption is a separate owner boundary. PlatformCapabilityManager's actual `platform.capability_evaluation.v1` supplies the immutable original evaluation; SP-290's actual capture reaches committed decision only after original event/first-receipt/full-value settlement. Executor's existing runtime identity resolver owns the immutable `pm.requested_effective_runtime@1.0.0` publication and later activation/start barrier. Orchestrator supplies its actual original execution context; preserved `run/tier` source language does not add a retired tier engine or alter `execution_unit_context` fields. The event is canonical persistence of its particular evaluated capability; a historical observation cannot create a new request, freeze a new run or mutate configuration.

The internal per-evaluation composition `platform.capability_run_context.consume.v1@1.0.0` is explicitly defined under DL-045 by `Plans/platform_capability_consumer_contracts.schema.json`. `Plans/platform_capability_consumer_resources.json` binds its exact three local schema resources; this mapping permits no remote fallback and grants no installed consumer role. It consumes the exact existing read selector, original admitted `evaluation_request` and actual original runtime-identity snapshot candidate. Platform and the existing Executor source owner authenticate these actual objects independently; serialized input equality is necessary but cannot provide original acceptance. The consumer calls the unchanged SP-290 event-bearing reader and then joins its complete original committed decision to the actual original request/context and runtime identity under one final held boundary. Its output is the exact committed decision and the unchanged selected runtime snapshot reference, with no action authority or family checkpoint. It is not a new stored family, aggregate capability catalog, source provider or event-append route.

Required joins are exact actual Storage instance, scope/project, original request/context identity, the owner-resolved `run_ref` to runtime `run_id`, thread binding, original platform/provider/execution-class subject, evaluation identity, catalog selection and frozen producer meaning. A nonnull `tier_ref` must resolve to the actual original owner's declared context member; null remains null. Do not parse a run/tier string, current UI selection, account ID or timestamp into missing identity. The runtime `effective_platform` and provider/model context must agree through their actual original semantic owners; a display label or coincidentally equal string is not that proof. The result preserves requested/effective states, degradation reason and source precedence exactly. Existing required/preferred/gated-feature policy remains with the original runtime/capability owner; this result neither grants a feature nor authorizes a provider/tool action.

Before the actual runtime snapshot publication or any owned feature-gate use that depends on this evaluation, the original Executor/context owner rechecks complete selected snapshot bytes/ref/hash and all six independent owner joins, each actually required original Platform request/decision and its admitted frozen-context association, unchanged SP-290 source/read-through and installed original roles, and its current permission/Stop/intake/source/admission predicates after all helpers. No active aggregate Platform requirement-set writer or aggregate coverage claim is admitted by this composition. OSI-373 preserves run/tier snapshot language only as compatibility/source lineage; promotion requires an explicit owner contract under canonical runtime identity. If a consumer asserts complete aggregate Platform coverage, it must already have an independently admitted original context-owner requirement-set contract defining the complete enumeration and exact frozen context/snapshot association. Without that contract, the aggregate-dependent use is unavailable; an empty current catalog, zero returned events, one decision, matching reference strings or successful decisions cannot supply an empty or complete expected set. This conditional refusal does not require creation of a durable aggregate, expand an execution-context family, add an evaluation trigger or block existing runtime behavior that does not depend on aggregate Platform coverage. Publication/retry remains the existing original runtime owner's transaction and immutable identity/CAS contract, not an event-consumer transaction or copied passive proof. A later refusal preserves actual Platform event/receipt/decision effects and any earlier independently committed runtime state.

`capability_snapshot_ref` in the existing 34-field requested/effective runtime record and CV-311 provider/model reference envelope keeps Models_System's meaning. This contract cannot replace it with a Platform decision key, add Platform payload fields to that record, copy capability tables, or treat one Platform decision as the complete provider/model snapshot. `models_resolution_ref` and the other five owner joins remain exact. Each actual run-context reference to a Platform decision remains subject to the original owner's authentic frozen-reference inventory and DL-048; no caller reference string or this transient result creates a hold. No current complete original Platform context/reference-set schema is specified or activated here. A future owner-approved aggregate use would need its own exact original requirement selection, complete enumeration, frozen reference, lifetime and provider/consumer binding before adoption; those are conditional design obligations, not a current durable-family migration or a coverage gap to fill by inventing a writer. Models-owned references keep their current independent meaning.

Passive replay remains read-only. Reusing a frozen original run-context decision preserves the original request, decision and runtime identity; it cannot reevaluate under a newer catalog, silently switch effective state or create another snapshot/run. Current live action admission remains independent. SP-290 event-bearing reads are unavailable after required event body or original-value proof is gone and must not downgrade to committed receipt-only retry. An already admitted frozen runtime snapshot retains its own original owner semantics; its existence is not permission to reconstruct a deleted Platform row or missing source. The event, original decision, frozen runtime snapshot and underlying source facts retain their independently owned lifetimes and backups. The empty active catalog permits no production Platform evaluation/event or new snapshot acceptance that depends on such an evaluation; it does not prohibit unrelated existing runtime snapshot publication. The new composition requires actual installed original consumer and dependency resource bindings; existing RSC-017 role bits and schema validity do not install it, and no sixth Storage operation is inferred.

ContractRef: ContractName:Plans/newtools.md#N2-157, ContractName:Plans/storage-plan.md#SP-290, ContractName:Plans/orchestrator-subagent-integration.md#OSI-373, ContractName:Plans/Executor_Protocol.md#EP-116, ContractName:Plans/Contracts_V0.md#requested-effective-runtime, ContractName:Plans/Contracts_V0.md#CV-311, ContractName:Plans/Models_System.md, ContractName:Plans/Release_Supply_Chain.md#RSC-017, ContractName:Plans/Decision_Log.md#DL-045, ContractName:Plans/Decision_Log.md#DL-048

### N2-157 - Platform Original Evaluation Decision Authority

```yaml
plan_unit_id: N2-157
unit_type: owner_boundary
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  PlatformCapabilityManager captures an actual original scoped evaluation, admitted catalog
  entry and independently authenticated source-owner facts through platform.capability_evaluation.v1.
  The Platform capability original decision authority contract preserves deterministic precedence,
  frozen producer input and original retry meaning. SP-290 owns physical custody and original
  append/full-value adoption. Doctor remains a router; Models and concrete capability owners
  retain source truth. The empty active catalog admits no production evaluation or event.
  Five installed operation roles separate fresh capture from authentic retained work;
  catalog lifecycle cannot substitute for package withdrawal or Storage cleanup.
gui_related: false
gui_classification_reason: Defines original evaluation authority and immutable decision meaning without specifying visual presentation.
depends_on: [N2-151, SP-290, DL-045, DL-048]
unblocks: []
acceptance_criteria:
  - Actual original owner-held request and application or project/run/tier/thread context establish identity and scope; caller fields, hashes and account choice cannot substitute.
  - Exact active revision and selected active entry admit execution class and source routes without introducing a whole-catalog perpetual archive.
  - Each source satisfies its original owner subject, kind, type, enumeration, verification, freshness and no-secrets rules; post-occurrence observations and conflicting revisions refuse.
  - Required/preferred/not_requested meanings, ordered evidence precedence, duplicate-source rejection and exact v2 payload remain unchanged.
  - All producer-controlled EventRecord input freezes before append; sequence and both Storage timestamps remain absent until original Storage assignment.
  - Changed requests at one scoped evaluation key refuse; historical custody never reruns evaluation or claims current installation or health.
  - Lawful original source disposal leaves authentic minimal decision custody under DL-048, without retaining raw source bodies or extending their owner policies.
  - Empty active catalog keeps production admission closed; prospective-only fixture identities never enter the catalog or become new triggers.
  - Retained committed-receipt retry follows SP-290 without fresh coverage, action authority, retention extension or fallback after decision-row deletion.
  - Five installed roles use RSC-017 original package currentness and SP-290 retained obligations; declaration alone grants no source, permission or cleanup authority.
  - Config/runner inspection and UI/diagnostics use unchanged SP-290 event-bearing passive read; no read result installs capabilities, mutates config or creates a family checkpoint.
  - The explicitly versioned per-evaluation run-context consumer joins authentic committed decision, actual original request/context and unchanged runtime snapshot under final native owner guards; no provider/model ref substitution or incomplete required-set claim is permitted.
  - Catalog supersession/deprecation/retirement neither rewrites admitted decisions nor withdraws readers, starts retention or admits inactive entries.
validation_surfaces:
  - Plans/platform_package_support_map.schema.json
  - reports/event-authority-20260911/step-08-platform-withdrawal-validation.md
  - Plans/platform_capability_catalog.json
  - Plans/platform_capability_catalog.schema.json
  - Plans/event_payload_platform_capability_evaluated.schema.json
  - Plans/platform_capability_decision_contracts.schema.json
  - Plans/platform_capability_consumer_contracts.schema.json
  - Plans/platform_capability_consumer_resources.json
  - reports/event-authority-20260911/step-08-platform-custody-validation.md
risk_class: fabricated_original_platform_decision_or_scope_authority
reasoning_tier: high
context_scope: original_platform_capability_evaluation
implementation_surfaces: [Plans/newtools.md, Plans/Models_System.md, Plans/orchestrator-subagent-integration.md]
node_compile_hint: {mode: original_platform_decision_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - reports/event-authority-20260911/step-08-platform-custody-validation.md
  - Plans/Decision_Log.md#DL-045
  - Plans/Decision_Log.md#DL-048
negative_constraints:
  - Do not populate the catalog, invent capability identity or triggers, change event scope or payload, or add Doctor source or mutation authority.
  - Do not retain raw probe/provider/account content or reevaluate a historical decision from current catalog or installation state.
  - Do not claim native execution, production positive admission, complete event depth, readiness or governance clearance from static model and schema evidence.
owner_hints: [Plans/newtools.md, Plans/Models_System.md, Plans/orchestrator-subagent-integration.md, Plans/storage-plan.md]
```

ContractRef: ContractName:Plans/newtools.md#N2-157, ContractName:Plans/storage-plan.md#SP-290, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Models_System.md, ContractName:Plans/Decision_Log.md#DL-045, ContractName:Plans/Decision_Log.md#DL-048, ContractName:Plans/platform_capability_catalog.json, ContractName:Plans/event_payload_platform_capability_evaluated.schema.json, ContractName:Plans/platform_capability_decision_contracts.schema.json


Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.


### N2-217 — doctor.custom_headless.checked 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-217
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'doctor.custom_headless.checked 1.0.0 — newly authored owner contract, initially prepared without
  admission (historical snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for doctor.custom_headless.checked.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: CheckRegistry Doctor custom-headless detection. Each actual Doctor invocation records exactly one detection
  outcome after config inspection. Valid registers CustomHeadlessTool; invalid warns and skips; absent skips cleanly.
  The event records the outcome, never authorizes an executable.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["doctor.custom_headless.checked", "1.0.0", actual project_id, doctor_invocation_id]); the ordered tuple
  is unambiguous, never delimiter concatenation. Changed bytes at the same identity refuse.

  Payload: Plans/ds15_doctor_custom_headless_checked.schema.json is the exact closed 1.0.0 payload. Refs are opaque
  owner-resolved non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content.
  For started, artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual
  driver session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.doctor_custom_headless_checked.v1@1.0.0, operating as Doctor detection outcome reader, reads
  only this exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token.
  Its checkpoint key is projector.checkpoint.ds15.doctor_custom_headless_checked:{project_id}, closed value Plans/ds15_doctor_custom_headless_checked_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-320 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Round 2 exact-family boundaries for doctor.custom_headless.checked: current writers and append recovery require
  EventRecord 2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only
  and normal append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded
  project~base64url partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt,
  stored custody_v2 and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment;
  a four-field test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic
  fields and stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original
  full-value custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for doctor.custom_headless.checked: retained read, checkpoint and rebuild accept
  supported 1.0.0 originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current
  writes/retries enforce replay_only_not_appendable. Authenticate original payload/version and original transition
  against retained original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt
  on every path, before checkpoint equality/advance. Current live transition state is not original authority; current
  exact-boolean owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical
  read/advance. Every selected matching global-index row resolves its own original event/receipt/source and must
  agree on event_id, event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory
  sources preserve the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): doctor.custom_headless.checked event history has retention_policy_ref = RP-OPERATIONAL-2555D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_doctor_custom_headless_checked_checkpoint checkpoint uses
  RP-PROJECTION-3GEN@1.0.0, under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies,
  holds and deletion rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2294 registers only doctor.custom_headless.checked;
  consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending
  marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported
  selected version, missing required producer adoption, authorization or original custody still refuses append/publication.
  Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance
  seal.


  Current selected assignment (2026-11-19): doctor.custom_headless.checked@1.0.0 is registered for project_only
  in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2294. Its event history selects RP-OPERATIONAL-2555D@1.0.0;
  Plans/storage-plan.md#SP-640 owns the event policy''s existing anchors, counts, holds and deletion rules. Separate
  stored-value assignment: ds15_doctor_custom_headless_checked_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500;
  this assigns that stored value, not event history. Separate checkpoint assignment: ds15_doctor_custom_headless_checked_checkpoint
  uses RP-PROJECTION-3GEN@1.0.0 under its existing Plans/storage-plan.md#SP-640 contract; checkpoint retention grants
  no event/source deletion. Original sources and coherent backups retain their independent owner policies; the event
  lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope,
  original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved
  required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance
  seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-217
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```


### N2-218 — tool.custom_headless.skipped — withdrawn DS15 draft; DT question reference

```yaml
{
  "plan_unit_id": "N2-218",
  "unit_type": "contract",
  "status": "superseded",
  "owner_doc": "Plans/newtools.md",
  "canonical_text": "Historical withdrawal of the unsupported tool.custom_headless.skipped draft. DL-436 (deck-2 item 4.f) now resolves first-absent-check eligibility/reset/import/restore; the newly authored DS15 owner contract is Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-326. DT cites DS15 rather than holding a separate row. This old unit id remains retired and is not reused; it grants no admission.",
  "gui_related": false,
  "gui_classification_reason": "Durable event contract only; existing presentation is consumed.",
  "depends_on": [
    "DL-045"
  ],
  "unblocks": [],
  "acceptance_criteria": [
    "No DS15 draft remains; DT question stays unresolved."
  ],
  "validation_surfaces": [
    "python3 scripts/pm-ds15-event-contracts.py"
  ],
  "risk_class": "event_authority_contract_drift",
  "reasoning_tier": "high",
  "context_scope": "ds15_event_preparation",
  "implementation_surfaces": [
    "Plans/newtools.md"
  ],
  "node_compile_hint": {
    "mode": "contract_only",
    "create_worknodes": false,
    "create_nodeseeds": false
  },
  "source_lineage": [
    "Plans/Decision_Log.md#DL-045"
  ],
  "preserved_exact_tokens": [
    "N2-218"
  ],
  "negative_constraints": [
    "No admission, retention decision, native proof, WorkNodes or NodeSeeds."
  ],
  "owner_hints": [
    "Plans/newtools.md"
  ]
}
```


### N2-219 — live.session.started 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-219
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'live.session.started 1.0.0 — newly authored owner contract, initially prepared without admission
  (historical snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for live.session.started.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: Unified live-visualization orchestrator launch hook. After successful target launch, record its actual
  target identity before reporting session start to chat. Do not emit on failed preflight or failed launch. An exact
  replay cannot launch a target again.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["live.session.started", "1.0.0", actual project_id, live_session_id]); the ordered tuple is unambiguous,
  never delimiter concatenation. Changed bytes at the same identity refuse. Browser optional fields are paired,
  require an ordinary actual BrowserSession, and never accept AuthBrowserSession.

  Payload: Plans/ds15_live_session_started.schema.json is the exact closed 1.0.0 payload. Refs are opaque owner-resolved
  non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content. For started,
  artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual driver
  session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.live_session_started.v1@1.0.0, operating as Chat live_run_card started reader, reads only
  this exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token. Its
  checkpoint key is projector.checkpoint.ds15.live_session_started:{project_id}, closed value Plans/ds15_live_session_started_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-322 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Round 2 exact-family boundaries for live.session.started: current writers and append recovery require EventRecord
  2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only and normal
  append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded project~base64url
  partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt, stored custody_v2
  and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment; a four-field
  test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic fields and
  stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original full-value
  custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for live.session.started: retained read, checkpoint and rebuild accept supported
  1.0.0 originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current writes/retries
  enforce replay_only_not_appendable. Authenticate original payload/version and original transition against retained
  original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt on every path,
  before checkpoint equality/advance. Current live transition state is not original authority; current exact-boolean
  owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical read/advance.
  Every selected matching global-index row resolves its own original event/receipt/source and must agree on event_id,
  event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory sources preserve
  the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): live.session.started event history has retention_policy_ref = RP-RUNTIME-365D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_live_session_started_checkpoint checkpoint uses RP-PROJECTION-3GEN@1.0.0,
  under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies, holds and deletion
  rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2322 registers only live.session.started; consult
  the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker
  above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected
  version, missing required producer adoption, authorization or original custody still refuses append/publication.
  Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance
  seal.


  Current selected assignment (2026-11-19): live.session.started@1.0.0 is registered for project_only in Plans/event_family_registry.json,
  as recorded by Plans/Decision_Log.md#DL-2322. Its event history selects RP-RUNTIME-365D@1.0.0; Plans/storage-plan.md#SP-642
  owns the event policy''s existing anchors, counts, holds and deletion rules. Separate stored-value assignment:
  ds15_live_session_started_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500; this assigns
  that stored value, not event history. Separate checkpoint assignment: ds15_live_session_started_checkpoint uses
  RP-PROJECTION-3GEN@1.0.0 under its existing Plans/storage-plan.md#SP-642 contract; checkpoint retention grants
  no event/source deletion. Original sources and coherent backups retain their independent owner policies; the event
  lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope,
  original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved
  required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance
  seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-219
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```


### N2-220 — live.step.updated 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-220
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'live.step.updated 1.0.0 — newly authored owner contract, initially prepared without admission (historical
  snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for live.step.updated.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: Unified live-visualization orchestrator scenario progress hook. An existing launched session emits one
  immutable update per actual step observation. step_revision strictly increases per step_id; delivery retries keep
  the same revision. Completed sessions cannot publish a later update. This records observed pass/fail/progress
  and never executes the step.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["live.step.updated", "1.0.0", actual project_id, live_session_id,step_id,step_revision]); the ordered tuple
  is unambiguous, never delimiter concatenation. Changed bytes at the same identity refuse. Browser optional fields
  are paired, require an ordinary actual BrowserSession, and never accept AuthBrowserSession.

  Payload: Plans/ds15_live_step_updated.schema.json is the exact closed 1.0.0 payload. Refs are opaque owner-resolved
  non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content. For started,
  artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual driver
  session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.live_step_updated.v1@1.0.0, operating as Chat live_run_card step reader, reads only this
  exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token. Its checkpoint
  key is projector.checkpoint.ds15.live_step_updated:{project_id}, closed value Plans/ds15_live_step_updated_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-323 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Round 2 exact-family boundaries for live.step.updated: current writers and append recovery require EventRecord
  2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only and normal
  append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded project~base64url
  partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt, stored custody_v2
  and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment; a four-field
  test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic fields and
  stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original full-value
  custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for live.step.updated: retained read, checkpoint and rebuild accept supported 1.0.0
  originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current writes/retries
  enforce replay_only_not_appendable. Authenticate original payload/version and original transition against retained
  original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt on every path,
  before checkpoint equality/advance. Current live transition state is not original authority; current exact-boolean
  owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical read/advance.
  Every selected matching global-index row resolves its own original event/receipt/source and must agree on event_id,
  event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory sources preserve
  the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): live.step.updated event history has retention_policy_ref = RP-RUNTIME-365D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_live_step_updated_checkpoint checkpoint uses RP-PROJECTION-3GEN@1.0.0,
  under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies, holds and deletion
  rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2323 registers only live.step.updated; consult the
  exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above
  does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version,
  missing required producer adoption, authorization or original custody still refuses append/publication. Native
  execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.


  Current selected assignment (2026-11-19): live.step.updated@1.0.0 is registered for project_only in Plans/event_family_registry.json,
  as recorded by Plans/Decision_Log.md#DL-2323. Its event history selects RP-RUNTIME-365D@1.0.0; Plans/storage-plan.md#SP-643
  owns the event policy''s existing anchors, counts, holds and deletion rules. Separate stored-value assignment:
  ds15_live_step_updated_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500; this assigns
  that stored value, not event history. Separate checkpoint assignment: ds15_live_step_updated_checkpoint uses RP-PROJECTION-3GEN@1.0.0
  under its existing Plans/storage-plan.md#SP-643 contract; checkpoint retention grants no event/source deletion.
  Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred
  to them. Current append/publication still requires the exact selected schema/scope, original custody, current
  permission, receipt and required producer adoption. Actual missing registration or unresolved required custody
  refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-220
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```


### N2-221 — live.artifact.created 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-221
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'live.artifact.created 1.0.0 — newly authored owner contract, initially prepared without admission
  (historical snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for live.artifact.created.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: Unified live-visualization orchestrator runtime artifact completion hook. Only after the runtime artifact
  pipeline has committed the actual artifact and its original receipt may this event link artifact_ref. One artifact_id
  identifies one immutable completion. This event neither duplicates runtime_artifact authority nor grants body
  access; a missing artifact admission fences publication.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["live.artifact.created", "1.0.0", actual project_id, live_session_id,artifact_id]); the ordered tuple is
  unambiguous, never delimiter concatenation. Changed bytes at the same identity refuse. Browser optional fields
  are paired, require an ordinary actual BrowserSession, and never accept AuthBrowserSession.

  Payload: Plans/ds15_live_artifact_created.schema.json is the exact closed 1.0.0 payload. Refs are opaque owner-resolved
  non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content. For started,
  artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual driver
  session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.live_artifact_created.v1@1.0.0, operating as Chat live_run_card artifact reader, reads only
  this exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token. Its
  checkpoint key is projector.checkpoint.ds15.live_artifact_created:{project_id}, closed value Plans/ds15_live_artifact_created_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-324 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Round 2 exact-family boundaries for live.artifact.created: current writers and append recovery require EventRecord
  2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only and normal
  append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded project~base64url
  partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt, stored custody_v2
  and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment; a four-field
  test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic fields and
  stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original full-value
  custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for live.artifact.created: retained read, checkpoint and rebuild accept supported
  1.0.0 originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current writes/retries
  enforce replay_only_not_appendable. Authenticate original payload/version and original transition against retained
  original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt on every path,
  before checkpoint equality/advance. Current live transition state is not original authority; current exact-boolean
  owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical read/advance.
  Every selected matching global-index row resolves its own original event/receipt/source and must agree on event_id,
  event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory sources preserve
  the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): live.artifact.created event history has retention_policy_ref = RP-RUNTIME-365D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_live_artifact_created_checkpoint checkpoint uses RP-PROJECTION-3GEN@1.0.0,
  under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies, holds and deletion
  rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2319 registers only live.artifact.created; consult
  the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker
  above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected
  version, missing required producer adoption, authorization or original custody still refuses append/publication.
  Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance
  seal.


  Current selected assignment (2026-11-19): live.artifact.created@1.0.0 is registered for project_only in Plans/event_family_registry.json,
  as recorded by Plans/Decision_Log.md#DL-2319. Its event history selects RP-RUNTIME-365D@1.0.0; Plans/storage-plan.md#SP-644
  owns the event policy''s existing anchors, counts, holds and deletion rules. Separate stored-value assignment:
  ds15_live_artifact_created_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500; this assigns
  that stored value, not event history. Separate checkpoint assignment: ds15_live_artifact_created_checkpoint uses
  RP-PROJECTION-3GEN@1.0.0 under its existing Plans/storage-plan.md#SP-644 contract; checkpoint retention grants
  no event/source deletion. Original sources and coherent backups retain their independent owner policies; the event
  lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope,
  original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved
  required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance
  seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-221
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```


### N2-222 — live.session.completed 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-222
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'live.session.completed 1.0.0 — newly authored owner contract, initially prepared without admission
  (historical snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for live.session.completed.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: Unified live-visualization orchestrator finalization hook. Only after the actual manifest.json, summary.md
  and checks.json are finalized and durably committed may the session complete. Exactly one completion per live_session_id;
  later step/artifact observations cannot reopen it. Completion does not declare that all checks passed.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["live.session.completed", "1.0.0", actual project_id, live_session_id]); the ordered tuple is unambiguous,
  never delimiter concatenation. Changed bytes at the same identity refuse. Browser optional fields are paired,
  require an ordinary actual BrowserSession, and never accept AuthBrowserSession.

  Payload: Plans/ds15_live_session_completed.schema.json is the exact closed 1.0.0 payload. Refs are opaque owner-resolved
  non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content. For started,
  artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual driver
  session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.live_session_completed.v1@1.0.0, operating as Chat live_run_card completion reader, reads
  only this exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token.
  Its checkpoint key is projector.checkpoint.ds15.live_session_completed:{project_id}, closed value Plans/ds15_live_session_completed_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-325 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Round 2 exact-family boundaries for live.session.completed: current writers and append recovery require EventRecord
  2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only and normal
  append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded project~base64url
  partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt, stored custody_v2
  and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment; a four-field
  test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic fields and
  stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original full-value
  custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for live.session.completed: retained read, checkpoint and rebuild accept supported
  1.0.0 originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current writes/retries
  enforce replay_only_not_appendable. Authenticate original payload/version and original transition against retained
  original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt on every path,
  before checkpoint equality/advance. Current live transition state is not original authority; current exact-boolean
  owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical read/advance.
  Every selected matching global-index row resolves its own original event/receipt/source and must agree on event_id,
  event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory sources preserve
  the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): live.session.completed event history has retention_policy_ref = RP-RUNTIME-365D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_live_session_completed_checkpoint checkpoint uses RP-PROJECTION-3GEN@1.0.0,
  under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies, holds and deletion
  rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2320 registers only live.session.completed; consult
  the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker
  above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected
  version, missing required producer adoption, authorization or original custody still refuses append/publication.
  Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance
  seal.


  Current selected assignment (2026-11-19): live.session.completed@1.0.0 is registered for project_only in Plans/event_family_registry.json,
  as recorded by Plans/Decision_Log.md#DL-2320. Its event history selects RP-RUNTIME-365D@1.0.0; Plans/storage-plan.md#SP-645
  owns the event policy''s existing anchors, counts, holds and deletion rules. Separate stored-value assignment:
  ds15_live_session_completed_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500; this
  assigns that stored value, not event history. Separate checkpoint assignment: ds15_live_session_completed_checkpoint
  uses RP-PROJECTION-3GEN@1.0.0 under its existing Plans/storage-plan.md#SP-645 contract; checkpoint retention grants
  no event/source deletion. Original sources and coherent backups retain their independent owner policies; the event
  lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope,
  original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved
  required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance
  seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-222
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```


### N2-223 — live.session.degraded 1.0.0 — newly authored owner contract, prepared without admission.

```yaml
plan_unit_id: N2-223
unit_type: contract
status: accepted
owner_doc: Plans/newtools.md
canonical_text: 'live.session.degraded 1.0.0 — newly authored owner contract, initially prepared without admission
  (historical snapshot 2026-11-18 at 0f2a90ece5).

  Search: all top-level Plans/*.md, Plans/*.json and scripts/*.py at base be4766513f; exact-family matches are preserved
  in the DS15 external search evidence. Existing newtools section 12.6 (Doctor) or 14.1/14.3/14.4 (live) supplies
  behavior; no exact versioned producer/consumer/checkpoint/identity/withdrawal definition was found for live.session.degraded.
  This family is explicitly inside DL-045''s exact scope. No sibling definition is adopted.

  Producer: Unified live-visualization orchestrator preflight/fallback hook. Record an actual capability loss for
  this live visualization occurrence, including prelaunch fallback. auto may fall back under section 14.3; forced_visible
  fails fast without launching a replacement. The event does not authorize fallback and must match requested/effective
  mode facts.

  Scope and identity: project_only; resolve the actual Project before work, never fabricate a Run for Doctor. EventRecord.project_id
  equals payload.project_id; live payload.run_id equals the actual EventRecord.run_id. Stable original event_id
  is allocated once and retained with the frozen original payload. Idempotency key is sha256(canonical MessagePack
  array ["live.session.degraded", "1.0.0", actual project_id, live_session_id,degradation_revision]); the ordered
  tuple is unambiguous, never delimiter concatenation. Changed bytes at the same identity refuse. Browser optional
  fields are paired, require an ordinary actual BrowserSession, and never accept AuthBrowserSession.

  Payload: Plans/ds15_live_session_degraded.schema.json is the exact closed 1.0.0 payload. Refs are opaque owner-resolved
  non-secret identifiers, never local absolute paths, credentials, executable arguments or raw content. For started,
  artifact_root/display_target name owner refs, not raw filesystem paths; session_id resolves the actual driver
  session (a PID alone is insufficient).

  Ordering and custody: explicitly adopt SP-286 / CV-339 and its full-value v2 successor, plus Case L-2/SP-026/SP-236
  ordinary SeglogFrameV2 append/read. Validate current exact family admission, actual source/producer/codec, root/dedupe
  and migration custody before original work; registry absence fences it only when this exact family/selected version
  is actually absent. Freeze producer fields only after authentic outcome/body commit; append through the admitted
  single writer; retain the original first AppendReceipt and full frozen value under SP-286 before any success/terminal
  publication. Lost acknowledgement returns the original receipt, event_id and payload; recovery inspects original
  outcome custody and never repeats a launch, step, artifact creation or detection just to recreate history. Uncertain
  outcome stays fenced. SP-286 owns receipt storage; this family creates no separate canonical receipt family.

  Replay: event delivery and passive reads execute no external action; exact duplicates leave the index state unchanged.
  Actual original run/Doctor source custody plus canonical event/receipt is mandatory for retry, not a caller hash
  or present-day reconstruction.

  Consumer: reader.ds15.live_session_degraded.v1@1.0.0, operating as Chat live_run_card capability reader, reads
  only this exact admitted event type at 1.0.0. It adopts SP-278 by name and DL-076''s nine-field durable token.
  Its checkpoint key is projector.checkpoint.ds15.live_session_degraded:{project_id}, closed value Plans/ds15_live_session_degraded_checkpoint.schema.json.
  It captures CURRENT-selected complete generic-index coverage, scans the entire selected sequence range with exact
  Project/type filter in canonical sequence order, then CASes the complete previous checkpoint and new value in
  one redb transaction. through_sequence_id is the last globally scanned sequence, last_event_id the last matching
  event. No checkpoint is created until a first matching event; gaps and filter-completeness failures refuse advance.
  The live redb_snapshot_id is rejoined for each read/advance/recovery and never persisted. Changed token, source,
  admission, access, deletion or installed reader at the final owner guard preserves the old checkpoint. Operating
  reads resolve original events from SP-278 rather than duplicate bodies into a new projection table. Rebuild uses
  a fresh complete captured source; missing retained prefix returns unavailable, never silent zero/reset or fabricated
  currentness.

  Redaction/custody: the actual Project original seglog/first-receipt owner holds original event bytes; source config,
  target, artifact and finalization bodies stay with their existing owners. Coherent backup/restore covers original
  log, receipts and the source closure; mandatory original custody missing or unverifiable fences retry and disclosure.
  The derived checkpoint is rebuildable from that authority and grants no access. Every read rechecks current Project/run/thread
  permissions and source deletion/tombstones before following any ref. Deleted or denied sources return unavailable
  without copying bodies into history. No raw probe/config, page, cookies, prompts, screenshot bytes, output or
  secret is stored in this payload.

  Historical preparation status (2026-11-18 snapshot at 0f2a90ece5; superseded by the current assignment below):
  Retention: retention_policy_ref = PENDING_RETENTION_DECISION for this event AND its checkpoint. Case L-3 candidates
  are approval/receipt/audit authority (indefinite), Runtime/run/node/attempt (365 days after completion, only where
  an actual Run exists), ordinary telemetry (90 days); these are candidates, not assignments. No expiry/count eviction,
  source retention extension or deletion rule is authorized by this draft. Do not admit until RT resolves both assignments.

  Compatibility and withdrawal: only exact 1.0.0 readers/writers; reject unknown payload/value version before effect
  or checkpoint. No deployed predecessor or lazy alias migration is presumed. A version change requires independently
  reviewed schema/codec and owner migration. Withdrawal first fences new writer admissions at an actual committed
  source frontier under Storage coordinator exclusion; drain and retain already admitted original receipts, then
  fence reader/checkpoint advance at that frontier. In-flight old reader CAS fails after withdrawal. Preserve original
  records under their eventual policy; mark existing checkpoint withdrawn, never reset it as current. Reinstall
  requires current owner authorization and complete rebuild against a fresh SP-278 selection; old publication/permissions
  cannot authorize it.

  Oracles: ATS-326 and scripts/pm-ds15-event-contracts.py exercise this exact closed payload and checkpoint identity.
  Native obligations: original-outcome/append crash boundaries, receipt loss, retry no-effect, complete filtered
  scan/CAS races, current authorization/deletion, backup/restore loss, forced-visible failure, and writer/reader
  withdrawal fences must be exercised independently before implementation claims. Native execution NOT_RUN; static
  fixtures prove no native behavior.

  Fallback binding (Section 14.3): on a missing required visible dependency, auto records effective_visual_mode=headless;
  forced_visible records null (no effective launch) and fails fast, never headless; forced_headless skips visible
  launch steps. A degraded preflight observation is not a successful session start. Null is an additive explicit
  no-launch value in this unadmitted draft, not a changed runtime policy.

  Round 2 exact-family boundaries for live.session.degraded: current writers and append recovery require EventRecord
  2.0.0 with replay_policy=dedupe_by_idempotency_key; projector_replay_only is compatibility-reader-only and normal
  append refuses as replay_only_not_appendable. Bind the actual storage instance and app or Storage-encoded project~base64url
  partition to the complete original EventRecord. Adopt CV-339 exact eleven-field AppendReceipt, stored custody_v2
  and full_value_result, with the domain/version/codec-bound complete original EventRecord commitment; a four-field
  test surrogate is insufficient. Retry equality compares only the CV-317 producer-supplied semantic fields and
  stable event_id, excluding Storage-assigned sequence_id, observed_at_utc and persisted_at_utc; original full-value
  custody still commits those original fields immutably. Final publication rechecks current owner authorization,
  permission, deletion and applicable sharing; denial preserves receipt custody and never reruns the old effect.
  Pure retained-receipt resolution remains independent of retired source controls under SP-286. Bind scan low/high
  and every global row to independently verified CURRENT-selected complete source and its exact storage/token identity.
  A complete later suffix with zero family matches advances the global frontier while retaining the verified prior
  last_event_id; before the first match no checkpoint exists. SP-337 caps inline body at 16384 bytes; larger content
  stays in owner-resolved payload references with BLAKE3 id, size and media type, never an enlarged inline body.
  Identifier patterns require an actual full match, including trailing-LF rejection. These static oracles grant
  no native proof; NOT_RUN remains.

  Round 7 authenticated history for live.session.degraded: retained read, checkpoint and rebuild accept supported
  1.0.0 originals written with projector_replay_only as well as dedupe_by_idempotency_key. Only current writes/retries
  enforce replay_only_not_appendable. Authenticate original payload/version and original transition against retained
  original_context, complete committed outcome, coherent backup closure and SP-286 full-value receipt on every path,
  before checkpoint equality/advance. Current live transition state is not original authority; current exact-boolean
  owner authorization, disclosure, source deletion, sharing and withdrawal still fence every historical read/advance.
  Every selected matching global-index row resolves its own original event/receipt/source and must agree on event_id,
  event_type, actual scope, scope_partition and Storage-assigned sequence; missing or contradictory sources preserve
  the prior checkpoint. Authority context is closed by the exact family definition in Plans/ds15_authority_context.schema.json.
  Check exact boolean and bounded integer types before interpreting flags, comparing revisions/frontiers or hashing.
  Malformed values refuse with zero effects, never an uncaught comparison exception. All eleven standing checks
  and item-11 type probes are executable, not inferred from schema syntax.

  Round 7 type/source refinement: original_context retains the complete writer transition schema; retained read/checkpoint/rebuild
  require only current scope and exact-boolean owner authorization, plus the existing disclosure/deletion/share/withdrawal
  fences. They do not require disposed live transition controls. Plans/ds15_index_inputs.schema.json closes the
  independent selected global source rows before partition/sequence work. Checkpoint schema/byte validation is the
  shared checkpoint_value_ok used by actual advance and the static checkpoint_boundary oracle; the boundary grants
  no advance or append authority.

  Round 7 closed evidence carrier: Plans/ds15_original_evidence.schema.json validates original/outcome wrappers,
  source-map shape and exact carrier metadata types before interpretation; only fields consumed by the operation
  are required. Original source controls remain frozen, and retained current disclosure context needs only actual
  subject scope and exact owner authorization. Every envelope joins the complete requested subject scope to the
  authenticated payload namespace. Candidate semantic body equality is checked before identity/hash construction.
  Unchanged checkpoint/rebuild results also verify complete selected source and each original Storage join. Pure
  stored receipt recovery still does not require disposed live transition controls. These are newly authored technical
  validation bindings, not a native admission.


  Current retention (2026-11-19): live.session.degraded event history has retention_policy_ref = RP-RUNTIME-365D@1.0.0,
  under Plans/Decision_Log.md#DL-401. The separate ds15_live_session_degraded_checkpoint checkpoint uses RP-PROJECTION-3GEN@1.0.0,
  under Plans/Decision_Log.md#DL-500. Use the existing assigned policy anchors, dependencies, holds and deletion
  rules; no new duration, count eviction or deletion authority is chosen here.

  Current registration (2026-11-19): Plans/Decision_Log.md#DL-2321 registers only live.session.degraded; consult
  the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker
  above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected
  version, missing required producer adoption, authorization or original custody still refuses append/publication.
  Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance
  seal.


  Current selected assignment (2026-11-19): live.session.degraded@1.0.0 is registered for project_only in Plans/event_family_registry.json,
  as recorded by Plans/Decision_Log.md#DL-2321. Its event history selects RP-RUNTIME-365D@1.0.0; Plans/storage-plan.md#SP-646
  owns the event policy''s existing anchors, counts, holds and deletion rules. Separate stored-value assignment:
  ds15_live_session_degraded_checkpoint uses RP-PROJECTION-3GEN@1.0.0 under Plans/Decision_Log.md#DL-500; this assigns
  that stored value, not event history. Separate checkpoint assignment: ds15_live_session_degraded_checkpoint uses
  RP-PROJECTION-3GEN@1.0.0 under its existing Plans/storage-plan.md#SP-646 contract; checkpoint retention grants
  no event/source deletion. Original sources and coherent backups retain their independent owner policies; the event
  lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope,
  original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved
  required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance
  seal follows.'
gui_related: false
gui_classification_reason: Durable event contract only; existing presentation is consumed.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- 'Exact family closure is checked by scripts/pm-ds15-event-contracts.py; Historical preparation snapshot (2026-11-19,
  received 2bda6aeed0): «production admission remains absent».'
validation_surfaces:
- python3 scripts/pm-ds15-event-contracts.py
risk_class: event_authority_contract_drift
reasoning_tier: high
context_scope: ds15_event_preparation
implementation_surfaces:
- Plans/newtools.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- N2-223
negative_constraints:
- No admission, retention decision, native proof, WorkNodes or NodeSeeds.
owner_hints:
- Plans/newtools.md
```

## Screen buttons addendum (2026-12-22)

### N2-244 - Check Buttons On A Settings Page

```yaml
plan_unit_id: N2-244
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  A check button on a Settings page runs exact Doctor checks through ui.doctor.run_check. It has no command of
  its own.
  Check on one item sends the one check that the Doctor table (section 14.10) declares for that kind of item,
  with that item as its target.
  Check every takes the items of that page that are switched on, in the order the page lists them, and sends
  one ui.doctor.run_check for each of them. It never sends a check without a target and never sends
  cmd.doctor.run_all.
  Each item shows its own outcome and the time of that run as soon as it has one. One failure does not stop
  the checks after it.
  A second press while an item is being checked joins the run that is under way.
  With nothing switched on, Check every is greyed out and says: Nothing is switched on here to check.
  An item that cannot be reached shows Not reached together with its last known outcome and time. It never
  shows a good outcome from this run.
  Without permission for the check, the item says Not allowed to check this and nothing is sent.
  Leaving the page closes the view only. The checks go on and their outcomes stand there when the person
  returns.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-151, N2-152, N2-153, SSYS-015]
unblocks: []
acceptance_criteria:
  - "Four web abilities exist and three are on: Check every web ability sends three checks with three different targets. Wrong: one check without a target, or a fourth check for the ability that is off."
  - "The second of three checks fails: the third still runs and shows its own outcome and time. Wrong: one shared outcome for the page."
  - "Check on one item sends one check for that item. Wrong: the other items show a new time."
  - "Two quick presses on the same item give one run. Wrong: two requests to the service."
  - "Nothing is on: the button is greyed out with its sentence and nothing is sent. Wrong: a run that ends with a good outcome over zero items."
  - "Offline: the item shows Not reached and the outcome of yesterday with yesterday's time. Wrong: yesterday's good outcome with the time of now."
  - "Permission is missing: the item names that and no check is sent. Wrong: the item shows Not reached."
  - "The person leaves the page during the second check and comes back: all three outcomes are there. Wrong: the checks after the second were cancelled."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: page_check_turns_into_unbounded_sweep
reasoning_tier: standard
context_scope: settings_check_buttons
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 1, 2, 3, 4, 5, 17"
  - "Concepts/PMConcept7.html, pm51-web-diagnostics, pm51-media-diagnostics (concept page)"
preserved_exact_tokens:
  - "N2-244"
  - "ui.doctor.run_check"
  - "cmd.doctor.run_all"
negative_constraints:
  - "Do not give a check button a command of its own."
  - "Do not run a check over all of Doctor from a Settings page."
owner_hints:
  - Plans/newtools.md
```

ContractRef: ContractName:Plans/newtools.md#N2-152, ContractName:Plans/newtools.md#N2-153, ContractName:Plans/Settings_System.md#SSYS-015

### N2-245 - Five Checks For Settings Pages

```yaml
plan_unit_id: N2-245
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Doctor has five more read-only checks. Their rows stand in section 14.10 and each has its Settings page's
  owner document as owner.
  doctor.media.ability takes one media ability. It reads the chosen model, the account, whether a key is
  stored, the quota left and the last verified state of the route. It makes no media and spends nothing. A
  real try stays with cmd.media.route.verify on the route's own row.
  doctor.bsd.advisor takes the chosen advisor. It sends one short request to that model and passes when an
  answer comes back within the time limit. Its cost class is expensive_explicit, so it runs only when the
  person presses the button.
  doctor.web.ability takes one web ability: search, read pages, extract, research, crawl or map. It sends one
  small request through the services of that ability in their set order, stops at the first that answers, and
  names the service that answered. Its cost class is expensive_explicit. doctor.websearch.cited stays the
  check of cited search.
  doctor.permissions.valid takes the permission rules of one scope. PS-170 owns what it reports.
  doctor.update.readiness takes this computer. It reads whether the update address answers, whether the
  signature of the newest listed version can be verified, and whether a version to go back to is stored. It
  downloads and installs nothing. Looking for a new version stays with cmd.update.app.check.
  A check whose part is not chosen, such as an advisor that is not set, says Not set up and sends nothing.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-152, N2-244, MGAC-020, BSD-013, RSC-014, PS-170]
unblocks: []
acceptance_criteria:
  - "A media ability with a model but no stored key shows that the key is missing. Wrong: the check makes a picture to find out."
  - "The media check of an ability that was never tried says Not tried yet. Wrong: it says Working because model and key are there."
  - "The advisor does not answer within the time limit: the outcome says so and names the model. Wrong: the check passes because the account is signed in."
  - "The first web service refuses and the second answers: the outcome names the second as the one that answered and the first as the one that refused. Wrong: a pass that names neither."
  - "Opening a Settings page starts neither the advisor check nor the web check. Wrong: a request is sent before anybody presses a button."
  - "The update address answers and nothing is stored to go back to: the outcome names the missing step back. Wrong: a pass because a newer version was found."
  - "No advisor is chosen: the outcome says Not set up. Wrong: a failure after waiting."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: check_costs_money_or_passes_without_proof
reasoning_tier: standard
context_scope: settings_page_doctor_checks
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 1 to 5, 17"
  - "Concepts/PMConcept7.html, pm51-media-diagnostics, pm51-bsd-diagnostics, pm51-web-check, pm51-updates-diagnostics (concept page)"
preserved_exact_tokens:
  - "N2-245"
  - "doctor.media.ability"
  - "doctor.bsd.advisor"
  - "doctor.web.ability"
  - "doctor.permissions.valid"
  - "doctor.update.readiness"
  - "doctor.websearch.cited"
negative_constraints:
  - "Do not make media, change a rule or install a version from a check."
  - "Do not show a stored state as the outcome of a new run."
owner_hints:
  - Plans/newtools.md
  - Plans/Media_Generation_and_Capabilities.md
  - Plans/Back_Seat_Driver.md
  - Plans/External_Research.md
  - Plans/Release_Supply_Chain.md
```

ContractRef: ContractName:Plans/newtools.md#N2-244, ContractName:Plans/Back_Seat_Driver.md#BSD-013, ContractName:Plans/Release_Supply_Chain.md#RSC-014, ContractName:Plans/Permissions_System.md#PS-170

## Screen buttons addendum (2026-12-24)

### N2-246 - A Report Of One Settings Page

```yaml
plan_unit_id: N2-246
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Export a report without keys, in the details of a service on Settings, Providers & Accounts, sends
  cmd.doctor.export_report. There is no second export. Its bounded_selection_ref names the findings of the one service it
  was opened at: its installation, its accounts, its models, and its free routes.
  The report says for each of them whether it is on, its state, the last check with its time, and the reason
  when something is wrong, with the diagnostic notes that stand under More options. It runs no check. Something that was
  never checked says Not checked yet.
  Keys, tokens and sign-in cookies are not in it. An account is not named at all: it is Account 1, Account 2 and so on, in
  the order of the page, and the report says so. A stored key is only said to be stored.
  It is one Markdown text file. The window for saving asks where, on the computer the person sits at, and suggests the name
  of the service with the date. export_destination_ref names that place. The file gets its name when it is whole, and a
  failure or Cancel leaves none.
  The accounts of a service belong to no project. So project_id is null in the request and the result when no project is
  open, and the export works in the same way.
  Every other button on a Settings page that exports a report of that page works in this way with the findings of
  its own page.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-155, N2-244]
unblocks: []
acceptance_criteria:
  - "The report is opened at Claude, which has 4 accounts, one of them signed out: it has Account 1 to Account 4 and says which one needs a sign-in. Wrong: an account name, or the findings of Codex are in it too."
  - "No project is open: the file is made, and project_id is null. Wrong: the button is greyed out, or a project is made up."
  - "A key is stored: the report says that a key is stored. Wrong: its first letters are shown."
  - "A service was never checked: Not checked yet. Wrong: the export sends a request to it."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: report_shows_a_key
reasoning_tier: standard
context_scope: settings_page_report
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 16"
preserved_exact_tokens:
  - "N2-246"
  - "cmd.doctor.export_report"
  - "bounded_selection_ref"
  - "export_destination_ref"
negative_constraints:
  - "Do not add an export command for one page."
owner_hints:
  - Plans/newtools.md
```

ContractRef: ContractName:Plans/newtools.md#N2-155, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/UI_Command_Catalog.md#UCC-147

### N2-247 - The Checks Behind The Settings Pages

```yaml
plan_unit_id: N2-247
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  The table below this unit gives every check button of a Settings page its check. N2-244 says how the button works,
  and section 14.10 has what each check needs and what it says when something is wrong. A button that names more
  than one check in the table sends all of them, each for its own items and with the kind of target in the table, which is
  target_kind in Plans/doctor_contracts.schema.json.
  Check plugin and Check all plugins send the eight checks that N2-154 registers, for one plugin or for each that is
  switched on. They read what the Plugins System last recorded and run nothing of a plugin. When the plugin changed since,
  they say Not up to date and lead to Validate on its page, which is cmd.agent_plugin.validate and no check. Each of the
  eight keeps its own outcome.
  Check backups sends four checks and keeps them apart, as N2-156 asks. Automatic backups that are switched off are a choice
  of the person and no fault.
  Every check here only reads (N2-152). It sends no message, writes no file of the person, starts no work, repairs
  nothing and changes no setting. Where an owner has a command that tests the same thing by reading, the check uses the
  answer of that command and has no second probe.
  Four checks send one small request, which can cost something: doctor.provider.service, doctor.free_route.ready,
  doctor.bsd.advisor and doctor.web.ability. They run only when the person presses the button.
  Run diagnostics on Testing also sends doctor.browser.runtime, doctor.mobile.ios-simulator,
  doctor.mobile.android-emulator and doctor.gui.custom-headless, each only when that tool is switched on. Run diagnostics on
  Agent Tools sends for each tool the check of its owner: the plugin checks, doctor.mcp.provider-ready for a server, and
  doctor.browser.runtime for the built-in browser.
  Check at a program that is still being typed sends the values of the window in draft_probe of the same request: the
  program, its arguments and the computer. target_id is then empty and nothing is saved. This does start the typed program,
  once, for its version or its first message. So only a person can send it, the computer is named beside the button, and
  FileSafe and the permission rules for that command decide first, as if the person had typed it in a terminal: never stops
  it, and asks first is answered in the same window. It runs without a shell, in an empty folder, is ended after 10 seconds,
  and the outcome shows at most 4,000 characters of what it said, masked.
  This check looks at the program and at nothing else: whether it is there, starts and answers. It does not look at a project
  or at a settings file, and the outcome says so: The program was checked. Your project was not looked at.
  The computer is the one where the open project runs. Without an open project it is the one for work without a project,
  general.interaction.no-project-default-computer (SRV-017), and Check works there in the same way. A saved language server
  or formatter that is checked without an open project is checked there too, and the outcome says what was not looked at.
  A check of a Persona or a crew takes no model into account, because neither holds one (MS-097).
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-152, N2-154, N2-156, N2-244, N2-245]
unblocks: []
acceptance_criteria:
  - "Check every destination with four destinations that are on: four outcomes and no message anywhere. Wrong: a tiny test message each."
  - "Check formatter on Prettier: its own sample is formatted, and the files of the project have the same content and time. Wrong: a file of the project is tidied."
  - "An account is at its limit: Check every service says so with the time it ends and sends no request with it. Wrong: No answer."
  - "A paired phone is switched off: Not seen since its last time. Wrong: a fault, or the pairing is ended."
  - "Check backups with automatic backups off, a verified backup from today and a kit that was never tested: only the kit has a finding. Wrong: one shared outcome, or a fault because the schedule is off."
  - "Check plugin at a plugin whose files changed since it was taken in: Not up to date, and nothing of it ran. Wrong: Doctor validates or starts it."
  - "/tmp/x is typed as the program and a rule says never for it: it is not started and the rule is named. Wrong: it runs because nothing was saved."
  - "An agent sends a request with draft_probe: refused, and nothing is started. Wrong: a check is a way to run any program."
  - "No project is open and zls is typed: the button names the computer for work without a project, zls answers there, and the outcome says that no project was looked at. Wrong: greyed out, or a fault because no file of a project was found."
  - "Every check in the table has exactly one row in section 14.10, and the eight of plugins stand in N2-154. Wrong: a button whose check only this table names."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: check_changes_something_or_passes_without_proof
reasoning_tier: standard
context_scope: settings_page_doctor_table
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, groups 1, 4, 9, 10, 14, 16, 20, 21, 22, 24, 25, 26 and 27"
preserved_exact_tokens:
  - "N2-247"
  - "ui.doctor.run_check"
  - "target_kind"
  - "draft_probe"
  - "doctor.backup.destination"
  - "doctor.backup.policy"
  - "doctor.backup.snapshot"
  - "doctor.backup.recovery_set"
  - "doctor.notifications.destination"
  - "doctor.persona.valid"
  - "doctor.history.readable"
  - "doctor.provider.service"
  - "doctor.free_route.ready"
  - "doctor.server.reachable"
  - "doctor.client.paired"
  - "doctor.skill.valid"
  - "doctor.source_control.service"
  - "doctor.source_control.tool"
  - "doctor.testing.setup"
  - "doctor.testing.tools"
  - "doctor.testing.debug_profile"
  - "doctor.toolchain.language_server"
  - "doctor.toolchain.formatter"
  - "doctor.plugin.manifest_resolution"
  - "doctor.plugin.conformance"
  - "doctor.plugin.containment"
  - "doctor.plugin.supply_chain"
  - "doctor.plugin.permission_update_review"
  - "doctor.plugin.runtime_bounds"
  - "doctor.plugin.rollback_health"
  - "doctor.plugin.promoted_routine_freshness"
negative_constraints:
  - "Do not send a message, write into the project or repair from a check."
  - "Do not give a check button a command of its own."
  - "Do not start a typed program for an agent or against a permission rule."
owner_hints:
  - Plans/newtools.md
```

| Settings page and button | Check | One run for | Kind of target | Owner of the truth |
|---|---|---|---|---|
| Backup & Restore > Check backups | `doctor.backup.destination` | one backup destination | `backup_destination` | `Plans/Backup_Restore_System.md#BRS-011` |
| Backup & Restore > Check backups | `doctor.backup.policy` | the backup schedule of this server | `backup_policy` | `Plans/Backup_Restore_System.md#BRS-011` |
| Backup & Restore > Check backups | `doctor.backup.snapshot` | the newest complete backup | `backup_snapshot` | `Plans/Backup_Restore_System.md#BRS-031` |
| Backup & Restore > Check backups | `doctor.backup.recovery_set` | the recovery kit | `backup_recovery_set` | `Plans/Backup_Restore_System.md#BRS-012` |
| Notifications & Sounds > Check every destination | `doctor.notifications.destination` | one alert destination | `notification_destination` | `Plans/UI_Command_Catalog.md#UCC-103` |
| Personas & Crews > Check all | `doctor.persona.valid` | one Persona or one crew | `persona` or `crew` | `Plans/Personas.md#P-011` |
| History & Artifacts > Run diagnostics | `doctor.history.readable` | one part of History: activity, sessions, artifacts or keep-for rules | `history_part` | `Plans/storage-plan.md#SP-340` |
| Providers & Accounts > Check connection, Check every service | `doctor.provider.service` | one AI service with its accounts | `provider_service` | `Plans/Models_System.md#MS-135` |
| Providers & Accounts > Check route | `doctor.free_route.ready` | one free route | `free_model_route` | `Plans/Models_System.md#MS-121` |
| Server & Project Location > Check server and devices | `doctor.server.reachable` | one server | `server` | `Plans/Server_System.md#SRV-012` |
| Server & Project Location > Check device, Check server and devices | `doctor.client.paired` | one paired device | `client` | `Plans/Server_System.md#SRV-001` |
| Skills > Check all, Check requirements | `doctor.skill.valid` | one skill | `skill` | `Plans/Skills_System.md#SS-035` |
| Source Control > Check connection, Run diagnostics | `doctor.source_control.service` | one connected code service | `source_control` | `Plans/Shared_Integration_Runtime.md#SIR-019` |
| Source Control > Check tool, Run diagnostics | `doctor.source_control.tool` | one local tool, such as Git, Jujutsu or Git LFS | `source_control` | `Plans/Source_Control_System.md#SCS-005` |
| Testing > Run diagnostics | `doctor.testing.setup` | the test setup of this project | `project` | `Plans/Automated_Testing_System.md#ATS-001` |
| Testing > Check test tools | `doctor.testing.tools` | the build tools and test runners on one computer | `execution_host` | `Plans/Automated_Testing_System.md#ATS-001` |
| Testing > Debug > Check launch | `doctor.testing.debug_profile` | one debug profile | `debug_profile` | `Plans/Automated_Testing_System.md#ATS-001` |
| Toolchain > Check server, Run diagnostics of a server, and Check at the program | `doctor.toolchain.language_server` | one language server | `language_server` | `Plans/LSPSupport.md#LSPS-194` |
| Toolchain > Check formatter, Run diagnostics of a formatter, and Check at the program | `doctor.toolchain.formatter` | one formatter | `formatter` | `Plans/Formatters_System.md#FS-007` |
| Plugins > Check all plugins, Check plugin | `doctor.plugin.manifest_resolution`, `doctor.plugin.conformance`, `doctor.plugin.containment`, `doctor.plugin.supply_chain`, `doctor.plugin.permission_update_review`, `doctor.plugin.runtime_bounds`, `doctor.plugin.rollback_health`, `doctor.plugin.promoted_routine_freshness` | one plugin | `plugin` | `Plans/newtools.md#N2-154` |

ContractRef: ContractName:Plans/newtools.md#N2-152, ContractName:Plans/newtools.md#N2-154, ContractName:Plans/newtools.md#N2-156, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/newtools.md#N2-245, ContractName:Plans/Backup_Restore_System.md#BRS-011, ContractName:Plans/Backup_Restore_System.md#BRS-031, ContractName:Plans/Backup_Restore_System.md#BRS-012, ContractName:Plans/UI_Command_Catalog.md#UCC-103, ContractName:Plans/Personas.md#P-011, ContractName:Plans/storage-plan.md#SP-340, ContractName:Plans/Models_System.md#MS-135, ContractName:Plans/Models_System.md#MS-121, ContractName:Plans/Server_System.md#SRV-012, ContractName:Plans/Server_System.md#SRV-001, ContractName:Plans/Skills_System.md#SS-035, ContractName:Plans/Shared_Integration_Runtime.md#SIR-019, ContractName:Plans/Source_Control_System.md#SCS-005, ContractName:Plans/Automated_Testing_System.md#ATS-001, ContractName:Plans/LSPSupport.md#LSPS-194, ContractName:Plans/Formatters_System.md#FS-007
