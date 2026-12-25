# File Manager & IDE-style Editor -- Plan


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


## Change Summary

- 2026-02-25: Added §13 Git Status Integration — repo-aware file tree overlays and Git panel strip; cross-references Plans/GitHub_Integration.md.

**Date:** 2026-02-20  
**Status:** Plan document  
**Cross-references:** Plans/assistant-chat-design.md (§9, §4.1, §13), Plans/Composergui5-concept.html (§5, §8 layout), Plans/feature-list.md, AGENTS.md (DRY Method)
**SSOT references (DRY):** `Plans/Spec_Lock.json`, `Plans/DRY_Rules.md`, `Plans/Glossary.md`, `Plans/Decision_Policy.md`, `Plans/Progression_Gates.md`, `Plans/Tools.md`, `Plans/LSPSupport.md`.

**ELI5/Expert copy alignment:** Authored tooltip/help/hint copy defined by this plan must provide both Expert and ELI5 variants and follow the single checklist in `Plans/FinalGUISpec.md` §7.4.0. Dynamic external payloads (for example live LSP hover content) are not treated as authored copy variants.

---

## Summary

The app provides a **File Manager** (pop-out side panel), an **in-app IDE-style editor** (File Editor strip), and **@ mention in chat** for file context. File Manager and editor share the exact Project or app Computer/working-root context, while foreign read references keep their own source identity; chat integrates via @ mention and **click-to-open** so file paths and code blocks in the thread open in the editor. Full behavior and MVP scope are defined below. Amended 2026-10-09 (DL-180): the editor is the editor tab kind in the home panels (`Plans/FinalGUISpec.md#F3-635`, `Plans/FinalGUISpec.md#F3-639`); the File Editor strip is lineage (section 2.1).

This plan also covers **image viewing** and **HTML-in-browser preview with hot reload**; **split editor panes**; **drag editor out to its own window and back** (detach/snap); **tabs** in the editor and Terminal and **browser tabs plus detached preview windows**; **language/framework presets**; and the editor enhancement set. **LSP (Language Server Protocol) is in scope for MVP**: diagnostics, hover, autocomplete, go-to-definition, and symbol search use language servers when available for the current preset; see **§10 Editor navigation and semantic affordances** (§10.1–§10.4) and **Plans/LSPSupport.md §5** for the editor-side split (the old `§10.10` pointer never existed; it is a retired alias). Full LSP integration in the **Chat Window** remains in **Plans/LSPSupport.md §5.1** and **Plans/assistant-chat-design.md §9.1**. Amended 2026-10-09 (DL-180): the editor is now the editor tab kind in the home panels (`Plans/FinalGUISpec.md#F3-635`, `Plans/FinalGUISpec.md#F3-639`); the File Editor strip, dragging the editor out to its own window and back, and split editor panes as editor-only groups are lineage (section 2.1), and split panes are the panels' own splits (`Plans/FinalGUISpec.md#F3-630`).

**Scope of this document:** This spec defines File Manager, editor, @ mention, click-to-open, image/HTML preview, tabs, and editor enhancements. It defers chat UX details to `Plans/assistant-chat-design.md`, layout to `Plans/FinalGUISpec.md`, and browser click-to-context / agent-driven browser actions to the promoted browser owner in `Plans/Section15_MVP_Promoted_Features_Spec.md` plus the reconciled browser chat, prompt, permission, and storage docs. Storage terms (`redb`, `seglog`, project storage design) are defined in rewrite-tie-in and storage-plan docs.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md

### Project-driven capability activation

The File Manager/editor surface belongs to one extensible Puppet Master platform with project-driven capability activation, not separate hard-forked products or rigid personalities. Project-open analysis MUST assemble language, framework, build, review, and remote support as capability packs/modules activated by detected project signals instead of shipping separate shells.

Project open MUST run explicit detection/import logic before enabling capability packs. When signals conflict, are incomplete, or match more than one project interpretation, the UI MUST surface the plausible interpretations and make autodetection visible and overridable before mutating durable project settings.

Indexing is a first-class background subsystem for the editor, file tree, search, and symbol workflows. While an index warms, rebuilds, is missing, or is unavailable, affected surfaces MUST show reduced-capability/degraded-mode state and keep fallback behavior explicit rather than pretending the project is fully indexed.

Diff/review/hosted-repository workflows stay in the same shell as local editing. File Manager, editor, Source Control, and GitHub consumers may hand off ownership between panels, but they MUST preserve one project identity and route review/diff actions through the same open-file and source-control contracts instead of creating separate tools.

Remote project support uses a thin local client/launcher with backend attachment/version management. Remote mode MUST NOT pretend remote is only local with different paths; attachment state, remote version compatibility, write availability, cache/index freshness, and reconnect/degraded state must be visible to the user.

Capability-pack breadth is a product constraint. Plugin/module growth can become dependency and dynamic-loading debt, so packs must be bounded/reused across projects where safe, lazy-loaded only behind explicit project signals, and tested against startup and large-workspace responsiveness. Indexing and external-model sync must be bounded/reused and must not dominate project open, navigation, or editor responsiveness.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Tools.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/storage-plan.md, ContractName:Plans/BinaryLocator_Spec.md

### External discovery cluster constraints

The File Manager/editor architecture also carries external discovery research-lineage anchors `bench-01`, `bench-04`, `bench-05`, `bench-06`, `bench-07`, `bench-08`, `bench-11`, `bench-15`, `bench-23`, `bench-25`, `bench-27`, and `bench-30`. These labels are not product names, but they identify the research cluster behind the following product constraints.

- `bench-01`: Puppet Master stays a local-first UI while supporting a remote-capable backend/proxy split. The editor core must account for background parsing/highlighting, a Rust-owned editor core, lifecycle-safe save/state handling, and GPU/platform crash risk.
- `bench-04`: Project open and navigation require incremental project scanning, small-module architecture, central command predicates for command availability, line-oriented document state where appropriate, plugin compatibility discipline, crash/regression hardening, and first-class file-tree/sidebar expectations.
- `bench-05`: The File Manager must preserve the file-manager inspiration for preview without download, chunked uploads, archive pack/unpack, direct links, per-user roots/read-only modes, and broad in-browser manage/edit flows. It must avoid monolithic customization debt and harden auth/path behavior.
- `bench-06`, `bench-08`, and `bench-15`: thin wrapper/overlay editors may help embed ergonomics and prop-driven APIs, but they are weak foundations for Puppet Master's deeper diff/workbench ambitions. Treat resize/SSR/bundler/worker/styling edge cases as architecture risk, not late polish.
- Early IDE and editor-engine findings are retained as File Manager/editor lineage, not MCP canon. AI-first IDE patterns validate planning `/execution/review` across editor, terminal, browser, docs, and integrations; editor-engine embeddability and `/customization` are useful only when PM also owns `/layout`, `/diff`, `/merge`, `/runtime`, and `/container` integration boundaries. A marker-based split comparison is not enough for PM's diff/merge goals, and fragile worker `/path/SSR/shadow-DOM` integration remains a failure mode to design against.
- `bench-07`: Lightweight collaborative editing is useful only when revision/reconnect recovery is first-class and the design guards against ephemeral persistence, Unicode/IME desync, and mobile density constraints.
- `bench-11`: first-class test/diff/task widgets must live beside the editor on the native desktop stack. JSON/timer-based hot-exit restore, deep editor affordances, and crash/backup/setup-friction risk are part of the same editor recovery and toolchain design, not follow-up polish.
- `bench-23`, `bench-25`, `bench-27`, and `bench-30`, alongside prior browser/editor-wrapper results, are implementation-reference anchors for operational local seams rather than surface-level editing alone. Preserve atomic save, watcher-driven external-change handling, persistent search/replace/location histories, explicit command registry / palette routing, renderer-independent text cores including piece-table style editing, terminal/build/run routing separated from editing state, and per-language workspace heuristics or synthetic-workspace creation for standalone files.
- The PM-positive implementation pattern is a reusable Rust text core separated from rendering/UI technology, with capability modules around the text core for LSP, build/run, preview, and shell integration instead of baking those services into the buffer model.
- File watching, atomic save, reload/conflict signaling, and explicit histories for search, replace, locations, and recent targets are first-class editor/File Manager services, not afterthoughts derived from transient UI state.
- The recurring cluster ideas to keep are local-first speed with an explicit remote/offline model, incremental/lazy file discovery and background work, first-class preview/manage operations in the file manager, durable session/hot-exit recovery, and native diff/test/task widgets integrated with editing rather than bolted on.
- The recurring failure modes to design against are crash-prone lifecycle/save edges, thin-wrapper resize/worker/SSR fragility, plugin/integration compatibility drag, ephemeral collaboration state and weak recovery, and IME/Unicode plus large-input correctness debt.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/Plugins_System.md, ContractName:Plans/Document_Packaging_Policy.md, ContractName:Plans/storage-plan.md

### Editor archetype constraints

File Manager/editor implementation also carries midpoint archetype evidence from lightweight native editors, thin wrappers / embeddable editor engines, collaborative / online editors, and terminal-native/modal editors.

External benchmark findings remain grouped by archetype, not just by target: `AI-native workbench/IDE`, `full traditional IDE/workbench`, `embedded editor engine/wrapper`, `collaborative/online editor`, and `terminal-native editor`. These archetypes preserve discovery lineage without turning benchmark labels into product names.

- Lightweight native editors validate virtualized file-tree and background-scan direction, but their recurring pain points are plugin compatibility lag, regex-heavy UI blocking, memory growth, rendering/platform bugs, and incomplete split/history/navigation surfaces.
- Thin wrappers / embeddable editor engines are strongest at host/editor separation, small integration footprint, direct access to underlying editor instances, and easy framework embedding. Puppet Master must still treat resize/container fragility, whole-buffer rehighlighting, global shims, worker/path/SSR/shadow-DOM issues, accessibility limitations, weak diff/merge support, and host apps needing deep editor-specific knowledge as architectural risks.
- Collaborative / online editors are strongest at room/share-link and share-by-link onboarding, cursor/presence awareness, simple split source+preview flows, `/preview/output` simplicity, and fast collaborative mental models. Puppet Master must not inherit ephemeral or memory-backed state, weak durable storage, reconnect/forced-refresh flows, limited multi-buffer/workspace models, no synced scrolling, `/sanitization` shortcuts, or backend/API dependency risk as hidden defaults.
- Terminal-native/modal editors are strongest at command discoverability, small-footprint responsiveness, async/lazy file loading, safe save/reload handling, and cache-conscious text storage. Those strengths can inform editor command design without making the broader File Manager/editor surface terminal-owned.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/Plugins_System.md, ContractName:Plans/storage-plan.md

### Editor adapter implementation-reference constraints

The early implementation-reference cluster keeps source-lineage anchors `bench-06`, `bench-07`, `bench-08`, `bench-12`, `bench-16`, `bench-18`, and `bench-26` for editor integration constraints. Those references are useful patterns, not full workbench references: many compelling demos are thin editor wrappers, browser-first shared-document apps, or single-file/browser-runner shells.

- Keep the editor adapter thin and let the host/workspace own file/project/runtime identity. The editor surface renders and edits; it does not own workspace truth, execution transport, or project identity.
- Preserve selection/caret explicitly when re-highlighting or applying controlled external value updates.
- Avoid feedback loops by using silent/guarded update paths when host state is mirrored back into the live editor.
- Keep split-pane/editor-instance undo ownership explicit instead of accidentally shared across panes or wrapper instances.
- Unicode-aware OT/revision transforms, cursor rebasing, and snapshot persistence are reusable Rust-side patterns for collaborative or remote-edit seams.
- Deterministic extension/file-name based language fallback is a degraded path only; it is not a substitute for real detection/indexing/LSP.
- Separate execution transport from editor state even when a browser-first or /browser-runner reference proves useful elsewhere.

ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md

### Definitions

- **Buffer:** In-memory representation of a file's content; one per file path. Edits apply to the buffer until Save.
- **Tab:** UI handle for an open buffer; one tab per path per editor group (no duplicate tabs for same path in one group). Amended 2026-10-09 (DL-180): a path is at most one editor tab in the whole workspace, and opening it again reveals that tab where it is (`Plans/FinalGUISpec.md#F3-635`, `Plans/FinalGUISpec.md#F3-634`).
- **Editor group:** One pane in a split editor layout; has its own tab list and active tab; shares the global buffer model. Amended 2026-10-09 (DL-180): an editor group is now a home panel holding editor tabs among other kinds (`Plans/FinalGUISpec.md#F3-630`, `Plans/FinalGUISpec.md#F3-639`).
- **Dirty:** Buffer state when in-memory content differs from last-saved content; UI shows unsaved indicator.
- **Preset:** Language/framework configuration (e.g. Rust, Python) that defines run/debug configs and tools (§11).
- **redb:** Durable key-value store for settings, sessions, project state, and editor state (see rewrite-tie-in-memo).
- **seglog:** Canonical append-only event ledger; optional editor lifecycle events for analytics (see project storage design).
- **FileSafe:** Patch/apply/verify pipeline and guards for agent edits; see Plans/FileSafe.md.

### Buffer transaction model

The editor buffer transaction model is explicit: user edits, preview edits, agent writes, FileSafe/LSP edits, restore/revert actions, and recovery replay all enter the shared buffer through typed transaction sources before dirty state, undo grouping, and save authority are updated.

- User edits and preview edits create ordinary buffer-local undo groups and dirty state unless the target is read-only, write-locked, or owned by an active recovery replay.
- Agent writes and FileSafe/LSP edits use FileSafe-backed mutation paths and must record whether they replace, patch, format, rename, or apply a code action. They do not silently merge into the user's current undo group.
- Restore/revert actions and recovery replay are explicit transaction sources with confirmation or recovery context; they may refresh the buffer from durable state, clear or replace dirty state only after the owner confirms the applied version, and must explain what happened to undo history.
- Save authority remains single-owner per file path: one shared buffer, one dirty flag, one last-saved version, and one authoritative save/retry path across split panes, preview surfaces, LSP apply-edit, and agent mutation flows.
- Text mutation sources include user typing and `/paste/delete`, preview-generated bounded source patches, FileSafe/LSP apply-edit paths, backend-owned restore or `/revert/history` refreshes, on-disk-change resolution, and agent write-stream updates for generated files. They all route through the shared buffer authority and may not create independent restore points, alternate dirty branches, bypass save/retry authority, or weaken required recover-unsaved handling on `/quit` and `/later`; legacy `unsaved-content` wording maps to that recovery contract.
- Layered change history is not one generic recovery bucket. Buffer-local history owns ordinary per-buffer `/undo` and `/redo`; user-visible restore history owns `Restore to… / History`, rollback, and `revert-last-agent-edit` through a user-confirmed backend-owned restore flow; git/source-control history owns `/revert/discard/stash`, `/history/graph`, staged, `/unstaged/conflicted`, and worktree compare/revert/discard semantics; runtime safe points remain `/internal` `/blocked` recovery anchors and are not restore points.
- Preview-generated, preview-originated, and preview-applied source patches plus single-file FileSafe/LSP `/apply-edit/conflict` operations may enter buffer-history as one coherent single-buffer undo group only when they mutate the open source-buffer in place. Multi-file apply-edit, rename, hunk-level patch-apply, repo/worktree restore, and conflict-resolution flows route through the broader `/diff`, `/review/FileSafe`, or source-control transaction model and MUST NOT masquerade as ordinary editor undo.
- Single-file assistant mutation batches produce one logical undo group for that file; multi-file assistant mutation batches produce one thread/run receipt and one undo group per affected file buffer while preserving multi-group shared-buffer semantics. Editor Ctrl+Z never becomes cross-file global undo. Hunk-level stage, unstage, discard, and `/stages` changes are git mutations; conflict-resolution buttons such as `accept ours`, `accept theirs`, and `accept both` are structured edits to the result buffer until final resolve/stage, after which the stage is source-control history.
- FileManager treats the editor as a shared-buffer, source-canonical workspace: file tree opens and `/targets` buffers, preview surfaces derive from buffers and return bounded patches, and diff/review surfaces compare or mutate buffers without becoming separate authorities. Remote `/SSH` changes the authority `/source-of-truth` and capability model, not the conceptual buffer contract.
- The editor adapter must treat accessibility, IME, selection, caret, clipboard, cursor drift, paste behavior, `/editor-wrapper` limitations, and input correctness as acceptance-criteria-level behavior. Requested-vs-effective modes include normal editable, truncated read-only with load-full, blocked too-large, binary read-only, decode-failed read-only, disk read-only, and visible `/degraded` reasons.

ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md

---

## Table of Contents

