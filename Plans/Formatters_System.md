# Formatters System (Canonical SSOT)


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.

## 0. Scope and SSOT status

This document is the **single canonical source of truth** for the Puppet Master formatter system — how formatters run, when they trigger, how they are configured, and how formatting changes are tracked. All other plan documents MUST reference this document by anchor (e.g., `Plans/Formatters_System.md#FORMATTER-CONFIG`) rather than restating formatter definitions or lifecycle rules.

Support-system SSOTs must surface runtime and safety gaps instead of hiding them: `Plans/Formatters_System.md` / `/Formatters_System.md` owns `format.*` event registration, HTE formatter delivery, and formatter `/schema`; `Plans/Tools.md` owns `mutation_capable` on the tool definition; `Plans/Plugins_System.md` / `/Plugins_System.md` owns in-process execution, subprocess-sandbox expectations, and prompt `/param` hooks; `Plans/Skills_System.md` / `/Skills_System.md` owns DAE `/bundling`, runtime skills `/listing`, and HTE reachability; `/FileSafe` owns file-safety boundaries when formatter subprocesses touch project files. Under-specified gaps must be visible in the owning SSOTs before implementation treats them as safe defaults.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md

### SSOT references (DRY)
- Locked decisions: `Plans/Spec_Lock.json`
- Canonical contracts (events/tools/auth): `Plans/Contracts_V0.md`
- DRY + ContractRef rule: `Plans/DRY_Rules.md`
- Canonical terms: `Plans/Glossary.md`
- Deterministic ambiguity handling: `Plans/Decision_Policy.md` + `Plans/auto_decisions.jsonl`
- Tool registry + tool semantics: `Plans/Tools.md`
- Run modes (HTE/DAE): `Plans/Run_Modes.md`
- Plugin system: `Plans/Plugins_System.md`
- OpenCode baseline (formatters): `Plans/OpenCode_Deep_Extraction.md` §7E
- GUI specification: `Plans/FinalGUISpec.md`
- Document packaging: `Plans/Document_Packaging_Policy.md` / `/Document_Packaging_Policy.md`
- File safety: `Plans/FileSafe.md` / `/FileSafe.md`
- Formatter owner path: `Plans/Formatters_System.md` / `/Formatters_System.md`

---

## 1. Definitions

<a id="DEF-FORMATTER"></a>
### 1.1 Formatter

A **Formatter** is an external command that transforms a file's content to conform to a style or convention. Puppet Master invokes formatters after file-write/edit operations during Hosted Tool Execution (HTE), and at the person's own save and paste as FS-076 says. Formatters are stateless; they read a file, transform it in-place, and exit.

<a id="DEF-FORMATTER-EVENT"></a>
### 1.2 Formatter trigger event

The formatter trigger event is an internal event equivalent to `File.Edited` — emitted whenever a hosted tool (`write`, `edit`, `patch`, `multiedit`) successfully modifies a file. This event carries the file path and extension.

ContractRef: ContractName:Plans/Glossary.md, ContractName:Plans/Run_Modes.md#STRATEGY-HTE

---

## 2. Lifecycle

<a id="LIFECYCLE"></a>

### 2.1 When formatters run

For the assistant, formatters run **after every file write/edit performed by hosted tools** (HTE strategy only). For the person's own files FS-076 holds. When a tool modifies a file:

1. The tool completes and emits a `File.Edited` event with the file path.
2. The formatter engine determines the file extension and finds matching enabled formatters (§3, §4).
3. Matching formatters are invoked **sequentially** in registration order.
4. The formatted file replaces the tool's output on disk.

Rule: Formatters MUST NOT run during Delegated Agent Execution (DAE). In DAE mode, the provider CLI manages its own formatting; Puppet Master performs no post-hoc formatting.

DAE analytics and `/blocked` truth still require a post-hoc `tool-event` story in the provider/run-mode event owners; the formatter subsystem records only HTE formatter events and must not synthesize DAE tool-event history after the fact.

ContractRef: ContractName:Plans/Run_Modes.md#STRATEGY-HTE, ContractName:Plans/Run_Modes.md#STRATEGY-DAE

### 2.2 Formatting changes in diffs and evidence


When a formatter modifies a file beyond whitespace-only changes, the diff between the tool's output and the formatted output is recorded in the evidence ledger as a `format.applied` event:

```
{
  "event_type": "format.applied",
  "formatter_id": "rustfmt",
  "file_path": "src/main.rs",
  "diff_bytes": 142,
  "timestamp": "..."
}
```

This ensures reviewers can distinguish agent-authored changes from formatter-applied changes.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord

### 2.3 Error handling

If a formatter command exits with a non-zero status:
- The original tool output is **preserved** (the file is not corrupted).
- A `format.error` event is logged with the formatter ID, file path, exit code, and stderr.
- The pipeline continues; formatter failures do not block the run.

ContractRef: PolicyRule:Decision_Policy.md§2

---

## 3. Built-in formatters

<a id="BUILT-IN-FORMATTERS"></a>

The following formatters are available out of the box. Each has an **auto-detection** check that runs once per session (or per project switch) to determine availability.

Rule: Built-in formatters are enabled by default when their detection check passes. Users can disable any formatter via config (§4).

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md