1. [File Manager panel](#1-file-manager-panel)
    - [1.1 Drag and drop (external ↔ File Manager)](#11-drag-and-drop-external--file-manager)
2. [In-app IDE-style editor (MVP)](#2-in-app-ide-style-editor-mvp)
3. [@ mention in chat](#3-mention-in-chat)
4. [Integration: File Manager, editor, and chat](#4-integration-file-manager-editor-and-chat)
    - [4.1 Open-file contract](#41-open-file-contract)
5. [Click-to-open from chat](#5-click-to-open-from-chat)
6. [Out of scope](#6-out-of-scope)
7. [Edge cases](#7-edge-cases)
8. [Image viewer and HTML preview](#8-image-viewer-and-html-preview)
9. [Tabs: Editor, Terminal, Browser](#9-tabs-editor-terminal-browser)
10. [Editor navigation and semantic affordances](#10-editor-navigation-and-semantic-affordances)
    - [10.1 Breadcrumbs and outline](#101-breadcrumbs-and-outline)
    - [10.2 Go to symbol and semantic navigation](#102-go-to-symbol-and-semantic-navigation)
    - [10.3 Diagnostics, gutter markers, and change markers](#103-diagnostics-gutter-markers-and-change-markers)
    - [10.4 Definition, references, hover, and code actions](#104-definition-references-hover-and-code-actions)
11. [File tree actions, local filter, and chat handoff](#11-file-tree-actions-local-filter-and-chat-handoff)
    - [11.1 Canonical tree action catalog](#111-canonical-tree-action-catalog)
    - [11.2 Clipboard, drag/drop, and transfer engine](#112-clipboard-dragdrop-and-transfer-engine)
    - [11.3 Local tree filter, selection, and current-file reveal](#113-local-tree-filter-selection-and-current-file-reveal)
    - [11.4 Open With and Save Local Copy](#114-open-with-and-save-local-copy)
12. [Source Control handoff, compare, and review](#12-source-control-handoff-compare-and-review)
    - [12.1 File-tree Source Control strip and diff entrypoints](#121-file-tree-source-control-strip-and-diff-entrypoints)
    - [12.2 Compare-target defaults](#122-compare-target-defaults)
    - [12.3 Hunk actions, conflict review, and diff-local search](#123-hunk-actions-conflict-review-and-diff-local-search)
    - [12.4 Change-marker ownership and revert boundaries](#124-change-marker-ownership-and-revert-boundaries)
13. [Git Status Integration](#13-git-status-integration)
14. [Markdown, Mermaid, HTML, SVG, and Image Rendering](#14-markdown-mermaid-html-svg-and-image-rendering-rewrite-addendum----2026-03-07)

## 1. File Manager panel

**Done when:** the tree lists files beneath the exact bound Project root or explicit app Computer/chat/granted directory; selecting a file uses §4.1/F-090; virtualized 10k+ rows remain usable; expansion restores by exact place/root/workspace identity. Open failed, directory read failure/Retry, empty root and inaccessible subfolders remain explicit. An inaccessible subfolder is not enumerated. Project expansion keeps `file_manager/expanded/{project_id}`; app expansion requires a separate versioned key from the storage owner with actual Server/root/workspace identity. Hide ignored stays default off (ignored dimmed), and row cap remains 10_000 with the existing setting/Show more behavior. Without an admitted app directory show a picker/empty state; never enumerate home or another Project implicitly.

Day-to-day tree interaction is implementation-ready and carries implementation-readiness detail: header search is an active repo/worktree tree filter, not universal search, full-text search, or a mixed-root result surface. Matching includes name-only and repo-relative path matches; ignored files remain dimmed by default or absent when Hide ignored is enabled. Floating-window File Manager behavior uses the same filter, `/worktree-aware` repo_id/worktree_id context, and Source Control strip (`Open in Source Control`, `Open diff`, `Open compare`) as the docked panel.

Worktree-variant opens are identity-rich rather than path-only. The default GUI action for the same `repo_relative_path` across worktrees is side-by-side compare with `project_id`, `repo_id`, `repo_relative_path`, `left_worktree_id`, `right_worktree_id`, and optional revision selectors; this is the same-file-across-worktrees rule for compare/open identity. A `/chip` may switch variants only inside a dedicated compare or multi-variant inspection surface, not as the primary ordinary editor-tab model. The editor `/header/status/breadcrumb` area shows `current worktree` plus `other variants available`, and `/recent/changed-file`, chat activity cards, search results, and review links must open the correct worktree variant rather than whichever tab is active. Normal editor tabs are path-backed and file-watch-backed to one concrete file identity; PM must not implement a content-swapping tab that hides dirty state, undo history, save target, file-watch identity, or chat/diff routing.

Mixed-worktree search/recent/changed-file lists show row-level and `/file-level` worktree-context badges or `/banners` when results from multiple worktrees or a mixed-root set appear together. Ordinary File Manager trees scoped to one active single-worktree root do not need duplicate per-row worktree icons. The design bias is explicit: edit one concrete variant, compare across variants explicitly, switch variants deliberately, expose `Open other worktree version`, `Compare with worktree...`, and optional `/dropdown` selection only as explicit compare/open actions, and never hide worktree context behind a generic tab that silently changes identity. Source Control owns the stronger `/switch/manage/conflict` worktree UI.

ContractRef: Plans/Decision_Policy.md, Plans/storage-plan.md §2.3, Plans/Tools.md §2.5

- **Placement:** Docked File Manager is the Activity Bar side-panel occupant in the single right-hand shell slot by default, with the same detachable/pop-out behavior as Chat and re-docking back to that slot. Per FinalGUISpec §4.1, Composergui5 §5, and feature-list layout: header ("FILES"), refresh, pop-out; search; virtualized file tree; optional Git status strip.
- **Virtualized file tree:** Only visible nodes are rendered; scroll position determines which slice of the tree is shown. Total height uses an estimated row height (AutoDecision: `row_height_px = 24`) so the scrollbar is correct. Supports deep trees; **very large directories** (e.g. node_modules): virtualize by row, apply a row cap per directory (AutoDecision: 10_000 entries; key `file_manager/row_cap_per_directory`) with "Show more" or type-ahead to narrow; AutoDecision: no explicit depth limit (children are loaded lazily on expand).
- **Behavior:** Lists files beneath the exact Project or admitted app working root, with current permission exclusions. **Selecting a file opens it in the in-app IDE-style editor** (§2). File Manager and editor share the same explicit place/Computer/root context. Amended 2026-10-09 (DL-180): the file opens as an editor tab in the home panels by F-090: a single click opens the panel's preview tab, a double click or Enter keeps it, Alt+click opens a new panel, and a file already open anywhere is revealed where it is.
- **.gitignore / exclude:** File tree respects `.gitignore` (and optionally a project exclude list) as the File Manager's gitignore-aware traversal contract. Ignored files/folders are **dimmed** by default. Optional user setting **"Hide ignored"** hides them entirely (toggle in header or Settings).
- **Context menu:** Summary-only entrypoint for the canonical file-tree action catalog in §11.1 and §11.4. Core actions include create/rename/delete/path copy, workspace-node clipboard actions, Add to Assistant Chat, Open in Terminal, Open With, and Save Local Copy. Aligns with selectable labels and context menus (AGENTS.md).
- **Drag and drop (external ↔ File Manager):** User can **drop** files/folders from the desktop (or another app) **onto** a folder or admitted working root in the tree; an app drop creates/uses the chat folder under the same FileSafe/Permissions rules (items are copied into that folder), and **drag** files/folders **out** of the tree onto the desktop or another app (copied to drop target). Copy is default; optional modifier for move. Full specification: **§1.1**.
- **Expand/collapse persistence:** Which folders are expanded is persisted per project (e.g. in redb under project key); restore on reopen.
- **Keyboard:** Arrow keys navigate the tree; Enter opens the selected file (or expands/collapses folders). Type-ahead (or search) narrows to matching nodes. Keyboard-only use must be supported for accessibility.
- **Current file ("you are here"):** When the editor has focus, optionally highlight and scroll the File Manager tree to the current file so the two surfaces stay visually connected.
- The selection-model keeps one active row while allowing additive/range multi-select for drag-out, delete, and path-copy. Open actions are `/open-on-click` and open-on-enter against the active row, not bulk-open of every selected file. `New file`, `New folder`, and `Rename` require a single concrete target context; `Delete` may operate on multi-select with recursive confirmation; `Copy full path` copies one absolute path for single-select or a newline-delimited list for multi-select. Create/rename rejects empty names, `.` / `..`, separators, and platform-reserved names before mutation; `/reveal` plus current-file `/highlight` is required when the file exists in-tree, and the GUI must disclose when filters or ignored settings hide it.
- **Detach/snap:** Same detach and snap behavior as Chat panel; user can dock left or right. Amended 2026-10-09 (DL-180): the chat no longer detaches, snaps or docks (it moves only by Pop out, `Plans/FinalGUISpec.md#F3-637`), so this bullet no longer borrows the chat's behaviour; the File Manager is the left rail's Files side panel, placed and sized by the rail canon (`Plans/FinalGUISpec.md#F3-618`). **Discoverability:** Provide a visible affordance (e.g. drag handle or "Pop out" in header) and optional first-time tooltip so users learn that the panel can be detached.

### 1.1 Drag and drop (external ↔ File Manager)

**Done when:** Drop onto folder copies files and tree refreshes; drag out provides URIs; copy/move modifier documented; name conflict dialog or setting works; progress shown for large drops; security checks reject paths outside project.

ContractRef: Plans/Tools.md §2.5, Plans/FileSafe.md

Users can move files between the project and the rest of the system by dragging: **drop onto** the File Manager tree (from desktop or another app) and **drag out of** the tree (to desktop or another app). This section specifies behavior, how we implement it, gaps, potential problems, and enhancements.

#### 1.1.1 Behavior summary

- **Drop onto File Manager:** Drag one or more files or folders from the **desktop**, **file picker**, or **another application** and drop them onto a **folder row** or the **project root** in the File Manager tree. The dropped items are **copied** into that folder (the drop target). The tree refreshes (or invalidates) so the new items appear; if the target folder was collapsed, optionally expand it and scroll to show the new items.
- **Drag out of File Manager:** Drag one or more files or folders from the File Manager tree and drop them onto the **desktop**, a **folder in the OS**, or **another application** (e.g. email client, file picker). The items are **copied** to the drop target. The source files in the project are unchanged unless the user explicitly used a "move" modifier (see below).
- **Copy vs move:** **Default is copy** for both directions (safe, no accidental removal). AutoDecision: **Shift** modifier triggers **move** (copy then delete source on success) for both directions. If move fails after copy (e.g. target OK but source delete failed), leave both in place and show an error; do not leave a half-moved state.
- **Valid drop targets (drop onto tree):** Only **folder** nodes and the **project root** row accept drops. Dropping onto a **file** row does nothing (or is ignored). The drop target is the **folder** that contains the row the user dropped on; if the user drops on the project root row, the target is the project root directory.
- **Multi-selection:** User can drag multiple selected items (if the tree supports multi-select). All selected items are copied/moved to the single drop target. AutoDecision: operation order is lexicographic by normalized source path; name conflicts are handled per item (see below).

#### 1.1.2 How we're going to do it

**Platform drag-and-drop APIs:** Use the host platform's D&D mechanism so the OS handles cross-app drag (e.g. desktop ↔ app).

- **Windows:** Implement `IDropTarget` (or the UI framework's drop target) on the tree control; accept `CF_HDROP` for file drops. For **drag out**, use `DoDragDrop` with `CF_HDROP` and provide the project file paths (or a shell data object with file paths). Slint / winit may expose higher-level APIs; use those if available so we don't hand-roll COM.
- **macOS:** Use `NSView` / `NSDraggingDestination` for drop; `NSDraggingSource` for drag out. Pasteboard type `NSPasteboardTypeFileURL` (or `NSFilenamesPboardType`). Provide file URLs for the project paths when dragging out.
- **Linux:** Use Xdnd (X11) or the Wayland drag-and-drop protocol. Accept `text/uri-list` for incoming drops (decode file:// URIs to paths). For drag out, offer `text/uri-list` with file:// URIs for the selected project paths.

If the UI stack (e.g. Slint) provides a **unified drag-drop API** that abstracts these, use it and document which formats we register (file list / URI list). Fallback: if the framework only supports in-app D&D, we can still implement **drop onto tree** by accepting the platform's file-drop format when the drag originates outside the app; **drag out** may require framework or OS support for exporting file URIs.

**Resolving the drop target:** On drop, we have (a) the **drop location** (e.g. row index or node id under the tree) and (b) the **project root path**. Map the drop location to a **target directory path**: if the row is the project root, target = project root path; if the row is a folder, target = that folder's full path (we must store or compute full path for each tree node). **Normalize** the target path (e.g. canonicalize) and **validate** that it is under the project root (see Security below). If validation fails, reject the drop and show a brief message (e.g. "Invalid drop target").

**Copy implementation:** For **drop onto tree:** For each source path from the OS D&D payload, copy the file or directory (recursively) into the target directory. Single-file drops without conflicts may execute immediately; multi-file and directory drops should run a short preflight first so conflicts and invalid targets are discovered before copying begins. Use a single **copy** operation (e.g. Rust `std::fs` or a crate that preserves permissions/timestamps if required). For **drag out:** The OS or target app performs the copy when it receives the file list/URIs; we only provide the paths. For **move:** After a successful copy, delete the source; if delete fails, report the error and do not remove the source.

**Name conflicts:** When the target directory already contains a file or folder with the same name:

1. **Option A (default):** Show a **dialog** per conflict (or one dialog with a list): "File already exists: {name}. **Overwrite** / **Keep both** (rename to e.g. name (1)) / **Cancel**." If "Keep both," generate a unique name (e.g. append (1), (2) until free). If "Cancel," AutoDecision: abort the whole drop before copying any items (preflight conflicts).
2. **Option B (setting):** Add a **Settings → File Manager** option: "When dropping, if name exists" → **Always ask** | **Always overwrite** | **Always keep both (rename)**. "Always ask" uses the dialog above; the other two avoid the dialog for batch drops.

**Progress and feedback:** For **large** drops (e.g. many files or one large folder), show a **progress indicator** (e.g. "Copying 3 of 50..." or a progress bar) so the UI doesn't appear frozen. Run the copy on a **background task** (e.g. tokio spawn or a thread); do not block the UI thread. On completion: **toast** "Copied N items to {folder}" or "Dropped N items into project." On **error**: toast or dialog with the error (e.g. "Permission denied for ...") and optionally "Retry" / "Skip" for multi-item.

**Visual feedback:** During drag-over-tree: **highlight** the drop target row (e.g. background color or border) so the user knows where the drop will go. Use a **cursor** or **drag image** that indicates copy vs move when the modifier is held (e.g. plus icon for copy, arrow for move) if the platform supports it.

#### 1.1.3 Gaps and how we address them

| Gap | Addressed how |
|-----|----------------|
| **Drop target when tree is scrolled** | The drop target is the **row under the cursor** at drop time, not the "selected" row. Tree must hit-test the cursor to the correct row (folder or root) when the drop occurs. |
| **Symlinks** | When **copying in**, AutoDecision: copy the symlink as a symlink (do not resolve). When **copying out**, the OS typically resolves; we provide the path. When **moving out**, deleting the source removes the symlink, not the target. |
| **Read-only or locked files** | If copy or delete (move) fails because the file is read-only or locked, show the error and do not overwrite. Optionally offer "Try again" or "Skip." |
| **Very long path** | If the resulting path exceeds OS limits (e.g. 260 chars on Windows), fail with a clear message ("Path too long") and suggest moving the project or shortening names. |
| **Drag from within the same project** | Default to **copy within project** so external drag/drop and in-project drag/drop share the same conflict model. Holding **Shift** switches the operation to **move within project** (copy then delete source). Same rules as external drop; no special case unless we add "reorder" semantics later. |
| **Accessibility** | Keyboard alternative: e.g. "Paste from clipboard" (paste files from clipboard into selected folder) and "Copy path to clipboard" (so user can paste elsewhere). Screen reader: announce "Drop target: {folder path}" when hovering over a valid target. |

#### 1.1.4 Potential problems and solutions

| Problem | Solution |
|---------|----------|
| **Security: dropping outside project** | When **dropping onto** the tree, resolve the drop target to an **absolute path** and check that it is **under the project root** (e.g. `target.starts_with(project_root)` with normalized paths). If not (e.g. path traversal), **reject** the drop and do not write anywhere. Never write to paths outside the project for this feature. | For app drops the corresponding boundary is the explicitly admitted Computer/chat/granted root; no read-only foreign Project reference becomes a writable drop target.
| **Security: drag out exposes sensitive paths** | When **dragging out**, we only expose **paths under the current project**. The user is explicitly moving project files; no other app state (e.g. config, tokens) is included in the D&D payload. |
| **Large drop blocks UI** | Run copy (and optional move) in a **background task**; show progress and allow cancel. Do not block the main thread or the tree UI. |
| **Partial failure (multi-item drop)** | If one of N items fails (e.g. permission denied), **continue** with the rest; at the end show a summary: "Copied N-1 items. Failed: {path} -- {reason}." Optionally "Retry failed" to retry only the failed items. |
| **Tree refresh after drop** | After a successful drop, **refresh** the target folder in the tree (e.g. re-read directory or invalidate cache) so the new items appear. If the tree uses a watcher (`File watcher and LRU eviction`; the old `§10.7` pointer never existed), the watcher may already fire; otherwise trigger an explicit refresh for the target path. |
| **Floating/detached File Manager** | When the File Manager is in a **floating** window, D&D must still work: the floating window receives drag/drop events. Use the same drop-target and copy logic; ensure the window has a window handle that participates in the OS D&D. |
| **Drop onto expanded-but-empty folder** | An empty folder is still a valid drop target; copy creates the first file(s) there. No special case. |

#### 1.1.5 Enhancements

- **Drag to reorder within tree:** Allow dragging a file/folder to a different folder in the **same** tree to move it (reorder). Same security (target must be under project root); implement as move within project. Optional for MVP. For app drops the corresponding boundary is the explicitly admitted Computer/chat/granted root; no read-only foreign Project reference becomes a writable drop target.
- **"Move" as default on same filesystem:** When source and target are on the same volume, some UIs default to move (faster). We keep **copy** as default for safety; the modifier for move remains optional.
- **Undo:** After a drop (copy or move), optionally offer "Undo" in the toast so the user can revert (e.g. delete the copied files or move back). Requires tracking the last drop operation; optional for MVP.
- **Settings:** Expose "Default action for drop: Copy / Move" and "When name exists: Ask / Overwrite / Keep both (rename)" in Settings → File Manager so power users can avoid dialogs.

---

## 2. In-app IDE-style editor (MVP)

The app includes an **IDE-style editor** so users can open, view, and edit project files without leaving the app. The editor is the **target for all "open file" actions** from the File Manager and from chat (files touched, activity "Read:" / "Edited:", code blocks).

**Done when:** (1) Open file from §4.1 adds/switches tab and optional line/range; (2) Save writes buffer and clears dirty; (3) Dirty + read-only states visible; (4) Large file threshold and hard cap enforced; (5) Transient UI states (Loading, File not found, etc.) shown consistently. **Open failure:** If load fails (permission, not found, decode error), show placeholder/tab with state message and "Retry" or "Close"; do not open empty tab without message. **Edge cases:** **Empty file (0 bytes):** Open as empty buffer; editable; save writes empty file. **Path:** Store path in canonical form so same file never has two buffers. **Requires** §4.1 open-file contract first; §2.4 split groups depend on §2.5 buffer model. **Scroll/cursor value shape:** e.g. `{ line, column, scroll_y }`; document in storage-plan or §2.9. **Settings:** Go to line highlight duration: Settings → Editor; default 5 s; key e.g. `editor/highlight_duration_ms`.

### 2.1 Placement and layout

Superseded 2026-10-09 (DL-180): the editor is now the editor tab kind in any panel of the home centre
(`Plans/FinalGUISpec.md#F3-635`, `Plans/FinalGUISpec.md#F3-639`). The File Editor strip, its collapse, dragging the editor out into its own
window and back, and the one-floating-editor policy below are lineage; where a file opens is F-090 and
`Plans/FinalGUISpec.md#F3-634`, tabs and their close and reorder are the panel tab strip's (`Plans/FinalGUISpec.md#F3-631`), and their
persistence is the v2 Home layout record's (`Plans/storage-plan.md#SP-330`). The editing, saving and display rules of
2.2 and 2.3 are unchanged.

- **Location:** File Editor strip (center-left between File Manager and Dashboard), per Composergui5 §8 and feature-list layout. When the File Manager or Chat panel is the focus, "open file" actions open or focus the editor and show the file there. The strip is **collapsible** (per feature-list); when collapsed and the user triggers "open file" from chat or File Manager, the editor **focuses and expands** so the file is visible. **Collapsed state** is persisted **per-project** (in redb); restore on reopen and when snapping the editor back.
- **Drag out / drag back:** The user can **drag the editor** (or an editor group) **out** of the main application into **its own window**, and **drag it back in** to re-dock. Same detach/snap pattern as File Manager and Chat: undock by drag or "Pop out" action; floating editor window shows the same tabs and content; snap zones (e.g. near main window edge) with visual cue when dragging back; close floating window to re-dock (collapsed or last dock position). Buffers and tabs stay in sync whether the editor is docked or floating. **Floating editor policy (MVP):** Exactly **one** floating editor window is supported; AutoDecision: when the user drags out again, re-dock the existing floating editor window and float the newly dragged group. **Discoverability:** Provide affordance (e.g. drag handle or "Pop out") and optional first-time tooltip so users learn that the editor can be detached.
- **Tabs:** Multiple open files are shown as **tabs** (or equivalent list). User can switch between open files, close a tab (with unsaved prompt if dirty), and reorder tabs if the design supports it (keyboard-accessible move tab left/right when reorder is supported). Persist open tab list per project so reopening the app restores the same set of open files (§2.9).

### 2.2 Editing and saving

- **Editable content:** Opened files are editable (not read-only preview). User edits update one shared authoritative buffer per file path.
- **Save:** Save writes the current buffer to the file path. On success, dirty state clears and the user sees explicit success feedback. On failure (disk full, permission denied, path deleted, read-only file, disconnected remote destination), the buffer stays dirty, last-saved state does not advance, and the user gets visible recovery actions such as `Retry` and optional `Save As`.
- **Unsaved indicator:** Each tab shows unsaved state, and at least one other stable shell location must also surface that state so it remains visible when the tab strip is crowded.
- Editor tab `/chrome` and secondary state-feedback surfaces show dirty, conflicted, read-only `/degraded`, change-marker, write-lock, stale-disk, changed-on-disk, transient `/save/reload` failure, and recovery attention as orthogonal facts rather than a `/vague` flat status. Save is explicit unless the person chose an automatic save (F-163), save failure leaves dirty state intact with retry, `save-as`, and reason, and backend-owned `/recovery/history` refreshes buffers through events such as `BufferReverted` / `BufferReverted(path)`. OpenFile callers from `/chat/file-tree/quick-open` converge on the same file-open path, and changed-on-disk prompts include a `Show diff` path.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/FileSafe.md, ContractName:Plans/FinalGUISpec.md

- **Revert:** `Revert` reloads from disk. `Revert last agent edit` is a chat-owned restore action that routes through `cmd.chat.revert`; the editor never fabricates the revert itself.
- **Revert last agent edit contract:** When `target_message_id` is omitted, the backend resolves it to the latest assistant turn in the active thread that produced persisted file mutations. This is a chat-owned turn-level restore action: if that turn touched multiple files, the revert applies to the whole turn across all affected files, while per-file restore remains in editor/history surfaces. After revert, the backend emits a refresh notification and the editor reloads the affected buffers.
- **Restore to… / History:** The editor and document pane fetch restore points from the backend store and invoke the same restore pipeline; neither surface stores or manufactures restore points independently.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Crosswalk.md, ContractName:Plans/FileSafe.md

- **Recover unsaved (required MVP):** Unsaved-buffer recovery is required for both local and remote-backed buffers.
- Recovery snapshots represent local unsaved buffer state only; they do not imply that a remote write succeeded.
- For recovered remote-backed buffers, the banner copy is: `Recovered local edits — remote destination not yet synchronized`.
- A recovered remote-backed buffer must reconnect or revalidate the destination before save/flush can claim success.
- Remote editing is MVP scope for FileManager buffers and save/recovery flows. Remote terminal and `/run-debug` execution are deferred or optional runtime-surface capabilities, so FileManager must not promise terminal/run-debug availability merely because a remote-backed file can be edited.
- `recover-unsaved` is required MVP behavior for local and remote-backed buffers. The recovered-remote state represents local unsaved buffer memory only; it never claims that remote save/flush succeeded until reconnect and destination revalidation pass.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/FinalGUISpec.md

### 2.2.1 Remote/offline cached-file wording

The File Manager/editor owns the cached-file-only offline editing affordance. The visible action label is `Work offline (cached files only)` whenever the user can open or keep editing only files that already have a validated local cache or snapshot. `Work offline (cached)` is a legacy shorthand that may appear only in migration aliases, telemetry lineage, or compatibility notes; live UI copy must not alternate between the two labels.

If no cached file snapshot exists, disable the offline action or show a no-cached-files state instead of implying a full-project offline mode. When remote connectivity returns, reconnect or revalidate before save/flush claims remote success.

Remote `/offline` and remote-degraded editor-state use explicit user-visible `/states`: host connected, `Remote host reconnecting`, `Remote host unavailable`, `Pending remote write`, and `Remote file is read-only`. While reconnecting, the editor preserves visible context and buffers but blocks operations that require confirmed remote round-trips unless they explicitly queue. When disconnected, remote file listings, `/searches/diffs`, git, shell, LSP, and file writes must show unavailable or pending write state instead of pretending-to-be-live behavior.

### 2.3 Display and navigation

- **Line numbers:** Show **line numbers** in the gutter (toggle optional). Enables "go to line" and correlation with chat diffs (e.g. "Edited: path (lines 12-45)").
- **Go to line / range:** When opening from chat with **line or range information**, the editor **opens the file and scrolls to that line or range** and **highlights the range** (read-only highlight). **Line/range format:** 1-based, inclusive; e.g. single line `12` or range `12-45`. Chat and editor use the same format (e.g. "lines 12-45" or L12-L45). Highlight stays until the user edits or moves the cursor; **optional fade** after a **configurable delay** (AutoDecision: default 5 s; Settings → Editor). Command or action "Go to line..." (e.g. Ctrl+G) for manual jump. If the requested line is beyond the file length, **clamp to the last line** (and optionally show a brief "Clamped to line N" hint).
- **Syntax highlighting:** **Basic syntax highlighting** by language (inferred from file extension or shebang). Extension → language map for common types (e.g. `.rs`, `.py`, `.md`, `.json`, `.toml`, `.html`, `.css`, `.js`); shebang in first line for scripts. Unknown extension or plain text: no highlighting. Palette respects app theme (Retro Light/Dark, Basic); token→color mapping is app-owned. **When LSP is available** for the file's language (§10 editor surface, with protocol behavior in Plans/LSPSupport.md §5 and §9; the old `§10.10` pointer never existed), **semantic highlighting** from the language server can augment or replace basic highlighting; basic highlighting remains the fallback when LSP is unavailable or for unsupported file types.

### 2.4 Split panes and editor groups

Amended 2026-10-09 (DL-180): editor groups are now home panels (`Plans/FinalGUISpec.md#F3-630`), and a path is one tab
in the whole workspace, so the same file is never open in two panels. A file from the File Manager or the chat goes to
the last-focused panel that holds documents (`Plans/FinalGUISpec.md#F3-634`), not to the focused group; "Open in other group" and "Open in
new group" become Open to the side and Open in new panel (F-090). The one shared buffer per path below still serves
the editor tab and every other surface that opens the path, such as the embedded document pane of 2.4.1.

**Split editor panes** are in scope for MVP. The user can split the editor area into **multiple editor groups** (e.g. side-by-side or top/bottom). **Tab bar model (MVP):** Each group has **its own tab list** and active tab; the **buffer model is shared** -- one buffer per file path across all groups. Opening a file from File Manager or chat targets the **active (focused) editor group** by default; optional "Open in" (e.g. right-click) can offer "Open in other group" or "Open in new group." **Single buffer, multiple views:** When the same path is open in more than one editor group, all views show the **same buffer** and **same dirty state**; any edit in one group updates the other views immediately. Cursor/scroll position is per-view; only one "active" tab per group.

### 2.4.1 Embedded document pane shared-buffer contract

- The embedded document pane (wizard/interview) uses the same file buffer and history model as File Editor.
- If File Editor and document pane open the same path at the same time:
  - both views read/write one shared in-memory buffer,
  - one dirty state is authoritative,
  - save in either surface persists the same underlying artifact.
- There is one source of truth for save history and restore points; document pane does not create a separate history branch.
- Restore actions launched from document pane (checkpoint restore or revert-to-checkpoint) must call the same open-file and buffer-refresh pipeline.
- The "Restore to…" / "History" action is available from both the File Editor and the embedded document pane. Both surfaces query the backend store for the restore-point list and invoke the same restore pipeline; neither surface stores or manages restore points independently.

**Write-in-progress lock (required to prevent dueling edits):**
- When a document is in DocumentPane status `writing…` (actively being written by a generation/revision worker), that path is considered **write-locked** for user edits across GUI surfaces:
  - Embedded document pane shows the doc as **read-only** with status `writing…`.
  - File Editor, if the same path is open, must prevent user edits (or immediately revert local edits) and show an inline banner: `Locked: agent is writing this document` (optionally with a pointer to run controls).
- Streaming updates from the agent still apply to the shared buffer so the user can watch content evolve.
- Once the doc leaves `writing…`, the lock is released and both surfaces return to normal edit/save behavior.

**Note:** This lock is an interaction rule only; it does not create a separate buffer or history branch. The shared-buffer invariant remains intact.

### 2.4.1A Embedded document annotations and chat handoff boundary

The Embedded Document Pane shares document identity and buffer state with File Editor, but annotation and chat-handoff state remain adjacent review state rather than extra file buffers.

Rules:
- Durable annotations anchor to canonical source text in the shared buffer, not to rendered DOM state.
- Creating or resolving annotations does not create a second buffer, a second dirty flag, or a separate undo/history branch for the file itself.
- `Send selection to chat` creates thread-scoped composer-prep state and does not mutate the file buffer.
- If a selection was made against stale rendered state, mutating annotation creation must fail explicitly rather than silently rebase to a different span.

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md

### 2.5 Data model and dirty state

- **Buffer model:** One buffer per file path; one tab per path per group (no duplicate tabs for same path in one group). The active tab is the current buffer. See §2.4 for same path in multiple groups. ContractRef: Plans/storage-plan.md §2.3, Plans/FileSafe.md
- **Dirty state:** A buffer is dirty when in-memory content differs from last-saved content (not necessarily on-disk). UI shows unsaved indicator per tab when dirty.
- **Revert (reload from disk):** Revert reloads current buffer from disk. If buffer is dirty, prompt "Discard unsaved changes and reload?" (Discard / Cancel). After reload, dirty state is cleared.
- **Revert last agent edit:** See §2.2 for the contract (backend reverts, sends refresh notification; editor reloads buffer). FileSafe: Plans/FileSafe.md.
- **File changed on disk:** When the file on disk has changed since the buffer was loaded or last saved, the editor prompts the user. **When to check:** On **Save** (before overwriting: prompt Reload / Overwrite / Cancel) and when the **editor pane or the file's tab gains focus** (app-global: when the user focuses any editor window or switches to that tab). Do not check on every keystroke. **Dirty + file changed on disk:** If the buffer is dirty and the file changed on disk, show **one combined prompt** (e.g. "File changed on disk. You have unsaved changes. Reload (discard yours) / Overwrite disk / Cancel") so the user gets a single decision; do not show two separate dialogs in sequence.

### 2.6 Text behavior, encoding, and file types

- **Undo/redo:** Per-buffer undo and redo; no cross-file undo. Standard shortcuts (e.g. Ctrl+Z / Ctrl+Shift+Z or Ctrl+Y).
- **Selection and clipboard:** Copy, Cut, Paste (keyboard and context menu). Paste uses system clipboard. Optionally normalize line endings on paste.
- **Word wrap:** Off by default for code; optional toggle.
- **Font:** Monospace; size and family follow app theme or editor font setting.
- **Encoding:** UTF-8 for editable text. If file cannot be decoded as UTF-8, open read-only with a clear message (e.g. "Cannot decode as UTF-8") and do not allow editing until the file is valid UTF-8 (e.g. user fixes externally and reverts).
- **Line endings:** Preserve on save (keep CRLF/LF/CR).
- **When content is written:** Only on explicit Save, or automatically when the person chose that in `code.editing.autosave`, which starts with Off (F-163).
- **Binary files:** Read-only with a clear reason: e.g. "Binary file -- cannot edit." Hex view out of scope for MVP.
- **Read-only files:** OS or Git read-only: show read-only indicator and **reason** (e.g. "Read-only on disk"); block Save; Save As allowed. **Read-only reason in UI:** Whenever a file is read-only, the UI must indicate **why**: e.g. "Binary file", "File too large", "Read-only on disk", "Cannot decode as UTF-8" (§2.7), so users are not confused.

### 2.7 Large files


- **Strategy (MVP):** Use **truncated view + "Load full file"** for files above the threshold. Open read-only with a truncated view (e.g. first N lines) and a "Load full file" control; if the user loads full, allow editing subject to the hard cap. Do not implement read-only virtualized editing in MVP unless needed.
- **Default threshold:** **10 000 lines** (primary metric for editor UX). Files above this are not loaded into an editable buffer by default; show truncated read-only view and "Load full file."
- **Hard cap:** Never load more than **5 MB** into a single buffer. Above 5 MB, show "File too large to edit" and offer "View read-only (truncated)" or "Open in system editor." Configurable in Settings → Editor: **Large file threshold (lines)** (e.g. 5k-50k) and **Hard cap (MB)** (e.g. 2-10); persist in redb.

### 2.8 Keyboard shortcuts

Amended 2026-10-09 (DL-180): there is no floating editor window any more (F-017); the editor is the editor tab kind in a
home panel (`Plans/FinalGUISpec.md#F3-635`, `Plans/FinalGUISpec.md#F3-639`), and where an open-file action lands is F-090's and
`Plans/FinalGUISpec.md#F3-634`'s. Closing a tab and moving between tabs use the panel keyboard map of
`Plans/FinalGUISpec.md#F3-635`, which gives Ctrl+Tab and Ctrl+Shift+Tab to recent tabs; the next and previous tab keys
below are lineage. Save, Go to line and Save As stay editor keys while focus is in an editor tab (F-029).


- **Editor shortcuts (when focus in editor):** Save (Ctrl+S), Close tab (Ctrl+W, with unsaved prompt), Go to line (Ctrl+G), Next tab (Ctrl+Tab), Previous tab (Ctrl+Shift+Tab). Save As via menu or command palette.
- **Focus rule:** When focus is in the editor (docked or floating), these shortcuts are handled by the editor; when focus is elsewhere, app/chat shortcuts apply. **Floating editor:** Editor shortcuts apply when **any editor window has OS focus** (docked or floating). So Ctrl+S in the floating editor window saves the current buffer. Open-file actions target the editor surface; when the editor is floating, focus the floating window and open the file there (§4, §5).

### 2.9 Persistence (open tabs)

Amended 2026-10-09 (DL-180): open tab order, the active tab, pinned and preview state and the panel layout live in the
v2 Home layout record, the only Home layout authority (`Plans/storage-plan.md#SP-330`). The redb `tabs.{project_id}`
and `active_tab.{project_id}` keys below and the "editor layout (split groups, active group, collapse state of File
Editor strip)" entry are superseded by it. Scroll and cursor view state, session view state, recent files, lazy
load, the max-tabs and persisted-tab caps, the exit prompt and recover-unsaved stay as written here, and a tab they
name is the panel's editor tab (`Plans/FinalGUISpec.md#F3-635`) (F-030).

- **Stored per project:** Open tab list (ordered paths), active tab index, and **scroll/cursor position per tab** (default: **persist**). Key: `project_id`. Persisted in **redb** (SSOT: Plans/storage-plan.md §2.3). **Editor state schema (redb):** Store in redb `editor` namespace per SSOT: `tabs.{project_id}` → ordered list of paths; `active_tab.{project_id}` → index; `scroll_cursor.{project_id}.{path_hash}` → optional scroll/cursor; `max_tabs` (app-level); and session-scoped view state under `session.{project_id}.{session_id}` when session-scoped view is used (the old `§10.7` pointer never existed; session view state stays with this section and F-030, as the DL-180 amendment above says). Do not persist full buffer content; recovery/unsaved content is separate and lives in the payload store (SP-337), with only small metadata in redb (SP-340). Amended 2026-10-31 (DL-270).
- **Max tabs (GUI setting):** The app exposes a **Max editor tabs** (or **Max open tabs**) setting in the GUI (e.g. Settings → Editor). This caps how many tabs (buffers) are kept in memory; when exceeded, LRU eviction applies (`File watcher and LRU eviction`; the old `§10.7` pointer never existed). AutoDecision: default 25; user can increase or decrease. Stored with other app settings in redb.
- **Other editor-related state in redb:** Consider storing **editor layout** (split groups, active group, collapse state of File Editor strip) and **recent files** list (for quick open / @ mention) in the same redb schema (settings/sessions) so they persist per project and survive restart.
- **Restore order and lazy load:** On app start (or project open), restore the tab list and active tab index; **load only the active tab's buffer** immediately. Load other tab contents **on first switch** to that tab (lazy load). **Max persisted tab count:** **50**. Config: `editor.max_persisted_tabs`, default `50`, stored in redb. Drop oldest from persisted list if over cap.
- **Dirty buffers on exit:** On quit or project switch with unsaved changes, prompt Save / Discard / Cancel.
- **Recover unsaved (required):** On crash or quit-with-unsaved, offer restore from the recovery store. Amended 2026-10-31 (DL-270): recovery bodies, up to the 5 MB hard cap, go to the content-addressed payload store (SP-337); redb holds only small metadata, at most 16 KiB per value (SP-340). The recovery family has a disk budget shown in storage health (SP-340). "redb or temp" is retired. Restore UI must be available from both File Editor and embedded document pane.

**Transient UI states:** The editor and File Manager must show clear, consistent states and copy for: **Loading...** (file open in progress); **Decoding...** (when applicable); **Cannot decode as UTF-8** (§2.6); **File not found** / **Deleted** (§7); **Binary file** (§2.6); **File too large** (§2.7); **Indexing...** (when building symbol index); **Open failed** (e.g. permission denied -- with brief reason). Use these in tabs, placeholders, or status so tests and UI stay consistent.

**Accessibility:** Support keyboard-only use for File Manager tree (§1), editor tabs, and dialogs. Provide visible focus indicators, logical focus order, and screen reader-friendly labels/ARIA where the UI stack allows. Respect reduced-motion preferences for animations if applicable. Detailed a11y requirements may live in a dedicated accessibility doc; this plan requires that editor and File Manager are not mouse-only.

---

## 3. @ mention in chat
ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/assistant-chat-design.md

The `@` mention system is place-scoped and identity-preserving: exact Project files when bound, explicit chat/granted Computer roots in No project, or an expressly selected foreign reference through T-185 read authority.

Rules:
- invoking `@` opens the File Manager-owned picker rooted in that explicit place/Computer context; choosing a foreign Project file is read-only under its current grant and does not widen roots
- sources may include recent files, modified files, folder navigation, and symbol-aware results when LSP data exists
- the inserted mention preserves the canonical file identity/path needed by prompt assembly and click-to-open behavior
- mentions work in Assistant and Interview chat surfaces
- when the referenced file is already open, mention navigation resolves to the existing editor state instead of opening duplicate buffers unnecessarily
## 4. Integration: File Manager, editor, and chat

- File Manager, editor and chat share the exact application-or-Project place, Computer and working-root context; selected foreign source references retain their separate read-only identity.
- `@` uses the File Manager file list for the selected root; cross-Project results come only from the approved T-185 tools and preserve source/coverage rather than entering an ambient combined tree.
- Clicking a file path or code block in chat opens the file in the editor; see §5.

### 4.1 Open-file contract

FileManager is the canonical owner of the file-open and artifact-storage contract. When a file is opened (via GUI, CLI, or internal routing), the following rules apply:

1. **Identity-based routing**: If the file path includes a route_target scheme (e.g., `github://owner/repo/file.md`), the open request is resolved through the shared route/open semantics in Contracts_V0.md, not a raw filesystem read.
2. **Worktree/root binding:** Project files bind to the exact execution_unit_context worktree; app files bind to the recorded absolute Computer/root/file/version identity with null Project. Neither focus nor an absent worktree chooses a main root.
3. **Chat edit-card open target**: For chat `file-edit` cards, the path `to-open` resolves from `working_directory + relative_path`: the card displays the worktree-relative path, and the File Manager/editor opens the worktree's filesystem location as a real file on disk at the worktree path without a special rewrite layer.
4. **Artifact-by-identity**: Artifacts (outputs, logs, diffs) are stored by content hash and indexed by (concern_id, route_target, artifact_type, timestamp); raw paths are deprecated.
5. **Open-file visibility**: The open-file list visible in the GUI is filtered by the active execution_role and the current approval_scope. Files opened in restricted approval scopes are not shown to unprivileged users.

### Route/open rules

<a id="fm-route-open-acceptance"></a>
#### Acceptance carry-through
- Let Contracts_V0 own canonical route_target and OpenSubject contracts
- Keep Crosswalk limited to primitive boundary ownership and FileManager OpenFile narrow and path-based
- Keep route_target small with subject_id or object_kind/object_id identity
- Limit subject_id families to doc:/artifact:, keep inspector_target secondary, and override only necessary destination/context state
- Keep `OpenFile { path, line?, range?, target_editor_panel_id?, target_editor_group_id?, target_group? }` as a file-system/editor realization only: `open-file`, `file-open`, `/navigation`, line `/range`, and the explicit compatibility alias `target_group` route workspace file paths, not every openable object. Amended 2026-10-09 (DL-180): `target_editor_panel_id`, `target_editor_group_id` and `target_group` no longer select a home panel; the placement fields of `Plans/Contracts_V0.md#CV-360` travel beside OpenFile on the open route (F-036, F-090).
- Use `OpenArtifact` for identity-native runtime-artifact opens: resolve `artifact_id` first, then follow envelope refs to `content_ref`, `linked_artifact_id`, `logical_artifact_id`, receipt-like refs, `attempt-level` evidence lineage, and Source Control, GitHub, Docker, or Kubernetes surfaces when relevant.
- Runtime artifact envelopes are attempt-native and bridge-aware: they carry `run_id`, `node_id`, `thread_id`, `attempt_id`, and `artifact_id`; `task_id` remains legacy `/compatibility` display metadata, not the primary execution anchor.
- Evidence artifacts such as `evidence`, `validation_test`, `failed_attempts`, and `before_after_snapshot` are attempt-native whenever produced by node worker or `/verifier/reviewer` flows.
- Route shell-state overrides only the necessary destination/context state; shell-state never replaces `subject_id`, `/object_id`, `object_kind`, or `object_kind/object_id` identity.
- Normalize legacy `/special-case` IDs into `subject_id` or `object_kind/object_id` before open/navigation handling.
- Tool/runtime artifact linkage is direct: `/tool` traces link to artifact refs, artifacts link back to originating `/attempt` and tool refs, and receipts preserve run/attempt plus cross-surface refs.
- FileManager route/open handling keeps ref families distinct instead of collapsing them under one loose link idea: inspection `/detail` refs, report `/evidence` refs, provenance `/source` refs, receipt `/external-operation` refs, and navigation `/deep-link` refs remain separate inputs to `OpenSubject`, `OpenArtifact`, or workspace-file realization.
- Node-first routing and attempt-native runtime identity flow through Usage and Evidence by carrying `run_id`, `node_id`, `thread_id`, `attempt_id`, `artifact_id`, and `route_target`/`subject_id` together; FileManager consumes those keys for evidence/artifact opens without requiring tier-first compatibility translation.
- FileManager's `runtime-identity` open path aligns `/artifact` and evidence keys with attempt-native records: `evidence`, `validation_test`, `failed_attempts`, `before_after_snapshot`, `content_ref`, `linked_artifact_id`, `logical_artifact_id`, and receipt-like refs resolve by artifact identity before path realization.

### Error recovery in file/artifact access

If a file path is broken or a route_target is unreachable:
- Log a visibility deferral (do not fail the entire run).
- Emit a navigable error in the concern record so the user can inspect what went wrong.
- Provide a fallback route (e.g., workspace://project/concern) for results if the primary route was unavailable.
- Search-in-files and Search side panel handoffs use the Search-owned `cmd.search.find_in_files` and `cmd.search.open_result` route; FileManager records only route/open recovery state. For remote `/SSH` file operations, failed open, save, listing, and search handoffs classify before recovery: network or trust failures map to `network_blocked_by_policy`, `host_unreachable`, or `host_untrusted`; access refusal maps to `permission_denied`; missing paths map to `path_not_found` / `File not found`. These classifications preserve the user-visible network vs permission vs not-found distinction and propagate to Search/FileManager UI state.

## 5. Open targets and chooser behavior

FileManager open targets are source-backed and identity-preserving. `cmd.file.open_with` offers PM-native targets first: `source_editor`, `image_viewer`, `workspace_preview`, `detached_preview`, and `diff_review`. `system_default` is a separate future handoff through `cmd.file.open_in_system_default`, not the MVP fallback for PM-native open behavior.

## 6. Preview subjects and rendered document modes

Preview subjects preserve the source file or artifact identity before selecting a renderer. Markdown, Mermaid, HTML, SVG, image, and generated document previews use shared preview/session identity so chat, editor, browser, and FileManager links resolve to the same subject instead of opening unrelated panes. Amended 2026-11-23 (`DL-2601`, `F-162`, `DR-093`): large Markdown file previews respect `F-028`'s configured hard file cap and truncation while using virtualized parser-confirmed closed-block chunking (`~4 KiB` UTF-8 byte target chunks, single blocks over `128 KiB` UTF-8 bytes shown as raw source, link/footnote reference definitions extracted strictly across the admitted buffer revision without scanning past truncation, `Select All` selecting the full admitted range and Copy writing it to the clipboard, and revision-checked `RTIM-033` task checkbox edits allowed only in writable buffers); `F-070` `preview_untrusted` subjects and `§11.5` Backup snapshot browsing automatically set the `inert` pipeline option with no user toggle or Settings row (non-navigable links, zero image/network/filesystem fetches, suppressed content mutation actions, raw HTML escaped as text); and relative image/sibling-link resolution keeps image paths literal and runs inside the unified `ACD-643` dispatch order before unknown-scheme rejection, applying a strict literal-first path-vs-`:line[:col]` order covering `notes:12`, `2026-11-23T14:05/README.md`, root-level `README.md`, Windows drive paths, blocked UNC fetches, and spaces.

## 7. Browser and terminal handoff boundaries

Amended 2026-10-09 (DL-180, DL-181): FileManager keeps its browser and terminal entrypoints, but where the tab they open
lands in the home panels is the one opening module's (`Plans/FinalGUISpec.md#F3-634`), and a terminal is one session per
tab (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`). "Open in Terminal" on a folder opens a new terminal tab
in that folder, and on a file a new terminal tab in its folder (F-090). The word "placement" below now means the
entrypoint, not the panel.

Browser and terminal entrypoints are FileManager placement/launch affordances, not runtime ownership. Browser session classes, DevTools, click-to-context, capture, takeover, and permission defaults remain owned by the promoted browser specs and UI command catalog; terminal sessions remain owned by terminal/runtime owners. FileManager records the route, target, and reveal context.

## 8. Image viewer and HTML preview

Image viewer and HTML preview are first-class FileManager preview surfaces. Image viewing uses `image_viewer` identity and preserves path/artifact provenance; HTML preview may open as `workspace_preview` or `detached_preview` and must disclose runtime unavailable or degraded browser capability instead of substituting screenshots as a pseudo-browser.

### 8.1 Image viewer

The image viewer opens workspace or artifact images with provenance, zoom, copy path, reveal, and open-with affordances while keeping image identity distinct from browser-session identity.

### 8.2 HTML and browser preview

HTML preview uses source-backed preview subjects and may route to workspace or detached browser preview when browser capability is available. Browser-specific capture, mutation, DevTools, and permissions remain owned by the browser specs and command catalog.

## 9. Tabs: Editor, Terminal, Browser

Amended 2026-10-09 (DL-180, DL-181): editor, terminal and browser are tab kinds of the home panels
(`Plans/FinalGUISpec.md#F3-635`). A terminal is one session per tab with no panes: `terminal_tab_id` holds the panel tab
id, `terminal_pane_id` retires, and `terminal_session_id` stays the session identity (F-040). Pinning and labels are the
panel tab strip's (`Plans/FinalGUISpec.md#F3-631`).

FileManager consumes terminal and browser tab ownership without collapsing them. Terminal tabs use `terminal_tab_id`, `terminal_pane_id`, and `terminal_session_id` from the terminal model; browser tabs use browser-session identity from the browser owner docs. Pinning, capability badges, and tab labels must keep terminal tab state separate from browser-tab state, so the source shorthand `/cap/browser-tab` is retired as an ambiguous combined concept rather than a live tab type.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md

## 10. Editor navigation and semantic affordances

The old placeholder `restore missing §10-§12` is retired. Sections 10, 11, and 12 are live owner sections for editor navigation, file-tree action handoff, and Source Control review behavior; they are not optional appendices.

### 10.1 Breadcrumbs and outline

FileManager owns the editor breadcrumb strip and outline. When LSP is available, breadcrumbs and outline data use `documentSymbol`; when LSP is unavailable, the fallback path uses heuristic or regex outline data and labels the degraded state.

The broad-sweep meta-findings are canonical for the editor surface. Better-specified implementation-level areas include file-tree behavior, tabs and `/buffers`, split panes, save `/dirty` state, `/drop`, LSP, image `/HTML` preview, keyboard shortcuts, persistence, and click-to-open. Sparse areas that must remain visible as product seams include rename, delete, duplicate, `/compare`, patch/conflict handling, symbol-index fallback, file watcher behavior, remote SSH/LSP, terminal tabs, build/debug integration, session-view restore, file-tree refresh, and bulk operations.

Already-strong coverage remains explicit: image viewing is first-class in `§8.1` and `§14`, HTML/browser preview and hot reload are covered in `§8.2` and `§14`, browser evidence capture includes screenshots/traces/videos, and `cmd.browser` / `cmd.browser.*` command routing belongs to the browser command family. Click-to-open from files-touched, `Read:`, and `Edited:` entries remains shared with `assistant-chat-design.md`.

### 10.2 Go to symbol and semantic navigation

FileManager §10.2 is the canonical owner for Go to symbol. The command-palette and quick-open symbol picker use `documentSymbol` and `workspace/symbol` when LSP is available, and use heuristic, regex, or indexed symbol fallback behavior when it is not. References to `FileManager §10.9` as the Go to symbol owner are stale and must be corrected rather than inventing a new §10.9 owner.

In `Plans/FileManager.md` (`/FileManager.md`), symbol-index `/status` language is scoped to Go to symbol and semantic navigation. It must not imply that the regex index owns File Manager search or symbol indexing; FileManager consumes search results and fallback labels while `grep` and Search regex acceleration stay under Tools and storage-plan.

### 10.3 Diagnostics, gutter markers, and change markers

Diagnostics, gutter markers, and editor change markers render in the editor surface, consume LSP or fallback projections, and preserve the open-file identity from §4.1.

### 10.4 Definition, references, hover, and code actions

Definition, references, hover, code actions, formatting, rename, and apply-edit flows route through the FileManager editor surface and use FileSafe where a mutation is applied.

## 11. File tree actions, local filter, and chat handoff

FileManager owns the file-tree action surface. `cmd.chat.add_file_reference` is a lock, not a recommendation: Add to Assistant Chat inserts a visible file reference chip into the active composer/thread context and does not inline full file contents as a hidden side effect. This alias is file-only and rejects a folder; folder attachment is added through `cmd.chat.attachment.add` with `semantic_kind: folder` (FOLDER-001..003).

Search entrypoints from command palette, keyboard shortcuts, Search panel chrome, and context menus normalize to the Search-owned `cmd.search.*` family. FileManager may reveal or open selected file results, but it must not duplicate search semantics under file-manager-local or legacy `/chat/lsp-local` names.

### 11.1 Canonical tree action catalog

File-tree context menus expose create, rename, delete, copy path, Add to Assistant Chat, Open in Terminal, Open With, Save Local Copy, compare, and reveal actions through canonical `cmd.file.*`, `cmd.chat.*`, and related command IDs rather than ad hoc UI callbacks.

Tree-level and tree-node `/menu` contracts include Copy / Cut / Paste, Copy relative path, Add to Assistant Chat, Open With, Download / Save Local Copy, and `/open-containing-folder` or reveal when supported. `Save As` remains editor-oriented; tree copy/cut/paste and `/export` flows use copy-vs-move and transfer semantics, so this area is no longer under-specified by a short menu label list.

Copy/Cut/Paste for tree nodes uses a dedicated file-operation clipboard model across FileManager `/surfaces`, not text-selection clipboard semantics. `Copy` duplicates on paste, `Cut` marks a pending move, paste targets must be a folder or project root, and path validation plus conflict handling reuse drag/drop rules. Open With selects PM-native surfaces first; `system-default` remains a separate future handoff rather than part of the MVP PM-native target set.

### 11.2 Clipboard, drag/drop, and transfer engine

Clipboard, drag/drop, upload, download, and archive flows reuse the File Manager transfer contracts from the external discovery constraints and must keep path hardening, read-only state, and transfer progress explicit.

### 11.3 Local tree filter, selection, and current-file reveal

The local tree filter is a File Manager filter/type-ahead, not semantic search. Current-file reveal uses the open-file contract and may reveal an existing tree node instead of opening a duplicate buffer.

### 11.4 Open With and Save Local Copy

`cmd.file.open_with` is the PM-native Open With command for MVP editor and preview targets. The MVP-native target set is exactly `source_editor`, `image_viewer`, `workspace_preview`, `detached_preview`, and `diff_review`. `system_default` is not part of the canonical MVP target enum for this command; future OS handoff must use a separate explicit command such as `cmd.file.open_in_system_default`.

`Open With…` is the user-facing chooser label for `cmd.file.open_with`; it must resolve to one of the PM-native targets above rather than a hidden preview host or system-default fallback.

`cmd.file.save_local_copy` is the explicit Download / Save Local Copy `/copy-out` flow for workspace nodes: it exports a readable source to a user-chosen local destination without changing the node's project-relative path identity. For remote projects, this is the canonical remote-to-local escape hatch and remains distinct from tree Copy/Paste, editor Save As, or a move into the workspace.

### 11.5 Backup snapshot browse and delivery consumer

File Manager, File Editor, and diff/review surfaces may consume the Backup-owned `BackupBrowseOperation` and its exact commands; they do not own snapshot catalogs, repository bytes, archive staging, decryption, restore execution, or private file-fetch handlers. The route identity is the tuple of `repository_id`, immutable `snapshot_id`, `capture_set_id`, `backup_destination_id`, `server_id`, optional `project_id`, `source_host_id`, `source_environment_id`, `initiating_client_id`, `selected_path_refs`, currentness, `return_route_ref`, and `focus_ref`. A refresh, stale selection, reconstructed tab, or Back navigation must not silently substitute the newest snapshot, a current workspace file, or another Project.

| File surface action | Backup-owned command | Required consumer behavior |
|---|---|---|
| Browse snapshot | `cmd.backup.browse` | Show a paginated, read-only, untrusted snapshot tree/preview pinned to the explicit backup/repository/snapshot/capture set. Browsing renders `inert` (`F-162`), does not open a writable workspace buffer, does not run preview content or fetch network/filesystem resources, and never becomes a restore mode. |
| Download to this Client | `cmd.backup.file.download` | Deliver only to the `initiating_client_id` through the Client-owned picker/transfer surface. It is not `cmd.file.save_local_copy`, does not redirect to a Server because the Client disconnects, and does not change workspace or snapshot path identity. |
| Extract to Host | `cmd.backup.extract` | Require the explicitly selected `target_host_id`, owning Server/Environment, an authorized target path reference, permission/currentness, and a FileSafe decision before any output. Symlink/reparse traversal, case/Unicode collision, reserved-name, metadata, executable-bit, ACL/xattr, existing-target, partial-output, cancellation, and rollback rules fail closed. |
| Compare with current, or with another backup | `cmd.backup.file.compare` | With `compare_with` both sides are immutable snapshots and the current file plays no part (UCC-256). Without it: Bind the immutable snapshot-side path and content identity plus the exact selected Project or app Computer/root/file/source version and currentness. The compare surface is read-only; a user must choose again when either side is ambiguous or stale, and no branch, worktree, current file, or latest snapshot is inferred. |
| Export portable backup | `cmd.backup.export` | Disclose output destination, artifact kind, encryption/protection state, selected coverage, dependency closure, and whether the result is partial/non-restorable before writing. A decrypted export warns that ordinary saved files no longer have backup encryption. Export is a delivery artifact, not a restored Project or Full Server archive, and never activates or executes content. |
| Retrieve archived snapshot | `cmd.backup.archive.retrieve` | Project provider capability, wait/external prerequisite, and fee/cost note without a hard-coded price; require explicit human consent before a billable external effect and show correlated `ObservableWork`/indeterminate-outcome recovery. Retrieval alone neither downloads nor restores content. |

`F-055` remains the workspace-node `cmd.file.save_local_copy` owner and is not an alias or handler for Backup download. `F-058` continues to split view/compare/FileSafe/Source Control ownership; it gains only a pivot to the Backup-owned immutable compare route. `F-059` compare defaults apply only when an exact target is current; a Backup side is never selected through `latest` or branch/worktree implication. FileSafe and Permissions own all target-write decisions. Ordinary results, logs, Usage, Chat, evidence, and reverse routes contain no raw Recovery Key/Kit material or unredacted foreign absolute path.

Every completion, failure, cancellation, Back, and reopen returns to the exact caller surface, Project, repository, immutable snapshot, capture set, selected path/filter, editor panel/group or file-tree row, focus target, initiating Client, and caller/Backup currentness. Browse, download, extract, compare, export, and archive retrieval remain outside the four `RestoreRun` modes and cannot mutate or activate a Project, execute recovered content, resume jobs, or register a Project.

These routes consume the Backup/Restore request/result/error/availability family and receipts or `ObservableWork` where applicable. File Manager adds no `handlers::file*` or `handlers::file_manager*` wrapper for them and emits no new EventRecord; `expected_event_types=[]` remains mandatory pending separate Event Authority admission. All named future Backup handlers remain `handler_unavailable` without source-hashed native proof. This prose, its route names, and any schema/fixture/static wiring are future contract truth only, not executable Files/Backup behavior, native Slint proof, provider readiness, security certification, or successful delivery evidence.

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-014, ContractName:Plans/Backup_Restore_System.md#BRS-016, SchemaID:pm.backup_restore_system.contracts.v2, ContractName:Plans/FileSafe.md, ContractName:Plans/Permissions_System.md

## 12. Source Control handoff, compare, and review

Source Control handoff from FileManager keeps file identity, worktree identity, and compare targets explicit. Handoff prose must not leave unresolved `if needed` or `only if clarification text is needed` conditions; a handoff either routes through a canonical command or is recorded as out of scope for the current surface.

### 12.1 File-tree Source Control strip and diff entrypoints

The file tree may expose Source Control status, compare, and diff entrypoints, but ownership of repository state remains with Source Control and worktree contracts.

File/file-manager surfaces may expose `Open in Source Control`, `Open diff`, and `Open compare`, but they must not absorb branch/history/worktree ownership. Those actions hand off file identity, active `repo_id`, `worktree_id`, and compare target to Source Control instead of inventing a file-surface history model.

Chat owns inline operation cards for `files changed` and `code diffs`, while File Editor and compare surfaces own source-level `/diff` viewing and `/focus` for concrete files and `/subjects`. FileManager may route preview-generated edits, Open diff, Open compare, `/file-manager` and `/file-manager/source-control` entrypoints, and `/history/worktree` handoff for repo-wide or multi-file changes, but FileSafe owns mutation safety and restore-before-rerun enforcement and Source Control remains the git-native owner.

The GUI ownership split is stable: the Source Control side panel owns change lists, Git mutations, compare target selection, and `history/graph/worktree` pivots; docked editor diff/review is the canonical detailed in-shell surface; detached review windows are optional large-screen focused review surfaces; chat remains compact preview/audit only; and editor gutter plus scrollbar overview own heat-map summaries and change-marker state-feedback.

### 12.2 Compare-target defaults

Compare targets default from the active worktree and source-control state. Ambiguous compare targets must surface choices instead of silently selecting a stale branch, remote, or generated artifact.

### 12.3 Hunk actions, conflict review, and diff-local search

Hunk actions and conflict review use the diff/review owner contracts. FileManager may launch or reveal those flows but does not bypass review policy. Stage, unstage, discard, apply, expand/collapse, search-within-diff, and conflict-resolution review UX stay Source Control or review-owner behavior even when FileManager provides the entrypoint.

FileManager diff/review entrypoints must preserve the later reconciliation ownership: `GitHub_Integration.md` owns compare-target defaults, hunk actions, conflict review, and diff-local search; `UI_Command_Catalog.md` owns `cmd.git` / `cmd.git.*` coverage; `assistant-chat-design.md` owns `cmd.chat.revert` default semantics and chat-thread diff exposure. The hunk catalog includes `/apply/review/conflict`, `/reject/stage/unstage/revert/collapse`, `/unstage`, `/comments`, `/reanchor`, and large-directory-safe review loading; if merge strategy is unavailable, the surface must show conflict UI or reject rather than silently applying. Generated-vs-workspace-file visibility, `/file-manager` location, `/unstaged/conflicted` ownership, and conflict-resolution routing remain explicit.

### 12.4 Change-marker ownership and revert boundaries

Change markers in the editor are visual projections over source-control and FileSafe state. Revert actions must identify the exact file, hunk, or persisted mutation being reverted.

Git/source-control discard/compare/stage actions are not ordinary editor undo. Restore points, rollback, and revert-last-agent-edit remain explicit restore-history actions and must not be hidden behind git-panel affordances. Diff-specific heat-map/change-marker, diff-edit, per-hunk controls, open-in-diff, scrollbar change-marker behavior, and diff-surface undo grouping are required editor projections over compare state, not optional source-control decoration. Top-level-doc and `assistant-chat-design.md` links such as files-touched and open-in-editor are routing affordances, not replacements for source-buffer review state.

Conflicted markers override staged/unstaged styling until resolved, and staged and unstaged state remain visually distinguishable when both exist for one file. Revert/restore outcomes surface through audit/history state plus toast/banner and MUST NOT create a new persistent heat-map class.

The diff-affecting taxonomy is canonical: source-buffer edits include typing, preview-originated bounded patch apply, assistant patch apply, and conflict-result text edits in source-backed panes; git mutations include stage, unstage, discard, `stash push/pop`, mark conflict resolved, and hunk-level Git actions; restore/rollback actions include Revert last agent edit, `Restore to…`, checkpoint restore, rewind, and rollback. These resolve to confirmed restore events that refresh affected buffers rather than popping a local editor stack.

Diff undo/redo remains scoped by action class: single-file assistant edits, multi-file assistant edits, hunk-level Git actions, patch-apply / preview-apply actions, and conflict-resolution actions use the grouping rules above and never collapse into one global editor undo stack. Chat routing exposes the `files-touched strip`, `diff card`, `open-in-editor`, and `open-in-diff` as distinct affordances; revert scope must be declared as `last edit`, `last turn`, per-file, or per-thread, with audit/history representation preserved after revert or rollback. GUI ownership remains split across docked editor diff, detached review window, Source Control side-panel pivot / selection state, scrollbar heat-map / gutter change markers, and dirty / staged / conflicted / reverted feedback loops.

## 13. Preview refresh and hot reload controls

Preview refresh and hot reload controls live where the preview subject is visible. FileManager may expose refresh, reopen, detach, and reveal actions for workspace previews and browser-backed previews, but command ids and browser/session behavior remain with the browser and UI command owners. Hot reload state is visible as preview/runtime status, not as a hidden file watcher side effect.

## 14. Rendering, browser preview, and detached preview compatibility

Section 14 is the FileManager anchor for rendering and preview placement. It preserves the source-backed rendering split for Markdown, Mermaid, HTML, SVG, and images; browser preview remains editor-tab-first and detached-window-capable through `workspace_preview`, `detached_preview`, `preview_subject_id`, and `browser_session_id`. `/cap/browser-tab` is compatibility shorthand only and not a live tab type. Large Markdown file chunking within `F-028` caps, automatic `inert` rendering for `F-070` `preview_untrusted` and `§11.5` snapshot previews, and literal-first path-vs-`:line[:col]` relative-link disambiguation follow `F-162` (`DL-2601`, `DR-093`).

### 14.6 Browser preview and hot reload controls

Hot reload controls appear only when the owning preview/runtime session exposes a refreshable subject. FileManager may reveal, refresh, detach, or reopen that subject, while browser runtime behavior and command ids remain with the browser and UI command owners.

## Runtime Artifact Open-by-Identity Consolidation Addendum (2026-03-09)


<a id="fm-runtime-artifact-open-identity-acceptance"></a>
#### Acceptance carry-through
- Make runtime artifacts attempt-native by default with artifact identity, routing refs, content refs, and provider/usage linkage
- Resolve artifact open flows by artifact_id and then by linked envelope refs

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/FileManager.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### F-002 - File Manager Editor Scope And Compliance

```yaml
plan_unit_id: F-002
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager owns the File Manager, in-app IDE-style editor, @ mention, click-to-open, image/HTML preview, tabs, and editor enhancement scope while deferring chat UX, layout, browser actions, and storage terms to their owner docs.
gui_related: true
gui_classification_reason: This unit defines user-visible File Manager/editor/chat integration scope and authored help-copy alignment.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: file_manager_editor_scope_and_compliance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0003
preserved_exact_tokens:
- Puppet Master
- File Manager
- IDE-style editor
- "@ mention"
- click-to-open
- redb
- seglog
- ELI5/Expert copy alignment
- ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Chat UX details defer to assistant-chat-design; layout defers to FinalGUISpec; browser click-to-context and agent-driven browser actions defer to the promoted browser owner docs.
owner_hints:
- Plans/FileManager.md
```

### F-003 - Project Driven Capability Activation

```yaml
plan_unit_id: F-003
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager/editor capability packs are activated by detected project signals after explicit detection/import logic, with plausible interpretations visible and overridable, indexing degraded states explicit, remote attachment state visible, and capability-pack breadth bounded and lazy-loaded.
gui_related: true
gui_classification_reason: This unit governs visible project-open detection, degraded states, and remote support affordances.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: project_driven_capability_activation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0004
preserved_exact_tokens:
- MUST assemble
- Project open MUST run explicit detection/import logic
- autodetection visible and overridable
- reduced-capability/degraded-mode state
- Remote mode MUST NOT pretend remote is only local with different paths
- bounded/reused
- lazy-loaded
- ContractName:Plans/Architecture_Invariants.md
negative_constraints:
- Remote mode must not pretend remote is only local with different paths.
- Indexing and external-model sync must be bounded/reused and must not dominate project open, navigation, or editor responsiveness.
compatibility_only_notes:
- Remote project support uses a thin local client/launcher with backend attachment/version management.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Mixed project-detection backend behavior and visible degraded/remote UI state are kept together for source preservation; later implementation may split detection service and UI projection work.
```

### F-004 - External Discovery Cluster Constraints

```yaml
plan_unit_id: F-004
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  External discovery research-lineage anchors constrain the editor/File Manager toward local-first remote-capable operation, incremental scanning, first-class preview/manage operations, durable recovery, native diff/test/task widgets, reusable Rust text core, atomic save/watch handling, and explicit histories while rejecting known fragility modes.
gui_related: true
gui_classification_reason: This unit carries file-tree/sidebar, preview, and editor recovery product constraints with visible surface implications.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A save of an editor buffer is atomic: a crash during the save leaves either the previous file content or the new content, never a partially written file."
- "The editor/File Manager uses a reusable Rust text core."
- "The File Manager offers preview and manage operations as first-class operations next to editing."
- "Where the persistent search/replace/location histories are stored has provenance: gap; gap_note: F-004 names the histories but no store or schema."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: external_discovery_cluster_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0005
preserved_exact_tokens:
- bench-01
- bench-04
- bench-05
- bench-06
- bench-08
- bench-15
- bench-23
- bench-25
- bench-27
- bench-30
- Rust text core
- atomic save
- watcher-driven external-change handling
- persistent search/replace/location histories
negative_constraints:
- Puppet Master must avoid monolithic customization debt and harden auth/path behavior.
- A marker-based split comparison is not enough for PM diff/merge goals.
- Fragile worker /path/SSR/shadow-DOM integration remains a failure mode to design against.
compatibility_only_notes:
- External discovery labels are research-lineage anchors, not product names.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Span mixes implementation-reference architecture constraints with visible File Manager/editor behavior; this PlanUnit preserves the grouped research-lineage cluster.
```

### F-005 - Editor Archetype Constraints

```yaml
plan_unit_id: F-005
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor archetype evidence is grouped by AI-native workbench/IDE, traditional IDE/workbench, embedded wrapper, collaborative/online editor, and terminal-native editor, preserving useful strengths while rejecting hidden defaults such as ephemeral state, weak recovery, limited workspace models, and terminal ownership of the broader surface.
gui_related: true
gui_classification_reason: This unit constrains visible editor/workbench behavior and collaboration affordances.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editor_archetype_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0006
preserved_exact_tokens:
- AI-native workbench/IDE
- full traditional IDE/workbench
- embedded editor engine/wrapper
- collaborative/online editor
- terminal-native editor
- room/share-link
- terminal-native editor
negative_constraints:
- Puppet Master must not inherit ephemeral or memory-backed state, weak durable storage, reconnect/forced-refresh flows, limited multi-buffer/workspace models, no synced scrolling, sanitization shortcuts, or backend/API dependency risk as hidden defaults.
- Terminal-native strengths can inform command design without making the broader File Manager/editor surface terminal-owned.
compatibility_only_notes:
- Lightweight native editors validate direction but also carry plugin compatibility, memory, rendering, and incomplete split/history/navigation risks.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Archetype evidence includes visible UI strengths and backend architecture risks; kept source-preserving as one archetype summary.
```

### F-006 - Editor Adapter Implementation Reference Constraints

```yaml
plan_unit_id: F-006
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The editor adapter stays thin: host/workspace owns file, project, runtime, execution transport, and project identity while the editor renders and edits; selection/caret, guarded updates, split-pane undo ownership, Unicode/revision transforms, degraded language fallback, and execution-transport separation remain explicit.
gui_related: false
gui_classification_reason: This unit defines adapter/runtime ownership constraints, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editor_adapter_implementation_reference_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0007
preserved_exact_tokens:
- thin
- host/workspace own file/project/runtime identity
- selection/caret
- silent/guarded update paths
- split-pane/editor-instance undo ownership
- Unicode-aware OT/revision transforms
- Deterministic extension/file-name based language fallback
- degraded path
negative_constraints:
- Deterministic extension/file-name based language fallback is degraded only, not a substitute for real detection/indexing/LSP.
- The editor surface does not own workspace truth, execution transport, or project identity.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-007 - File Manager Editor Definitions

```yaml
plan_unit_id: F-007
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager defines Buffer, Tab, Editor group, Dirty, Preset, redb, seglog, and FileSafe terms for the editor and File Manager surface.
gui_related: true
gui_classification_reason: Definitions describe user-visible editor concepts such as buffers, tabs, groups, dirty state, and presets.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: file_manager_editor_definitions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0008
preserved_exact_tokens:
- Buffer
- Tab
- Editor group
- Dirty
- Preset
- redb
- seglog
- FileSafe
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- seglog is the canonical append-only event ledger; FileSafe owns patch/apply/verify pipeline guards.
owner_hints:
- Plans/FileManager.md
```

### F-008 - Shared Buffer Transaction And Save Authority

```yaml
plan_unit_id: F-008
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  All user, preview, agent, FileSafe/LSP, restore/revert, and recovery replay mutations enter the shared buffer through typed transaction sources before dirty state, undo grouping, and save authority update; one save authority per file path governs split panes, previews, LSP edits, and agent mutations.
gui_related: false
gui_classification_reason: This unit defines buffer transaction, save, history, and mutation authority behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "One save authority per file path governs split panes, previews, LSP edits and agent mutations, so two panes on one path do not each hold a save authority."
- "A mutation from the user, a preview, an agent, FileSafe/LSP, restore/revert or recovery replay enters the shared buffer through a typed transaction source before dirty state, undo grouping and save authority update."
- "A multi-file apply-edit, a rename, a hunk-level patch-apply, a repo/worktree restore or a conflict-resolution flow does not appear in ordinary editor undo."
- "A runtime safe point stays an internal blocked recovery anchor and is not offered as a restore point."
- "Editor Ctrl+Z stays scoped to the buffer it is pressed in and never becomes cross-file global undo."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: shared_buffer_transaction_and_save_authority
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0009
preserved_exact_tokens:
- typed transaction sources
- Save authority remains single-owner per file path
- one shared buffer
- one dirty flag
- one authoritative save/retry path
- /paste/delete
- /revert/history
- /undo
- /redo
- Restore to… / History
- MUST NOT masquerade as ordinary editor undo
- Remote `/SSH`
negative_constraints:
- Multi-file apply-edit, rename, hunk-level patch-apply, repo/worktree restore, and conflict-resolution flows must not masquerade as ordinary editor undo.
- Editor Ctrl+Z never becomes cross-file global undo.
- Runtime safe points remain internal blocked recovery anchors and are not restore points.
compatibility_only_notes:
- legacy `unsaved-content` wording maps to recover-unsaved handling on /quit and /later.
stale_retired_dispositions: []
owner_boundary_notes:
- FileSafe, LSPSupport, FinalGUISpec, and storage-plan own adjacent mutation, LSP, UI, and storage behavior.
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Span mixes buffer transaction classes, visible requested/effective modes, and restore/history boundaries; this unit preserves the shared authority contract.
```

### F-009 - File Manager Panel MVP Tree Behavior

```yaml
plan_unit_id: F-009
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The File Manager panel lists project files under root, opens selected files through the editor
  open-file contract, virtualizes large trees, restores expand/collapse state, exposes Hide ignored
  and row-cap settings, and shows explicit open/refresh/empty/permission error states. Amended
  2026-10-09 (DL-180): opening a selected file into the home panels follows F-090: a single click
  opens the target panel's preview tab, a double click or Enter keeps it, Alt+click opens a new panel,
  and a file already open anywhere is revealed where it is; the target panel is the opening module's
  (Plans/FinalGUISpec.md#F3-634). In No project the same tree is rooted in an explicitly selected
  Computer/chat/granted directory, with app workspace/root-keyed view state; it does not enumerate the
  whole home by default.
gui_related: true
gui_classification_reason: This unit defines visible File Manager tree behavior, settings, and error states.
split_recommended: true
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- 'Amended 2026-10-09 (DL-180): a single click on a file row opens a preview tab and a double click a kept tab in the panel the opening module chooses (F-090).'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: file_manager_panel_mvp_tree_behavior
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0011
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- File Manager panel
- Done when
- Virtualized tree handles 10k+ rows
- Open failed
- Refresh failure
- Empty project
- No permission on subfolder
- Hide ignored
- Row cap per directory
- file_manager/expanded/{project_id}
- file_manager/row_cap_per_directory
negative_constraints:
- Open failure must not leave the tree in an inconsistent state.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): the editor open-file contract now names the panel and the preview or kept tab through F-090 and F3-634.'
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Source span also includes worktree identity and context-menu/layout details split into F-010 and F-011.
```

### F-010 - Worktree Aware File Identity

```yaml
plan_unit_id: F-010
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Worktree-variant opens are identity-rich: same repo-relative path across worktrees defaults to side-by-side compare with project, repo, path, left/right worktree, and optional revision identity; ordinary tabs stay path-backed to one concrete file identity and must not hide dirty state, undo history, save target, file-watch identity, or chat/diff routing.
gui_related: true
gui_classification_reason: This unit governs visible worktree variant compare/open behavior and editor tab identity.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: worktree_aware_file_identity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0011
preserved_exact_tokens:
- same-file-across-worktrees
- project_id
- repo_id
- repo_relative_path
- left_worktree_id
- right_worktree_id
- current worktree
- other variants available
- Open other worktree version
- Compare with worktree...
- content-swapping tab
negative_constraints:
- PM must not implement a content-swapping tab that hides dirty state, undo history, save target, file-watch identity, or chat/diff routing.
- A worktree variant chip may switch variants only inside compare or multi-variant inspection, not ordinary editor-tab identity.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Source Control owns stronger switch/manage/conflict worktree UI.
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Split from File Manager panel behavior so worktree identity does not get buried in generic tree behavior.
```

### F-011 - Panel Placement Context Menu Keyboard And Accessibility

```yaml
plan_unit_id: F-011
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager panel placement supports left/right dock or pop-out, optional detach/snap behavior, filter/search, .gitignore dimming or hiding, context menu entrypoints for canonical tree actions, active-row plus multi-select behavior, create/rename validation, reveal/current-file highlighting, and keyboard-only accessibility.
gui_related: true
gui_classification_reason: This unit covers visible panel placement, context menus, keyboard interaction, and accessibility.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: panel_placement_context_menu_keyboard_accessibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0011
preserved_exact_tokens:
- pop-out
- left sidebar
- right sidebar
- Search/filter box
- dock/pin position
- Detach/snap
- Context menu
- Add to Assistant Chat
- Open in Terminal
- Open With
- Save Local Copy
- Arrow keys
- Enter
- multi-select
- Copy full path
- reveal
- current-file /highlight
negative_constraints:
- Open actions are open-on-click and open-on-enter against the active row, not bulk-open of every selected file.
- Create/rename rejects empty names, . / .., separators, and platform-reserved names before mutation.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Split from File Manager panel MVP tree behavior for GUI interaction details.
```

### F-012 - External Drag Drop Behavior Summary

```yaml
plan_unit_id: F-012
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager external drag/drop supports dropping files/folders onto project folders with copy
  default, Shift-move semantics, valid drop target validation, tree refresh/progress, drag-out URIs
  for project files, and deterministic per-item handling for multi-select operations. An app-context
  drop or saved attachment creates/uses the owned chat folder or an explicitly admitted destination;
  Project references remain read-only and cannot be drop/write targets through a cross-read grant.
gui_related: true
gui_classification_reason: This unit governs user-visible external drag/drop behavior and multi-selection operations.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Drop two permitted files, supplied in reverse normalized path order, onto a writable Project folder with no name conflict. The default drop copies both and processes them in lexicographic order of normalized source path."
- "On a successful Shift-drop, the file is copied to the target and then removed from the source."
- "In app context, granting read access to a Project reference does not make it a writable drop target. A saved drop uses the owned chat folder or an explicitly admitted destination."
- "If a Project drop target resolves outside the Project root, validation rejects the drop with a message and writes nothing there."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: external_drag_drop_behavior_summary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0013
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- Drag and drop
- external ↔ File Manager
- copy
- move
- Shift
- valid drop targets
- multi-selection
- lexicographic by normalized source path
- name conflicts
- ContractRef: Plans/Tools.md §2.5, Plans/FileSafe.md
negative_constraints:
- Drag/drop operations must reject paths outside the project through security validation.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-013 - Drag Drop Implementation And Feedback

```yaml
plan_unit_id: F-013
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Drag/drop implementation uses platform file-drop APIs for Windows, macOS, and Linux, normalizes and
  validates target paths under the project root, provides conflict dialog or setting behavior,
  performs large copy/move in background tasks with progress/cancel, and shows visual drag target plus
  post-drop feedback. For an app write, canonicalization binds the actual Computer and admitted root
  instead of a Project root, with the same traversal, symlink, sensitivity, conflict, cancel and
  rollback rules.
gui_related: true
gui_classification_reason: This unit defines visible drag target feedback and platform drag/drop implementation behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Before a drop writes, a Project target is normalized and checked against its Project root. An app target is checked on the actual Computer against its admitted root."
- "A large file drop runs in the background with progress and cancellation available while the tree UI remains responsive."
- "In a multi-item Shift-move, if copying one item succeeds but deleting its source fails, both copies remain and an error is shown. Processing continues with the other items and the final summary includes the failed item."
- "Dragging over a valid folder highlights its target row. A name conflict uses the configured conflict behavior or presents the decision in a dialog."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: drag_drop_implementation_and_feedback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0014
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- IDropTarget
- CF_HDROP
- DoDragDrop
- NSDraggingDestination
- NSPasteboardTypeFileURL
- Xdnd
- Wayland
- text/uri-list
- Normalize
- under the project root
- Name conflict dialog
- background task
- progress
- visual drag target
negative_constraints:
- Large drop operations must not block the main thread or tree UI.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Implementation and user feedback details are combined in the source span.
```

### F-014 - Drag Drop Gaps Security And Failure Handling

```yaml
plan_unit_id: F-014
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Drag/drop gap handling covers cross-platform behavior, directory drops, move-versus-copy clarity, name conflicts, symlink policy, sensitive path exposure, cancellation, errors, locked files, path-too-long messages, project-root write guards, permission-denied errors, disk-space checks, rollback cleanup, and background execution.
gui_related: true
gui_classification_reason: This unit covers user-visible drag/drop failure handling and security prompts.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A dragged-in path is checked against the allowed workspace and project boundaries before anything is mutated, and a path outside them leaves the project unchanged."
- "After a cancel or a failure mid-copy, rollback cleanup runs; which artefacts that cleanup removes has provenance: gap; gap_note: F-014 lists rollback cleanup without saying what it removes."
- "While a large drop copies in the background, the main thread and the tree UI stay free."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: drag_drop_gaps_security_failure_handling
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0015
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0016
preserved_exact_tokens:
- Symlinks
- Sensitive path exposure
- Cancel / failure mid-copy
- Locked files / permissions
- Path too long
- project-root write guard
- permission-denied
- insufficient space
- rollback cleanup
- background task
negative_constraints:
- Dragged-in paths must be validated against allowed workspace/project boundaries before mutation.
- Do not block the main thread or tree UI.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Security/backend failure and user-visible error handling are preserved together from adjacent spans.
```

### F-015 - Deferred Drag Drop Enhancements

```yaml
plan_unit_id: F-015
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Deferred drag/drop enhancements include internal reorder for custom sort, same-filesystem move fallback, undo toast for recent copies, drag-to-chat attachment, and Settings options for default drop action, conflict policy, and show hidden files.
gui_related: true
gui_classification_reason: This unit captures optional visible drag/drop enhancements and settings.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: deferred_drag_drop_enhancements
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0017
preserved_exact_tokens:
- Internal reorder
- Move instead of copy
- Undo toast
- Drag to chat
- Default drop action
- Conflict policy
- Show hidden files
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- These are enhancements, not MVP hard blockers unless promoted by later owner docs.
owner_hints:
- Plans/FileManager.md
```

### F-016 - IDE Style Editor MVP Acceptance

```yaml
plan_unit_id: F-016
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The in-app IDE-style editor MVP opens files from the open-file contract, saves buffers, shows dirty and read-only states, enforces large-file limits, shows transient states, handles empty-file behavior, preserves canonical paths, and records cursor/scroll payload shape and highlight duration settings.
gui_related: true
gui_classification_reason: This unit defines visible editor MVP acceptance behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: ide_style_editor_mvp_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0018
preserved_exact_tokens:
- In-app IDE-style editor (MVP)
- Open failure
- Empty file behavior
- canonical path
- §4.1
- { line, column, scroll_y }
- editor/highlight_duration_ms
- Loading
- File not found
negative_constraints:
- Editor behavior must enforce large file threshold and hard cap.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-017 - Editor Placement Layout Detach And Tabs

```yaml
plan_unit_id: F-017
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor placement uses the File Editor strip and supports docked visibility, detach/redock, four stable independently floating editor panels, tabs with active-buffer switching, close/unsaved prompts, reorder, and persistence.
  Amended 2026-10-09 (DL-180): the editor is the editor tab kind in any home panel (Plans/FinalGUISpec.md#F3-635, #F3-639). The File Editor strip, detach and redock, and the four stable independently floating editor panels retire with the universal panels; where a file opens is F-090's and F3-634's; tabs, their reorder and the close prompt for unsaved changes are the panel tab strip's (F3-631, F3-635), and their persistence is the v2 Home layout record's (Plans/storage-plan.md#SP-330).
gui_related: true
gui_classification_reason: This unit defines editor placement, layout, detach, and tab UI behavior.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editor_placement_layout_detach_and_tabs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0019
preserved_exact_tokens:
- File Editor strip
- Placement
- layout
- detach
- redock
- four independently floating editor panels
- tabs
- reorder
- persistence
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): the File Editor strip, detach and redock, and the four stable floating editor panels are retired; the editor is a tab kind in the universal panels.'
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-018 - Editing Save State Model

```yaml
plan_unit_id: F-018
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor save state keeps dirty, read-only, degraded, change-marker, write-lock, stale-disk, changed-on-disk, transient save/reload failure, and recovery attention as orthogonal facts; Save is explicit unless the person chose an automatic save (F-163), save failure leaves dirty state intact with retry, save-as, and reason, and shared buffers remain authoritative.
gui_related: true
gui_classification_reason: This unit covers user-visible dirty/read-only/degraded/change-marker/write-lock/stale-disk facts and save behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Where more than one editor holds the same file, the shared buffer stays the authoritative copy of the content."
- "A save that fails leaves the buffer dirty and shows the reason with retry and save-as."
- "Dirty, read-only, degraded, change-marker, write-lock, stale-disk and changed-on-disk are tracked as independent facts, so a write-lock on the file does not make the buffer dirty."
- "Typing in the editor updates the one shared authoritative buffer for that file path without writing the target file, which changes only when Save, or the automatic save of F-163, writes the current buffer to the file path."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editing_save_state_model
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0020
preserved_exact_tokens:
- dirty
- read-only
- /degraded
- change-marker
- write-lock
- stale-disk
- changed-on-disk
- Save is explicit
- save failure leaves dirty
- retry
- save-as
- ContractName:Plans/storage-plan.md
negative_constraints:
- Save failure must not silently clear dirty state.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Source span also carries revert/restore and remote recovery contracts split into F-019 and F-020.
```

### F-019 - Revert Restore Boundaries

```yaml
plan_unit_id: F-019
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Revert and restore flows route through explicit backend-owned restore history: cmd.chat.revert resolves target_message_id or latest assistant turn, whole-turn multi-file restores update each buffer via backend refresh notification, and document pane restore/history uses the same restore pipeline without owning separate restore points.
gui_related: false
gui_classification_reason: This unit defines backend restore/revert routing and history boundaries, not GUI layout.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "On first delivery, cmd.chat.revert resolves a valid target_message_id for an eligible mutating turn to its immutable mutation record, or, with no target, selects the latest eligible assistant turn with persisted file mutations in the current thread. Replaying the original command identity after a newer mutating turn returns the recorded result or resumes or reconciles the same nonterminal FileSafe transaction."
- "After a successful multi-file revert, every affected buffer refreshes from the backend only after the owner’s restore result is durable, and the conversation transcript retains the intervening turns."
- "File Editor and the document pane get restore points from the backend and invoke the same restore pipeline. A revert creates no separate history branch on either surface."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: revert_restore_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0020
preserved_exact_tokens:
- cmd.chat.revert
- target_message_id
- latest assistant turn
- whole-turn multi-file restore
- backend refresh notification
- Restore to… / History
- document pane
- restore points
negative_constraints:
- Neither File Editor nor document pane stores or manufactures restore points independently.
- Restore/revert must not create separate history branches.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Split from editing/save source span to keep backend restore history separate from GUI save states.
```

### F-020 - Recover Unsaved And Remote Backed Recovery

```yaml
plan_unit_id: F-020
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Recover-unsaved is required for local and remote-backed buffers; recovered remote-backed buffers represent local unsaved memory only, show the exact recovery banner, and must reconnect or revalidate destination before save or flush claims remote success.
gui_related: true
gui_classification_reason: This unit governs visible recover-unsaved and remote-backed recovery banners and states.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Recover-unsaved is offered for a local buffer and for a remote-backed buffer alike."
- "A recovered remote-backed buffer shows the recovery banner Recovered local edits — remote destination not yet synchronized, and its content counts as local unsaved memory only."
- "A save or flush of a recovered remote-backed buffer reconnects or revalidates the destination before it reports remote success."
- "Editing a remote-backed file promises neither a remote terminal nor /run-debug execution."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: recover_unsaved_remote_backed_recovery
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0020
preserved_exact_tokens:
- Recover unsaved
- local and remote-backed buffers
- Recovered local edits — remote destination not yet synchronized
- reconnect
- revalidate
- remote save/flush
- remote terminal
- /run-debug
negative_constraints:
- Remote terminal and /run-debug execution must not be promised merely because a remote-backed file can be edited.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Split from broader editing/save source span for recovery-specific user-visible behavior.
```

### F-021 - Remote Offline Cached File Wording

```yaml
plan_unit_id: F-021
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager/editor owns cached-file-only offline editing: live UI uses Work offline (cached files only), legacy Work offline (cached) is compatibility shorthand only, no cached snapshot disables or shows no-cached-files state, and remote degraded states disclose host, pending write, read-only, search, git, shell, LSP, and file write availability.
gui_related: true
gui_classification_reason: This unit defines visible offline/cached-file labels and remote degraded states.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: remote_offline_cached_file_wording
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0021
preserved_exact_tokens:
- Work offline (cached files only)
- Work offline (cached)
- legacy shorthand
- no-cached-files state
- Remote host reconnecting
- Remote host unavailable
- Pending remote write
- Remote file is read-only
- remote `/offline`
negative_constraints:
- Live UI copy must not alternate between Work offline (cached files only) and legacy shorthand.
- When disconnected, remote file listings, searches/diffs, git, shell, LSP, and file writes must not pretend to be live.
compatibility_only_notes:
- Work offline (cached) may appear only in migration aliases, telemetry lineage, or compatibility notes.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-022 - Display Navigation Line Range And Highlighting

```yaml
plan_unit_id: F-022
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor display and navigation show line numbers, open and scroll to requested line/range data, highlight read-only ranges, clamp beyond-EOF requests, support go-to-line, and use basic syntax highlighting with LSP semantic highlighting augmentation or fallback.
gui_related: true
gui_classification_reason: This unit defines visible editor display, line navigation, highlighting, and syntax behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: display_navigation_line_range_highlighting
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0022
preserved_exact_tokens:
- Line numbers
- Go to line / range
- 12
- 12-45
- L12-L45
- 1-based, inclusive
- highlights the range
- AutoDecision: default 5 s
- Clamped to line N
- .rs
- .py
- .md
- .json
- .toml
- .html
- .css
- .js
- semantic highlighting
negative_constraints:
- Unknown extension or plain text has no highlighting beyond fallback behavior.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-023 - Split Panes And Editor Groups

```yaml
plan_unit_id: F-023
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Split editor panes are MVP scope with multiple editor groups, one tab list and active tab per group, one shared buffer per file path, focused group open targeting by default, optional Open in other group/new group actions, and per-view cursor and scroll state.
  Amended 2026-10-09 (DL-180): editor groups are now home panels (Plans/FinalGUISpec.md#F3-630). The default open target is no longer the focused group but the last-focused panel that holds documents (F3-634); Open in other group and Open in new group become Open to the side and Open in new panel (F-090). One path is one tab in the whole workspace, so the same file is never shown in two panels; the one shared buffer per path still serves the editor tab and every other surface that opens the path, such as the embedded document pane (F-024), and cursor and scroll stay per view.
gui_related: true
gui_classification_reason: This unit defines visible split-pane editor group behavior.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: split_panes_and_editor_groups
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0023
preserved_exact_tokens:
- Split editor panes
- multiple editor groups
- Tab bar model (MVP)
- one buffer per file path
- active (focused) editor group
- Open in other group
- Open in new group
- Cursor/scroll position is per-view
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): focused group open targeting by default becomes the last-focused document panel (F3-634), and a path is open in at most one panel.'
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-024 - Embedded Document Pane Shared Buffer And Write Lock

```yaml
plan_unit_id: F-024
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Embedded document pane shares the same file buffer, dirty state, save authority, restore pipeline, and history model as File Editor; when DocumentPane status is writing…, File Editor and document pane are write-locked/read-only for user edits with a visible lock banner while streaming updates still apply.
gui_related: true
gui_classification_reason: This unit governs visible embedded document pane editing, read-only, and lock states.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "While DocumentPane status is writing, File Editor and the document pane are read-only for user edits and show a visible lock banner."
- "While user edits are locked, streaming updates still apply to the buffer."
- "The document pane shares the File Editor's file buffer, dirty state, save authority, restore pipeline and history model."
- "Taking the writing lock creates no separate buffer and no separate history branch."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: embedded_document_pane_shared_buffer_write_lock
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0024
preserved_exact_tokens:
- Embedded document pane
- same file buffer
- one dirty state
- same restore pipeline
- writing…
- read-only
- Locked: agent is writing this document
- Streaming updates
- shared-buffer invariant
negative_constraints:
- The lock is an interaction rule only; it does not create a separate buffer or history branch.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Combines shared-buffer backend invariant with visible write-lock/banner behavior.
```

### F-025 - Embedded Annotation Chat Handoff Boundary

```yaml
plan_unit_id: F-025
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Embedded document annotations and chat handoff share document identity and buffer state while keeping annotation and composer-prep state adjacent to, not part of, file buffers: annotations anchor to canonical source text, send selection to chat does not mutate the buffer, and stale rendered selections fail explicitly.
gui_related: false
gui_classification_reason: This unit defines annotation and chat handoff state boundaries rather than GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Send selection to chat leaves the document buffer's content untouched."
- "Creating or resolving an annotation adds no second buffer, no second dirty flag and no separate undo/history branch."
- "An annotation created from a stale rendered selection fails explicitly instead of silently rebasing onto the current text."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: embedded_annotation_chat_handoff_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0025
preserved_exact_tokens:
- Embedded Document Pane
- annotations
- chat handoff
- canonical source text
- rendered DOM state
- second buffer
- second dirty flag
- separate undo/history branch
- Send selection to chat
- thread-scoped composer-prep state
- stale rendered state
negative_constraints:
- Creating or resolving annotations must not create a second buffer, second dirty flag, or separate undo/history branch.
- Stale rendered-state annotation creation must fail explicitly rather than silently rebase.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-026 - Data Model Dirty State And Changed On Disk Prompt

```yaml
plan_unit_id: F-026
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor data model uses one buffer per file path and no duplicate tabs per group; dirty state reflects in-memory versus last-saved content, revert prompts before discarding dirty data, and file-changed-on-disk checks on save or focus show one combined prompt for dirty plus changed-on-disk cases.
gui_related: true
gui_classification_reason: This unit defines visible buffer dirty state and file-changed prompts.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Opening the same file path twice in one group shows one tab and one buffer for that path."
- "A revert on a dirty buffer asks before discarding, and the prompt offers discarding the unsaved changes and reloading."
- "A file that is both dirty and changed on disk yields one combined prompt offering reload, overwrite and cancel, not two dialogs in sequence."
- "Dirty state compares in-memory content with the last-saved content."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: data_model_dirty_state_changed_on_disk_prompt
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0026
preserved_exact_tokens:
- One buffer per file path
- one tab per path per group
- Dirty state
- Revert (reload from disk)
- Discard unsaved changes and reload?
- File changed on disk
- Reload / Overwrite / Cancel
- Do not check on every keystroke
- File changed on disk. You have unsaved changes. Reload (discard yours) / Overwrite disk / Cancel
negative_constraints:
- Do not show two separate dialogs in sequence for dirty plus file-changed-on-disk.
- Do not check for file-changed-on-disk on every keystroke.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Span combines buffer data model and visible prompt behavior.
```

### F-027 - Text Encoding File Type And Read Only Reasons

```yaml
plan_unit_id: F-027
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor text behavior includes per-buffer undo/redo, selection and clipboard, optional word wrap, monospace font, UTF-8 editable text, line-ending preservation, explicit Save with the automatic save of F-163 as a choice, binary/read-only file handling, and user-visible read-only reasons.
gui_related: true
gui_classification_reason: This unit covers visible text behavior, decode errors, binary/read-only states, and editor settings.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: text_encoding_file_type_read_only_reasons
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0027
preserved_exact_tokens:
- Undo/redo
- Ctrl+Z
- Ctrl+Shift+Z
- Ctrl+Y
- Copy, Cut, Paste
- UTF-8
- Cannot decode as UTF-8
- Only on explicit Save
- Binary file -- cannot edit.
- Read-only on disk
- File too large
- read-only reason in UI
negative_constraints:
- No automatic save unless the person chose one in code.editing.autosave (F-163).
- Hex view is out of scope for MVP.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-028 - Large File Strategy And Limits

```yaml
plan_unit_id: F-028
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Large-file MVP uses truncated read-only view plus Load full file above the line threshold, enforces a 10 000-line default and 5 MB hard cap, offers read-only/system-editor alternatives above cap, and persists configurable editor thresholds.
gui_related: true
gui_classification_reason: This unit defines visible large-file affordances and settings.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: large_file_strategy_and_limits
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0028
preserved_exact_tokens:
- truncated view + "Load full file"
- 10 000 lines
- 5 MB
- File too large to edit
- View read-only (truncated)
- Open in system editor
- Large file threshold (lines)
- Hard cap (MB)
negative_constraints:
- Do not implement read-only virtualized editing in MVP unless needed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-029 - Editor Keyboard Shortcuts And Focus Policy

```yaml
plan_unit_id: F-029
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor focus handles Save, Close tab, Go to line, Next/Previous tab, Save As, and app/chat shortcut routing; floating editor windows handle editor shortcuts when any editor window has OS focus and open-file actions target/focus the floating editor.
  Amended 2026-10-09 (DL-180): floating editor windows retire with the File Editor strip (F-017), and the editor is the editor tab kind in a home panel (Plans/FinalGUISpec.md#F3-635, #F3-639); where an open-file action lands is F-090's and Plans/FinalGUISpec.md#F3-634's; the keys that close a tab and move between tabs, including next and previous tab, are the panel keyboard map of Plans/FinalGUISpec.md#F3-635, which gives Ctrl+Tab and Ctrl+Shift+Tab to recent tabs. Save, Go to line and Save As stay editor keys while focus is in an editor tab, and the dirty-tab prompt on close stays.
gui_related: true
gui_classification_reason: This unit covers user-visible keyboard shortcuts and floating-editor focus routing.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editor_keyboard_shortcuts_focus_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0029
preserved_exact_tokens:
- Ctrl+S
- Ctrl+W
- Ctrl+G
- Ctrl+Tab
- Ctrl+Shift+Tab
- Save As
- Floating editor
- OS focus
- open the file there
negative_constraints:
- When focus is elsewhere, app/chat shortcuts apply instead of editor shortcuts.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): floating editor windows and their focus routing retire; open-file actions follow F-090 and F3-634, and the tab navigation and close keys are F3-635''s panel keyboard map (Ctrl+Tab is recent tabs, not next tab).'
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
```

### F-030 - Editor Persistence Schema

```yaml
plan_unit_id: F-030
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor persistence stores open tab order, active tab index, scroll/cursor state, max tabs, session view state, layout/recent files, lazy-load restore behavior, persisted tab cap, dirty-buffer exit prompts, and recover-unsaved availability using redb-backed per-project/session keys without persisting full buffer content.
  Amended 2026-10-09 (DL-180): open tab order, the active tab, pinned and preview state and the panel layout (split groups, the active group and collapse) live in the v2 Home layout record, the only Home layout authority (Plans/storage-plan.md#SP-330), and the redb `tabs.{project_id}` and `active_tab.{project_id}` keys and the editor layout entry are superseded by it; buffers, per-tab scroll and cursor view state, session view state, recent files, lazy-load restore, the max-tabs and persisted-tab caps, the dirty-buffer exit prompt and recover-unsaved stay this unit's, and a tab they name is the panel's editor tab (Plans/FinalGUISpec.md#F3-635).
gui_related: true
gui_classification_reason: This unit defines persisted editor tab, cursor, and layout state visible across sessions.
split_recommended: true
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Editor persistence writes scroll and cursor state, session view state, recent files and lazy-load restore state, and never writes full buffer content as ordinary editor state."
- "Open tab order, the active tab, pinned and preview state and the panel layout live in the v2 Home layout record, the only Home layout authority, and the redb tabs and active_tab keys are superseded by it."
- "On the next start the editor restores its tabs lazily, and recover-unsaved availability is offered rather than a persisted buffer."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: editor_persistence_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0030
preserved_exact_tokens:
- tabs.{project_id}
- active_tab.{project_id}
- scroll_cursor.{project_id}.{path_hash}
- max_tabs
- session.{project_id}.{session_id}
- Do not persist full buffer content
- editor.max_persisted_tabs
- default `50`
- Dirty buffers on exit
- Recover unsaved
negative_constraints:
- Do not persist full buffer content as ordinary editor state.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): open tab order, the active tab, pinned and preview state and the editor layout move to the v2 Home layout record (SP-330); buffers, scroll and cursor view state, the tab caps, the exit prompt and recover-unsaved stay here.'
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Source span also contains transient state and accessibility requirements split into F-031.
```

### F-031 - Transient Editor States And Accessibility

```yaml
plan_unit_id: F-031
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Editor and File Manager surfaces show consistent transient UI states and support keyboard-only operation, focus indicators, logical focus order, screen-reader-friendly labels where available, and reduced-motion preferences.
gui_related: true
gui_classification_reason: This unit covers visible loading/error states and accessibility behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: transient_editor_states_and_accessibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0030
preserved_exact_tokens:
- Loading...
- Decoding...
- Cannot decode as UTF-8
- File not found
- Deleted
- Binary file
- File too large
- Indexing...
- Open failed
- keyboard-only use
- visible focus indicators
- logical focus order
- screen reader-friendly labels
- reduced-motion preferences
negative_constraints:
- Editor and File Manager must not be mouse-only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/FileManager.md
split_recommendation_reason: Split from persistence schema so accessibility and transient UI states are independently addressable.
```

### F-032 - Mention In Chat Identity Preserving References

```yaml
plan_unit_id: F-032
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The @ mention system is project-scoped and identity-preserving: invoking @ opens a picker rooted in
  active project context, sources can include recent/modified/folder/symbol results, inserted mentions
  preserve canonical file identity/path, and already-open references resolve to existing editor state.
  The app picker uses the chat folder and explicitly admitted directories; an explicit foreign
  Project/file pick follows T-185 read grants and preserves its source identity/read-only posture,
  never an ambient all-Project picker.
gui_related: true
gui_classification_reason: Although span_map inferred non-GUI, this unit governs the visible @ mention picker and chat navigation behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "@ opens a picker rooted in the active project context, and its results can come from recent, modified, folder and symbol-aware sources."
- "An inserted @ mention keeps the canonical file identity/path of the picked file, and a file already open resolves to its existing editor state."
- "A pick of a file from a foreign Project follows the read grants of that scope and keeps the source's identity and read-only posture."
- "The app picker lists the chat folder and the explicitly admitted directories, never every Project."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: mention_in_chat_identity_preserving_references
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0031
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- "@ mention"
- project-scoped
- identity-preserving
- recent files
- modified files
- folder navigation
- symbol-aware results
- canonical file identity/path
- Assistant and Interview chat surfaces
- existing editor state
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- GUI-related classification corrects span_map inference because this span defines visible chat picker/navigation behavior.
owner_hints:
- Plans/FileManager.md
```

### F-033 - File Manager Editor Chat Shared Project Integration

```yaml
plan_unit_id: F-033
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager, editor, and chat share one project context, @ mention uses the same file list as File
  Manager, and clicking a file path or code block in chat opens the file in the editor. Amended
  2026-10-09 (DL-180): a file path clicked in the chat opens by the same rules as the file tree
  (F-090): the panel's preview tab on a single click, revealed where it is when already open; what the
  chat opens is Plans/assistant-chat-design.md#ACD-500's and the rules are
  Plans/FinalGUISpec.md#F3-634's. The shared context may instead be an explicit app
  Computer/root/thread binding with null Project; selected foreign read references keep their own
  source scope and grant rather than rebinding the active editor.
gui_related: true
gui_classification_reason: Although span_map inferred non-GUI, this unit governs visible click-to-open integration between chat and editor.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A single click on a file path in chat opens it in the panel preview tab by the file tree rules, a path already open is revealed where it is instead of opened twice, and with Preview Tabs off the same click opens the file kept."
- "@ mention resolves against the same file list the File Manager shows, so both name the same project files."
- "A selected foreign read reference keeps its own source scope and grant instead of rebinding the active editor."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: file_manager_editor_chat_shared_project_integration
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0032
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- same project context
- "@ mention resolution"
- same file list
- single source of truth for project files
- Clicking a file path or code block in chat opens the file in the editor
- §5
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): chat file opens follow the one opening module (F3-634, ACD-500).'
owner_boundary_notes:
- GUI-related classification corrects span_map inference because this span defines visible click-to-open behavior.
owner_hints:
- Plans/FileManager.md
```

### F-034 - Identity-Based Open Routing And Worktree File Realization

```yaml
plan_unit_id: F-034
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager owns identity-based file-open routing: route_target paths resolve through Contracts_V0
  route/open semantics, opened files bind to the active worktree execution_unit_context, and chat
  file-edit cards open the worktree filesystem path resolved from working_directory + relative_path
  without a special rewrite layer. Amended 2026-10-09 (DL-180): which home panel an opened file lands
  in is decided by the one opening module (Plans/FinalGUISpec.md#F3-634) from the placement fields of
  Plans/Contracts_V0.md#CV-360, never by an editor panel or group target; route_target resolution and
  worktree binding are unchanged. App files use recorded absolute Computer/root/file/version identity
  in the scope-aware execution context; no main worktree or Project is inferred when unbound.
gui_related: true
gui_classification_reason: >-
  This unit governs visible file/editor open behavior from GUI, CLI, chat cards, and internal
  routing.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: identity_based_open_routing_and_worktree_file_realization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0033
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- "route_target"
- "github://owner/repo/file.md"
- "execution_unit_context"
- "working_directory + relative_path"
- "to-open"
- "real file on disk"
- "worktree path"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): editor panel and editor group targets no longer route an open; placement is CV-360 and F3-634.'
owner_boundary_notes:
- "Contracts_V0 owns shared route/open semantics; FileManager realizes workspace file opens rather than raw route_target reads."
owner_hints:
- "Plans/FileManager.md"
```

### F-035 - Artifact Identity Storage And Approval-Scoped Open Visibility

```yaml
plan_unit_id: F-035
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Artifact opens are identity-backed and approval-scoped: artifacts are stored by content hash
  with concern_id, route_target, artifact_type, and timestamp identity, raw paths are deprecated,
  and the GUI open-file list filters by active execution_role and approval_scope.
gui_related: true
gui_classification_reason: >-
  This unit affects the GUI open-file list and approval-scoped visibility of opened files and
  artifacts.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "An artifact opened under a restricted approval scope is absent from the open-file list for a viewer whose active execution_role and approval_scope do not admit it."
- "On a current identity-backed artifact open, the stored artifact is addressed by content hash and the index identifies it by concern_id, route_target, artifact_type and timestamp."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: artifact_identity_storage_and_approval_scoped_open_visibility
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0033"
preserved_exact_tokens:
- "content hash"
- "(concern_id, route_target, artifact_type, timestamp)"
- "raw paths are deprecated"
- "execution_role"
- "approval_scope"
- "Open-file visibility"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "Raw paths are deprecated for artifact identity."
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-036 - Route Target And OpenFile Boundary Rules

```yaml
plan_unit_id: F-036
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Route/open handling keeps Contracts_V0 as owner for canonical route_target and OpenSubject
  contracts, keeps Crosswalk limited to primitive boundary ownership, and keeps OpenFile narrow as
  a filesystem/editor realization for path, optional line/range, target_group, navigation, and
  workspace file paths. Amended 2026-10-09 (DL-180): `target_editor_panel_id`, `target_editor_group_id` and
  `target_group` no longer select a home panel; the placement fields `where`, `mode`, `by` and `background` travel
  beside OpenFile on the open route, never inside its identity (Plans/Contracts_V0.md#CV-360), and OpenFile stays
  the narrow file realization.
gui_related: false
gui_classification_reason: >-
  This unit defines routing and owner-boundary contracts rather than visual presentation.
split_recommended: false
depends_on: [DL-180]
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: route_target_and_openfile_boundary_rules
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0034"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0035"
preserved_exact_tokens:
- "route_target"
- "OpenSubject"
- "Crosswalk"
- "OpenFile { path, line?, range?, target_editor_panel_id?, target_editor_group_id?, target_group? }"
- "open-file"
- "file-open"
- "/navigation"
- "line /range"
- "target_group"
negative_constraints:
- "OpenFile must not become the owner for every openable object."
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-09 (DL-180): the editor panel and group target fields of OpenFile are retired as home placement; CV-360 carries placement.'
owner_boundary_notes:
- "Contracts_V0 owns route_target and OpenSubject; Crosswalk owns primitive boundary ownership; FileManager owns narrow workspace-file realization."
owner_hints:
- "Plans/FileManager.md"
```

### F-037 - OpenArtifact Attempt-Native Resolution

```yaml
plan_unit_id: F-037
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  OpenArtifact resolves identity-native runtime-artifact opens by artifact_id first, then follows
  envelope references to content_ref, linked_artifact_id, logical_artifact_id, receipt-like refs,
  attempt-level evidence lineage, and Source Control, GitHub, Docker, or Kubernetes surfaces when
  relevant.
gui_related: false
gui_classification_reason: >-
  This unit defines artifact identity resolution and runtime envelope linkage.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: openartifact_attempt_native_resolution
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0035"
preserved_exact_tokens:
- "OpenArtifact"
- "artifact_id"
- "content_ref"
- "linked_artifact_id"
- "logical_artifact_id"
- "receipt-like refs"
- "attempt-level"
- "run_id"
- "node_id"
- "thread_id"
- "attempt_id"
- "task_id"
negative_constraints: []
compatibility_only_notes:
- "task_id remains legacy /compatibility display metadata, not the primary execution anchor."
stale_retired_dispositions: []
owner_boundary_notes:
- "Runtime artifact envelopes carry run_id, node_id, thread_id, attempt_id, and artifact_id."
owner_hints:
- "Plans/FileManager.md"
```

### F-038 - Route Open Ref Family Separation

```yaml
plan_unit_id: F-038
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager route/open handling keeps inspection detail refs, report evidence refs, provenance
  source refs, receipt external-operation refs, and navigation deep-link refs distinct as inputs
  to OpenSubject, OpenArtifact, or workspace-file realization.
gui_related: false
gui_classification_reason: >-
  This unit defines route/open taxonomy and identity boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: route_open_ref_family_separation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0035"
preserved_exact_tokens:
- "/detail"
- "/evidence"
- "/source"
- "/external-operation"
- "/deep-link"
- "OpenSubject"
- "OpenArtifact"
- "workspace-file realization"
- "subject_id"
- "object_kind/object_id"
negative_constraints: []
compatibility_only_notes:
- "Normalize legacy /special-case IDs into subject_id or object_kind/object_id before open/navigation handling."
stale_retired_dispositions: []
owner_boundary_notes:
- "FileManager consumes route_target and subject_id identity without collapsing ref families under one loose link idea."
owner_hints:
- "Plans/FileManager.md"
```

### F-039 - File And Artifact Open Recovery Classification

```yaml
plan_unit_id: F-039
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Broken file paths or unreachable route_targets log visibility deferral, emit a navigable concern
  error, provide a fallback route when primary routing is unavailable, and classify remote SSH
  open/save/list/search failures before recovery while preserving network, permission, and
  not-found distinctions in Search/FileManager UI state.
gui_related: true
gui_classification_reason: >-
  This unit governs navigable user-visible recovery state for broken file, artifact, Search, and
  remote SSH access.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: file_and_artifact_open_recovery_classification
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0036"
preserved_exact_tokens:
- "visibility deferral"
- "navigable error"
- "workspace://project/concern"
- "cmd.search.find_in_files"
- "cmd.search.open_result"
- "network_blocked_by_policy"
- "host_unreachable"
- "host_untrusted"
- "permission_denied"
- "path_not_found"
- "File not found"
- "remote /SSH"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Search owns cmd.search.find_in_files and cmd.search.open_result; FileManager records route/open recovery state."
owner_hints:
- "Plans/FileManager.md"
split_recommendation_reason: >-
  The span mixes backend recovery classification with user-visible Search/FileManager UI state;
  both remain source-preserved in one unit for this standardization pass.
```

### F-040 - Terminal And Browser Tab Identity Separation

```yaml
plan_unit_id: F-040
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager consumes terminal and browser tab ownership without collapsing them: terminal tabs
  use terminal_tab_id, terminal_pane_id, and terminal_session_id from the terminal model, browser
  tabs use browser-session identity from browser owner docs, and pinning, capability badges, and
  labels keep the state separate.
  Amended 2026-10-09 (DL-180, DL-181): a terminal is one session per tab, with no panes (Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180); terminal_tab_id holds the panel tab id (`terminal:<session>`, Plans/FinalGUISpec.md#F3-635), terminal_pane_id retires, and terminal_session_id stays the session identity. Terminal and browser tabs stay separate kinds.
gui_related: true
gui_classification_reason: >-
  This unit governs visible tabs, labels, pinning, and capability badges.
split_recommended: false
depends_on: [DL-180, DL-181]
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: terminal_and_browser_tab_identity_separation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0037"
preserved_exact_tokens:
- "terminal_tab_id"
- "terminal_pane_id"
- "terminal_session_id"
- "browser-session identity"
- "Pinning"
- "capability badges"
- "tab labels"
- "/cap/browser-tab"
- "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "The source shorthand /cap/browser-tab is retired as an ambiguous combined concept rather than a live tab type."
- "Amended 2026-10-09 (DL-180, DL-181): terminal_pane_id is retired with panes; terminal_tab_id holds the panel tab id."
owner_boundary_notes:
- "Terminal and browser owner docs define their respective tab/session identity models."
owner_hints:
- "Plans/FileManager.md"
```

### F-041 - Live Section 10-12 Ownership Restoration

```yaml
plan_unit_id: F-041
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The old restore missing §10-§12 placeholder is retired; sections 10, 11, and 12 are live owner
  sections for editor navigation, file-tree action handoff, and Source Control review behavior and
  are not optional appendices.
gui_related: false
gui_classification_reason: >-
  This unit records canonical owner-section restoration and stale placeholder retirement.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: live_section_10_12_ownership_restoration
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0038"
preserved_exact_tokens:
- "restore missing §10-§12"
- "Sections 10, 11, and 12"
- "editor navigation"
- "file-tree action handoff"
- "Source Control review behavior"
- "not optional appendices"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "The old placeholder restore missing §10-§12 is retired."
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-042 - Breadcrumb And Outline LSP Fallback

```yaml
plan_unit_id: F-042
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The editor breadcrumb strip and outline rail chrome are retired per Jared's 2026-07-16
  decision; no breadcrumb or outline chrome renders in the editor. FileManager continues to own
  the underlying symbol data pipeline: available LSP data uses documentSymbol, fallback uses
  heuristic or regex outline data, and degraded state is labeled when LSP is unavailable, with
  that data available to search and navigation consumers. Retired lineage (kept findable): the
  prior contract had FileManager own the editor breadcrumb strip and outline surfaces.
gui_related: true
gui_classification_reason: >-
  This unit governs visible editor breadcrumb and outline surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: breadcrumb_and_outline_lsp_fallback
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0039"
preserved_exact_tokens:
- "breadcrumb strip"
- "outline"
- "documentSymbol"
- "heuristic or regex outline data"
- "degraded state"
- "LSP"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-043 - Editor Surface Seams And Strong Preview Coverage

```yaml
plan_unit_id: F-043
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager keeps broad editor meta-findings canonical, preserves sparse implementation seams as
  visible product seams, keeps image and HTML/browser preview coverage explicit, keeps cmd.browser
  command routing with the browser command family, and shares click-to-open from files-touched,
  Read:, and Edited: entries with assistant-chat-design.
gui_related: true
gui_classification_reason: >-
  This unit carries user-visible editor, preview, browser, and chat routing surface boundaries.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: editor_surface_seams_and_strong_preview_coverage
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0039"
preserved_exact_tokens:
- "/buffers"
- "/dirty"
- "/drop"
- "image /HTML preview"
- "rename"
- "delete"
- "duplicate"
- "/compare"
- "patch/conflict handling"
- "symbol-index fallback"
- "remote SSH/LSP"
- "cmd.browser"
- "cmd.browser.*"
- "files-touched"
- "Read:"
- "Edited:"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Browser preview and cmd.browser routing belong to the browser owner docs; click-to-open from chat entries is shared with assistant-chat-design.md."
owner_hints:
- "Plans/FileManager.md"
split_recommendation_reason: >-
  The span mixes strong existing preview coverage, sparse editor seams, and cross-doc browser/chat
  routing boundaries; later implementation may split those surfaces.
```

### F-044 - Go To Symbol Owner And Fallbacks

```yaml
plan_unit_id: F-044
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager §10.2 is the canonical owner for Go to symbol; command-palette and quick-open symbol
  picker behavior uses documentSymbol and workspace/symbol when LSP is available and heuristic,
  regex, or indexed symbol fallbacks when it is not.
gui_related: true
gui_classification_reason: >-
  This unit governs command-palette and quick-open symbol picker behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: go_to_symbol_owner_and_fallbacks
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0040"
preserved_exact_tokens:
- "FileManager §10.2"
- "Go to symbol"
- "command-palette"
- "quick-open symbol picker"
- "documentSymbol"
- "workspace/symbol"
- "heuristic, regex, or indexed symbol fallback"
- "FileManager §10.9"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- "References to FileManager §10.9 as the Go to symbol owner are stale and must be corrected rather than inventing a new §10.9 owner."
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-045 - Symbol Index Status Search Boundary

```yaml
plan_unit_id: F-045
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Symbol-index /status language in FileManager is scoped to Go to symbol and semantic navigation;
  FileManager consumes search results and fallback labels while grep and Search regex acceleration
  stay under Tools and storage-plan.
gui_related: true
gui_classification_reason: >-
  This unit governs visible symbol-index status and fallback labels while preserving Search
  ownership boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: symbol_index_status_search_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0040"
preserved_exact_tokens:
- "symbol-index /status"
- "/FileManager.md"
- "grep"
- "Search regex acceleration"
- "Tools"
- "storage-plan"
- "fallback labels"
negative_constraints:
- "Symbol-index /status language must not imply that the regex index owns File Manager search or symbol indexing."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Search and grep acceleration remain under Tools and storage-plan; FileManager consumes results and labels."
owner_hints:
- "Plans/FileManager.md"
```

### F-046 - Diagnostics Gutter And Change Marker Projection

```yaml
plan_unit_id: F-046
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Diagnostics, gutter markers, and editor change markers render in the editor surface, consume LSP
  or fallback projections, and preserve open-file identity from §4.1.
gui_related: true
gui_classification_reason: >-
  Diagnostics, gutter markers, and change markers are visible editor projections.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: diagnostics_gutter_and_change_marker_projection
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0041"
preserved_exact_tokens:
- "Diagnostics"
- "gutter markers"
- "editor change markers"
- "LSP"
- "fallback projections"
- "§4.1"
- "open-file identity"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-047 - Editor Semantic Actions And FileSafe Mutation Boundary

```yaml
plan_unit_id: F-047
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Definition, references, hover, code actions, formatting, rename, and apply-edit flows route
  through the FileManager editor surface, with FileSafe used whenever a mutation is applied.
gui_related: true
gui_classification_reason: >-
  Definition, hover, code action, formatting, rename, and apply-edit flows are visible editor
  actions.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "When a supported code action applies an edit from the FileManager editor, the mutation goes through FileSafe."
- "For a focused file without an available language server, the editor offers no LSP code actions. If a code-action request times out, the editor hides those actions."
- "For an available language server that supports definition, references and hover on the focused file, those semantic actions route through the FileManager editor surface."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: editor_semantic_actions_and_filesafe_mutation_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0042"
preserved_exact_tokens:
- "Definition"
- "references"
- "hover"
- "code actions"
- "formatting"
- "rename"
- "apply-edit"
- "FileSafe"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-048 - Add To Assistant Chat File Reference Lock

```yaml
plan_unit_id: F-048
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager owns the file-tree action surface, and cmd.chat.add_file_reference is a lock: Add to
  Assistant Chat inserts a visible file reference chip into the active composer or thread context,
  this alias is file-only and rejects a folder, and folder attachment is added through
  cmd.chat.attachment.add with semantic_kind folder.
gui_related: true
gui_classification_reason: >-
  This unit governs the visible Add to Assistant Chat action and composer reference chip.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: add_to_assistant_chat_file_reference_lock
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0043"
preserved_exact_tokens:
- "cmd.chat.add_file_reference"
- "lock, not a recommendation"
- "Add to Assistant Chat"
- "visible file reference chip"
- "active composer/thread context"
- "file-only in MVP"
- "folder insertion goes through cmd.chat.attachment.add"
negative_constraints:
- "Add to Assistant Chat must not inline full file contents as a hidden side effect."
- "Folder insertion must not use this file-only alias; it uses cmd.chat.attachment.add with semantic_kind folder."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-049 - Search Entrypoint Delegation

```yaml
plan_unit_id: F-049
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Search entrypoints from command palette, keyboard shortcuts, Search panel chrome, and context
  menus normalize to the Search-owned cmd.search.* family; FileManager may reveal or open selected
  file results but must not duplicate Search semantics under file-manager-local or legacy
  /chat/lsp-local names.
gui_related: true
gui_classification_reason: >-
  This unit governs command palette, keyboard shortcut, Search panel, and context-menu entrypoints
  visible to users.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: search_entrypoint_delegation
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0043"
preserved_exact_tokens:
- "cmd.search.*"
- "Search panel chrome"
- "command palette"
- "keyboard shortcuts"
- "context menus"
- "file-manager-local"
- "/chat/lsp-local"
negative_constraints:
- "FileManager must not duplicate search semantics under file-manager-local or legacy /chat/lsp-local names."
compatibility_only_notes:
- "Legacy /chat/lsp-local search semantics normalize to Search-owned cmd.search.* behavior."
stale_retired_dispositions: []
owner_boundary_notes:
- "Search owns search semantics; FileManager may reveal or open selected file results."
owner_hints:
- "Plans/FileManager.md"
```

### F-050 - Canonical File Tree Action Catalog

```yaml
plan_unit_id: F-050
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File-tree context menus expose create, rename, delete, copy path, Add to Assistant Chat, Open in
  Terminal, Open With, Save Local Copy, compare, and reveal actions through canonical cmd.file.*,
  cmd.chat.*, and related command IDs rather than ad hoc UI callbacks.
gui_related: true
gui_classification_reason: >-
  This unit governs visible file-tree context menu actions and command IDs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: canonical_file_tree_action_catalog
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0044"
preserved_exact_tokens:
- "create"
- "rename"
- "delete"
- "copy path"
- "Add to Assistant Chat"
- "Open in Terminal"
- "Open With"
- "Save Local Copy"
- "compare"
- "reveal"
- "cmd.file.*"
- "cmd.chat.*"
negative_constraints:
- "File-tree actions must use canonical command IDs rather than ad hoc UI callbacks."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-051 - Tree Node Clipboard And Menu Semantics

```yaml
plan_unit_id: F-051
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Tree-level and tree-node menus include clipboard, path, chat, Open With, Download / Save Local
  Copy, and reveal actions; tree Copy/Cut/Paste uses a dedicated file-operation clipboard model
  where Copy duplicates on paste, Cut marks a pending move, paste targets are folder or project
  root, and validation/conflict handling reuse drag/drop rules.
gui_related: true
gui_classification_reason: >-
  This unit governs visible tree-node menu and clipboard behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: tree_node_clipboard_and_menu_semantics
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0044"
preserved_exact_tokens:
- "Copy / Cut / Paste"
- "Copy relative path"
- "/open-containing-folder"
- "Download / Save Local Copy"
- "Save As"
- "tree copy/cut/paste"
- "/export"
- "dedicated file-operation clipboard model"
- "Copy duplicates on paste"
- "Cut marks a pending move"
- "system-default"
negative_constraints: []
compatibility_only_notes:
- "system-default remains a separate future handoff rather than part of the MVP PM-native target set."
stale_retired_dispositions: []
owner_boundary_notes:
- "Save As remains editor-oriented; tree copy/cut/paste and export flows use copy-vs-move and transfer semantics."
owner_hints:
- "Plans/FileManager.md"
```

### F-052 - Transfer Engine Progress And Hardening

```yaml
plan_unit_id: F-052
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Clipboard, drag/drop, upload, download, and archive flows reuse File Manager transfer contracts
  and keep path hardening, read-only state, and transfer progress explicit.
gui_related: true
gui_classification_reason: >-
  This unit has visible transfer progress and read-only-state implications.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: transfer_engine_progress_and_hardening
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0045"
preserved_exact_tokens:
- "Clipboard"
- "drag/drop"
- "upload"
- "download"
- "archive"
- "File Manager transfer contracts"
- "path hardening"
- "read-only state"
- "transfer progress explicit"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-053 - Local Tree Filter And Current File Reveal

```yaml
plan_unit_id: F-053
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The local tree filter is a File Manager filter/type-ahead rather than semantic search, and
  current-file reveal uses the open-file contract and may reveal an existing tree node instead of
  opening a duplicate buffer.
gui_related: true
gui_classification_reason: >-
  This unit governs visible File Manager filter/type-ahead and current-file reveal behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: local_tree_filter_and_current_file_reveal
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0046"
preserved_exact_tokens:
- "local tree filter"
- "filter/type-ahead"
- "not semantic search"
- "Current-file reveal"
- "open-file contract"
- "existing tree node"
- "duplicate buffer"
negative_constraints:
- "The local tree filter must not become semantic search."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-054 - PM-Native Open With Target Enum

```yaml
plan_unit_id: F-054
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  cmd.file.open_with is the PM-native Open With command for MVP editor and preview targets; Open
  With… resolves to exactly source_editor, image_viewer, workspace_preview, detached_preview, or
  diff_review rather than a hidden preview host or system-default fallback.
gui_related: true
gui_classification_reason: >-
  This unit governs the visible Open With chooser label and PM-native target set.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: pm_native_open_with_target_enum
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0047"
preserved_exact_tokens:
- "cmd.file.open_with"
- "source_editor"
- "image_viewer"
- "workspace_preview"
- "detached_preview"
- "diff_review"
- "Open With…"
- "system_default"
- "cmd.file.open_in_system_default"
negative_constraints:
- "system_default is not part of the canonical MVP target enum for cmd.file.open_with."
- "Open With… must not resolve to a hidden preview host or system-default fallback."
compatibility_only_notes:
- "Future OS handoff must use a separate explicit command such as cmd.file.open_in_system_default."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-055 - Save Local Copy Copy-Out Flow

```yaml
plan_unit_id: F-055
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  cmd.file.save_local_copy is the explicit Download / Save Local Copy copy-out flow for workspace
  nodes: it exports a readable source to a user-chosen local destination without changing
  project-relative path identity, is the remote-to-local escape hatch for remote projects, and
  remains distinct from tree Copy/Paste, editor Save As, or moving into the workspace.
gui_related: true
gui_classification_reason: >-
  This unit governs visible Download / Save Local Copy export behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: save_local_copy_copy_out_flow
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0047"
preserved_exact_tokens:
- "cmd.file.save_local_copy"
- "Download / Save Local Copy"
- "/copy-out"
- "user-chosen local destination"
- "project-relative path identity"
- "remote-to-local escape hatch"
- "tree Copy/Paste"
- "editor Save As"
- "move into the workspace"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Save Local Copy does not change the node project-relative path identity."
owner_hints:
- "Plans/FileManager.md"
```

### F-056 - Source Control Handoff Command Boundary

```yaml
plan_unit_id: F-056
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Source Control handoff from FileManager keeps file identity, worktree identity, and compare
  targets explicit; handoff prose cannot leave unresolved clarification conditions and must either
  route through a canonical command or record the behavior as out of scope for the current
  surface.
gui_related: false
gui_classification_reason: >-
  This unit defines command/routing boundary and owner handoff rules.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: source_control_handoff_command_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0048"
preserved_exact_tokens:
- "file identity"
- "worktree identity"
- "compare targets"
- "if needed"
- "only if clarification text is needed"
- "canonical command"
- "out of scope"
negative_constraints:
- "Handoff prose must not leave unresolved if needed or only if clarification text is needed conditions."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Source Control handoff either routes through a canonical command or is out of scope for the FileManager surface."
owner_hints:
- "Plans/FileManager.md"
```

### F-057 - File Tree Source Control Entry Points

```yaml
plan_unit_id: F-057
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The file tree may expose Source Control status, Open in Source Control, Open diff, and Open
  compare entrypoints, but repository state ownership remains with Source Control and worktree
  contracts, with file identity, active repo_id, worktree_id, and compare target handed off
  explicitly.
gui_related: true
gui_classification_reason: >-
  This unit governs visible file-tree Source Control status, compare, and diff entrypoints.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: file_tree_source_control_entry_points
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0049"
preserved_exact_tokens:
- "Source Control status"
- "Open in Source Control"
- "Open diff"
- "Open compare"
- "repo_id"
- "worktree_id"
- "compare target"
- "branch/history/worktree ownership"
negative_constraints:
- "File/file-manager surfaces must not absorb branch/history/worktree ownership or invent a file-surface history model."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Repository state remains with Source Control and worktree contracts."
owner_hints:
- "Plans/FileManager.md"
```

### F-058 - Diff Review Surface Ownership Split

```yaml
plan_unit_id: F-058
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Diff and review ownership is split across chat inline operation cards, File Editor and compare
  source-level viewing, FileManager preview/open entrypoints, FileSafe mutation safety and
  restore-before-rerun enforcement, Source Control git-native ownership, docked editor review,
  optional detached review windows, Source Control side panel pivots, compact chat preview/audit,
  and editor gutter or scrollbar state feedback.
gui_related: true
gui_classification_reason: >-
  This unit governs visible diff/review, chat, Source Control panel, editor gutter, and detached
  review surfaces.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Git stage, unstage and discard stay with Source Control, while review of the same change is offered in the docked editor review surface."
- "A change opened for review from a FileManager entrypoint lands in the compare source-level view, with the editor gutter or scrollbar showing change-marker feedback."
- "A rerun of a FileSafe-blocked mutation that preserved local work runs as restore_safe_point_then_retry, so the safe-point restore happens before the retry and no other rerun path is taken."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: diff_review_surface_ownership_split
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0049"
preserved_exact_tokens:
- "files changed"
- "code diffs"
- "/diff"
- "/focus"
- "/subjects"
- "preview-generated edits"
- "Open diff"
- "Open compare"
- "/file-manager"
- "/file-manager/source-control"
- "/history/worktree"
- "restore-before-rerun"
- "history/graph/worktree"
- "heat-map summaries"
- "change-marker state-feedback"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Chat owns inline operation cards; File Editor and compare own source-level viewing; FileSafe owns mutation safety; Source Control remains the git-native owner."
owner_hints:
- "Plans/FileManager.md"
split_recommendation_reason: >-
  The span intentionally mixes FileManager entrypoints, FileSafe mutation safety, Source Control
  ownership, chat previews, and detailed review surfaces; later implementation may split by owner
  surface.
```

### F-059 - Compare Target Defaults And Choice Surfacing

```yaml
plan_unit_id: F-059
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Compare targets default from active worktree and source-control state, and ambiguous compare
  targets must surface choices instead of silently selecting a stale branch, remote, or generated
  artifact.
gui_related: true
gui_classification_reason: >-
  This unit requires ambiguous compare choices to surface to the user.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: compare_target_defaults_and_choice_surfacing
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0050"
preserved_exact_tokens:
- "Compare targets"
- "active worktree"
- "source-control state"
- "stale branch"
- "remote"
- "generated artifact"
negative_constraints:
- "Ambiguous compare targets must surface choices instead of silently selecting a stale branch, remote, or generated artifact."
compatibility_only_notes: []
stale_retired_dispositions:
- "Silent stale branch, remote, or generated-artifact selection is disallowed."
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-060 - Hunk Conflict And Diff Search Launch Boundary

```yaml
plan_unit_id: F-060
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Hunk actions and conflict review use diff/review owner contracts; FileManager may launch or
  reveal stage, unstage, discard, apply, expand/collapse, search-within-diff, and
  conflict-resolution review flows but does not bypass review policy.
gui_related: true
gui_classification_reason: >-
  This unit governs visible hunk action, conflict review, and diff-local search entrypoints.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: hunk_conflict_and_diff_search_launch_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0051"
preserved_exact_tokens:
- "hunk actions"
- "conflict review"
- "Stage"
- "unstage"
- "discard"
- "apply"
- "expand/collapse"
- "search-within-diff"
- "conflict-resolution review UX"
negative_constraints:
- "FileManager may launch or reveal review flows but must not bypass review policy."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "Diff/review owner contracts own hunk actions and conflict review behavior."
owner_hints:
- "Plans/FileManager.md"
```

### F-061 - Hunk Catalog Reconciliation Owners

```yaml
plan_unit_id: F-061
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager diff/review entrypoints preserve later reconciliation ownership across
  GitHub_Integration.md, UI_Command_Catalog.md cmd.git coverage, assistant-chat-design.md
  cmd.chat.revert defaults and chat-thread diff exposure, and the hunk catalog; if merge strategy
  is unavailable, the surface shows conflict UI or rejects instead of silently applying.
gui_related: true
gui_classification_reason: >-
  This unit governs visible hunk/review command UX and cross-owner command routing.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: hunk_catalog_reconciliation_owners
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0051"
preserved_exact_tokens:
- "GitHub_Integration.md"
- "UI_Command_Catalog.md"
- "cmd.git"
- "cmd.git.*"
- "assistant-chat-design.md"
- "cmd.chat.revert"
- "/apply/review/conflict"
- "/reject/stage/unstage/revert/collapse"
- "/unstage"
- "/comments"
- "/reanchor"
- "large-directory-safe review loading"
- "/file-manager"
- "/unstaged/conflicted"
negative_constraints:
- "If merge strategy is unavailable, the surface must show conflict UI or reject rather than silently applying."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "GitHub_Integration.md owns compare-target defaults, hunk actions, conflict review, and diff-local search; UI_Command_Catalog.md owns cmd.git coverage; assistant-chat-design.md owns cmd.chat.revert defaults and chat-thread diff exposure."
owner_hints:
- "Plans/FileManager.md"
split_recommendation_reason: >-
  This span carries multiple owner-doc reconciliation boundaries for hunk actions, command
  catalog, chat revert, and conflict UI.
```

### F-062 - Change Marker Projection And Exact Revert Identity

```yaml
plan_unit_id: F-062
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Change markers in the editor are visual projections over source-control and FileSafe state, and
  revert actions identify the exact file, hunk, or persisted mutation being reverted.
gui_related: true
gui_classification_reason: >-
  Change markers and revert actions are visible editor/review behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: change_marker_projection_and_exact_revert_identity
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0052"
preserved_exact_tokens:
- "Change markers"
- "visual projections"
- "source-control"
- "FileSafe state"
- "exact file"
- "hunk"
- "persisted mutation"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-063 - Git Mutations Versus Restore History Boundary

```yaml
plan_unit_id: F-063
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Git source-control discard, compare, and stage actions are not ordinary editor undo; restore
  points, rollback, and revert-last-agent-edit remain explicit restore-history actions,
  diff-specific projections are required over compare state, and
  conflicted/staged/unstaged/reverted feedback stays visually distinct without creating a new
  persistent heat-map class.
gui_related: true
gui_classification_reason: >-
  This unit governs visible undo/revert controls, git-panel affordances, heat maps, and change
  markers.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "A git discard, compare or stage stays outside the ordinary editor undo, so undo and redo never step through a staged change."
- "Restore points, rollback and revert-last-agent-edit appear as explicit restore-history actions and are not hidden behind git-panel affordances."
- "A conflicted file keeps its conflicted marker, over staged and unstaged styling, until the conflict is resolved."
- "A revert or restore outcome adds no new persistent heat-map class; the existing diff-specific heat-map and change-marker classes carry that feedback."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: git_mutations_versus_restore_history_boundary
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0052"
preserved_exact_tokens:
- "Git/source-control discard/compare/stage"
- "ordinary editor undo"
- "Restore points"
- "rollback"
- "revert-last-agent-edit"
- "diff-specific heat-map/change-marker"
- "diff-edit"
- "per-hunk controls"
- "open-in-diff"
- "scrollbar change-marker"
- "Conflicted markers"
- "staged and unstaged"
- "toast/banner"
- "persistent heat-map class"
negative_constraints:
- "Git/source-control discard/compare/stage actions are not ordinary editor undo."
- "Restore points, rollback, and revert-last-agent-edit must not be hidden behind git-panel affordances."
- "Conflicted markers override staged/unstaged styling until resolved."
- "Revert/restore outcomes MUST NOT create a new persistent heat-map class."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-064 - Diff-Affecting Taxonomy And Restore Event Refresh

```yaml
plan_unit_id: F-064
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The diff-affecting taxonomy distinguishes source-buffer edits, git mutations, and
  restore/rollback actions, and those actions resolve to confirmed restore events that refresh
  affected buffers rather than popping a local editor stack.
gui_related: true
gui_classification_reason: >-
  This unit governs source-buffer refresh and review-state feedback after diff-affecting actions.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Typing in a writable source buffer outside recovery replay creates buffer-local undo history. Staging a change is a Git action."
- "A confirmed Restore to… affecting multiple open buffers refreshes those buffers from the backend without consuming their local undo stacks."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: diff_affecting_taxonomy_and_restore_event_refresh
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0052"
preserved_exact_tokens:
- "source-buffer edits"
- "typing"
- "preview-originated bounded patch apply"
- "assistant patch apply"
- "conflict-result text edits"
- "stage"
- "unstage"
- "discard"
- "stash push/pop"
- "mark conflict resolved"
- "Restore to…"
- "checkpoint restore"
- "rewind"
- "rollback"
- "confirmed restore events"
- "refresh affected buffers"
negative_constraints:
- "Diff-affecting restore events refresh affected buffers rather than popping a local editor stack."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-065 - Diff Undo Scope And Chat Diff Affordances

```yaml
plan_unit_id: F-065
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Diff undo/redo scope remains action-class based and never collapses into one global editor undo
  stack; chat routing exposes files-touched strip, diff card, open-in-editor, and open-in-diff as
  distinct affordances, revert scope is declared as last edit, last turn, per-file, or per-thread,
  and GUI ownership remains split across docked editor diff, detached review, Source Control
  side-panel state, scrollbar heat-map, gutter markers, and dirty/staged/conflicted/reverted
  feedback loops.
gui_related: true
gui_classification_reason: >-
  This unit governs visible chat, diff, editor affordances and undo scope declarations.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "Diff undo and redo stay scoped by action class and never collapse into the editor global undo stack, while a revert of the last assistant turn restores that whole turn through backend history."
- "Chat routing exposes the files-touched strip, the diff card, open-in-editor and open-in-diff as distinct affordances."
- "A revert declares its scope as last edit, last turn, per-file or per-thread."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: diff_undo_scope_and_chat_diff_affordances
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0052"
preserved_exact_tokens:
- "single-file assistant edits"
- "multi-file assistant edits"
- "hunk-level Git actions"
- "patch-apply / preview-apply actions"
- "conflict-resolution actions"
- "one global editor undo stack"
- "files-touched strip"
- "diff card"
- "open-in-editor"
- "open-in-diff"
- "last edit"
- "last turn"
- "per-file"
- "per-thread"
- "docked editor diff"
- "detached review window"
- "Source Control side-panel pivot"
- "scrollbar heat-map"
- "dirty / staged / conflicted / reverted feedback loops"
negative_constraints:
- "Diff undo/redo actions never collapse into one global editor undo stack."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- "GUI ownership remains split across docked editor diff, detached review window, Source Control side-panel pivot/selection state, scrollbar heat-map/gutter change markers, and dirty/staged/conflicted/reverted feedback loops."
owner_hints:
- "Plans/FileManager.md"
split_recommendation_reason: >-
  The span mixes action-class undo grouping, chat routing affordances, revert scope labels, and
  GUI surface ownership.
```

### F-066 - Runtime Artifact Open By Identity Addendum

```yaml
plan_unit_id: F-066
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The Runtime Artifact Open-by-Identity Consolidation Addendum makes runtime artifacts
  attempt-native by default with artifact identity, routing refs, content refs, and provider/usage
  linkage, and resolves artifact open flows by artifact_id before linked envelope refs.
gui_related: false
gui_classification_reason: >-
  This addendum defines runtime artifact identity resolution rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "The covered source span remains losslessly available for exact-text audit."
- "The behavior is addressable through this fine-grained PlanUnit instead of broad F-001 coverage."
- "ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: runtime_artifact_open_by_identity_addendum
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0053"
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0054"
preserved_exact_tokens:
- "Runtime Artifact Open-by-Identity Consolidation Addendum (2026-03-09)"
- "attempt-native"
- "artifact identity"
- "routing refs"
- "content refs"
- "provider/usage linkage"
- "artifact_id"
- "linked envelope refs"
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FileManager.md"
```

### F-001 - File Manager Retired Source-Preserving Bridge

```yaml
plan_unit_id: F-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The former FileManager source-preserving bridge is retired after Phase 2B atomized
  FileManager-S0001 through FileManager-S0054 into F-002 through F-066 and structurally
  dispositioned the owner map, PlanUnits heading, retired bridge lineage, and Migration Coverage.
  F-001 remains only as migration lineage for the retired bridge span and must not re-own atomized
  source coverage.
gui_related: false
gui_classification_reason: >-
  The retired bridge is migration lineage and no longer owns GUI or product behavior; coverage_map
  preserves gui_related_inferred=true from the historical broad bridge span.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- "F-001 no longer uses the source-preserving PlanUnit compile hint."
- "F-002 through F-066 own product coverage for FileManager-S0001 through FileManager-S0054."
- "FileManager-S0055, S0056, and S0058 are structural owner-map, heading, and migration-coverage dispositions."
- "The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: migration_lineage
reasoning_tier: standard
context_scope: plan_standardization
implementation_surfaces:
- "Plans/FileManager.md"
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:FileManager-S0057"
preserved_exact_tokens:
- "F-001"
- "source_preserving_planunit"
- "source_preserving_bridge_retired"
- "F-002"
- "F-066"
- "FileManager-S0001"
- "FileManager-S0058"
- "Owner / Consumer Map"
- "PlanUnits"
- "Migration Coverage"
negative_constraints:
- "Do not remap atomized FileManager spans back to F-001."
- "Do not treat the retired bridge as implementation-ready product coverage."
- "Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this migration-lineage unit."
compatibility_only_notes:
- "The old source-preserving bridge is retained only so migration lineage and historical references to F-001 remain auditable."
stale_retired_dispositions: []
owner_boundary_notes:
- "F-002 through F-066 own product coverage for FileManager-S0001 through FileManager-S0054."
owner_hints:
- "Plans/FileManager.md"
```
## Migration Coverage

Original hash: `665c217a8e576921149964c9a0f864af053a2f6b3ceb2d62b4742bc5c6d7a426`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

Phase 2B batch 054 atomized or structurally dispositioned `FileManager-S0001` through `FileManager-S0032` into `F-002` through `F-033`. Phase 2B batch 055 atomized `FileManager-S0033` through `FileManager-S0054` into `F-034` through `F-066`, structurally dispositioned `FileManager-S0055`, `FileManager-S0056`, and `FileManager-S0058`, and retired `F-001` as a `source_preserving_bridge_retired` migration-lineage unit for `FileManager-S0057`. FileManager.md now has no residual source-preserving product coverage. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, or executable build tasks.

## Ledger Compile Addendum - pldg-20260614-001

### F-067 - Preview Browser Terminal And Hot Reload Recovery Compile Addendum

```yaml
plan_unit_id: F-067
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager owns file-surface placement for editor, terminal, browser tab, image viewing, HTML/browser preview, and hot-reload entrypoints.
  Missing Sections 5 through 8 and 13 through 14, plus the three-line Section 9 Tabs stub, must recover by consuming live browser,
  terminal, preview, persistence, and command-owner PlanUnits rather than inventing separate FileManager-only behavior.
  Amended 2026-10-09 (DL-180): FileManager keeps these entrypoints, but where an editor, terminal, browser or preview tab lands in the home panels is the one opening module's (Plans/FinalGUISpec.md#F3-634), not FileManager's. Open in Terminal on a folder reveals the last-focused terminal tab whose folder is that folder, else opens a new terminal tab there; on a file it uses the file's folder in the same way (F-090).
gui_related: true
gui_classification_reason: This unit governs visible file manager tabs, previews, browser/terminal panes, image viewing, and hot-reload controls.
depends_on: [F-002, F-009, F-010, DL-180]
unblocks: [F3-387]
acceptance_criteria:
  - Image viewing remains first-class where FileManager references Sections 8.1 and 14.
  - HTML/browser preview and hot reload controls resolve to FileManager placement plus Section15/UI Command behavior owners.
  - Section 9 Tabs covers Editor, Terminal, and Browser without re-owning terminal or browser runtime internals.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual FileManager cross-reference review
risk_class: file_surface_anchor_loss
reasoning_tier: standard
context_scope: file_manager_preview_tabs
implementation_surfaces: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/Section15_MVP_Promoted_Features_Spec.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: file_surface_recovery, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0016
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0048
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0049
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0050
  - source_ref:chat:next-gui-filemanager-cluster
preserved_exact_tokens: ["§5", "§8.1", "§8.2", "§9", "§13", "§14", "§14.6", "Tabs: Editor, Terminal, Browser", "built-in browser", "browser/terminal tabs", "hot-reload controls", "image viewing"]
stale_retired_dispositions:
  - "Amended 2026-10-10 (lead ruling L11): Open in Terminal reveals the last-focused terminal tab in the target folder, else opens one there."
  - 'Amended 2026-10-09 (DL-180): FileManager no longer owns where editor, terminal, browser and preview tabs are placed; F3-634 does.'
negative_constraints:
  - Do not make FileManager the browser behavior SSOT.
  - Do not leave the Tabs section as a three-line stub when compiling this recovery.
owner_hints: [Plans/FileManager.md, Plans/Section15_MVP_Promoted_Features_Spec.md, Plans/UI_Command_Catalog.md, Plans/Runtime_Artifacts_Panel.md]
```

## Ledger Compile Addendum - pldg-20260614-002

### F-068 - Shared Mutation Session Actions

```yaml
plan_unit_id: F-068
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager edit, rename, delete, duplicate, patch, preview-edit, and generated-output apply actions
  must open or join a FileSafe mutation session before mutation. The UI derives save, apply, discard,
  stage, retry, request approval, resolve conflict, open diff, and rollback actions from session state,
  permission result, conflict policy, preview trust, watcher snapshot, and degraded/offline/LSP state.
gui_related: true
gui_classification_reason: FileManager mutation actions, buttons, diffs, and conflict controls are user-visible UI behavior.
depends_on: [F-067, F2-188]
unblocks: []
acceptance_criteria:
  - Mutating FileManager actions join a FileSafe mutation session before side effects.
  - UI actions derive from structured session state and guard inputs rather than local ad hoc checks.
  - Preview-edit and generated-output apply flows share the same mutation-session model as user/agent edits.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: filemanager_mutation_bypass
reasoning_tier: high
context_scope: filemanager_mutation_session_actions
implementation_surfaces: [Plans/FileManager.md, Plans/FileSafe.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: filemanager_mutation_session_actions, create_worknodes: false}
source_lineage:
  - pldg-20260614-002-part-3-fable-cleanup:atom-0082
  - pldg-20260614-002-part-3-fable-cleanup:atom-0083
preserved_exact_tokens: ["rename/delete/duplicate", "patch/conflict handling", "FileManager mutation UI derives actions from structured session"]
negative_constraints:
  - Do not implement FileManager mutating actions without FileSafe session state.
  - Do not derive conflict or rollback controls from unstructured error messages.
owner_hints: [Plans/FileManager.md, Plans/FileSafe.md, Plans/FinalGUISpec.md]
```

### F-069 - Operation Conflict Lifecycle

```yaml
plan_unit_id: F-069
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager operations use controlled `operation_type` values for create, edit, rename, delete,
  duplicate, move, patch, and bulk. Compare is a read-only comparison session linked to mutation
  sessions rather than a file-changing operation. Mutation sessions use explicit `conflict_policy`
  values `fail_if_changed`, `auto_merge_if_clean`, `require_review`, `staged_preview_only`, and
  `force_with_backup`, plus status values `draft`, `validating`, `pending_review`, `applied`,
  `conflicted`, `rolled_back`, `failed`, and `abandoned`. Conflict payloads carry conflict_id,
  target refs, baseline/current/proposed refs, conflict_kind, affected ranges or paths,
  actor/runtime_identity, recoverability, allowed_action_ids, selected resolution, evidence refs,
  and rollback refs. FileManager operations must use this lifecycle before mutating files.
gui_related: true
gui_classification_reason: Operation status, conflict resolution, compare, patch, and bulk controls are user-visible FileManager behavior.
depends_on: [F-068]
unblocks: []
acceptance_criteria:
  - "`operation_type` is limited to create, edit, rename, delete, duplicate, move, patch, and bulk."
  - "`conflict_policy` is limited to fail_if_changed, auto_merge_if_clean, require_review, staged_preview_only, and force_with_backup."
  - "Operation status includes draft, validating, pending_review, applied, conflicted, rolled_back, failed, and abandoned."
  - Compare remains a read-only comparison session linked to mutation sessions.
  - Conflict payloads identify target, baseline/current/proposed refs, conflict kind, recoverability, actions, resolution, evidence, and rollback.
  - Create, edit, rename, delete, duplicate, move, patch, and bulk operations do not use ad hoc conflict state.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: file_operation_conflict_drift
reasoning_tier: high
context_scope: filemanager_operation_conflict_lifecycle
implementation_surfaces: [Plans/FileManager.md, Plans/FileSafe.md]
node_compile_hint: {mode: filemanager_operation_conflict_lifecycle, create_worknodes: false}
source_lineage:
  - pldg-20260614-002-part-3-fable-cleanup:atom-0085
  - pldg-20260614-002-part-3-fable-cleanup:atom-0086
preserved_exact_tokens: ["operation_type", "create", "edit", "rename", "delete", "duplicate", "move", "patch", "bulk", "compare", "read-only comparison session", "conflict_policy", "status", "fail_if_changed", "auto_merge_if_clean", "require_review", "staged_preview_only", "force_with_backup", "draft", "validating", "pending_review", "applied", "conflicted", "rolled_back", "failed", "abandoned", "operation UI/actions", "controlled operation_type", "comparison-session", "mutation session contract"]
negative_constraints:
  - Do not mutate files after a conflict without selected resolution and rollback refs.
  - Do not leave operation_type or conflict_policy as unconstrained strings.
  - Do not treat compare as a mutation that changes files.
  - Do not let bulk operations bypass per-file conflict, evidence, rollback/recovery, and refresh state.
owner_hints: [Plans/FileManager.md, Plans/FileSafe.md]
```

### F-070 - Degraded State And Preview Trust

```yaml
plan_unit_id: F-070
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager surfaces must model degraded state and preview trust explicitly. Mutation sessions include
  controlled `environment_state` and `trust_state` fields for `online`, `offline`,
  `remote_unavailable`, `cache_stale`, `lsp_ready`, `lsp_degraded`, `watcher_active`,
  `watcher_suspended`, `external_change_detected`, `preview_trusted`, `preview_untrusted`, and
  `fallback_required`. UI actions, allowed operations, refresh/reconcile behavior, preview fallback,
  open-in-editor, symbol navigation, build/debug affordances, warning surfaces, evidence refs, recovery
  paths, and trust warnings derive from those structured states.
gui_related: true
gui_classification_reason: Degraded banners, preview trust, refresh, symbol navigation, and build/debug affordances are user-visible FileManager UI.
depends_on: [F-068]
unblocks: []
acceptance_criteria:
  - FileManager exposes structured degraded-state and preview-trust inputs.
  - "`environment_state` and `trust_state` preserve the accepted state tokens, including remote_unavailable, cache_stale, lsp_ready, lsp_degraded, watcher_active, watcher_suspended, external_change_detected, preview_trusted, preview_untrusted, and fallback_required."
  - Watcher, remote SSH, offline cache, LSP, symbol-index, preview, and build/debug conditions drive actions and disclosures.
  - Preview fallback and trust warnings are not inferred from file extension or path alone.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: filemanager_degraded_state_drift
reasoning_tier: high
context_scope: filemanager_degraded_preview_trust
implementation_surfaces: [Plans/FileManager.md, Plans/FileSafe.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: filemanager_degraded_preview_trust, create_worknodes: false}
source_lineage:
  - pldg-20260614-002-part-3-fable-cleanup:atom-0088
  - pldg-20260614-002-part-3-fable-cleanup:atom-0089
preserved_exact_tokens: ["environment_state", "trust_state", "online", "offline", "remote_unavailable", "cache_stale", "lsp_ready", "lsp_degraded", "watcher_active", "watcher_suspended", "external_change_detected", "preview_trusted", "preview_untrusted", "fallback_required", "allowed operations", "refresh/reconcile actions", "warning surfaces", "evidence refs", "recovery paths", "remote SSH/LSP", "symbol-index fallback", "file-watcher behavior", "remote cache/offline/LSP degraded states", "preview trust/fallback"]
negative_constraints:
  - Do not render stale or sandboxed previews as trusted live source.
  - Do not hide watcher/LSP/symbol-index degradation behind generic file errors.
  - Do not allow visible FileManager actions to ignore environment_state or trust_state.
owner_hints: [Plans/FileManager.md, Plans/FileSafe.md, Plans/FinalGUISpec.md]
```

### F-071 - Workspace Adjunct Sessions

```yaml
plan_unit_id: F-071
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager workspace adjunct sessions cover terminal tabs, build/debug sessions, compare sessions,
  symbol-index sessions, remote SSH/LSP sessions, session-view restore, file-tree refresh, and bulk
  operation sessions. Each adjunct session carries session_id, workspace/worktree scope, actor/runtime_identity,
  source_surface, remote endpoint identity, terminal/build/debug kind, command/task identity,
  environment/credential boundary, target refs, lifecycle state, degraded/trust inputs, output/artifact
  refs, evidence refs, restore token, restore scope, recovery/cleanup policy, and owning surface so
  FileManager can restore views without re-owning terminal, LSP, build, debug, or remote transport internals.
gui_related: true
gui_classification_reason: Workspace tabs, session restore, terminal/build/debug controls, file-tree refresh, and bulk operation views are user-visible UI.
depends_on: [F-067, F-070]
unblocks: []
acceptance_criteria:
  - Adjunct sessions have identity, source_surface, remote endpoint identity, terminal/build/debug kind, command/task identity, environment/credential boundary, lifecycle, degraded/trust inputs, output/artifact refs, evidence refs, restore scope, recovery/cleanup policy, and owner surface.
  - Session-view restore does not imply FileManager owns terminal, LSP, build/debug, or remote transport behavior.
  - File-tree refresh and bulk operations use adjunct session state instead of untracked local UI state.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: filemanager_adjunct_session_drift
reasoning_tier: standard
context_scope: filemanager_workspace_adjunct_sessions
implementation_surfaces: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/LSPSupport.md]
node_compile_hint: {mode: filemanager_workspace_adjunct_sessions, create_worknodes: false}
source_lineage:
  - pldg-20260614-002-part-3-fable-cleanup:atom-0091
  - pldg-20260614-002-part-3-fable-cleanup:atom-0092
preserved_exact_tokens: ["remote SSH/LSP sessions", "terminal tabs", "build/debug integration", "session-view restore", "first-class workspace adjunct sessions", "project/worktree identity", "mutation sessions", "session_id", "actor/runtime_identity", "source_surface", "remote endpoint identity", "terminal/build/debug kind", "command/task identity", "environment/credential boundary", "lifecycle status", "output/artifact refs", "restore scope", "recovery/cleanup policy", "file-tree refresh", "bulk operations"]
negative_constraints:
  - Do not let FileManager re-own terminal, LSP, build/debug, or remote transport internals.
  - Do not restore workspace views from unversioned UI-only state.
  - Do not hide credential boundary, restore scope, output/artifact refs, or recovery/cleanup policy from the workspace adjunct session model.
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/LSPSupport.md]
```

## Ledger Compile Addendum - pldg-20260622-001-fff

### F-072 - File Manager Type-Ahead Discovery Consumer

```yaml
plan_unit_id: F-072
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager type-ahead and editor file navigation delegate fuzzy/frecency file and directory ranking to DiscoveryService. File Manager shows policy-safe file/directory candidates with stale, fallback, remote, SSH, denied, hidden-by-policy, or no-results state where relevant, preserves DiscoveryService order unless a local filter is disclosed, and remains a navigation consumer rather than semantic/content search or exact verification owner.
gui_related: true
gui_classification_reason: This is File Manager type-ahead and visible navigation candidate behavior.
depends_on: [F3-399, T-160, F2-191]
unblocks: [ATS-011]
acceptance_criteria:
  - File Manager type-ahead uses DiscoveryService for fuzzy/frecency path candidates.
  - Hidden paths are absent without leaking blocked names or counts.
  - Local filters are disclosed when they refine visible results.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future File Manager type-ahead discovery tests.
  - Future remote/SSH file navigation no-leak tests.
risk_class: filemanager_discovery_consumer_drift
reasoning_tier: standard
context_scope: file_manager_navigation
implementation_surfaces: [Plans/FileManager.md, future File Manager type-ahead UI]
node_compile_hint: {mode: filemanager_discovery_consumer, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0013
  - pldg-20260622-001-fff:atom-0021
  - pldg-20260622-001-fff:atom-0056
  - pldg-20260622-001-fff:atom-0059
  - pldg-20260622-001-fff:atom-0087
  - pldg-20260622-001-fff:atom-0090
  - pldg-20260622-001-fff:state/consumer_conformance_matrix.json#file_manager_typeahead
source_atom_ids: [atom-0013, atom-0021, atom-0056, atom-0059, atom-0087, atom-0090]
preserved_exact_tokens: ["File Manager type-ahead", "file_manager", "fuzzy/frecency ranking", "policy-safe labels", "remote/SSH file navigation", "hidden path no-leak", "local filter disclosure"]
negative_constraints:
  - Do not bypass worktree/remote identity boundaries.
  - Do not make File Manager the content-search or exact-verification owner.
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/Tools.md]
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime File Manager rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-dfd13953288650afdc87e4ad`: canonical file command IDs are the ones `Plans/UI_Command_Catalog.md` registers (§2.1B and the FileManager command contracts): create is `cmd.file.new_file` and `cmd.file.new_folder`; move is `cmd.file.cut_nodes` followed by `cmd.file.paste_nodes` with `mode: "move"`; and `cmd.file.rename`, `cmd.file.delete`, `cmd.file.copy_path`, `cmd.file.reveal`, `cmd.file.open`, and `cmd.file.refresh` keep their names. `cmd.file.create` and `cmd.file.move`, named here earlier, were never registered; they are retired aliases and no surface dispatches them.
- Repairs `sfk-727204593d5dec2cd6e647bc`: file watcher/LRU behavior is owned by named anchor `File watcher and LRU eviction`, the subsection below. It uses `watch_root_ref`, `event_kind`, `path_ref`, `debounce_ms=100`, `max_cached_entries=10000`, and eviction order least-recently-viewed then lexical path.
- Repairs `sfk-5d6a5537857b5a5be3432001`: Sections 5-8 and 13-14 are not considered present from pointer-only recovery prose. Their live coverage must be explicit owner sections or explicit source-lineage references; this row is repaired by this canonical negative constraint.
- Repairs `sfk-def5ee8b66e138410b66ee36`: peer references to nonexistent `§10.10.5-8` are retired aliases. LSP-adjacent File Manager behavior routes to `Plans/LSPSupport.md` plus the named File Manager command anchors above.

### File watcher and LRU eviction

This subsection is the target of §1.1.4 (tree refresh after drop) and §2.9 (Max editor tabs), which earlier pointed at a §10.7 that never existed.

**Tree watcher.** Each watched project or worktree root emits `FileWatchEvent { watch_root_ref, event_kind, path_ref, old_path_ref? }`. `watch_root_ref` (string) is the root's identity, not its path spelling; `path_ref` (string) is root-relative; `event_kind` is the closed enum `created`, `modified`, `removed`, `renamed`, and `overflow`; `old_path_ref` is present only for `renamed`. Events are debounced per root for `debounce_ms=100` and coalesced per `path_ref`, with the last event kind winning. `overflow`, or a watcher error, re-reads the whole watched root. After a drop, §1.1.4's explicit refresh of the target folder runs whenever no watcher is active for that root.

**Tree cache eviction.** The directory-listing cache holds at most `max_cached_entries=10000` entries per project. Past that, it evicts entries least-recently-viewed first, breaking ties by lexical path (ascending UTF-8 bytes). Entries of folders currently expanded and visible are not evicted. An evicted folder re-reads from disk when it is next expanded.

**Editor buffer eviction.** When open tab buffers exceed the Max editor tabs setting (§2.9; default 25), the least-recently-viewed buffer is released, with ties broken by lexical path. A dirty buffer, the active tab's buffer, and a buffer with a pending save or recovery are never released; if every candidate is excluded, the limit is exceeded until one becomes eligible, and nothing is discarded. A released buffer keeps its tab entry and persisted scroll and cursor (§2.9) and reloads from disk when activated; the LSP client sends `didClose` for it (LSPSupport §8, "Many open documents").

## PMConcept6 Shell Sweep Addendum - 2026-07-16

This addendum promotes user-approved PMConcept6 editor viewer renderer mechanics into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F-073 - Editor Viewer Renderer Mechanics

```yaml
plan_unit_id: F-073
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The rich file and editor viewer renderer reveals newly opened viewer content with a staggered content reveal, and reduced motion disables the stagger so content renders immediately in final position. Long documents expose a canvas-style minimap with a viewport thumb that tracks the visible region during ordinary scrolling; clicking the minimap navigates to the clicked region, and pointer drag-scrub on the minimap scrolls the document continuously while the thumb follows the pointer until release. The document scroll position remains the single scroll authority: minimap interactions issue scroll intents against the shared editor buffer view rather than owning a second scroll state.
gui_related: true
gui_classification_reason: This is visible editor viewer reveal motion, minimap rendering, and scroll interaction behavior.
depends_on: [F-043, DL-180]
unblocks: []
acceptance_criteria:
  - Opening a rich file or editor viewer staggers content reveal, and reduced motion renders content immediately without stagger.
  - Long documents show a canvas-style minimap whose viewport thumb tracks the visible region during ordinary scrolling.
  - Minimap click navigates to the target region, and pointer drag-scrub scrolls continuously until pointer release.
  - Minimap interactions never fork scroll state away from the shared editor buffer view.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future editor viewer staggered-reveal and reduced-motion tests.
  - Future editor viewer minimap drag-scrub and thumb-tracking tests.
risk_class: filemanager_viewer_renderer_drift
reasoning_tier: standard
context_scope: file_manager_viewer_renderer
implementation_surfaces: [Plans/FileManager.md, future editor viewer renderer]
node_compile_hint: {mode: filemanager_viewer_renderer, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
  - Concepts/pm6-build/parts/24-js-main.part.html
  - Concepts/pm6-build/parts/10x-pm6-css-global.part.html
  - Plans/FileManager.md:24
  - Plans/FileManager.md:262
  - Plans/FileManager.md:448-450
source_atom_ids: []
preserved_exact_tokens: ["staggered content reveal", "reduced motion", "minimap", "viewport thumb", "drag-scrub"]
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-180): the minimap stays the only scrollbar of the editor tab's code pane and is polished there (Plans/FinalGUISpec.md#F3-639); this unit stays its file-side owner."
negative_constraints:
  - Do not create a second scroll authority; minimap interactions issue scroll intents against the shared editor buffer view.
  - Do not block editing, input, or save authority while the staggered reveal runs.
compatibility_only_notes:
  - "Slint compatibility: the minimap renders as a retained canvas-style element with transform-driven thumb and scroll updates rather than per-frame style writes; no arbitrary-content backdrop blur, no SVG filters, color math precomputed; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
owner_boundary_notes:
  - "The RGV-004 minimap precedent is graph-scoped (Run Graph canvas minimap); this unit owns the editor viewer minimap variant inside FileManager viewer surfaces."
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md]
```

## Cozy Shelves Panel Reconciliation Addendum - 2026-07-27

This addendum closes File Manager spec gaps exposed by the Cozy Shelves left-rail concept review and promotes the user-ratified rulings from that review (user decisions 2026-07-27) into canonical PlanUnits. `Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves.html` and `Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html` remain illustrative source-lineage only: no HTML, CSS, color values, demo data, or class names from those files may enter spec or implementation. No existing PlanUnit, preserved_exact_tokens list, canonical_text, or retired bridge is edited; stale-prose supersession is expressed only through the new successor units below. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F-074 - File Tree Git Status Decoration Owner Ruling

```yaml
plan_unit_id: F-074
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  FileManager owns the presentation of per-node git status decorations in the file tree (user
  decision 2026-07-27). A decorated node shows a trailing single-letter text badge: M (modified),
  A (added), D (deleted), ? (untracked), C (conflicted). Badge colors resolve through per-theme
  status-decoration text tokens rather than hard-coded values and must meet WCAG AA text contrast
  on light themes; the selection accent (--accent-primary indirection) is reserved for selection
  and is never used as a git-status color. A collapsed folder rolls up descendant status as a
  folder-name tint using the strongest descendant state plus an optional "N changed" count chip;
  the strongest-descendant precedence order is C > D > M > A > ?. Decorations are a consumer
  projection of Source Control state: repository state ownership, git semantics, staging, and
  refresh cadence remain with Source Control and worktree contracts per F-057, with file identity,
  repo_id, and worktree_id handed off explicitly.
  Amended 2026-10-09 (DL-162): the letters draw without a capsule in one fixed column, and the
  rollup's "N changed" count is a plain number, not a chip (FinalGUISpec F3-619).
gui_related: true
gui_classification_reason: This unit governs visible file-tree git badge, rollup tint, and count-chip presentation.
depends_on: [F-057]
unblocks: []
acceptance_criteria:
  - Per-node badges are limited to the text letters M, A, D, ?, and C; no emoji glyphs.
  - Badge and rollup colors come from per-theme tokens and meet AA text contrast on light themes.
  - Collapsed-folder rollup uses strongest-descendant precedence C > D > M > A > ? with an optional N-changed chip.
  - The selection accent is never used as a git-status decoration color.
  - FileManager renders projected Source Control state and never computes git state locally.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future file-tree git decoration precedence and contrast tests.
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_git_decorations
implementation_surfaces: [Plans/FileManager.md, future file tree renderer]
node_compile_hint: {mode: filemanager_git_decorations, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - user decision 2026-07-27 (Cozy Shelves panel review)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
  - Plans/FileManager.md:165
  - Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; letters and counts without capsules, FinalGUISpec F3-619)
source_atom_ids: []
preserved_exact_tokens: ["optional Git status strip"]
negative_constraints:
  - Do not let FileManager own git semantics, staging, or repository refresh; F-057 handoff boundaries apply.
  - Do not hard-code badge colors or reuse the selection accent for status decoration.
compatibility_only_notes:
  - "Slint compatibility: badges and rollup tints render as opaque precomputed surfaces with precomputed color math; no arbitrary-content backdrop blur, no SVG filters; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
owner_boundary_notes:
  - "Source Control and worktree contracts own git state; this unit owns only the tree-side presentation of the projected state."
owner_hints: [Plans/FileManager.md, Plans/WorktreeGitImprovement.md, Plans/GitHub_Integration.md]
```

### F-075 - Section 10.1 Breadcrumb Prose Stale Disposition

```yaml
plan_unit_id: F-075
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The section 10.1 prose sentence "FileManager owns the editor breadcrumb strip and outline"
  (Plans/FileManager.md:472) is stale source-lineage superseded by accepted F-042: the editor
  breadcrumb strip and outline rail chrome are retired per Jared's 2026-07-16 decision, and
  FileManager retains only the underlying symbol data pipeline (documentSymbol when LSP is
  available, heuristic or regex outline fallback, labeled degraded state) for search and
  navigation consumers. Readers and ports must treat the section 10.1 chrome-ownership wording
  as retired lineage; no Cozy Shelves rail or editor surface may reintroduce breadcrumb or
  outline chrome. This successor unit records the disposition without editing preserved prose.
gui_related: true
gui_classification_reason: This unit dispositions stale prose about visible editor breadcrumb and outline chrome.
depends_on: [F-042]
unblocks: []
acceptance_criteria:
  - Section 10.1 chrome-ownership prose is read as retired lineage; F-042 remains the live canon.
  - No new surface reintroduces breadcrumb or outline chrome; the symbol pipeline remains available to consumers.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_standardization
implementation_surfaces: [Plans/FileManager.md]
node_compile_hint: {mode: filemanager_stale_prose_disposition, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/FileManager.md:472
  - Plans/FileManager.md F-042 (Jared's 2026-07-16 decision)
source_atom_ids: []
preserved_exact_tokens: []
negative_constraints:
  - Do not edit the preserved section 10.1 prose or F-042 canonical_text; supersession lives in this unit.
compatibility_only_notes: []
owner_boundary_notes: []
owner_hints: [Plans/FileManager.md]
```

### F-076 - Bulk Operation Selection Basket And Ops Tray Contract

```yaml
plan_unit_id: F-076
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager bulk operations use a selection-basket-plus-ops-tray UI contract (user decision
  2026-07-27). The selection basket persists across scrolling, expansion, and filter changes and
  is disclosed by an always-visible "N selected" chip; range-select extends only across currently
  visible rows, and filtered-out or collapsed rows are never silently added to the basket.
  Executing bulk operations render in an ops-tray footer row inside the panel with per-operation
  and aggregate progress, a cancel control, and a retry-failed action scoped to the failed subset.
  Post-operation refresh contract: on a terminal operation state the affected directory nodes are
  refreshed or invalidated so results appear without manual refresh; the basket clears on full
  success and retains only the failed subset while retry-failed is offered. Destructive bulk
  actions route through the shared confirm surface with exact target preview. Every bulk mutation
  joins the F-068 FileSafe mutation-session model and the F-069 operation lifecycle
  (operation_type bulk with per-file conflict, evidence, rollback/recovery, and refresh state).
  Amended 2026-10-09 (DL-162): in the left rail the N selected disclosure is a plain count with its word, not a chip
  (FinalGUISpec F3-619).
gui_related: true
gui_classification_reason: Selection chips, ops-tray progress, cancel/retry controls, and refresh behavior are user-visible panel behavior.
depends_on: [F-068, F-069]
unblocks: []
acceptance_criteria:
  - The selection basket persists across scroll/filter changes and is disclosed by a visible N-selected chip.
  - Range-select is limited to visible rows; hidden rows never join the basket implicitly.
  - The ops tray shows per-op and aggregate progress with cancel and retry-failed controls.
  - Terminal operations refresh affected directories; the basket clears on success and retains the failed subset for retry.
  - Destructive bulk actions use the shared confirm surface with exact target preview and the F-068/F-069 lifecycle.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future bulk-operation basket persistence and ops-tray progress tests.
risk_class: file_operation_conflict_drift
reasoning_tier: high
context_scope: filemanager_bulk_operation_ui
implementation_surfaces: [Plans/FileManager.md, Plans/FileSafe.md, future File Manager panel]
node_compile_hint: {mode: filemanager_bulk_operation_ui, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - user decision 2026-07-27 (Cozy Shelves panel review)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
  - Plans/FileManager.md:174
  - "Plans/Decision_Log.md#DL-162 (owner decision 2026-10-09; Polish presentation of the remaining rail panels)"
source_atom_ids: []
preserved_exact_tokens: ["operation_type", "bulk"]
negative_constraints:
  - Do not let bulk operations bypass per-file conflict, evidence, rollback/recovery, and refresh state (F-069).
  - Do not run bulk mutations outside a FileSafe mutation session (F-068).
  - Do not add hidden rows to the basket through range-select.
compatibility_only_notes:
  - "Slint compatibility: basket chip and ops-tray progress render as opaque precomputed surfaces with transform-driven updates and precomputed color math; no arbitrary-content backdrop blur, no SVG filters; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
owner_boundary_notes: []
owner_hints: [Plans/FileManager.md, Plans/FileSafe.md, Plans/FinalGUISpec.md]
```

### F-077 - Keyboard Tree Interaction Model Reaffirmation

```yaml
plan_unit_id: F-077
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  This unit reaffirms and concretizes the keyboard contract at Plans/FileManager.md:172. The file
  tree is fully keyboard operable: Up/Down move the active row; Right expands a collapsed folder
  or moves to its first child; Left collapses an expanded folder or moves to the parent; Enter
  opens the active file or toggles the active folder; printable-character type-ahead narrows to
  matching nodes with DiscoveryService ordering per F-072; F2 begins rename on the active row;
  Delete requests deletion of the current selection through the standard confirm and
  mutation-session path. The tree exposes assistive-technology semantics equivalent to
  role=tree/role=treeitem with per-node level (aria-level), expanded state (aria-expanded), and
  selection state, delivered through Slint accessibility properties.
gui_related: true
gui_classification_reason: Keyboard navigation and assistive-technology exposure are user-visible tree interaction behavior.
depends_on: [F-068, F-072]
unblocks: []
acceptance_criteria:
  - Arrow keys, Enter, type-ahead, F2, and Delete behave as specified with keyboard-only operation supported end to end.
  - Delete routes through the standard confirm and FileSafe mutation-session path, never a direct unlink.
  - Tree nodes expose role/level/expanded/selection semantics equivalent to role=tree with aria-level and aria-expanded.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future keyboard-only tree navigation and accessibility exposure tests.
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_keyboard_model
implementation_surfaces: [Plans/FileManager.md, future file tree renderer]
node_compile_hint: {mode: filemanager_keyboard_tree_model, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/FileManager.md:172
  - Plans/FileManager.md:174
source_atom_ids: []
preserved_exact_tokens: ["Keyboard-only use must be supported for accessibility."]
negative_constraints:
  - Do not fork a second keyboard model between docked and floating File Manager surfaces.
compatibility_only_notes:
  - "Slint compatibility: accessibility semantics are exposed through Slint accessible-role/accessible-* properties; role=tree/aria-* names are the contract vocabulary, not a DOM requirement."
owner_boundary_notes: []
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md]
```

### F-078 - Changed And Open Pane Expander Consumption

```yaml
plan_unit_id: F-078
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The File Manager panel's Changed-files and Open-editors panes consume the shared unified
  expander contract owned by the Cozy Shelves Panel Reconciliation Addendum - 2026-07-27 in
  Plans/FinalGUISpec.md; FileManager does not re-own that contract. Consumption binds: rows are
  collapsed by default; each row header is a single accessible button exposing expanded state;
  the expanded body renders slots in the order kv-facts, status-detail, blocked-reason-detail,
  actions, overflow; the body is capped near 200px with internal scroll; blocked reasons remain
  visible outside the collapsible body; destructive row actions route through the shared confirm
  surface; blocked payloads carry blocked_reason_code plus ordered allowed_action_ids[]. Changed
  rows are presentation consumers only: git semantics, staging, and discard ownership remain with
  Source Control per F-057, and row actions hand off file identity, repo_id, and worktree_id
  explicitly.
gui_related: true
gui_classification_reason: Expander rows, slot order, and blocked-reason presentation are user-visible panel behavior.
depends_on: [F-057]
unblocks: []
acceptance_criteria:
  - Changed and Open pane rows follow the shared expander contract without local variants of slot order, cap, or header semantics.
  - Blocked reasons stay visible when the row body is collapsed.
  - Destructive row actions use the shared confirm surface; blocked payloads use blocked_reason_code plus ordered allowed_action_ids[].
  - Git semantics remain owned by Source Control; rows hand off identity explicitly.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future Changed/Open pane expander conformance tests.
risk_class: file_manager_drift
reasoning_tier: standard
context_scope: file_manager_panel_expanders
implementation_surfaces: [Plans/FileManager.md, future File Manager panel]
node_compile_hint: {mode: filemanager_expander_consumption, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - user decision 2026-07-27 (Cozy Shelves panel review)
  - Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (source-lineage-only)
source_atom_ids: []
preserved_exact_tokens: []
negative_constraints:
  - Do not re-own or locally fork the unified expander contract; FileManager is a consumer.
  - Do not render staging or discard controls whose semantics FileManager would own; hand off to Source Control.
compatibility_only_notes:
  - "Slint compatibility: expander bodies are opaque precomputed surfaces with internal scroll; no arbitrary-content backdrop blur, no SVG filters, precomputed color math; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
owner_boundary_notes:
  - "The unified expander contract itself is owned by Plans/FinalGUISpec.md; this unit binds only FileManager's consumption of it."
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md]
```

## PMConcept7 Cozy Shelves Integration Addendum - 2026-07-28

This addendum records the File Manager behavior illustrated by the ratified Cozy Shelves concept (`Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html`, source-lineage-only per `Plans/usage-feature.md`) and `Concepts/PMConcept7.html`. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F-079 - Cozy Shelves File Manager PM7 Integration

```yaml
plan_unit_id: F-079
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The File Manager panel-files view follows the Cozy Shelves concept shown in
  Concepts/PMConcept7.html: explorer/changed/open segmented tabs, a measured-height tree
  animator with full keyboard tree model, hover quick actions per row kind,
  multi-select with a selection bar, type-ahead filter, hide-ignored toggle,
  collapse-all, worktree root menu, and the sprout context menu. The context menu's Delete affordance follows the F2-205
  trash-first decision (OS-trash soft delete with undo toast; permanent delete
  stays behind the fail-closed confirm; explicit disclosure when trash is
  impossible), and Open with / Copy path submenu entries keep their c2 command
  bindings. The earlier PM6 file-tree presentation is retired; its markup and
  filter wiring are historical only.
gui_related: true
gui_classification_reason: This unit records the user-visible File Manager panel behavior shown in PMConcept7.
split_recommended: false
depends_on: [F-078, F2-205]
unblocks: []
acceptance_criteria:
- "The integrated File Manager opens from the FILES activity-bar icon with the three segmented tabs and all tree folders collapsed by default except the reveal chain of the active file."
- "Right-click and Shift+F10 open the sprout context menu; submenu hover/click/keyboard paths work; Delete routes the trash-first flow per F2-205."
- "Tree keyboard model works: arrows walk visible rows, Right expands, Left collapses or focuses parent, Enter activates, letters type-ahead."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: filemanager_drift
reasoning_tier: standard
context_scope: pm7_cozy_shelves_integration
implementation_surfaces: []
node_compile_hint:
  mode: cozy_shelves_fm_pm7_integration_record
  create_worknodes: false
source_lineage:
- "Concepts/rail-concepts/QwenRailConcepts/c2-cozy-shelves-files.html (winning files concept; source-lineage-only)"
- "Plans/FileSafe.md (F2-205 trash-first delete decision)"
preserved_exact_tokens:
- "explorer"
- "changed"
- "open"
negative_constraints:
- "Do not reintroduce the retired PM6 file-tree markup or its filter wiring."
- "Do not surface a permanent-delete primary action; trash-first per F2-205 with permanent only behind the fail-closed confirm."
compatibility_only_notes:
- "Slint: the tree maps to a model-driven TreeView with measured expand animation per F3-473; the context menu maps to PopupWindow (F3-242 contract); no DOM-shaped hover quick actions — use Slint hover delegates."
stale_retired_dispositions: []
owner_boundary_notes:
- "Plans/FinalGUISpec.md owns the panel integration record (F3-497) and the unified expander contract; Plans/FileSafe.md owns the delete safety semantics; this unit owns only the File Manager surface realization."
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/FileSafe.md]
```

## PMConcept7 Home Workspace reconciliation — 2026-08-04

Superseded 2026-10-09 (DL-180): Home is one universal panel system (`Plans/FinalGUISpec.md#F3-630`). The four stable
editor panel identities, the Open in Panel submenu with Panel 1 to Panel 4, `target_editor_panel_id` routing and the
floating editor panels below are retired; the file tree opens files by F-090 through the opening module of
`Plans/FinalGUISpec.md#F3-634`. F-080 is superseded by F-090. What survives: an open from the tree renders the file in the tab it opens or
reveals, never a placeholder, and closing a panel or a tab never silently discards a shared buffer, its dirty state,
undo history or save authority: a dirty editor tab asks first (`Plans/FinalGUISpec.md#F3-635`).

Amended 2026-08-12 — `Open in Panel` must open the file, in every panel. A leaf routes
through the canonical open path so the buffer is added to the panel's open-tab model, the
tab strip re-renders, and the file body renders into that panel's own editor surface.
Panels that are opened on demand carry the same internal editor structure as the default
panels; writing a placeholder string into a panel's code surface, or activating a tab that
was never added to the open-tab model, does not satisfy this contract. Evidence must assert
the rendered buffer, not only a global "last opened file" marker.

The File Manager/editor owner adopts the Home workspace's four stable editor panel
identities: `editor_panel_1`, `editor_panel_2`, `editor_panel_3`, and
`editor_panel_4`. Panel 1 and Panel 2 are open by default; Panel 3 and Panel 4
start closed, remain addressable, and reopen with the same identity. Closing a
panel is presentation state and is non-destructive to its shared buffers, tabs,
dirty state, undo history, save authority, or browser/editor session references.

File Manager exposes one compact body-portaled `Open in Panel` submenu directly
above the context-menu resizer/divider; its four leaf rows are `Panel 1` through
`Panel 4` and remain above every panel/resizer stacking context. A leaf targets the
selected stable editor identity, reopens it if closed, resolves that panel's active
editor group unless an explicit group was supplied, and dispatches exactly one
`cmd.file.open`. The `OpenFile` payload carries
`target_editor_panel_id` and optional `target_editor_group_id`. The historical
`target_group` field is retained only as an explicitly documented compatibility
alias during migration; `cmd.file.open_with` is not extended and does not become a
layout command. Existing open-file, browser, and editor commands are reused where
their owner contracts already cover the action.

The panel options menu exposes close, reopen/focus, split or dock movement, and
Browser access without replacing the shared buffer model. Moving or docking an
editor panel changes only its Home presentation record; it never duplicates a
buffer, browser session, tab identity, or save target. File Manager and editor
surfaces may be docked in `home_main` or any Home edge dock, or shown as independent
floating editor panels subject to the shared layout validator and safe off-screen
fallback.

### Superseded File Manager constraint

The former one-floating-editor limit in this document is superseded by the four
stable panel identities and independent floating editor presentation above. The
former single detached editor assumption remains compatibility/source lineage only;
it is not a limit on the Home workspace implementation.

### F-080 - Home Four-Panel File And Browser Routing

```yaml
plan_unit_id: F-080
unit_type: requirement
status: superseded
owner_doc: Plans/FileManager.md
superseded_by: F-090
canonical_text: >-
  COMPATIBILITY AND SOURCE-LINEAGE ONLY -- NOT ACTIVE CURRENT-PRODUCT TRUTH. The four stable editor panels and the Open in Panel submenu with Panel 1 to Panel 4 are retired: Home is one universal panel system, the file tree opens files through the one opening module, and its context menu offers Open, Open in new panel and Open to the side. The text below is retained verbatim for lineage and audit and must not be accepted or indexed as active current-product truth. Superseded by F-090 (DL-180).
  File Manager and editor routing use four stable editor panel identities; a compact body-portaled Open in Panel submenu dispatches cmd.file.open to the requested panel and its active or explicit editor group, while Browser routing reuses one Browser session in any panel without an agent.
gui_related: true
gui_classification_reason: This unit owns the user-visible file/editor target routing and non-destructive close/reopen behavior.
split_recommended: false
depends_on: [F-079, F3-501, UCC-144, CV-323, DL-180]
unblocks: []
acceptance_criteria:
- The File Manager context menu contains one Open in Panel submenu with exactly Panel 1 through Panel 4 leaf actions.
- A closed target panel is restored before the file is focused; an open target is focused without a duplicate panel, group, worktree, or buffer.
- OpenFile carries target_editor_panel_id and target_editor_group_id; target_group is a compatibility alias only.
- cmd.file.open_with retains its native target enum unchanged and never carries Panel 1 through Panel 4 routing.
- Browser can be opened or focused visibly in each panel through cmd.browser.open_workspace_preview while retaining one browser_session_id.
validation_surfaces:
- node Concepts/pm7-tools/verify/home_workspace_matrix.mjs
- python3 scripts/pm-plan-index.py validate
risk_class: file_panel_routing_drift
reasoning_tier: standard
context_scope: home_editor_file_routing
implementation_surfaces: [Plans/FileManager.md, Concepts/pm7-tools/home_workspace_source.py]
node_compile_hint:
  mode: home_file_panel_routing
  create_worknodes: false
source_lineage:
- PMConcept7_Home_Workspace_Audit_Packet_v1/shared/01_REQUIREMENTS.jsonl
preserved_exact_tokens: [Open in Panel, target_editor_panel_id, target_editor_group_id, target_group, cmd.file.open_with]
negative_constraints:
- Do not extend cmd.file.open_with with panel targets.
- Do not duplicate editor or Browser identity during routing.
compatibility_only_notes:
- target_group remains a migration alias of target_editor_group_id.
stale_retired_dispositions:
- The one-floating-editor limit is retired.
- 'Superseded 2026-10-09 (DL-180): the four stable editor panel identities, the Open in Panel submenu and target_editor_panel_id routing retire; the file tree opens files by F-090 and the opening module of F3-634.'
owner_hints: [Plans/FileManager.md, Plans/FinalGUISpec.md, Plans/Contracts_V0.md]
```

## Backup v2 File consumer addendum - 2026-09-01

### F-081 - Immutable Backup Snapshot Browse And Delivery Consumer

```yaml
plan_unit_id: F-081
unit_type: integration_contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  File Manager consumes Backup-owned immutable snapshot browse, initiating-Client download, explicitly
  authorized Host extraction, snapshot-to-current-file compare, disclosed portable export, and
  consented archive retrieval. Every route preserves repository, snapshot, capture set,
  Project/path/current-file, Client/Host, currentness, return, and focus identity; no Files handler,
  latest-by-implication, RestoreRun mode, Project activation, or content execution is created. With no
  active Project, Compare with current names an explicitly selected authorized
  Computer/root/file/source version; the snapshot and current side are independently pinned and a
  Project is never inferred.
gui_related: true
gui_classification_reason: Snapshot tree, download/extract/compare/export/retrieve choices, FileSafe decisions, progress, disabled reasons, and exact reverse focus are visible Files surfaces.
depends_on: [F-055, F-058, F-059, BRS-014, BRS-016]
unblocks: []
acceptance_criteria:
  - Snapshot browse remains read-only and pinned to repository_id, immutable snapshot_id, capture_set_id, exact selected paths, currentness, return route, and focus.
  - cmd.backup.file.download returns only to the initiating Client and never aliases cmd.file.save_local_copy or redirects implicitly to a Host.
  - cmd.backup.extract requires an explicit authorized Host/path plus FileSafe and fails closed for traversal, collision, stale-target, partial-output, cancellation, and rollback ambiguity.
  - cmd.backup.file.compare binds immutable snapshot/path identity and exact current Project/file/version currentness; ambiguity or staleness requires a new choice and never implies latest.
  - cmd.backup.export discloses artifact destination, protection, coverage, closure, and non-restorable limits and cannot activate or execute content.
  - cmd.backup.archive.retrieve requires capability/wait/cost disclosure and human consent before billable external effect, with ObservableWork or indeterminate-outcome recovery.
  - Files owns no private Backup handler or EventRecord; expected_event_types stays empty and static contract evidence remains handler_unavailable without native proof.
validation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, future Files snapshot topology FileSafe currentness reverse-route archive-consent and event-silence tests]
risk_class: backup_snapshot_wrong_target_or_files_owner_leak
reasoning_tier: high
context_scope: file_manager_backup_snapshot_consumer
implementation_surfaces: [Plans/FileManager.md, future File Manager snapshot browser and compare surfaces, future Backup Restore native owner]
node_compile_hint: {mode: filemanager_backup_consumer_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:REST-002-REST-005
- source_ref:packet:2026-09-01:REST-009
- source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4.3
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
negative_constraints:
  - Do not create FileManager-owned snapshot, fetch, download, extract, compare, export, archive, or restore handlers.
  - Do not infer latest snapshot, current file, Host, Project, path, or successful delivery.
  - Do not activate a Project, execute browsed/exported content, or model delivery as RestoreRun.
  - Do not expose raw Recovery Key/Kit material or foreign absolute paths in ordinary evidence.
owner_hints: [Plans/FileManager.md, Plans/Backup_Restore_System.md, Plans/FileSafe.md, Plans/Permissions_System.md, Plans/Source_Control_System.md]
```

## Additive Correction v4 — Folder Attachments Through The Shared Command (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` (`FOLDER-001..008`) to this owner.

### FOLDER-001..003 — One attachment command, one owner

Files and folders both normalize through `cmd.chat.attachment.add` with
`semantic_kind: file | folder`, using the shared attachment request and result owner. The
attachment picker, drag-and-drop, and a File Manager reference path all converge on it. No
parallel folder attachment service exists.

`cmd.chat.add_file_reference` survives only as a **file-specific compatibility alias** to the
shared command. It rejects `semantic_kind: folder`. Its former statement that all folder
references are out of scope is retired.

No `cmd.chat.add_folder_reference` and no folder-specific handler, event, or storage family is
created. A command census must find no independent folder effect; attachment ownership is not
duplicated.

### FOLDER-004 — A folder is a bounded manifest, not a dump

A folder attachment carries a bounded manifest and reference:

```text
folder_root_identity      exact root path identity plus its stable reference
entries / hash policy     which entries are enumerated and how they are hashed
exclusions                ignore rules actually applied
permissions               the read scope that was granted
materialization_status    what has been materialized versus referenced
```

The context compiler selects bounded content from that manifest. A folder is never recursively
dumped into every prompt.

### FOLDER-005..006 — Scheduling and later change

A scheduled folder reference freezes the exact retained manifest and hash and holds or fails when
that version is unavailable at dispatch. Current folder contents are never substituted and the
manifest is not rebuilt at dispatch without an explicit user policy. This is the folder side of
`SMSG-008`.

A folder that changed after a message was sent is disclosed through changed or stale state while
preserving what the agent actually saw. Details show captured versus current identity; historical
message context is never rewritten.

### FOLDER-007..008 — Shared capabilities and separate identities

Folder open, reveal, export, and download reuse File Manager and artifact capabilities with exact
permission and currentness checks. An unsupported download or export is disabled with a stated
reason rather than reimplemented as chat-local file transfer code.

The folder manifest and any selected extracted contents keep separate identities, so context
selection never mutates the attachment itself. A materialization receipt records what was
included and what was omitted, and one extraction is never treated as the folder's canonical
bytes.

### F-084 - Attachment Command Owner And Unmaterialized Contract Boundary

```yaml
plan_unit_id: F-084
unit_type: integration_contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The eight existing cmd.chat.attachment commands add, remove, retry, open, download, details,
  freeze_reference and save_to_project remain File Manager-owned. Their exact request/result names and
  sole handlers are the existing UCC-156 declarations with UCC-158 corrections, not new chat-local
  file services. Attachment identity, captured version, permissions, bounded folder materialization
  and originating thread/composer identity survive every route. FileSafe alone owns project writes.
  Owner placement, named contracts and production-intent rows are not proof that machine schemas or
  native effects exist. In app scope attachments bind the real thread/Computer and folder.
  save_to_project requires a chosen real destination Project and its current owner authority;
  otherwise offer the existing save-to-disk/download flow without inventing a Project. A foreign
  Project read grant cannot authorize that write.
gui_related: true
gui_classification_reason: Attachment tray, details, viewers, downloads and save controls are visible file-owner consumers.
depends_on: [F-048, UCC-156, UCC-158, DR-040, DR-041]
unblocks: []
acceptance_criteria:
  - Reuse the eight exact catalog command IDs, named request/result contracts and sole future handlers; add no folder command or independent transfer service.
  - Picker, drag-and-drop and file-reference paths converge on attachment.add; the existing add_file_reference alias remains file-only and cannot create a peer handler.
  - Remove changes only the selected unsent tray member; retry resumes its recorded failed operation and neither action clears unrelated composer state.
  - Open, download and details resolve the recorded attachment/version and disclose unavailable, stale, unsupported, retained or redacted states rather than substituting current bytes.
  - Freeze_reference captures the exact send-time project reference; save_to_project delegates to FileSafe with exact path, permission and lineage binding.
  - Folder manifest and selected extraction identities remain separate; scheduled and historical content never silently follows current folder bytes.
  - Touch Closure carries one partial row per command. Markdown contract refs denote owner declarations only; absent executable request/result/error schemas, native dispatch, storage, receipt and GUI proof remain explicit gaps.
  - Required unadmitted event families block their effect; an empty production event list or a receipt cannot authorize an otherwise inadmissible mutation.
validation_surfaces: [Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json, Plans/touch_closure.json, scripts/pm-assistant-contract-check.py, future native attachment identity permission folder FileSafe and reverse-route fixtures]
risk_class: attachment_owner_split_or_false_contract_closure
reasoning_tier: high
context_scope: attachment_owner_reference_repair
implementation_surfaces: [Plans/FileManager.md, Plans/touch_closure.json, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: owner_and_touch_accounting_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- USER-PACKET-GAP-CLOSURE-20260910
- Plans/UI_Command_Catalog.md#UCC-158
- PM_Assistant_v2_Additive_Correction_v4:FOLDER-001..008
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
negative_constraints: [No invented machine schema or native proof., No peer file or folder transfer owner., No loss of captured version or source identity., No event or readiness admission.]
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-158, ContractName:Plans/FileSafe.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/DRY_Rules.md#DR-040

## Jujutsu D5 Owner Requirements (2026-09-11)

These accepted requirements consume the native owner in `Plans/Jujutsu_Integration.md` and the shared Source Control boundary; planning acceptance is not runtime or readiness evidence.

### F-082 - Nearest Existing Newline Policy

```yaml
plan_unit_id: F-082
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: For newly inserted newline boundaries in mixed-ending text, the shared editor buffer uses the nearest
  existing line ending. Ordinary Save preserves surviving existing CRLF, LF and CR boundaries exactly. This is a
  required editing policy. The existing optional paste normalization remains limited to the inserted paste transaction
  and does not normalize surviving surrounding file content or reopen ordinary Save behavior.
gui_related: false
gui_classification_reason: Defines safety, persistence, or verification behavior rather than visual presentation.
depends_on:
- F-008
- F-027
unblocks: []
acceptance_criteria:
- Insertion and replacement in mixed CRLF/LF/CR fixtures inherit the nearest surviving existing boundary for each
  newly created newline; surviving boundaries outside the edited range are byte-preserved.
- Ordinary Save with no edit preserves the complete existing line-ending sequence; save after a local edit changes
  no surviving boundary outside that edit.
- Paste with normalization off preserves pasted endings; when the existing optional normalization is selected, newly
  normalized boundaries follow the nearest-existing policy without normalizing the whole buffer.
- The policy does not change shared-buffer undo grouping, explicit Save, dirty-state preservation after failure,
  encoding limits, or FileSafe write authority.
validation_surfaces:
- future focused F-082 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_filemanager
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d020
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/FileManager.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

### F-083 - Native Historical And Read-Only File View Consumers

```yaml
plan_unit_id: F-083
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: File Manager and editor consume Jujutsu-owned read-only browsing, earlier-state browsing, workspace
  adoption/hide state, grouped recovery, supported redo, reverse-selected-operation and managed rewrite previews
  through the shared Source Control route. Historical and preview content carries exact Project, repository, workspace,
  selected operation/revision and file identity and remains distinct from the current path-backed writable buffer.
  The shared buffer authority retains editor-local undo and Save; native operation recovery never becomes editor
  Ctrl+Z.
gui_related: true
gui_classification_reason: Defines visible editor identity and state behavior.
depends_on:
- F-008
- F-019
- F-055
- F-081
unblocks: []
acceptance_criteria:
- Earlier-state graph/tree/bookmark navigation and file opens preserve the chosen operation context. Missing/pruned
  targets and unsupported reads remain visible; browsing never restores, switches or writes the active workspace.
- Read-only and preview file views cannot silently snapshot, migrate, reconcile or update original native metadata.
  Any supported disposable indexing or preview storage follows FileSafe and storage owners.
- Adoption/repair refreshes file routes only after the native owner confirms the explicit identity mapping and applied
  state. Hide/unhide changes visibility only and preserves dirty buffers, native workspace registration and file
  identity.
- Group undo, redo, reverse-selected-operation and preview apply use the native transaction owner with currentness
  and authorization checks; affected current buffers refresh only on confirmed applied state, preserve recovery
  attention on failure and explain changed undo history.
- Preview and historical views cannot silently replace the contents, dirty state, save target, file-watch identity
  or undo branch of a current ordinary file tab.
validation_surfaces:
- future focused F-083 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_filemanager
implementation_surfaces:
- Plans/FileManager.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d001
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d003
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d004
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d008
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d009
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d043
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/FileManager.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-043, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Source_Control_System.md

## DL-180 to DL-185 — Opening Files From The File Tree Into Panels (2026-10-09)

Jared's home redesign (`Plans/Decision_Log.md#DL-180`, decision D7) makes Home's centre one universal panel system and
gives every file reference one set of opening rules. This addendum adds F-090: how the file tree opens files into the
panels. The rules themselves are `Plans/FinalGUISpec.md#F3-634`'s (one opening module, kept single by
`Plans/DRY_Rules.md#DR-071`), and the placement fields are `Plans/Contracts_V0.md#CV-360`'s; F-090 cites them and adds
only what is the file tree's own. It supersedes F-080 (the four stable editor panels and the Open in Panel 1 to 4
submenu) and the Home reconciliation of 2026-08-04 above it, and amends with dated notes F-009 (which panel a click
lands in), F-017 (the File Editor strip and the floating editor panels), F-023 (the focused editor group as the open
target), F-033 (file paths clicked in chat), F-034 and F-036 (the editor-panel target fields), F-040 (terminal tab
identity), F-067 ("Open in Terminal" and placement), F-073 (the minimap scrollbar stays) and the prose of sections 1,
2.1, 2.4, 4.1's route rules, 7 and 9. It creates no WorkNodes, NodeSeeds, executable queues, implementation files or
production build tasks.

### F-090 - Opening Files From The File Tree Into Panels

```yaml
plan_unit_id: F-090
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  The file tree opens files into the home panels through the one opening module (DL-180, D7;
  Plans/FinalGUISpec.md#F3-634, Plans/DRY_Rules.md#DR-071) and keeps no placement or dedupe rule of
  its own. A single click on a file row opens the file in the target panel's preview tab, with an
  italic label, which the next single click replaces, and leaves keyboard focus in the tree so the
  arrow keys keep walking it; a double click opens the file kept and moves focus to its tab; an edit
  in the tab, or dragging the tab, keeps a preview tab. With the Preview Tabs setting off
  (`general.interaction.preview-tabs`, Plans/Settings_System.md#SSYS-050), a single click opens the
  file kept. Enter on a focused file row opens it as a double click does. The tree dispatches the
  existing `cmd.file.open` with the placement fields of Plans/Contracts_V0.md#CV-360 beside the file's
  identity: `mode: preview` for a single click, `mode: keep` for a double click or Enter, `where:
  panel` for Alt+click, and `background: true` for Ctrl+click (Cmd+click on macOS), which opens the
  file without taking focus. A file already open anywhere is revealed where it is, as F3-634 says.
  Alt+click opens the file in a new panel by the fit rule (Plans/FinalGUISpec.md#F3-630). The target
  of an ordinary click is the last-focused panel that holds documents, as F3-634 says; this unit does
  not restate that rule. The file row's context menu starts with Open (kept, in that target), Open in
  new panel (`where: panel`) and Open to the side (`where: right`, a new panel to the right of the
  target panel), then a separator and the existing file-tree actions of section 11. The Open in Panel
  submenu with Panel 1 to Panel 4 and its `target_editor_panel_id` routing retire. Open in Terminal on
  a folder reveals the last-focused terminal tab whose folder is that folder, else opens a new
  terminal tab there; on a file it uses the file's folder in the same way; the terminal tab lands
  where F3-634 places a terminal. A folder row's single click still expands or collapses it and opens
  nothing. Opening, revealing and keeping a file change only the Home layout and the file's tab: the
  tree's selection, expansion, filter and multi-select state are its own (F-009, F-011) and never
  written into the Home layout record. This supersedes F-080 and the editor-panel targets of F-017,
  F-034 and F-036, and amends F-009, F-023, F-033, F-040 and F-067. The same opening module and
  preview/keep rules serve explicit app file identities; Open in Terminal uses that file's admitted
  Computer/folder/profile. Conversion maps moved files and preserves outside-file/buffer identities
  without opening a second Assistant or losing unsaved edits.
gui_related: true
gui_classification_reason: Defines what a person sees happen when they click, double-click, Alt+click or right-click a file or folder in the file tree.
split_recommended: false
depends_on: [DL-180, F3-634, CV-360]
unblocks: [ATS-075, GRRC-040]
acceptance_criteria:
  - "A single click on a file row opens that file in the target panel's one italic preview tab, replacing the previous preview there, and focus stays in the tree; with Preview Tabs off it opens the file kept."
  - "A double click, or Enter on a focused file row, opens the file kept and moves focus to its tab; an edit in a preview tab or a drag of it keeps it."
  - "Each open dispatches exactly one `cmd.file.open` with CV-360's placement fields and no `target_editor_panel_id`, `target_editor_group_id` or `target_group`."
  - "Clicking a file that is already open in any panel, including a collapsed panel or one hidden in \"+N\", reveals that tab and opens no second tab."
  - "Alt+click opens the file in a new panel by the fit rule, and Ctrl+click (Cmd+click) opens it without taking focus."
  - "The file row's context menu starts with Open, Open in new panel and Open to the side, and has no Open in Panel submenu."
  - "Open in Terminal on a folder reveals the last-focused terminal tab whose folder is that folder, else opens a new terminal tab there; on a file it uses the file's folder in the same way."
  - "No WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, or production build tasks are created by this unit."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/FileManager.md
  - Plans/FinalGUISpec.md
  - Plans/Contracts_V0.md
node_compile_hint:
  mode: gui_promotion_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-180
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D7, D8)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-CONTRACT-v1-778c8494e6.md,
  SHA-256 aa16fc080f44f6824b0ef32a2b568bfcae81277b6962caaba1b441015d68dae9 (sections 6 and 6.2; concept lineage
  only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md, SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8
  (section 3.4 and gap C5; audit lineage only)
- Concepts/home-redesign/src/panels/js/48-shims.js on concept/home-panels-20261009 (the tree's clicks and its context-menu
  rows; concept lineage only)
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N3/N6/N12/N24/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
  - "cmd.file.open"
  - "mode: preview"
  - "mode: keep"
  - "where: panel"
  - "where: right"
  - "background: true"
  - "Open in new panel"
  - "Open to the side"
  - "Open in Terminal"
negative_constraints:
  - "Do not give the file tree a placement or dedupe rule of its own."
  - "Do not open a file that is already open a second time, or move its tab."
  - "Do not route a tree open by `target_editor_panel_id`, `target_editor_group_id` or `target_group`, or offer Panel 1 to Panel 4."
  - "Do not write the tree's selection, expansion or filter into the Home layout record."
compatibility_only_notes:
  - "The concept routes the tree through a compatibility shim over its old handlers; the shim and its names are concept lineage, not product names."
stale_retired_dispositions:
  - "Amended 2026-10-10 (lead ruling L11): Open in Terminal reveals the last-focused terminal tab in the target folder, else opens one there."
  - "Superseded 2026-10-09 (DL-180): F-080's Open in Panel submenu with Panel 1 to Panel 4, its four stable editor panel identities and its target_editor_panel_id routing."
owner_boundary_notes:
  - "F3-634 owns the opening rules and where a new tab lands, CV-360 the placement fields, F3-635 the tab kinds, and F3-639 the editor tab; this unit owns only the file tree's gestures and its context-menu open rows."
owner_hints:
  - Plans/FileManager.md
  - Plans/FinalGUISpec.md
  - Plans/Contracts_V0.md
  - Plans/UI_Command_Catalog.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/FinalGUISpec.md#F3-634, ContractName:Plans/Contracts_V0.md#CV-360, ContractName:Plans/DRY_Rules.md#DR-071, ContractName:Plans/FileManager.md#F-080

### F-150 - file.copied prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.copied@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.copied.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Clipboard Copy alone produces no event. A completed paste duplicates the source into a distinct result node; source identity and bytes remain unchanged. Conflict cancellation, a failed copy or a partial transfer produces no completed event. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::paste_nodes for cmd.file.paste_nodes, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_copied.schema.json
(pm.file_manager_event.file_copied.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

Actual identity requirement: result_node_ref != source_node_ref; the original resolver must also reject distinct aliases of the same native node. Claimed semantic booleans cannot override this relation.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.copied, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.copied", operation_id, original_subject_ref].
event_id is "evt_file_copied_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.copied:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_copied.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.copied,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.copied:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.copied@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.copied payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-150
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.copied@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::paste_nodes uses cmd.file.paste_nodes, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_copied.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.copied@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2295. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_copied_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_copied.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.copied", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-151 - file.created prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.created@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.created.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Creation requires a single valid parent and validated name; empty names, dot/dot-dot, separators and platform-reserved names are refused before mutation. The result must be a newly committed node in that exact container. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::new_file for cmd.file.new_file, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_created.schema.json
(pm.file_manager_event.file_created.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

Actual identity requirement: result_node_ref != destination_container_ref; the resolved result is a new child of that exact existing container, never an alias of the container. Claimed semantic booleans cannot override this relation.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.created, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.created", operation_id, original_subject_ref].
event_id is "evt_file_created_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.created:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_created.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.created,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.created:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.created@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.created payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-151
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.created@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::new_file uses cmd.file.new_file, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_created.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.created@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2296. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_created_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_created.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.created", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-152 - file.deleted prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.deleted@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.deleted.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** F2-205 is adopted unchanged: default OS trash, explicitly confirmed permanent deletion for Shift+Delete or trash-unavailable, and separate FileSafe journaled same-directory tombstone custody where applicable. No quarantine label may impersonate OS trash; no silent permanent fallback. Only settled deletion emits; denial or partial deletion does not. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::delete for cmd.file.delete, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_deleted.schema.json
(pm.file_manager_event.file_deleted.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.deleted, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.deleted", operation_id, original_subject_ref].
event_id is "evt_file_deleted_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.deleted:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_deleted.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.deleted,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.deleted:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.deleted@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.deleted payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-152
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.deleted@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::delete uses cmd.file.delete, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_deleted.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.deleted@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2297. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_deleted_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_deleted.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.deleted", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-153 - file.exported prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.exported@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.exported.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Save Local Copy requires a verified readable source and an explicitly chosen authorized local destination. A committed copy-out preserves the source Project-relative identity and source bytes. A picker opening, offered OS drag URI, cancelled transfer or partial transfer is not export completion. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::save_local_copy for cmd.file.save_local_copy, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_exported.schema.json
(pm.file_manager_event.file_exported.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.exported, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.exported", operation_id, original_subject_ref].
event_id is "evt_file_exported_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.exported:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_exported.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.exported,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.exported:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.exported@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.exported payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-153
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.exported@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::save_local_copy uses cmd.file.save_local_copy, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_exported.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.exported@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2298. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_exported_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_exported.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.exported", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-154 - file.moved prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.moved@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.moved.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Cut alone produces no event. Completed paste in move mode requires destination commit and successful source removal. Copy success with source removal failure leaves both and reports the existing error, with no completed moved event. Preserve the node identity across the move. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::paste_nodes for cmd.file.paste_nodes, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_moved.schema.json
(pm.file_manager_event.file_moved.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.moved, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.moved", operation_id, original_subject_ref].
event_id is "evt_file_moved_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.moved:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_moved.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.moved,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.moved:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.moved@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.moved payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-154
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.moved@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::paste_nodes uses cmd.file.paste_nodes, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_moved.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.moved@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2299. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_moved_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_moved.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.moved", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-155 - file.renamed prepared Event Authority contract

Newly authored owner contract under DL-045 for **file.renamed@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row file.renamed.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Rename changes the basename of one exact node after name validation and FileSafe commit, preserves its node identity, and binds old and new path snapshots. It is not a copy, export or a different-parent move. Exactly one file root is the subject; no folder event substitutes for it.
The only producer is handlers::file::rename for cmd.file.rename, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/file_renamed.schema.json
(pm.file_manager_event.file_renamed.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For file.renamed, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "file.renamed", operation_id, original_subject_ref].
event_id is "evt_file_renamed_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"file.renamed:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.file_renamed.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw file.renamed,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:file.renamed:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** file.renamed@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed file.renamed payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-155
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  file.renamed@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::rename uses cmd.file.rename, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.file_renamed.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): file.renamed@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2300. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: file_renamed_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/file_renamed.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["file.renamed", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-156 - folder.copied prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.copied@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.copied.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Clipboard Copy alone produces no event. A completed paste duplicates the source into a distinct result node; source identity and bytes remain unchanged. Conflict cancellation, a failed copy or a partial transfer produces no completed event. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::paste_nodes for cmd.file.paste_nodes, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_copied.schema.json
(pm.file_manager_event.folder_copied.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

Actual identity requirement: result_folder_ref != source_folder_ref; the original resolver must also reject distinct aliases of the same native node. Claimed semantic booleans cannot override this relation.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.copied, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.copied", operation_id, original_subject_ref].
event_id is "evt_folder_copied_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.copied:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_copied.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.copied,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.copied:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.copied@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.copied payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-156
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.copied@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::paste_nodes uses cmd.file.paste_nodes, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_copied.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.copied@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2308. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_copied_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_copied.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.copied", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-157 - folder.created prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.created@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.created.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Creation requires a single valid parent and validated name; empty names, dot/dot-dot, separators and platform-reserved names are refused before mutation. The result must be a newly committed node in that exact container. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::new_folder for cmd.file.new_folder, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_created.schema.json
(pm.file_manager_event.folder_created.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

Actual identity requirement: result_folder_ref != destination_container_ref; the resolved result is a new child of that exact existing container, never an alias of the container. Claimed semantic booleans cannot override this relation.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.created, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.created", operation_id, original_subject_ref].
event_id is "evt_folder_created_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.created:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_created.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.created,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.created:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.created@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.created payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-157
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.created@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::new_folder uses cmd.file.new_folder, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_created.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.created@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2309. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_created_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_created.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.created", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-158 - folder.deleted prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.deleted@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.deleted.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** F2-205 is adopted unchanged: default OS trash, explicitly confirmed permanent deletion for Shift+Delete or trash-unavailable, and separate FileSafe journaled same-directory tombstone custody where applicable. No quarantine label may impersonate OS trash; no silent permanent fallback. Only settled deletion emits; denial or partial deletion does not. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::delete for cmd.file.delete, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_deleted.schema.json
(pm.file_manager_event.folder_deleted.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.deleted, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.deleted", operation_id, original_subject_ref].
event_id is "evt_folder_deleted_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.deleted:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_deleted.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.deleted,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.deleted:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.deleted@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.deleted payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-158
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.deleted@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::delete uses cmd.file.delete, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_deleted.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.deleted@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2310. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_deleted_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_deleted.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.deleted", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-159 - folder.exported prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.exported@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.exported.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Save Local Copy requires a verified readable source and an explicitly chosen authorized local destination. A committed copy-out preserves the source Project-relative identity and source bytes. A picker opening, offered OS drag URI, cancelled transfer or partial transfer is not export completion. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::save_local_copy for cmd.file.save_local_copy, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_exported.schema.json
(pm.file_manager_event.folder_exported.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.exported, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.exported", operation_id, original_subject_ref].
event_id is "evt_folder_exported_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.exported:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_exported.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.exported,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.exported:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.exported@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.exported payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-159
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.exported@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::save_local_copy uses cmd.file.save_local_copy, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_exported.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.exported@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2311. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_exported_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_exported.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.exported", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-160 - folder.moved prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.moved@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.moved.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Cut alone produces no event. Completed paste in move mode requires destination commit and successful source removal. Copy success with source removal failure leaves both and reports the existing error, with no completed moved event. Preserve the node identity across the move. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::paste_nodes for cmd.file.paste_nodes, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_moved.schema.json
(pm.file_manager_event.folder_moved.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.moved, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.moved", operation_id, original_subject_ref].
event_id is "evt_folder_moved_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.moved:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_moved.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.moved,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.moved:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.moved@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.moved payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-160
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.moved@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::paste_nodes uses cmd.file.paste_nodes, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_moved.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.moved@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2312. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_moved_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_moved.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.moved", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

### F-161 - folder.renamed prepared Event Authority contract

Newly authored owner contract under DL-045 for **folder.renamed@1.0.0** only; prepared without admission.
Per-family search and negative evidence: reports/event-authority-20261104/DFM.md, row folder.renamed.
No append is permitted until this exact family/version is admitted and native gates pass.

**Semantics and transitions.** Rename changes the basename of one exact node after name validation and FileSafe commit, preserves its node identity, and binds old and new path snapshots. It is not a copy, export or a different-parent move. Exactly one selected folder root is the subject; descendants belong to that root operation and are not independently reported as completed roots. Descendant counts and any manifest refs must match the original verified transfer/deletion receipt, including zero for an empty folder.
The only producer is handlers::file::rename for cmd.file.rename, through the existing FileManager transfer/mutation owner;
no watcher, clipboard-copy action, renderer or history reader emits it. Capture the actual accepted
OperationId, original command instance/correlation, Project, selected root and receipt before effects.
The payload is the closed schema Plans/event_payloads/file_manager/folder_renamed.schema.json
(pm.file_manager_event.folder_renamed.schema.v1, version 1.0.0), adopted in full. Required fields are not inferred from UI focus.

**Ordering and first custody.** Validate exact scope, permissions, FileSafe decision, source version and
conflict outcome before mutation. The original FileSafe/transfer owner settles the actual filesystem
effect and original receipt before this producer prepares a completed event. Original operation
receipt/evidence refs must authenticate the entire payload, node kind, affected set, command/handler,
timestamp and terminal result, not merely report success. Append follows that settled receipt;
terminal public completion follows the original append acknowledgement. Explicitly adopt
SP-286/CV-339 storage.first_append_receipt.resolve.v2 for semantic acknowledgement replay only,
including the original eleven-field AppendReceipt and four-field original_append_result. Full-value
recovery separately adopts storage.first_append_receipt.resolve_full_value.v1 with the exact closed
Plans/event_append_receipt_contracts.schema.json#/$defs/full_value_request containing the complete
ORIGINAL EventRecord, including its three Storage-assigned fields, never an asserted digest. Require
the actual selected canonical custody_v2 row (2.0.0), exact original event ID and recomputed CV-339
full-value commitment. The closed #/$defs/full_value_result returns first_append_receipt,
original_segment_ref and original_event_value_commitment; compare all three to that immutable row.
After every resolver, validator and copy, recheck the complete original request, frozen operation
payload/epoch, candidate, selected row, current SP-278 authority, access and control revision before
terminalization or disclosure. Alternate semantic IDs, v1/no witness, changed typed values, source or
backup skew and late changes fence; no backfill, reconstruction or fallback to semantic proof.
Use the actual current ordinary SeglogFrameV2 append/read and SP-336 group durability; no invented
per-group manifest sync. Uncertain mutation or append is recovery-required. Reconcile the original
operation receipt and first append with their original owners; never perform a second filesystem
effect to repair missing history. A lost previously issued receipt is not permission to mint one.
Failed/cancelled/no-op originals use SP-560 no_event_settled and append no completed event; uncertain
effects stay fenced. Missing or contradictory original custody fences completion. The SP-560 domain intent/receipt is
original operation custody, not a dispatchable pending-event outbox; it never authorizes effect replay.

**Identity and scope.** This schema's scope is project_only: its real project_id equals the EventRecord
Project and original command/operation scope. App operations do not acquire a fabricated Project or
this Project payload; their existing product behavior is unchanged and no app event is admitted here.
operation_id is the genuine immutable accepted OperationId, not a retry counter or newly generated
replacement. A batch has one completed event per selected root, keyed by that root's original opaque
subject ref (result_node_ref/result_folder_ref for creation, source_node_ref/source_folder_ref for
copy/export, prior_node_ref/prior_folder_ref for delete, node_ref/folder_ref for rename/move).
For folder.renamed, let T be RFC 8785 canonical JSON of the string array
[storage_instance_id, recovery_epoch_decimal, project_id, "folder.renamed", operation_id, original_subject_ref].
event_id is "evt_folder_renamed_" plus lowercase SHA-256(UTF8(T)); the scoped idempotency_key is
"folder.renamed:" plus that same digest. Envelope source is the captured command owner and envelope timestamp
equals payload ts; correlation_id equals the original command correlation. No Run or Thread is invented.
Freeze this identity with the original effect receipt; retries preserve the original epoch and tuple.
A verified older restore never renames an old operation as fresh. An actual new accepted operation
uses Storage's current recovery epoch. Duplicate identity with unequal payload/custody is a conflict.

**Replay and consumers.** reader.filemanager.folder_renamed.v1@1.0.0 is the newly authored operating
history-inspection reader of this exact family, not a mutation or tree-state projector. It explicitly
adopts SP-278 reader.storage.event_record_index@1.0.0 and its generic EventRecord-index checkpoint:
authenticate the CURRENT-selected root/generation, source frames, CRC/schema, complete coverage,
frontier, original scope and dedupe before delivery. SP-278 alone owns its durable checkpoint schema,
key, same-redb CAS advance and rebuild; this family owns no stored projection, offset or checkpoint,
and creates no storage-value registry row. Its transient read position may not be persisted.
Each live read joins its actual transaction snapshot to SP-278's nine-field durable token (DL-076);
never persist redb_snapshot_id. Replay returns the original history and receipt, with no filesystem,
clipboard, tree refresh mutation, network transfer, toast or new event. Lost acknowledgement resolves
the same first receipt; re-reading cannot claim that the current disk still matches historical state.
Generic checkpoint failure fences the reader until the actual SP-278 owner rebuilds from retained
canonical seglog. Retention gaps remain disclosed as gaps, never recreated file operations.

**Custody and retention.** Canonical seglog owns the event and coherent canonical backup; SP-286 owns
first-receipt custody. This family separately adopts SP-560 filemanager_operation_custody.v1
and its closed operation_custody, accepted_command, settlement and path_snapshot_entry schemas
in Plans/filemanager_operation_contracts.schema.json. FileManager owns its accepted intent and
settled original receipt; FileSafe/transfer owners keep their distinct original journals. The event
contains no raw paths, file-content copy, transfer manifest or undo authority.
receipt_ref is exactly pmref:filemanager_operation:<H>, where H is SP-560's SHA-256
original-operation token for the original accepted root slot. filemanager.operation_custody.resolve.v1
reads that exact table/key/store, joins Project/OperationId/family/command/correlation and frozen
acceptance recovery_epoch, and returns the immutable settlement; caller copies are not authority.
Opaque pm-path-ref:v1:project:<token> resolves through filemanager.path_snapshot.resolve.v1
only to its unique settled path_snapshot_entry in that receipt and snapshot revision, preserving
Computer/root identity, exact relative components and captured node-or-absence. The resolver
checks current access/deletion/retention before returning any private location; spelling never
proves existence. Never use current focus, current paths or another receipt as a substitute. Other pmref values resolve
only under their actual typed original owner. Reject raw paths, file bodies, credentials, URLs with
secrets and arbitrary evidence text. A retained event or backup does not grant access to a deleted,
expired or unauthorized body; render its reference unavailable. Restore reconciles the original
event/receipt/source backup epoch before reads; skew fences, never reconstructs originals.
Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «retention_policy_ref: PENDING_RETENTION_DECISION.»
Candidate existing classes: receipt/audit/source-lineage authority versus ordinary telemetry or
non-authority operational history (Storage Case L-3, SP-026; table at lines 17403-17418 at base
be4766513f). Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «No class is selected.» File bytes, OS trash and FileSafe tombstone policies remain their
own owners' policies. The generic checkpoint keeps SP-278's existing policy, with no new assignment.

**Compatibility and withdrawal.** Dispatch only this exact schema ID and 1.0.0; unknown revisions
are unavailable, never coerced or treated as sibling families. Existing unadmitted drafts gain no
historical admission. No alias, sibling outcome or app variant is admitted. To withdraw folder.renamed,
this family independently adopts SP-560 filemanager_family_control.v1 at the literal key
filemanager_family_control.v1:{hex(storage_instance_id)}:folder.renamed:1.0.0 and its closed
family_control schema. storage.filemanager_family_control.cas.v1 owns its revision-checked durable
publication under the same writer/coordinator gate as command acceptance and append issuance.
Active-to-draining CAS fences fresh dispatch and freezes exact in-flight operation keys; only those
originals may reconcile. Unresolved effects or receipts prevent final cutoff. After all issued original
receipts settle, one durable CAS publishes withdrawn with writer_cutoff_sequence equal to the last
admitted sequence and no drain members. No append crosses that final cutoff. The reader joins this
actual control, exact version and SP-278 snapshot and revalidates control revision immediately before
delivery; missing control, post-cutoff sequence or late withdrawal fences. Reader retirement sets
reader_enabled=false by the same CAS before replacement; the replacement
must prove its own version/schema and SP-278 current coverage. No family projector is rebuilt because
none exists. SP-278 rebuild never repeats original effects, rewrites originals or changes the cutoff.
Retention and writer admission remain open; this document grants no runtime authority.

**Bounded storage and current-writer refusal.** folder.renamed@1.0.0 independently adopts
SP-337/SP-340 and SP-560's physical operation_custody_value/family_control_value alternatives.
Both companions use canonical redb, coordination_and_storage, the existing advisory 2147483648-byte
canonical group budget and a 16384-byte canonical MessagePack physical-value limit. Above that limit,
store the complete logical value through the closed SP-337 reference alternative; no truncation,
inline oversized receipt or cap on legitimate drain membership. Event bodies through 16384 bytes
stay inline; larger bodies use empty payload={} and the SP-560 BLAKE3/size/media payload_ref.
Resolve and validate the exact closed folder.renamed payload before semantic checks; compare the ORIGINAL
stored EventRecord representation for full-value proof. Referents are durable before reference
publication, included in coherent backup and rechecked for exact bytes/hash/size, current access and
retention before use. Missing or changed referents fence. This family's current append AND retry
refuse replay_policy=projector_replay_only as replay_only_not_appendable; its writer uses
replay_policy=dedupe_by_idempotency_key. Compatibility replay never grants writer authority.
Retry equality selects exactly CV-339's caller-owned semantic fields, excluding Storage-assigned
sequence_id, observed_at_utc and persisted_at_utc; fetching the original complete value remains a
separate strict proof. This family's transient SP-278 delivery binding joins the exact original
storage_instance_id, recovery_epoch, event_id and encoded Project partition; a foreign checkpoint
identity fences. No family checkpoint or durable snapshot ID is introduced. Its history_settled CAS
requires the exact original settled payload, original complete EventRecord and original first receipt,
together with the strict full-value request/result/v2 witness and final equality/currentness checks.
An unrelated well-formed event or semantic-only proof cannot terminalize this operation.

**Oracles.** Plans/filemanager_event_contract_fixtures.json and
scripts/pm-filemanager-event-contracts.py cover this exact family's positive completed payload,
extra-field/missing-field/kind/scope refusals, original-identity retry and unequal retry conflict,
effect-before-append-before-ack ordering, lost receipt fencing, and side-effect-free replay.
Native original receipt authentication, filesystem races, crash/restore, permissions and actual
SP-278/SP-286 execution are required and NOT_RUN; static models do not prove them.

```yaml
plan_unit_id: F-161
unit_type: contract
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: |-
  folder.renamed@1.0.0 has its own prepared contract in the immediately preceding section. Producer handlers::file::rename uses cmd.file.rename, original operation custody, SP-286/CV-339, and its exact history reader reader.filemanager.folder_renamed.v1@1.0.0 through SP-278. No admission, stored family projection, new filesystem behavior or retention choice is granted.

  Current selected assignment (2026-11-19): folder.renamed@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2313. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/storage-plan.md#SP-560 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Binds internal event persistence for existing file actions.
split_recommended: false
depends_on: [DL-045, SP-278, SP-286, CV-339, SP-560, CV-560, ATS-280]
unblocks: []
acceptance_criteria:
  - "Exact family schema, identity, receipt ordering, replay, custody and withdrawal are enforced."
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «PENDING_RETENTION_DECISION and absent admission prohibit runtime append.»"
validation_surfaces:
  - python3 scripts/pm-filemanager-event-contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: file_event_original_custody
reasoning_tier: high
context_scope: folder_renamed_event_authority
implementation_surfaces: [Plans/FileManager.md, Plans/event_payloads/file_manager/folder_renamed.schema.json]
node_compile_hint: {mode: prepared_without_admission, create_worknodes: false}
source_lineage: [Plans/UI_Command_Catalog.md, Plans/Decision_Log.md#DL-045, reports/event-authority-20261104/DFM.md]
preserved_exact_tokens: ["folder.renamed", "PENDING_RETENTION_DECISION"]
negative_constraints:
  - No event registry append or native readiness claim.
owner_hints: [Plans/FileManager.md]
```

## Markdown Preview Chunking, Automatic Inert Option, And Path Disambiguation Addendum (2026-11-23, DL-2601)

### F-162 - Large Chunked Markdown Previews, Automatic Inert Option, And Path Disambiguation

```yaml
plan_unit_id: F-162
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Large and untrusted Markdown file previews in FileManager (§6, §11.5, §14) use the standalone shared Rust Markdown
  pipeline (DR-093, ACD-641, ACD-643, DL-2601) with three required protections: (1) Block-boundary chunked
  virtualization within F-028 limits: preserve F-028's configured hard file cap and truncation (5 MB default),
  virtualizing admitted Markdown content at parser-confirmed closed block boundaries into roughly 4 KiB UTF-8 byte
  chunks, rendering any single block over 128 KiB UTF-8 bytes as raw source, extracting link and footnote reference
  definitions once strictly across the admitted buffer revision (never scanning beyond F-028 truncation; out-of-range
  definitions stay unresolved until an authorized load expands the admitted range) and propagating them to every
  admitted chunk (rebinding spans, revisions, references, and capabilities per subject), ensuring Select All selects
  the full admitted canonical range and Copy writes it to the clipboard, and allowing revision-checked preview task
  checkbox edits (RTIM-033 toggle_checkbox mapped to canonical file byte offsets) strictly in writable workspace
  buffers (read-only in inert and snapshot previews). (2) Automatic inert pipeline option: derived automatically by
  the preview host before rendering whenever trust_state is preview_untrusted (F-070) or the subject is a Backup
  snapshot browse (§11.5 cmd.backup.browse), with no user toggle, command, or Settings row; inert rendering shows
  links as non-navigable text, renders images as alt text or placeholders with zero network or filesystem fetches,
  suppresses all content mutation actions, and escapes raw HTML as literal text. (3) Deterministic literal-first
  path-vs-:line[:col] resolution order integrated with ACD-643 URL dispatch: image paths are always treated literally
  and never stripped of trailing :line[:col] suffixes; for preview file and code links/citations that are not
  forbidden schemes (javascript:, vbscript:, data:), protocol-relative //host, same-document #fragment anchors, or
  explicit web schemes (https:, http:, mailto:), ACD-643 dispatches to this subject-bound FileManager resolver BEFORE
  unknown-scheme rejection so that (a) Windows drive paths (C:\...) and UNC paths (\\host\share) are detected first
  (drive letters are never parsed as URL schemes and UNC paths never trigger network fetches), (b) the literal
  relative path is tested against the containing file's directory first (preserving POSIX filenames such as notes:12,
  timestamped folders such as 2026-11-23T14:05/README.md, and paths containing spaces), (c) a trailing :\d+(:\d+)?$
  locator is stripped only when the literal path does not exist and the stripped target resolves, and (d) workspace-
  root fallback applies only on a leading / or an explicit containing-directory miss (including root-level README.md),
  emitting a typed PM internal route to the exact PreviewSession subject or rendering unresolved targets as
  non-navigable plain text without silent directory misrouting.
gui_related: true
gui_classification_reason: Defines visible Markdown file preview chunking, automatic inert untrusted presentation, and relative link/image resolution.
split_recommended: false
depends_on:
- DL-2601
- DR-093
- F-028
- F-043
- F-070
- RTIM-027
- RTIM-033
- ACD-641
- ACD-643
unblocks: []
acceptance_criteria:
- "Large Markdown previews preserve F-028's hard file cap/truncation, virtualize admitted content at parser-confirmed closed block boundaries (~4 KiB UTF-8 byte chunks), render single blocks over 128 KiB UTF-8 bytes as raw source, extract and propagate reference definitions strictly across the admitted buffer revision (leaving definitions beyond truncation unresolved), select the full admitted canonical range on Select All (Copy writes clipboard), and restrict revision-checked RTIM-033 task edits to writable buffers."
- "F-070 preview_untrusted subjects and §11.5 Backup snapshot previews automatically set the inert pipeline option before rendering (no command, toggle, or Settings row) with non-navigable links, zero network/filesystem image fetches, suppressed mutation actions, and escaped raw HTML."
- "Image paths stay literal, while file/code link resolution runs inside ACD-643 dispatch before unknown-scheme rejection, detecting Windows drive/UNC paths first (blocking UNC fetches), testing literal containing-directory paths (notes:12, 2026-11-23T14:05/README.md, spaces) before stripping trailing :line[:col] locators, and using workspace-root fallback only on leading / or explicit miss."
- "No WorkNodes, NodeSeeds, executable queues, implementation files, or governance reseals are created by this unit."
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
risk_class: preview_scaling_security_and_path_misrouting
reasoning_tier: high
context_scope: markdown_streaming_and_preview_hardening_20261123
implementation_surfaces:
- Plans/FileManager.md
- Plans/rewrite-tie-in-memo.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: file_markdown_preview_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-2601
- Plans/FileManager.md#F-028
- Plans/FileManager.md#F-043
- Plans/FileManager.md#F-070
- Plans/rewrite-tie-in-memo.md#RTIM-033
preserved_exact_tokens:
- "4 KiB"
- "128 KiB"
- "inert"
- "2026-11-23T14:05/README.md"
- "PreviewSession"
- "Select All"
negative_constraints:
- Do not allow inert Markdown previews to perform network or filesystem fetches, activate link navigation, or expose content mutation actions.
- Do not add a user toggle, command, or Settings row for inert mode; derive it automatically from F-070 preview_untrusted and §11.5 snapshot identity.
- Do not strip :line[:col] suffixes from image paths or misparse colons in literal filenames, timestamped folders, or Windows drive letters as locators or URL schemes.
- Do not exceed F-028 hard file caps, scan past truncation for reference definitions, or break full-admitted-range Select All when chunking large Markdown previews.
owner_hints:
- Plans/FileManager.md
- Plans/Automated_Testing_System.md#ATS-086
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2601, ContractName:Plans/DRY_Rules.md#DR-093, ContractName:Plans/assistant-chat-design.md#ACD-641, ContractName:Plans/assistant-chat-design.md#ACD-643, ContractName:Plans/rewrite-tie-in-memo.md#RTIM-033, ContractName:Plans/Automated_Testing_System.md#ATS-086

## Screen buttons addendum (2026-12-24)

### F-163 - Save Files Automatically

```yaml
plan_unit_id: F-163
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Save files automatically (code.editing.autosave) has four steps: Off, After 500 ms, After 1 second and On focus
  change. It starts with Off. F3-651 says when each step saves, that a file without a name and a read-only one are never
  saved by it, and that it is announced without a message on the screen.
  An automatic save writes the same file as Save, with the same line endings and the same right to write.
  It never overwrites a change from outside. Before each write the file on disk is compared with the state the editor
  loaded or saved last, and the comparison and the write are one step that nothing else can come between. When an agent
  or another program changed the file, nothing is written. The automatic save of this file pauses, and the one question
  of F-026 is asked: Reload, Overwrite or Cancel, with Show diff. It stands as a line above the text and does not take the
  keyboard away. Until it is answered both versions stay. After Cancel the pause goes on until the person saves or
  reloads. A file that was deleted outside is not made again; the same line says so.
  A file that is binary, too large or cannot be decoded is opened without editing (F-027), so there is nothing to save.
  When a file can no longer be written while it is open, F-018 holds: the text stays unsaved, with the reason,
  Retry and Save As. The automatic save shows that once and tries again only after the next change, not every second. While
  an agent holds the write lock of the file it waits, and compares afterwards.
  An automatic save does not touch Undo. It is no step of its own and cuts nothing off: Undo goes back past it to what was
  there before, and the result counts as a change like any other.
  It writes exactly what was typed. It starts no formatter and changes no character, so nothing moves under the person's
  hands. What watches the file, such as a preview or the language server, sees it like every save.
  Save itself works as before with every step. Turning a step on writes nothing at once. With Off, unsaved text is still
  kept safe by general.startup.unsaved-capture.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [F-018, F-026, F-027, F3-651]
unblocks: []
acceptance_criteria:
  - "Nobody touched the setting: 10 typed lines stay unsaved until Save, and are there after a crash. Wrong: they are in the file after a second."
  - "After 1 second is on, an agent changes the file while the person types: the file keeps the agent's version, the text of the person stays in the editor, and one line asks. Wrong: one of the two is lost, or a window takes the next key."
  - "The agent writes between the comparison and the write: it counts as changed and nothing is overwritten. Wrong: the agent's version is gone."
  - "Three automatic saves while typing, then Undo four times: each Undo goes back one step of typing, past the saves. Wrong: Undo stops at the last save."
  - "The disk becomes read-only: one line with the reason, and the text stays unsaved. Wrong: a new message every second, or the unsaved mark goes away."
  - "A line with uneven spaces is saved automatically: the file has the same spaces and the cursor does not move. Wrong: a formatter tidied it."
  - "The file is deleted by another program: it is not made again without a yes. Wrong: it is back after a second."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: automatic_save_overwrites_the_work_of_an_agent
reasoning_tier: standard
context_scope: editor_automatic_save
implementation_surfaces:
  - Plans/FileManager.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q8; the advised way"
preserved_exact_tokens:
  - "F-163"
  - "code.editing.autosave"
  - "general.startup.unsaved-capture"
  - "Reload"
  - "Overwrite"
  - "Cancel"
negative_constraints:
  - "Do not overwrite a change from outside without a yes."
  - "Do not start a formatter from an automatic save."
owner_hints:
  - Plans/FileManager.md
```

ContractRef: ContractName:Plans/FileManager.md#F-018, ContractName:Plans/FileManager.md#F-026, ContractName:Plans/FileManager.md#F-027, ContractName:Plans/FinalGUISpec.md#F3-651