| Formatter | Extensions | Detection |
|-----------|-----------|-----------|
| `prettier` | .js, .jsx, .ts, .tsx, .html, .css, .json, .yaml, .md | `prettier` in package.json dependencies |
| `biome` | .js, .jsx, .ts, .tsx, .json, .css, .html | `biome.json` or `biome.jsonc` exists |
| `rustfmt` | .rs | `rustfmt` binary on PATH |
| `gofmt` | .go | `gofmt` binary on PATH |
| `ruff` | .py, .pyi | `ruff` binary on PATH + config present |
| `shfmt` | .sh, .bash | `shfmt` binary on PATH |
| `clang-format` | .c, .cpp, .h, .hpp | `.clang-format` file exists |
| `dart` | .dart | `dart` binary on PATH |
| `mix` | .ex, .exs, .eex | `mix` binary on PATH |
| `zig` | .zig, .zon | `zig` binary on PATH |
| `ktlint` | .kt, .kts | `ktlint` binary on PATH |
| `rubocop` | .rb, .rake | `rubocop` binary on PATH |
| `standardrb` | .rb, .rake | `standardrb` binary on PATH |
| `pint` | .php | `laravel/pint` in composer.json |
| `ocamlformat` | .ml, .mli | `ocamlformat` binary + `.ocamlformat` exists |
| `nixfmt` | .nix | `nixfmt` binary on PATH |
| `ormolu` | .hs | `ormolu` binary on PATH |
| `terraform` | .tf, .tfvars | `terraform` binary on PATH |
| `latexindent` | .tex | `latexindent` binary on PATH |
| `gleam` | .gleam | `gleam` binary on PATH |
| `cljfmt` | .clj, .cljs | `cljfmt` binary on PATH |

---

## 4. Configuration

<a id="FORMATTER-CONFIG"></a>

### 4.1 Global disable

Setting `config.formatters.enabled = false` disables **all** formatters globally. No formatters run regardless of per-formatter config.

ContractRef: PolicyRule:Decision_Policy.md§2

### 4.2 Per-formatter config

Each formatter can be individually configured:

```toml
[formatter.rustfmt]
disabled = false
command = ["rustfmt", "--edition", "2021", "$FILE"]
environment = { RUST_LOG = "warn" }
extensions = [".rs"]
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `disabled` | `bool` | `false` | When `true`, this formatter is skipped even if detected. |
| `command` | `string[]` | Built-in default | Command and arguments. `$FILE` is replaced with the file path at execution time. If empty (`[]`), the formatter is skipped. |
| `paths` | `object` | `{}` | One full path of the program for each `execution_host_id` on which the person chose one (LSPS-194). On any other computer the program is looked for by its name in `command`. |
| `environment` | `map<string, string>` | `{}` | Environment variables set when running the formatter command. |
| `extensions` | `string[]` | Built-in default | File extensions this formatter handles. Overrides the built-in extension list. |
| `on_save` | `bool` | `true` | When `true`, this formatter also runs when the person saves a file (FS-076). |
| `on_paste` | `bool` | `false` | When `true`, this formatter also tidies the lines the person pastes (FS-076). |
| `changed_lines_only` | `bool` | `false` | When `true`, this formatter changes only lines that were edited, for the person and for the assistant (FS-076). |

### 4.3 `$FILE` placeholder

The literal string `$FILE` in the `command` array is replaced with the absolute path of the file being formatted at execution time. If `$FILE` does not appear in the command, the file path is appended as the last argument.

### 4.4 Custom formatters

Users can define custom formatters by adding entries to the config with `command` and `extensions`. Custom formatters have no auto-detection; their `enabled()` check is always `true` (unless `disabled = true`).

```toml
[formatter.my-custom-formatter]
command = ["my-fmt", "--fix", "$FILE"]
extensions = [".xyz", ".abc"]
```

### 4.5 Config persistence

Formatter config is stored in:
- **Global:** `~/.config/puppet-master/config.toml` under the `[formatter]` section.
- **Project:** `.puppet-master/config.toml` under the `[formatter]` section (overrides global per-formatter).

ContractRef: ContractName:Plans/Plugins_System.md#PLUGIN-CONFIG

---

## 5. GUI requirements

<a id="GUI-FORMATTERS"></a>

The Formatters settings screen is a tab in the unified Settings page (`Plans/FinalGUISpec.md` §7.4).

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/DRY_Rules.md

### 5.1 Formatters tab

A dedicated **Formatters** tab in Settings MUST provide:

1. **Global disable toggle:** "Enable formatters" toggle (default on). When off, all formatters are skipped.

2. **Formatter list:** Table of all formatters (built-in + custom). Columns: Name, Extensions (truncated), Status (detected/not found/disabled/custom), Enable/Disable toggle. Built-in formatters that fail detection show "(not found)" in Status.

3. **Formatter detail (expand row):** Expanding a row shows:
   - **Command:** Editable command array (text input or tag list). `$FILE` placeholder highlighted.
   - **Environment:** Key-value editor for environment variables.
   - **Extensions:** Editable extension list.
   - **Format on save**, **Format on paste**, **Only changed lines:** three switches (FS-076).
   - "Reset to defaults" per field (for built-in formatters).

4. **Add custom formatter:** "Add formatter" button with fields: Name (ID), Command, Extensions, Environment. Validates: name unique, command non-empty, at least one extension.

5. **Remove:** Remove button for custom formatters. Built-in formatters can only be disabled, not removed.

6. **Scope selector:** Toggle between Global and Project config (same pattern as Permissions tab in `Plans/Permissions_System.md` §10.8).

### 5.2 ELI5/Expert copy

Formatter UI elements follow the app-level Interaction Mode (Expert/ELI5) toggle per `Plans/FinalGUISpec.md` §7.4.0. Tooltip keys: `tooltip.formatters.*` prefix.

- **ELI5:** Simplified view showing formatter list with enable/disable toggles only. Command, environment, and extension editing are hidden.
- **Expert:** Full view with all sections visible.

---

## 6. OpenCode baseline and Puppet Master deltas

<a id="BASELINE-DELTAS"></a>

Per `Plans/OpenCode_Deep_Extraction.md` §7E and §9E:

### 6.1 Baseline

OpenCode formatters run automatically after every `File.Event.Edited` bus event. Built-in formatters auto-detect availability via binary checks and config file presence. Config `formatter: false` disables all. Per-formatter config: `{ disabled, command, environment, extensions }`. `$FILE` placeholder in command arrays. Custom formatters added via config with `command` and `extensions`.

### 6.2 Puppet Master deltas

1. **Event-driven trigger in Rust:** OpenCode uses a TypeScript bus event system. Puppet Master implements the trigger via internal event dispatch after hosted tool write/edit operations.
2. **Formatter auto-detection in Rust:** OpenCode uses `BunProc.which()` for binary detection. Puppet Master uses `which` crate or PATH search via `path_utils::resolve_executable`.
3. **Evidence tracking:** OpenCode does not explicitly track formatting diffs. Puppet Master records `format.applied` events with diff metadata in the evidence ledger.
4. **HTE-only enforcement:** OpenCode runs formatters regardless of execution strategy. Puppet Master restricts formatters to HTE mode only; DAE delegates formatting to the provider CLI.
5. **GUI settings:** OpenCode has no GUI. Puppet Master provides a dedicated Formatters settings tab with per-formatter config editing.

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md

---

## 7. Acceptance criteria

<a id="ACCEPTANCE"></a>

These criteria are testable assertions that MUST hold for any conforming implementation.

ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md

<a id="AC-FMT01"></a>
**AC-FMT01:** Formatters MUST run after every file write/edit performed by hosted tools in HTE mode. Formatters MUST NOT run in DAE mode.

<a id="AC-FMT02"></a>
**AC-FMT02:** Setting `config.formatters.enabled = false` MUST disable all formatters globally.

<a id="AC-FMT03"></a>
**AC-FMT03:** Per-formatter `disabled = true` MUST prevent that formatter from running, even if auto-detection passes.

<a id="AC-FMT04"></a>
**AC-FMT04:** The `$FILE` placeholder in command arrays MUST be replaced with the actual file path at execution time.

<a id="AC-FMT05"></a>
**AC-FMT05:** Formatter errors (non-zero exit) MUST NOT corrupt the file. The original tool output MUST be preserved.

<a id="AC-FMT06"></a>
**AC-FMT06:** Formatting changes MUST be recorded as `format.applied` events in the evidence ledger with diff metadata.

<a id="AC-FMT07"></a>
**AC-FMT07:** The GUI Formatters tab MUST display all formatters with enable/disable toggles, and support per-formatter command/environment/extension editing.

---

*Document created for planning only; no code changes.*

## Owner / Consumer Map

`Plans/Formatters_System.md` remains the owner doc for formatter scope, definitions, HTE lifecycle, formatter evidence, built-in and custom formatter configuration, formatter Settings UI requirements, and OpenCode formatter deltas. Cross-doc consumers must continue to use the anchors and ContractRefs in the source body instead of restating formatter behavior.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### FS-002 - Formatter Scope, SSOT, And Support Boundaries

```yaml
plan_unit_id: FS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Formatters_System.md is the canonical formatter SSOT for formatter execution, trigger timing, configuration, evidence tracking, format.* event registration, HTE formatter delivery, and formatter /schema, while Plugins_System, Skills_System, and FileSafe retain their own subprocess, skill-delivery, prompt-hook, and file-safety boundaries.
gui_related: false
gui_classification_reason: This unit defines formatter ownership and cross-document boundaries, not GUI presentation; SSOT references to GUI docs are routing references only.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_scope_ssot_support_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0003
preserved_exact_tokens:
- Formatters System (Canonical SSOT)
- single canonical source of truth
- Plans/Formatters_System.md#FORMATTER-CONFIG
- format.*
- HTE formatter delivery
- formatter /schema
- mutation_capable
- /param
- /FileSafe
negative_constraints:
- All other plan documents MUST reference this document by anchor rather than restating formatter definitions or lifecycle rules.
- Under-specified gaps must be visible in the owning SSOTs before implementation treats them as safe defaults.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Formatters_System.md owns formatter lifecycle, config, evidence, event registration, HTE delivery, and formatter /schema.
- Plans/Tools.md owns mutation_capable as each tool definition's field; Plans/Plugins_System.md owns in-process execution, subprocess-sandbox expectations, and prompt /param hooks.
- Plans/Skills_System.md owns DAE /bundling, runtime skills /listing, and HTE reachability.
- Plans/FileSafe.md owns file-safety boundaries when formatter subprocesses touch project files.
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
```

### FS-003 - Formatter Definitions And Trigger Event

```yaml
plan_unit_id: FS-003
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: A Formatter is a stateless external command that transforms a file in place after hosted file-write/edit tools succeed or, when the person chose it, at the person's own save and paste (FS-076). For the assistant's edits the formatter trigger event is the File.Edited-equivalent internal event carrying file path and extension for write, edit, patch, and multiedit operations.
gui_related: false
gui_classification_reason: This unit defines runtime formatter and event semantics, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For an edit of the assistant, a formatter runs only after the hosted file-write or edit tool has succeeded, and transforms the file in place. For the person's own save and paste FS-076 says when it runs."
- "The formatter trigger is the File.Edited-equivalent internal event raised for a write, edit, patch or multiedit operation."
- "That trigger event carries the file path and the file extension, which are what formatter matching reads."
- "A formatter carries no state between invocations: each run is an external command over the file as it stands."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_definitions_and_trigger_event
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0004
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0005
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0006
preserved_exact_tokens:
- DEF-FORMATTER
- DEF-FORMATTER-EVENT
- Formatter
- File.Edited
- write
- edit
- patch
- multiedit
- file path and extension
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Glossary.md, ContractName:Plans/Run_Modes.md#STRATEGY-HTE'
```

### FS-004 - HTE Formatter Lifecycle And DAE Exclusion

```yaml
plan_unit_id: FS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: In HTE mode, formatters run after every hosted-tool file write/edit by resolving matching enabled formatters from file extension and invoking them sequentially in registration order; formatters never run during DAE, where provider CLIs own their formatting behavior.
gui_related: false
gui_classification_reason: This unit constrains runtime lifecycle and execution-strategy boundaries, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "In HTE mode a formatter runs after every hosted-tool file write or edit, chosen by matching enabled formatters against the file extension."
- "When more than one enabled formatter matches a file, they are invoked sequentially in registration order."
- "No formatter runs during DAE, and the formatter subsystem records no DAE tool-event history after the fact."
- "DAE formatting belongs to the provider CLI, and Puppet Master performs no post-hoc formatting in DAE mode."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: hte_formatter_lifecycle_dae_exclusion
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0007
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0008
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0024
preserved_exact_tokens:
- LIFECYCLE
- AC-FMT01
- HTE strategy only
- File.Edited
- sequentially
- registration order
- DAE
- post-hoc formatting
- tool-event
negative_constraints:
- Formatters MUST NOT run during Delegated Agent Execution (DAE).
- Puppet Master performs no post-hoc formatting in DAE mode.
- The formatter subsystem records only HTE formatter events and must not synthesize DAE tool-event history after the fact.
- 'AC-FMT01: Formatters MUST run after every file write/edit performed by hosted tools in HTE mode and MUST NOT run in DAE mode.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Run_Modes.md#STRATEGY-HTE, ContractName:Plans/Run_Modes.md#STRATEGY-DAE'
- 'ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md'
```

### FS-005 - Formatter Evidence Events

```yaml
plan_unit_id: FS-005
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: When formatter output differs beyond whitespace-only changes, Puppet Master records the tool-output-to-formatted-output diff in the evidence ledger as a format.applied event with formatter_id, file_path, diff_bytes, and timestamp metadata.
gui_related: false
gui_classification_reason: This unit defines evidence event recording, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When formatter output differs from the hosted tool output by more than whitespace, the evidence ledger records a format.applied event."
- "A format.applied event carries formatter_id, file_path, diff_bytes and the timestamp metadata of that formatting run."
- "A whitespace-only difference produces no format.applied event, because the record covers differences beyond whitespace-only changes."
- "The evidencing diff is the one between the tool output and the formatted output, so the ledger shows what formatting changed in the file."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_evidence_events
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0009
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0024
preserved_exact_tokens:
- format.applied
- formatter_id
- file_path
- diff_bytes
- timestamp
- evidence ledger
- AC-FMT06
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord'
- 'ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md'
```

### FS-006 - Formatter Error Preservation

```yaml
plan_unit_id: FS-006
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Formatter non-zero exits preserve the original hosted-tool output, log a format.error event with formatter ID, file path, exit code, and stderr, and allow the pipeline to continue without corrupting the file.
gui_related: false
gui_classification_reason: This unit defines error handling and file preservation behavior, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A formatter that exits non-zero leaves the file holding the original hosted-tool output, because formatter errors must not corrupt the file."
- "That non-zero exit logs a format.error event carrying the formatter ID, the file path, the exit code and stderr."
- "The pipeline continues after the format.error event rather than stopping the file write."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_error_preservation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0024
preserved_exact_tokens:
- format.error
- non-zero status
- original tool output
- exit code
- stderr
- pipeline continues
- AC-FMT05
negative_constraints:
- Formatter errors MUST NOT corrupt the file.
- The original tool output MUST be preserved.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md'
```

### FS-007 - Built-In Formatter Detection Catalog

```yaml
plan_unit_id: FS-007
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Built-in formatters are enabled by default when their per-session or per-project-switch detection checks pass, with the canonical catalog preserving every formatter name, extension set, and detection rule from prettier through cljfmt.
gui_related: false
gui_classification_reason: This unit defines formatter catalog and detection behavior, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: builtin_formatter_detection_catalog
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0011
preserved_exact_tokens:
- BUILT-IN-FORMATTERS
- auto-detection
- enabled by default
- prettier
- biome
- rustfmt
- gofmt
- ruff
- shfmt
- clang-format
- dart
- mix
- zig
- ktlint
- rubocop
- standardrb
- pint
- ocamlformat
- nixfmt
- ormolu
- terraform
- latexindent
- gleam
- cljfmt
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md'
```

### FS-008 - Formatter Config Switch, Schema, And File Placeholder

```yaml
plan_unit_id: FS-008
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Formatter configuration supports a global config.formatters.enabled kill switch, per-formatter disabled/command/environment/extensions fields, empty-command skip behavior, and $FILE replacement or final-argument append semantics for command execution.
gui_related: false
gui_classification_reason: This unit defines configuration and command argument semantics, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_config_schema_and_file_placeholder
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0013
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0014
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0015
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0024
preserved_exact_tokens:
- FORMATTER-CONFIG
- AC-FMT02
- AC-FMT03
- AC-FMT04
- config.formatters.enabled = false
- disabled
- command
- environment
- extensions
- $FILE
- empty (`[]`)
- absolute path
negative_constraints:
- If config.formatters.enabled = false, no formatters run regardless of per-formatter config.
- Per-formatter disabled = true prevents that formatter from running even if auto-detection passes.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md'
```

### FS-009 - Custom Formatter Definitions

```yaml
plan_unit_id: FS-009
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Users can define custom formatters with command and extensions; custom formatters have no auto-detection and their enabled check is always true unless disabled = true.
gui_related: false
gui_classification_reason: This unit defines custom formatter config behavior, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: custom_formatter_definitions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0016
preserved_exact_tokens:
- Custom formatters
- command
- extensions
- no auto-detection
- enabled()
- disabled = true
- '[formatter.my-custom-formatter]'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
```

### FS-010 - Formatter Config Persistence And Scope Overrides

```yaml
plan_unit_id: FS-010
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Formatter config persists under the global ~/.config/puppet-master/config.toml and project .puppet-master/config.toml [formatter] sections, with project per-formatter config overriding global config.
gui_related: false
gui_classification_reason: This unit defines config storage and override behavior, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_config_persistence_scope_overrides
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0017
preserved_exact_tokens:
- ~/.config/puppet-master/config.toml
- .puppet-master/config.toml
- '[formatter]'
- Project
- Global
- overrides global per-formatter
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Plugins_System.md#PLUGIN-CONFIG'
```

### FS-011 - Formatters Settings Tab Controls

```yaml
plan_unit_id: FS-011
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: The unified Settings page's Toolchain manager exposes Formatters as its own group with a global enable toggle, built-in and custom formatter table, detected/not found/disabled/custom status, expandable command/environment/extensions editors, reset-to-default controls, custom formatter add/remove workflows, validation, and Global/Project scope selection.
gui_related: true
gui_classification_reason: This unit defines a user-visible Settings tab, controls, form fields, table columns, and validation behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatters_settings_tab_controls
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0018
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0019
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0024
preserved_exact_tokens:
- GUI-FORMATTERS
- AC-FMT07
- Settings page
- Formatters tab
- Enable formatters
- Name, Extensions, Status
- detected/not found/disabled/custom
- Command
- Environment
- Reset to defaults
- Add formatter
- Remove
- Global and Project config
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/DRY_Rules.md'
- 'ContractRef: ContractName:Plans/Formatters_System.md, ContractName:Plans/Progression_Gates.md'
```

### FS-012 - Formatter Interaction Mode Copy

```yaml
plan_unit_id: FS-012
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: 'Formatter UI follows the app-level Expert/ELI5 interaction mode: ELI5 shows the formatter list with enable/disable toggles only, while Expert exposes command, environment, and extension editing and uses tooltip.formatters.* copy keys.'
gui_related: true
gui_classification_reason: This unit defines visible UI copy and mode-dependent control exposure.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With the app-level interaction mode in its simplified setting, the Formatters settings tab shows the formatter list with enable/disable toggles only, and the command, environment and extension editors are hidden."
- "In Expert mode the formatter editor exposes command, environment and extension editing with all sections visible and uses the tooltip.formatters.* copy keys."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: formatter_interaction_mode_copy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0020
preserved_exact_tokens:
- ELI5
- Expert
- Interaction Mode
- tooltip.formatters.*
- enable/disable toggles only
- Command, environment, and extension editing are hidden
- Full view with all sections visible
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
```

### FS-013 - OpenCode Formatter Baseline

```yaml
plan_unit_id: FS-013
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: 'The OpenCode formatter baseline records automatic File.Event.Edited handling, binary/config-file detection, formatter: false global disable, per-formatter { disabled, command, environment, extensions } config, $FILE placeholder behavior, and custom formatter config.'
gui_related: false
gui_classification_reason: This unit records external baseline behavior for comparison, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: opencode_formatter_baseline
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0021
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0022
preserved_exact_tokens:
- BASELINE-DELTAS
- OpenCode
- File.Event.Edited
- binary checks
- config file presence
- 'formatter: false'
- '{ disabled, command, environment, extensions }'
- $FILE
- Custom formatters
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
```

### FS-014 - Puppet Master Runtime And Evidence Deltas

```yaml
plan_unit_id: FS-014
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Puppet Master differs from OpenCode by implementing formatter triggers through Rust internal event dispatch after hosted tool writes/edits, resolving binaries with the which crate or path_utils::resolve_executable, recording formatter diff evidence, and enforcing HTE-only formatter execution.
gui_related: false
gui_classification_reason: This unit defines runtime, detection, evidence, and execution-strategy deltas, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Formatter triggers fire through Rust internal event dispatch after the hosted tool write or edit lands, so the trigger follows the write."
- "A formatter binary is resolved through the which crate or through path_utils::resolve_executable before it is invoked."
- "Formatter execution is HTE-only: in DAE the provider CLI owns formatting and no formatter is run."
- "Formatter diff evidence is recorded as a format.applied event for the formatted file."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: puppet_master_formatter_runtime_evidence_deltas
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0023
preserved_exact_tokens:
- Event-driven trigger in Rust
- Formatter auto-detection in Rust
- which crate
- path_utils::resolve_executable
- Evidence tracking
- format.applied
- HTE-only enforcement
- provider CLI
negative_constraints:
- DAE delegates formatting to the provider CLI.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Runtime formatter event dispatch and evidence deltas remain owned by Plans/Formatters_System.md; provider execution-strategy behavior remains cross-referenced to Run_Modes.
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md'
```

### FS-015 - Puppet Master Formatter GUI Delta

```yaml
plan_unit_id: FS-015
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: Puppet Master adds a GUI delta absent from OpenCode by providing a dedicated Formatters settings tab with per-formatter config editing.
gui_related: true
gui_classification_reason: This unit defines the user-visible GUI delta for formatter configuration.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- The behavior is addressable through this fine-grained PlanUnit instead of broad FS-001 coverage.
- ContractRefs, anchors or aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: formatter_drift
reasoning_tier: standard
context_scope: formatters_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: puppet_master_formatter_gui_delta
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0023
preserved_exact_tokens:
- GUI settings
- OpenCode has no GUI
- dedicated Formatters settings tab
- per-formatter config editing
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/Formatters_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md'
```

### FS-001 - Formatters System Source-Preserving Bridge Retired

```yaml
plan_unit_id: FS-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: The former Formatters_System doc-level source-preserving bridge is retired after Phase 2B atomized Formatters_System-S0001 through Formatters_System-S0024 into FS-002 through FS-015 and structurally dispositioned Formatters_System-S0025, S0026, and S0028. FS-001 remains only as migration lineage for Formatters_System-S0027 and must not re-own atomized source coverage or use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: This retired bridge records migration lineage only; product GUI coverage is owned by fine-grained FS-011, FS-012, and FS-015.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- FS-001 no longer uses source_preserving_planunit compile mode.
- FS-002 through FS-015 own product coverage for Formatters_System-S0001 through Formatters_System-S0024.
- Formatters_System-S0025, S0026, and S0028 are structural owner-map, PlanUnits-heading, and Migration Coverage dispositions.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Formatters_System-S0027
preserved_exact_tokens:
- FS-001
- source_preserving_planunit
- source_preserving_bridge_retired
- Formatters_System-S0001
- Formatters_System-S0028
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
negative_constraints:
- FS-001 must not re-own Formatters_System-S0001 through Formatters_System-S0024 product coverage.
- FS-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks from this retired bridge.
compatibility_only_notes:
- FS-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The broad Formatters_System source-preserving bridge was retired in Phase 2B batch 075.
owner_boundary_notes:
- FS-002 through FS-015 own Formatters_System product coverage for Formatters_System-S0001 through Formatters_System-S0024.
- Formatters_System-S0025, S0026, and S0028 are structural/coverage dispositions, not product coverage owned by FS-001.
owner_hints:
- Plans/Formatters_System.md
```

## Migration Coverage

Original hash: `841153deb0b40a91ed918a8627949361b605326365dffbe4a2a5b2eb5e09c592`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batch 075 atomized `Formatters_System-S0001` through `Formatters_System-S0024` into `FS-002` through `FS-015`, with mixed GUI/runtime spans split where safe. `Formatters_System-S0025`, `Formatters_System-S0026`, and `Formatters_System-S0028` are structural owner-map, PlanUnits-heading, and Migration Coverage dispositions. `Formatters_System-S0027` maps to retired bridge lineage `FS-001`; `FS-001` no longer uses source-preserving compile mode, and `Plans/Formatters_System.md` has no remaining source-preserving product coverage. This batch did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime formatter rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-52b912e858e3f723a8838777`: formatter registration order is deterministic: built-in formatters in documented order, then project formatters sorted by `formatter_id`, then user/global formatters sorted by `formatter_id`. Ties are invalid and must fail validation with `duplicate_formatter_id`.


### FS-075 - Event Authority format.applied 1.0.0 — newly authored owner contract under DL-045.

```yaml
plan_unit_id: FS-075
unit_type: event_contract
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: |-
  format.applied 1.0.0 — newly authored owner contract under DL-045.
  Prepared without admission. Exact payload is Plans/event_payloads/format_applied.schema.json (pm.event_payload.format_applied.v1); no sibling or legacy spelling is admitted. Scope is project_only; project_id is a real immutable Project ID; application scope, null, empty and sentinel Project identities are forbidden. Payload project_id equals the envelope join. Existing CV-365 scope rules remain mandatory. Optional envelope lineage comes from the original operation, never ambient focus. Schema-only validity is insufficient.
  Producer: HTE formatter completion adapter. After a successful HTE write/edit formatter changes the tool output beyond whitespace, capture the tool-output and formatted-output evidence refs before publication. DAE remains unenforceable; whitespace-only changes and failed formatter output emit no format.applied.
  Freeze operation_id from fresh entropy in the original owning operation before its effect; preserve it and all source facts on retry/restart. Freeze the completion payload after owner success, before append. If the original operation cannot durably retain its intent/result, publication fails closed: never rerun the effect to reconstruct evidence. This contract creates no independent operation journal or stored value. The owner retains its existing intent/result and source refs under its existing storage contract.
  Adopt SP-286 first-AppendReceipt custody and CV-339 full-value v2 successor by name, including SP-336/SP-347 current group-commit rules. Validate admission before append; absent membership, unresolved retention or unavailable source custody prevents activation. Referenced bodies commit under SP-337 before append. The first original AppendReceipt is exposed only after the durable group frame; terminal event success publication follows that receipt. Lost acknowledgement returns that original full stored result and receipt, never a second effect or new receipt; equal identity with different semantic digest is a conflict, not a retry.
  Identity digest is SHA-256 of UTF-8 compact JSON array ["format.applied", "1.0.0", storage_instance_id, payload.project_id, payload.operation_id], with ensure_ascii=false, no whitespace and array order preserved. event_id="evt_"+digest; idempotency_key="format.applied:"+digest; family_revision=1.0.0, replay_policy=dedupe_by_idempotency_key, redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecord for the closed envelope, not a local field list. Envelope occurred_at_utc equals payload.timestamp byte-for-byte from the original HTE write/edit operation; retry time is forbidden. Storage alone assigns sequence_id, observed_at_utc and persisted_at_utc. Full producer semantic digest uses EventRecord and CV-339, not only the identity tuple.
  Exact envelope joins for format.applied: actor_ref is the non-empty non-secret actor reference retained by the original HTE write/edit operation from its accepted owner request, never the retrying Client. correlation_id is the non-empty correlation_id frozen by that same original owner operation; payload.operation_id equals its immutable operation_id. Never synthesize either required value as null. Scope/project and the entire frozen payload must equal that original operation result. The original HTE result must join formatter_id, project-relative file_path, diff_bytes and both output refs exactly. Other nullable EventRecord lineage, account, causal and upstream-sequence joins copy the retained original operation facts, including required-present nulls only when that original has no such join; they are never populated from ambient focus. payload_ref is null for this bounded inline payload; enforce Storage's 16 KiB inline canonical MessagePack byte limit before append; new-native migration fields are null. Freeze all these producer values before append and resolve the complete original EventRecord through storage.first_append_receipt.resolve_full_value.v1 on receipt-dependent recovery. Required non-null fields retain their schema-required types.
  Operating consumer reader.evidence.format_applied@1.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index@1.0.0, explicitly adopting SP-278. It reads this exact event_type/revision/scope only after the complete CURRENT-selected global frontier is verified. Its checkpoint is the existing checkpoints key event_record_index_checkpoint.v1:{storage_instance_id}, value Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint; no family-specific persisted cursor or projection is introduced. Generic rows and frontier advance atomically by the existing SP-278 CAS; a failed CAS preserves the old publication and is retried from a fresh snapshot. Operating reads are passive with no durable progress, so their own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in one real redb snapshot; any stored read token must instead be the nine-field DL-076 durable token with redb_snapshot_id removed, never a persisted snapshot identity. Rebuild uses original retained seglog through SP-278, preserving identity and no side effects. Unauthorized, deleted, unsupported, stale or unresolved source reads return unavailable; they cannot produce empty-success evidence.
  Profile rationale for format.applied: HTE formatter output and formatted body remain behind the two authorized evidence refs; redaction_profile=secret_refs_only is an existing EventRecord value and does not grant source access.
  Custody remains with HTE formatter completion adapter and Storage's original seglog/payload owners. Store only bounded metadata and opaque authorized source refs; no transcript, diff body, secrets, provider response, private absolute path or credential content. file_path, where present, is a FileSafe-approved project-relative display path. Recheck current permission, source deletion/tombstone and hold gates before each disclosure; a ref is not permission. Backup captures coherent original events, refs and first-receipt custody under BRS-031; derived index is rebuildable, never backup authority. Restore verifies original identities and current source availability; missing originals remain unavailable rather than reconstructed from an index.
  Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «Retention policy: PENDING_RETENTION_DECISION.» For a PENDING marker no class is selected: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D (operational diagnostic), or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual role. Existing generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints; no new stored derived record is owned here.
  Compatibility: only this exact 1.0.0 schema is a current writer candidate. Historical names/bytes remain unchanged; unknown future revisions halt the consumer before advance, never normalize by guessed payload. Withdrawal first disables the exact producer's admission, drains/fences outstanding intents and prohibits append under stale admission. Then reader.evidence.format_applied@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing remains available for other families. Re-enable only after governed schema/admission validation and verified SP-278 rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution is authorized.
  Exact-family oracle matrix for format.applied: Plans/small_owner_event_fixtures.json owns its full EventRecord, independent original owner operation/result, original eleven-field receipt and four-field append result, full-value commitment, and positive/negative vectors; scripts/pm-small-owner-events.py validates them without registry admission. Positive append vectors assume fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DECISION refuse activation. Every required envelope field, profile (including redacted_refs_only), actor/correlation/time/payload/subject join and same-identity changed semantic value has a refusal vector. The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original intent/original result/current owner acceptance/body commit/current lease/restore controls before append, then cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A durable commit with lost acknowledgement or lagging custody rows returns the same original result/receipt; no durable commit returns no receipt. The original owner acceptance freezes its admission epoch, actual owner session and restore occurrence; seal compares all three to current owner/Storage controls. Re-enable never relabels an old intent: fresh acceptance uses a different logical operation_id. Recovery never reruns HTE formatter completion adapter or reconstructs old owner admission. Withdrawal vectors fence pending/prepared and stale-epoch intents, preserve previously issued immutable replay without effects, refuse the withdrawn operating reader, keep unrelated global indexing, and require governed new admission plus verified SP-278 rebuild/currentness before fresh work. Backup/source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the old complete publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, restore authority and action-spy execution of these authored cases remain NOT_RUN.
  Static schema and semantic oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py. Native append durability, crash cuts, backup/restore and live permission/CAS tests are authored obligations, NOT_RUN. No writer, handler or native availability follows from this preparation.
  format.applied append and current retry reject replay_policy=projector_replay_only as replay_only_not_appendable before semantic receipt resolution. That policy remains compatibility-reader-only; immutable historical semantic/full-value reads retain their separate role and unchanged digest. Before terminal publication validate the delivered eleven-field first AppendReceipt against protected original committed full-value custody and its exact EventRecord/result; a foreign, missing or mutated receipt publishes no success and never undoes or duplicates the already durable frame. Each identifier/path regex uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its exact-family fixture matrix tests replay-only append/retry, every receipt-publication field, encoded project~ partitions, the inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body boundaries.
  Checkpoint identity for format.applied: before atomic rebuild publication, validate the nine-field durable token against the SP-278 read_token schema with redb_snapshot_id removed and full-match identifier checks. Its storage_instance_id, source_selection.storage_instance_id and event_record_index_checkpoint.v1:{storage_instance_id} key must identify the Storage instance of this original event; its index_dataset_name must identify its generation_id. Match every durable field to the independently captured CURRENT-selected live token after removing only redb_snapshot_id, and match the publication frontier_revision to that token. Missing, malformed, foreign, coherently substituted, trailing-LF or stale tokens preserve the old rows and checkpoint without effects; never copy an unchecked proposed checkpoint. Passive reads validate the same Storage/key/generation joins before comparing the exact selected live token. Each exact-family oracle includes these identity failures, persisted-snapshot refusal and immutable-publication checks.
  Historical operating reads and rebuild for format.applied authenticate the retained EventRecord against Storage's protected original source and full-value commitment at the selected CURRENT frontier, including Storage-assigned sequence_id, observed_at_utc and persisted_at_utc. A retained event valid when written remains readable after live owner request/session/admission retirement, including compatibility-reader-only projector_replay_only history; never rerun current-writer admission or require a transient old owner request. Current reader withdrawal, permission, source presence/deletion/hold and supported-version fences still apply. Forged bytes, foreign family/Storage/source selection or missing protected originals refuse disclosure and preserve the old rebuild publication. Caller semantic retry continues to exclude Storage-assigned metadata; append/current retry still refuse replay_only_not_appendable. Check 11 isolation is exercised by scripts/pm-small-owner-guard-audit.py: each refusal witness starts from a valid case, changes one semantic fact and keeps all Storage/source, generation/dataset and selected/durable observation copies coherent. Each enforcement rule is removed only in memory; its witnesses must become accepted, unrelated witnesses must still reject, and the complete checker must fail. Identifier grammar failures are separate from valid-grammar identity mismatches; no production guard is weakened.

  Current selected assignment (2026-11-19): format.applied@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2314. Its event history selects RP-TELEMETRY-90D@1.0.0; Plans/storage-plan.md#SP-600 owns the event policy's existing anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Backend EventRecord contract, not a visual specification.
depends_on:
- CV-620
- SP-600
unblocks: []
acceptance_criteria:
- Exact family semantics, schema, identity, replay and withdrawal checks pass; no admission or native proof follows.
validation_surfaces:
- python3 scripts/pm-small-owner-events.py
risk_class: event_authority_binding_drift
reasoning_tier: high
context_scope: event_authority_DM_20261104
implementation_surfaces:
- Plans/Formatters_System.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- reports/event-authority-20261104/DM-search.json
preserved_exact_tokens: []
negative_constraints:
- No Event Authority admission, native readiness, retention choice or new user-visible behavior.
```

## Screen buttons addendum (2026-12-24)

### FS-076 - Tidy The Person's Own Files

```yaml
plan_unit_id: FS-076
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: >-
  Each formatter has three switches in its details: Format on save is on at first, Format on paste and Only changed
  lines are off. They are the fields on_save, on_paste and changed_lines_only of its entry in the list
  code.editing.formatter-catalog and are saved with that list, everywhere or for one project. In config.toml they stand with
  the other fields of that formatter (section 4.5). They are no settings rows
  of their own, and the retired format-save row stays retired. code.editing.formatters-enabled turns all of it off.
  Tidying the person's own text never works on the file itself. The formatter gets the text on its input where it can take it
  there. A formatter that needs a file gets a copy with the same ending, in a private folder of the computer that is deleted
  afterwards, and is run from the folder of the project, so that it finds the project's formatter settings. Only when it ends
  without an error is its text taken.
  Save tidies the text and writes the file once, with the tidied text. The change is one step in Undo, and the cursor
  stays at the word where it was.
  Files that are saved automatically (code.editing.autosave) are not tidied by that. They are tidied when the person
  saves.
  Paste puts the text in at once and then tidies only the lines that were pasted. Undo takes back first the tidying and then
  the paste. When the tidying takes longer than 2 seconds, when the person presses Esc or types on, or when the text cannot be
  read by the formatter because it is only a part, the pasted lines stay as they were pasted and no message comes.
  Only changed lines leaves every line alone that was not edited since the last commit, or in Jujutsu since the parent of the
  current change. It counts for the assistant's edits too. A formatter that can only do whole files works on a copy, and only
  its changes in those lines are taken. In a file that no version control knows, every line counts as changed.
  When a formatter is missing, fails or takes too long at a save, the file is saved as it was typed, and a line under the
  editor names the formatter and its message. Saving never waits for more than 2 seconds for all of them together.
  When more than one formatter fits the file they run in the order of FS-004, each with its own switches.
  What a formatter changed at the person's own save or paste is the person's edit. It raises no File.Edited event of an
  assistant and stands in no proof of what an assistant did.
  A file outside the project, a file that cannot be written and a file above the size limit of the editor are not
  tidied.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [FS-004, FS-007]
unblocks: []
acceptance_criteria:
  - "Save on a file with uneven spaces: one write with the tidied text, and one Undo brings back what was typed. Wrong: two writes, or the cursor jumps to the top."
  - "A formatter that needs a file ends in the middle: the file of the project has what was typed, and no copy is left. Wrong: half a file, or a file with another name in the project."
  - "The project has a .prettierrc with 4 spaces: the tidied text has 4 spaces. Wrong: the copy lies elsewhere and gets the usual 2."
  - "Format on paste is on and 20 lines are pasted: only these 20 change, the first Undo brings back the lines as pasted, the second takes them out. Wrong: the whole file changes, or one Undo does both."
  - "Format on paste is on and half a function is pasted: it stays as it was and no message comes. Wrong: lines are lost, or a window tells of an error."
  - "The person types and the automatic save runs: nothing moves under the cursor. Wrong: the line being typed is changed."
  - "The formatter ends with an error at a save: the file holds what was typed and the message is shown. Wrong: nothing was saved."
  - "Only changed lines and 3 edited lines in a file of 900: at most those lines differ. In a Jujutsu project the lines edited in the current change count. Wrong: the whole file is new."
  - "Format on paste is off: 20 pasted lines stay as they were until the next save. Wrong: they change at once."
  - "The person's save tidies 5 lines while an assistant works on another file: the assistant's proof names only its own file. Wrong: the 5 lines are counted as its work."
  - "Tidy code automatically is off: saving tidies nothing, whatever the three switches say. Wrong: it still does."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: typed_text_lost_or_moved_by_a_formatter
reasoning_tier: standard
context_scope: formatter_own_files
implementation_surfaces:
  - Plans/Formatters_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q5; the advised way"
preserved_exact_tokens:
  - "FS-076"
  - "on_save"
  - "on_paste"
  - "changed_lines_only"
  - "code.editing.formatter-catalog"
  - "code.editing.formatters-enabled"
  - "code.editing.autosave"
negative_constraints:
  - "Do not lose typed text because a formatter failed."
  - "Do not bring the format-save row back."
owner_hints:
  - Plans/Formatters_System.md
```

ContractRef: ContractName:Plans/Formatters_System.md#FS-003, ContractName:Plans/Formatters_System.md#FS-004, ContractName:Plans/Formatters_System.md#FS-007
