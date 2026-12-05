# Shard 064: Settings System Addendum - 2026-07-16

Source: `Plans/FinalGUISpec.md`

Source lines: L31864-L32773

Source SHA256: `f34e144132d9b6ae8b6b4c3fa2a53e29b2587d28156b2b2bc7f20c03d9e0dcf4`

---

## Settings System Addendum - 2026-07-16

This addendum promotes the user-approved PMConcept6 search-first Settings surface, its shelves and curation service, the setting-row contracts, the canonical settings inventory registry binding, and the theme/settings persistence key additions into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F3-432 - Search-First Settings Surface Supersession

```yaml
plan_unit_id: F3-432
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The current Settings shell and information architecture follow SSYS-001 and SSYS-003, with workspace tabs,
  a continuous category document, a page index and a details inspector. Owner mappings in the former 19-tab
  registry remain resolvable as routing and search/migration lineage. Every setting remains searchable and
  command-addressable, including unavailable and unsupported results. Owner-routed deep links open the current
  Settings shell. The s4 search-first one-box, category-chip bloom and Fix These, Recents and Suggested shelves
  describe the superseded 2026-07-16 presentation (F3-434 through F3-437).
gui_related: true
gui_classification_reason: This unit defines the visible Settings home surface model of search box, category chips, bloom modals, and shelves.
split_recommended: false
depends_on: [F3-109, F3-441]
unblocks: []
acceptance_criteria:
- "Superseded (`Plans/Settings_System.md#SSYS-001`): the Fix These, Recents and Suggested shelves, the category-chip bloom and the no-visible-tab home are retired as the visible Settings architecture; the Settings owner's shell and information architecture hold instead (`Plans/Settings_System.md#SSYS-003`, K3 Tome Tabs geometry)."
- "The former 19-tab registry table is preserved as owner-routing and search/migration lineage and every owner mapping in it remains resolvable."
- "Every setting, including hidden or unsupported items, remains searchable and command-addressable and shows unavailable or unsupported state instead of disappearing silently."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: search_first_settings_surface_supersession
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Plans/FinalGUISpec.md:9363"
- "Plans/FinalGUISpec.md:16858"
- "Plans/FinalGUISpec.md:17716"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "Fix These"
- "Recents"
- "Suggested"
- "bloom"
negative_constraints:
- "The Settings surface must not render the 19-tab two-level sidebar as the visible navigation model; the preserved registry table is routing lineage, not UI."
compatibility_only_notes:
- "Slint portability: the search box, category chips, shelves, and modal chrome render as opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed rather than runtime-mixed; any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- "The 19-tab two-level-sidebar Settings registry is superseded as the visible Settings surface per the 2026-07-16 theme and settings canon promotion; its table in the Settings (Unified) panel specification is preserved as owner-routing and search/migration lineage only."
owner_boundary_notes:
- "Owner-doc mappings in the preserved registry table continue to route settings detail ownership; this unit changes surface presentation, not owner boundaries."
- "The Settings owner controls current tooltip, scope, origin-badge and override presentation. The search-first surface is historical."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-433 - Settings Fuzzy Search And Relevance Contract

```yaml
plan_unit_id: F3-433
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Settings search is a fuzzy multi-token AND contract: the query splits into
  whitespace-separated tokens, every token must match, and each token matches by
  case-insensitive subsequence scoring over the id, label, desc, and search[] index fields
  that the settings inventory registry provides per setting. Relevance adds three boosts to
  the summed subsequence scores: +40 when the setting is curated, +22 when the setting is
  simple-tier, and +10 when the setting's derived status is non-ok, consuming the same
  derived-status feed specified by F3-435. Results are capped at the best 60 matches and
  render grouped by category with match highlighting on the matched label and description
  characters. Search input is debounced at 80ms. Keyboard navigation over results: ArrowUp
  and ArrowDown move the active result, Enter opens the active result through the category
  deep-link contract, and Escape clears the query in All Settings under SSYS-005.
gui_related: true
gui_classification_reason: This unit defines visible settings search behavior including matching, ranking, result caps, highlighting, and keyboard navigation.
split_recommended: false
depends_on: [F3-432, F3-441, F3-435]
unblocks: []
acceptance_criteria:
- "Search tokenizes on whitespace, requires every token to match, and scores each token by case-insensitive subsequence over the registry id, label, desc, and search[] fields."
- "Relevance boosts are +40 curated, +22 simple-tier, and +10 non-ok derived status, consuming registry fields and the F3-435 derived-status feed."
- "Results cap at the best 60 matches, group by category, and highlight matched characters in label and description text."
- "Input is debounced at 80ms; ArrowUp and ArrowDown move the active result, Enter opens it through the deep-link contract, and Escape clears the query in All Settings under SSYS-005."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: settings_fuzzy_search_and_relevance_contract
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Plans/FinalGUISpec.md:16858"
- "Plans/FinalGUISpec.md:17716"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "+40"
- "+22"
- "+10"
- "60"
- "80ms"
negative_constraints:
- "Relevance boost inputs must come from registry fields and the derived-status feed; boosts must not be driven by hardcoded per-setting id lists in UI code."
compatibility_only_notes:
- "Slint portability: match highlighting maps to styled text runs over opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed rather than runtime-mixed."
stale_retired_dispositions: []
owner_boundary_notes:
- "The id, label, desc, search[], tier, and curated fields are owned by the settings inventory registry binding (F3-441); the derived-status feed is owned by F3-435; this unit owns the scoring and interaction contract that consumes them."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-434 - Category Chips, Attention Dots, And Bloom Modal

```yaml
plan_unit_id: F3-434
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The Settings home renders 12 category chips, one per category in the settings inventory
  registry. Each chip shows an attention dot when its category contains any setting with
  non-ok derived status, driven by the same derived-status feed that populates the Fix These
  shelf (F3-435). Activating a chip opens that category's bloom modal, which morphs open from
  the activating chip; under reduced motion the bloom opens without the morph animation. The
  bloom modal lists the category's simple-tier setting rows first, followed by a
  "Show N advanced" expander where N is the count of the category's advanced-tier rows, which
  reveals those rows in place. Each bloom modal carries a per-category two-step Reset control:
  the first activation arms a confirmation state, a second activation within the confirmation
  timeout performs the category reset, and the timeout expiring disarms the control back to
  idle without resetting. The bloom modal supports the deep-link contract
  open(category, focusSettingId): opening with a focus target scrolls the target row into view
  and flash-highlights it.
gui_related: true
gui_classification_reason: This unit defines visible category chip, attention dot, bloom modal, expander, reset, and deep-link focus behavior.
split_recommended: false
depends_on: [F3-432, F3-435, F3-441]
unblocks: []
acceptance_criteria:
- "Historical presentation (F3-432): 12 category chips render, one per registry category, and a chip shows an attention dot exactly when its category contains a setting with non-ok derived status."
- "Historical presentation (F3-432): Activating a chip opens the category bloom modal with a morph from the chip; reduced motion opens the modal without the morph."
- "Historical presentation (F3-432): The bloom lists simple-tier rows first with a Show N advanced expander that reveals the category's advanced-tier rows in place."
- "Historical presentation (F3-432): The bloom's first per-category Reset activation arms confirmation, a second activation within the confirmation timeout performs the reset, and timeout expiry disarms without resetting."
- "Historical presentation (F3-432): open(category, focusSettingId) opens the category bloom, scrolls the focused row into view, and flash-highlights it."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: category_chips_attention_dots_and_bloom_modal
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Plans/FinalGUISpec.md:9363"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "Show N advanced"
- "12"
negative_constraints:
- "No per-setting favorites or copy-id surfaces render on chips, shelves, bloom rows, or search results."
compatibility_only_notes:
- "Slint portability: chips, dots, and the bloom modal render as opaque precomputed surfaces, and the chip-to-modal morph maps to a geometry animation between two opaque surfaces; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed rather than runtime-mixed; the settings-modal backdrop-filter budget is enumerated by F3-431."
stale_retired_dispositions:
- "F3-432 and Settings_System SSYS-001/SSYS-003 supersede the category chips, attention dots and bloom modal as the visible Settings architecture. The acceptance criteria marked historical describe that 2026-07-16 presentation; the derived-status feed (F3-435) and setting search stay current."
owner_boundary_notes:
- "Command-palette invocation of the deep link reuses the existing Open setting: {name} palette pattern; this unit mints no new command IDs, and command registration is a separate UI_Command_Catalog and Wiring_Matrix round."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-435 - Fix These Shelf And Status Derivation Contract

```yaml
plan_unit_id: F3-435
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Every setting carries a derived status of ok, needs-setup, or attention, with an optional
  short status note, and status is always derived from live subsystem state rather than
  authored as data. Subsystem status publishers own the derivation: provider and auth
  subsystems publish needs-setup for provider-scoped settings whose provider or account is
  not authenticated, and path and probe validation publishes attention for settings whose
  current value fails validation, such as missing or invalid paths and failing probes.
  Publishers re-emit their status on subsystem state change and whenever a settings surface
  opens. The Fix These shelf lists the settings with non-ok derived status, capped at 12,
  ordered attention before needs-setup and then by category order. The same derived-status
  feed drives the category-chip attention dots (F3-434) and the +10 non-ok search relevance
  boost (F3-433); no surface derives status independently.
gui_related: true
gui_classification_reason: This unit defines the visible Fix These shelf and the derived-status feed behind attention dots, status pills, and search boosts.
split_recommended: false
depends_on: [F3-432, F3-441]
unblocks: []
acceptance_criteria:
- "Per-setting status (ok, needs-setup, attention, with optional note) is derived from live subsystem state; the settings inventory registry carries no status values."
- "Provider and auth subsystems publish needs-setup for unauthenticated provider-scoped settings, and path and probe validation publishes attention for failing values."
- "Status publishers re-emit on subsystem state change and on settings surface open."
- "Historical presentation (F3-432): The Fix These shelf lists non-ok settings, capped at 12, ordered attention before needs-setup and then by category order."
- "The +10 non-ok search boost consumes this same derived-status feed; the category-chip attention dots it fed are historical presentation (F3-432)."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: fix_these_shelf_and_status_derivation_contract
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Plans/FinalGUISpec.md:9363"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "needs-setup"
- "attention"
- "12"
negative_constraints:
- "Status must not be authored as static inventory data."
compatibility_only_notes:
- "Slint portability: attention dots and status presentation render as opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed rather than runtime-mixed."
stale_retired_dispositions:
- "The concept sidecar's static per-setting status values are demo residue; the canonical settings inventory registry excludes status fields and status is derived at runtime."
- "F3-432 and Settings_System SSYS-001/SSYS-003 supersede the Fix These shelf as visible Settings architecture; the derived status, its publishers and re-emit triggers stay current."
owner_boundary_notes:
- "Provider, auth, path, and probe subsystem behavior remains owned by the respective subsystem docs; this unit owns the GUI-facing status vocabulary, the publisher obligations and re-emit triggers, and the Fix These shelf presentation."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-436 - Recents Shelf And Persistence

```yaml
plan_unit_id: F3-436
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  User edits mark settings into the Recents shelf as a most-recent-first, deduplicated list
  capped at 8 entries and persisted at `settings_recents:v1`. Editing a setting that is
  already on the list moves it to the front rather than duplicating it. The list records real
  user edits only: the concept's seeded recents rows (theme and ui-scale) are demo
  scaffolding, not canonical defaults, and a fresh profile starts with an empty Recents
  shelf. Shelf-level dedupe precedence across Fix These, Recents, and Suggested is owned by
  the curation service contract (F3-437).
gui_related: true
gui_classification_reason: This unit defines the visible Recents shelf and its persistence behavior.
split_recommended: false
depends_on: [F3-432, F3-444]
unblocks: []
acceptance_criteria:
- "User edits append settings to a most-recent-first deduplicated Recents list capped at 8, persisted at settings_recents:v1; re-editing a listed setting moves it to the front."
- "A fresh profile starts with an empty Recents list; the concept's seeded theme and ui-scale recents rows are not promoted as defaults."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: recents_shelf_and_persistence
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Plans/FinalGUISpec.md:2301"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "8"
- "settings_recents:v1"
negative_constraints:
- "Do not promote the concept's seeded theme and ui-scale recents rows as default Recents content; the shelf reflects real user edits only."
compatibility_only_notes:
- "Slint portability: the Recents shelf renders as an ordered list bound to typed persisted state; no arbitrary-content backdrop blur, no SVG filters, and color styling is precomputed rather than runtime-mixed."
stale_retired_dispositions:
- "F3-432 and Settings_System SSYS-001/SSYS-003 supersede the Recents shelf as a visible home shelf; the recents list, its real-edits-only rule and settings_recents:v1 persistence are unchanged by that supersession."
owner_boundary_notes:
- "Storage-key registration for settings_recents:v1 is owned by F3-444; cross-shelf dedupe precedence is owned by F3-437."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-437 - Suggested Shelf Curation Service Contract

```yaml
plan_unit_id: F3-437
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The Suggested shelf is produced by a deterministic, fully local settings curation service
  that merges three candidate layers. Layer one, curated baseline: settings whose `curated`
  flag is set in the settings inventory registry (24 curated at promotion), ranked by
  inventory order as the curation rank; curators update `Plans/settings_inventory.json`, not
  UI code. Layer two, context signals (project-aware): settings whose owning subsystem
  reports an available-but-default capability in the current project, a state distinct from
  the needs-setup and attention statuses that route to Fix These; examples are container
  configuration present suggesting docker settings, a GitHub remote suggesting github and
  actions settings, a detected test framework with testing policy unset suggesting testing
  settings, and configured MCP servers suggesting MCP settings. Context signals come from the
  same subsystem status publishers as F3-435 plus existing project capability detection.
  Layer three, usage signals (behavior-aware): settings related to recently used features via
  local per-project rolling 30-day feature-usage counters, with the relation expressed by the
  sparse authored `related_features` field on inventory registry rows (empty allowed;
  populated per category at authoring time for the ai, safety, code, memory, planning, branching, media, web, personas, and extensions categories). Candidates are
  ranked deterministically: score equals the layer weight (context 300, usage 200, curated
  100) plus a usage-recency bonus of 0-50 scaled by days since last use, with curation rank
  as the tiebreak; the sort is stable and the shelf caps at 12 entries. Dedupe precedence
  across shelves is Fix These over Recents over Suggested, so a setting appears on exactly
  one shelf. Each suggestion card exposes a dismiss control; dismissals persist at
  `settings_suggestions_dismissed:v1`, scoped to the project when the driving signal was
  project-scoped and global otherwise, and dismissed entries expire after 90 days. The
  service refreshes, debounced, on settings surface open, on subsystem status-change events,
  and on project switch. When the context and usage layers are empty the shelf falls back to
  the curated baseline only; when all layers are empty the shelf is hidden. The service is
  fully local: it collects no telemetry and makes no network calls.
gui_related: true
gui_classification_reason: This unit defines the visible Suggested shelf and the curation service contract that populates it.
split_recommended: false
depends_on: [F3-432, F3-435, F3-436, F3-441]
unblocks: []
acceptance_criteria:
- "Suggested candidates merge exactly three layers: registry curated flags (24 curated at promotion, ranked by inventory order), available-but-default context signals from the F3-435 status publishers plus project capability detection, and related_features usage signals from local per-project rolling 30-day feature-usage counters."
- "Ranking is deterministic: layer weights context 300, usage 200, curated 100, plus a usage-recency bonus of 0-50 scaled by days since last use and a curation-rank tiebreak, stable-sorted and capped at 12."
- "Dedupe precedence Fix These over Recents over Suggested places each included setting in exactly one result list. Dismissals persist at settings_suggestions_dismissed:v1 with 90-day expiry, project-scoped when the driving signal was project-scoped and global otherwise."
- "The service refreshes debounced on settings surface open, subsystem status change, and project switch; empty context and usage layers fall back to the curated baseline only, three empty layers produce no suggestions, and the service collects no telemetry and makes no network calls."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: suggested_shelf_curation_service_contract
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
- "PMConcept6 demonstrates only the curated baseline layer; the context-signal, usage-signal, ranking, dismissal, and refresh clauses are Plans-canonical extensions decided at the 2026-07-16 promotion."
preserved_exact_tokens:
- "curated"
- "24"
- "available-but-default"
- "related_features"
- "300"
- "200"
- "100"
- "0-50"
- "12"
- "settings_suggestions_dismissed:v1"
- "90"
negative_constraints:
- "The curation service must not transmit usage or context signals off the local machine; no telemetry collection and no network calls are part of this contract."
- "Curated membership is registry data: curators update Plans/settings_inventory.json, and the Suggested shelf must not hardcode a curated list in UI code."
- "Available-but-default context signals must not be conflated with needs-setup or attention statuses, which route to Fix These."
compatibility_only_notes:
- "Slint portability: the curation service is pure local computation over typed state feeding a list model; suggestion cards render as opaque precomputed surfaces with no arbitrary-content backdrop blur, no SVG filters, and color math precomputed rather than runtime-mixed."
stale_retired_dispositions:
- "F3-432 and Settings_System SSYS-001/SSYS-003 supersede the Suggested shelf as a visible home shelf; the curation service, its ranking, dedupe precedence and settings_suggestions_dismissed:v1 persistence are unchanged by that supersession."
owner_boundary_notes:
- "Subsystem status publishers are owned by F3-435; the curated and related_features registry fields are owned by F3-441; settings_suggestions_dismissed:v1 key registration is owned by F3-444; command-catalog registration for the dismiss control is handled by the command and wiring registration seal, and this unit mints no cmd IDs."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-438 - Setting Row Renderer, Badge, And Scope Contract

```yaml
plan_unit_id: F3-438
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Setting rows render their control by mapping the inventory type field to a renderer. The renderer
  set is: toggle, select, radio, slider with a value bubble showing the current value, number, text,
  path with a Browse control, color, action with working-then-done verb states on invocation,
  multiselect, list, and keyvalue, where multiselect, list, and keyvalue render as expandable
  editors that open in place beneath the row. The live inventory’s reviewed rows resolve across eleven
  of these renderer types at promotion; the color renderer is part of the contract and serves
  color-typed rows. Rows show badges from the vocabulary restart, adjudication, and new; status
  marks for ok, needs-setup, and attention from the derived-status feed; and offered-level origin words from SSYS-059/063. Default, Everywhere, Computer or Device, Project
  and applicable owner levels consume one resolver; legacy global metadata normalizes before policy.
  Amended 2026-10-10 (DL-184, F3-648): a status renders as a mark and a word, the mark in a 1em
  glyph slot with no container, never a pill; the toggle renderer follows the approved switch
  grammar below; Glass has F3-652's later curved lens variant. A Settings switch has a gripped key
  and power marks (bar on, hollow square off); the key slides while color wipes behind it, with
  stepped reverse-video Retro and ink-block NieR variants. Under Reduced Motion the key goes
  straight to its place and only color may fade for 160 ms. Joined choices fill their selected cell;
  meters have square ends and Retro counts in blocks. Non-label switch keys are outside the
  label-pill detector. The general.visual.wallpaper select renderer is the catalog-backed radio
  gallery of F3-653; this is a registered presentation of select, not a new inventory type. Scope
  metadata such as global is compatibility input; layering determines offered levels under SSYS-059.
  Settings shell navigation, retained updates and first-frame width consume SSYS-053. One shared
  one-of-several selector grammar applies in Settings, Customize, Usage, the Wizard and other
  consumers. Choices never wrap while sharing a sliding highlight. First stack neighbouring fields,
  then shorten visible choices while retaining full accessible names; if the choices still cannot
  fit, use a one-choice-per-line list with instant highlight placement. A highlight never spans
  wrapped lines. Joined highlights glide in Basic, Friendly and Glass, step in Retro and NieR, and
  place immediately under Reduced Motion. Amended 2026-10-16 (DL-214; Jared kept Retro and NieR
  stepped): Retro's step is two hard jumps on a 33 ms tick, the item half way and then its own (a
  neighbour is one jump, at once), with no easing, landing on its own item after the last jump once that
  item is chosen; NieR's cut places the chip at once. This holds on every strip that uses F3-652's switcher. Keyboard activation and an in-place Settings update retain
  focus on the operated control. Current/default values in rows, Details, search and result toasts
  consume SSYS-006's one formatter and effective display floor; percentage representation never
  changes the stored fractional value.
  Amended 2026-10-17 (DL-228): this switch grammar is the one for every switch on every surface, the
  onboarding window and the Guided Tour included, not only Settings rows: the look's rectangle with a gripped
  square key, never a radius of half its height, and Glass alone takes F3-652's curved lens variant. SSYS-029
  and F3-656 consume it. The concept's capsule switches in Basic and Friendly onboarding are not adopted.
gui_related: true
gui_classification_reason: This unit defines visible setting row control renderers, badge and status mark vocabulary, offered-level origin words, and the Details/Changed presentation.
split_recommended: false
depends_on: [F3-432, F3-441]
unblocks: []
acceptance_criteria:
- Renderer types and all existing switch/selector/material/motion/accessibility rules remain as stated.
- F3-670 adds Changed plus a 1px control outline and origin-word Details; default rows stay quiet.
- Offer only inventory-declared levels and keep requested/effective values and reasons distinct.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: setting_row_renderer_badge_and_scope_contract
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:1329
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/share/puppet-master/2026-10-11-onboarding-no-pills/README.md, SHA-256 1ab0aedc5910ab03097439cf9cd48da77eb7cefad458ca705a556727d327fd1a
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-14-plans-canon/sources/EDITOR-QUICKSETS.js, SHA-256 3e41e8ae1594be81401985bebaa2a4917e066593236fca04e54f02f9b7e7f7f6
  (decision/source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-topup/sources/pm-mail-1016075014-d904.txt, SHA-256 c47ba9668ab4537387f255ce3c05384c84c114d4f27eb04a1572a1adf337dcf6
  (Jared's stepped-motion ruling; decision lineage)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-topup/sources/aec2916c94--Concepts--liquid-glass--opus-5.5--src--glass.js,
  SHA-256 782352b2f604875dcb16ae6683a033b5a8bd0bbd0af39d3de70300b4dadc6593 (Q16 landed on main as aec2916c94, Retro's
  two-jump step and NieR's cut; source lineage; not native certification)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F02,A-F09,A-F10
preserved_exact_tokens:
- "toggle"
- "select"
- "radio"
- "slider"
- "number"
- "text"
- "path"
- "color"
- "action"
- "multiselect"
- "list"
- "keyvalue"
- "Browse"
- "restart"
- "adjudication"
- "new"
- "global"
- "project"
- "run"
- "persona"
- "account"
- "provider"
negative_constraints:
- "Renderer selection must consume the inventory type field only; renderers must not be inferred from labels, descriptions, or id patterns."
compatibility_only_notes:
- "Slint portability: control renderers map to native widget composition and expandable editors to conditional in-place composition over opaque precomputed surfaces; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed rather than runtime-mixed."
stale_retired_dispositions:
- 'Amended 2026-10-16 (DL-214): Retro''s step is defined as two hard jumps on a 33 ms tick; Retro and NieR
  stay stepped, never gliding.'
owner_boundary_notes:
- "Scope semantics and concrete Project-value source disclosure remain carried by F3-510/F3-442; badge semantics route to their owner contracts (restart rules and adjudication ownership); this unit owns the visible row presentation vocabulary."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-439 - Instant Apply Model And Save Exceptions

```yaml
plan_unit_id: F3-439
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  Ordinary settings rows apply instantly through the existing Settings transaction owner, with one outcome note, origin and narrow Undo under SSYS-063. There is no global Save, per-setting copy-id or favorites surface. Settings History, Recent changes, Differences and explicit Reset are available under SSYS-009/018/060/063. Permissions keeps its existing dirty/save review. The Project Settings modal keeps its explicit Save and Cancel for the pending batch under F3-442; its Save is local to that modal. Schema-versioned lifecycle previews and owner readback/rollback remain F3-511.
gui_related: true
gui_classification_reason: This unit defines the user-facing apply model for settings changes.
split_recommended: false
depends_on: [F3-432]
unblocks: []
acceptance_criteria:
- Ordinary row edits apply once at the shown origin with truthful outcome and Undo.
- History/Recent changes are available without a second writer.
- Permissions and Project Settings retain their scoped review/Save exceptions.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: instant_apply_model_and_save_exceptions
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:1329
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F04,A-F10
preserved_exact_tokens:
- "Reset"
- "dirty/save"
negative_constraints:
- No fake success, global Save, or second transaction engine.
compatibility_only_notes:
- "Slint portability: instant apply maps to typed state setters invoked on control change; no arbitrary-content backdrop blur, no SVG filters, and color styling is precomputed rather than runtime-mixed."
stale_retired_dispositions: []
owner_boundary_notes:
- "The Permissions dirty/save review model remains owned by its existing Permissions surface contract; this unit records only its exemption from instant apply. The per-category Reset interaction is owned by F3-434."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-440 - Settings Live-Apply Wiring Map

```yaml
plan_unit_id: F3-440
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  The instant-apply model binds specific settings to live shell surfaces: the theme setting drives the theme engine and persists at `theme:v1`; the shared Wallpaper setting drives F3-653 through SSYS-054 and SP-333; `glass_background_mode:v1` is a retired migration input with no live writer; the glass alpha setting drives the shared Glass transparency scalar within the per-theme clamps of F3-429 and persists at `glass_alpha:v1`; the reduce-animations setting drives the application reduced-motion state; and the chat layout mode setting drove the chat mount layout until it retired (amended 2026-10-10, DL-187: general.visual.chat-layout-mode retires with no options; the chat is a fixed column, F3-637, and a stored Overlay or Detached value is ignored and cleared on first read, SSYS-050). Each binding applies on change with no reload. The concept's interface-density live-apply hook had no consumer and is demo residue excluded from this canonical wiring map. SSYS-002/059 and F3-670 supply the single effective result for Default → Everywhere → Computer (Device for screen rows) → Project → existing owner/chat/run/tab levels, with Managed constraints and the declared more-careful/Computer-ceiling exceptions. App contexts omit Project. Own values remain sparse; detached copied own values do not follow their source Project. Existing theme:v1/glass_alpha:v1 names are compatibility/reader bindings, not additional independent writers; SP-348 owns level storage.
gui_related: true
gui_classification_reason: This unit defines visible live-apply bindings between settings and shell surfaces.
split_recommended: false
depends_on: [F3-425, F3-428, F3-429, F3-432, F3-444, DL-187]
unblocks: []
acceptance_criteria:
- Theme, Wallpaper, Glass transparency and reduced-motion changes reach their existing owner bindings
  live; the retired background-mode and chat-layout preferences have no writer.
- Theme and transparency retain theme:v1 and glass_alpha:v1; Wallpaper uses SP-333's Project Settings
  custody, while glass_background_mode:v1 is migration input only.
- The interface-density hook is excluded from the wiring map as demo residue and gains no canonical binding.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- "scripts/pm-plan-migration.py"
- "scripts/pm-plan-index.py"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: settings_live_apply_wiring_map
  create_worknodes: false
source_lineage:
- "DL-260/DL-280 source lineage only (no product CSS or exact-token obligation): --glass-alpha was the concept paint scalar; current Glass transparency remains owned by SSYS-010 and F3-652, with existing storage compatibility names unchanged."
- Plans/FinalGUISpec.md:1329
- Plans/FinalGUISpec.md:2291
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F01,A-F08,A-F09
preserved_exact_tokens:
- "theme:v1"
- "glass_background_mode:v1"
- "glass_alpha:v1"
negative_constraints:
- "Do not promote the concept's interface-density hook into the live-apply wiring map; it had no consumer and is demo residue."
compatibility_only_notes:
- "Slint portability: live-apply bindings map to typed state setters; theme switches swap precomputed per-variant token tables and glass alpha updates a single scalar, with no arbitrary-content backdrop blur, no SVG filters, and no runtime color math."
stale_retired_dispositions:
- "The concept's interface-density live-apply hook is demo residue with no consumer; it is excluded from the canonical wiring map and retired without replacement."
- "Amended 2026-10-10 (DL-187, D32): the chat layout mode binding retires with general.visual.chat-layout-mode; the chat is a fixed column (F3-637) and a stored value never pops it out."
owner_boundary_notes:
- "Theme engine and token tables are owned by F3-425 and F3-426; glass composition and background modes by F3-427 and F3-428; glass alpha clamps by F3-429; storage-key registration by F3-444."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-441 - Settings Inventory Registry Binding

```yaml
plan_unit_id: F3-441
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  `Plans/settings_inventory.json` is the canonical inventory registry of the live settings across 12 categories; 1010 is the pre-pass starting census. Its shape is owned by `Plans/settings_inventory.schema.json` with schema_id `pm.settings_inventory.v1`; layering metadata is owner-validated before use. Registry rows carry id, label, desc, type, options, default, scope, tier, recommended, curated, search, badges, and related_features, where related_features is the sparse mapping vocabulary consumed by the curation service usage-signal layer (F3-437). The demo runtime fields value, status, and src are dropped and excluded by the schema: setting values live in real settings storage, status is derived live per F3-435, and src was concept scaffolding. Registry provenance pins the concept sidecar extraction `Concepts/pm6-build/sidecar/pm_settings_data.json` at sha256 9b24e5bcf7f3dae8f0251215eb113c357d1a0ee22f185ac035e8969fd76b5c8d as source-lineage-only. Settings surfaces, including search, category chips, bloom modals, shelves, row renderers, and the Project Settings Modal, bind to this registry rather than hardcoding inventory rows. Amended 2026-10-17 (DL-228): each row's label, desc and option words in this inventory are the one wording the product renders for it, on every surface that draws the row: Settings, hosted controls (SSYS-044) and the Customize screens (DR-068). A concept's own row wording, such as the onboarding Settings kit's plain- language rows.d labels and help, is a proposal until adopted here. Amended 2026-10-17 (DL-230, Jared): the concept's plain-language labels and help are adopted for the rows it rewrote (for example Theme Mode as "Light or dark", UI Scale as "Size of everything", Reduce Animations as "Reduce motion") in one wording pass: a row's label and desc are its rows.d label and help, its old label stays one of its search aliases, and its option words are option_labels, display words for stored option values that never change what is stored (a value without an entry shows as stored). The Customize words (Fill and Fit for Picture Fit, Still for Background Motion's Off, the materials' "plastic", "Less colour", "Grain", "Text drawing") are adopted the same way (DR-068). Retired rows keep their words. The rows carry option_labels beside options; the schema admits it. Amended 2026-10-29 (S1–S9, D5; PM7): Admit general.visual.pip-parts and general.interaction.status-bar-words, historically taking the inventory from 1009 to 1011; Q22 retires one row, yielding 1010. SSYS-056/057 own their defaults/placement; Parts is one multiselect, not a Pip master or sound row. Amended Q22, Jared 2026-10-30 (DL-257): the current family/variant and inventory census supersede earlier counts. Historical census token 1011 is retained solely as pre-Q22 lineage. Every live row carries reviewed layering metadata; legacy scope remains lineage and does not determine the offered level menu. The seven canonical inventory additions preserve the twelve category prefixes and the unchanged 38 manager keys; recompute the actual census after collision checks, never display an invented fixed count. F3-670 consumes canonical code.execution.projects-folder, code.execution.no-project-chats-folder, general.interaction.no-project-default-computer, safety.rules.cross-project-read-policy, safety.rules.allow-project-reading, safety.rules.incoming-chat-messages and safety.rules.computer-use. The earlier assistant.* proposal spellings are source-lineage only and accept no write alias. The registry carries the exact seven Storage & Retention rows owned by 15.6 Durable Storage Recovery, Continuity, and Trust Surfaces (Case L): system.advanced.chat-history-retention, system.advanced.runtime-history-days, system.advanced.diagnostic-history-days, system.advanced.released-safe-point-days, system.advanced.preserved-terminal-runs, system.advanced.request-storage-compaction and system.advanced.inspect-holds-quarantine; that heading carries their row contracts, and deletion and hold rules remain storage-owned. Settings batch 3 (models), Jared 2026-11-12, removes the 18 model-related rows registered in settings_inventory.json compatibility_reads and admits Easy, routine jobs, one per-account model/depth default, and video/speech/music model rows. The live census is derived from unique active inventory IDs, never a dated fixed number. Retired values have read-only compatibility inspection/omission notices, no active search/All Settings/reset controls or new transfer writes. The image provider row folds into the single Making pictures route; independent effort folds into the everyday model choice. Model picker metadata and model/depth value shape are owned by settings_inventory.schema.json.
gui_related: true
gui_classification_reason: This unit binds the visible settings surfaces to their canonical inventory registry.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - "Plans/settings_inventory.json parses as JSON and conforms to Plans/settings_inventory.schema.json (schema_id pm.settings_inventory.v1); schema conformance is enforced by this unit's acceptance criteria, not a machine gate."
  - "The registry contains the complete unique live setting IDs counted from Plans/settings_inventory.json across 12 categories, including the exact seven Case L Storage & Retention rows; rows carry id, label, desc, type, options, default, scope, tier, recommended, curated, search, badges, and related_features, and provenance pins the concept sidecar at sha256 9b24e5bcf7f3dae8f0251215eb113c357d1a0ee22f185ac035e8969fd76b5c8d."
  - "The demo runtime fields value, status, and src appear in no registry row and are excluded by the schema."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: settings_inventory_registry_binding
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:1329
- Plans/FinalGUISpec.md:1359
- Concepts/pm6-build/sidecar/pm_settings_data.json (sha256 9b24e5bcf7f3dae8f0251215eb113c357d1a0ee22f185ac035e8969fd76b5c8d)
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F02,A-F10,B-F01,E-F05
preserved_exact_tokens:
- "Plans/settings_inventory.json"
- "Plans/settings_inventory.schema.json"
- "pm.settings_inventory.v1"
- "1011"
- "system.advanced.chat-history-retention"
- "system.advanced.runtime-history-days"
- "system.advanced.diagnostic-history-days"
- "system.advanced.released-safe-point-days"
- "system.advanced.preserved-terminal-runs"
- "system.advanced.request-storage-compaction"
- "system.advanced.inspect-holds-quarantine"
- "12"
- "related_features"
- "9b24e5bcf7f3dae8f0251215eb113c357d1a0ee22f185ac035e8969fd76b5c8d"
negative_constraints:
- "The demo runtime fields value, status, and src must not be reintroduced into the registry or its schema."
- "Settings surfaces must not hardcode inventory rows independently of the registry."
compatibility_only_notes:
- "Slint portability: the registry is build-time data compiled into typed setting models; no arbitrary-content backdrop blur, no SVG filters, and no runtime color math are implicated by this binding."
stale_retired_dispositions: []
owner_boundary_notes:
- "Governance registration of the registry pair (Spec_Lock hashes, sharding sources, 00-plans-index rows) is performed by the seal's register-canonical-docs step, not by this unit's text; per-setting runtime policy remains with the owner docs named in the Settings tab registry."
owner_hints:
- "Plans/FinalGUISpec.md"
- "Plans/settings_inventory.json"
- "Plans/settings_inventory.schema.json"
```

Amended 2026-09-27 (user-approved inventory wave, `Plans/Settings_System.md#SSYS-040` section 9): the registry
admits eleven rows that the Settings surface drew by hand without inventory ids, bringing it to 900 rows:
`general.visual.accent-color`, `general.visual.animation-speed`, `general.interaction.activity-bar-labels`,
`general.startup.first-screen`, `general.interaction.spellcheck`, `general.interaction.spellcheck-languages`,
`general.interaction.spellcheck-words`, `code.editing.autosave`, `code.editing.default-encoding`,
`code.terminal.paste-protection` and `web.index.mode`. The same wave changes the defaults of
`general.visual.border-radius`, `general.visual.border-width` and `general.visual.scrollbar-width` from the Retro
theme's literal values to `theme`: an unchanged row uses the active theme's own token, a number overrides it on every
theme, and resetting hands it back to the theme.

Amended 2026-09-28 (user-approved inventory wave, `Plans/Settings_System.md#SSYS-042` section 10): the registry
admits thirteen rows that the Settings guided set-ups for Git and SSH write, bringing it to 913 rows:
`branching.worktrees.git-author-name`, `branching.worktrees.git-author-email`, `branching.worktrees.git-push-method`
and `branching.worktrees.git-push-key` (scope `provider`, set per code service), `branching.worktrees.commit-signing`,
`branching.worktrees.commit-signing-key`, `branching.worktrees.large-file-storage`,
`branching.worktrees.large-file-threshold`, `branching.worktrees.large-file-types`,
`branching.worktrees.default-ignore-patterns`, `branching.worktrees.protected-branches`, `code.execution.ssh-keys` and
`code.execution.server-sign-in`. Key rows name keys from the SSH key list; no row holds a private key half or a
password.

Amended Q22, Jared 2026-10-30 (DL-257): the old three-row NieR admission is superseded. general.visual.nier-mode is migration-only, removed from the active inventory; family nier and its NieR Light/Dark variants use general.visual.theme. The retained 29-part general.visual.nier-parts and eight-scene general.visual.nier-background are NieR-only Adjust rows. Existing literal palette/font values, original art, motion/audio gates and the one editor are unchanged; SSYS-043 and DL-257 own migration and direction-sensitive covers.

Amended 2026-10-09 (per-provider auto-switch, `Plans/Decision_Log.md#DL-174`, owner `Plans/Multi-Account.md#MA-073`):
four rows gain the `provider` scope beside the scopes they already have, `ai.accounts.cooldown-policy` also gains
the `global` and `project` scopes so that each of the four has a global value and resolves through the same order,
and the row count stays 916:
`ai.accounts.multi-account-switching` (global, project, provider), `ai.accounts.hard-switch-level` and
`ai.accounts.soft-warning-level` (global, project, provider, account), and `ai.accounts.cooldown-policy` (global,
project, provider, account). MA-073 owns the order in which these scopes resolve, the shared value that a provider
without a value of its own follows, and the switching rules. The provider value is set in the provider's own section of
Settings > AI > Providers & Accounts and, for the toggle and the switch level, also on the Usage Accounts room's
provider controls (`Plans/usage-feature.md#UF-107`); both are the same row, written only through the Settings owner's
`cmd.settings.transaction.preview` and `cmd.settings.transaction.apply` with `scope=provider` (SSYS-009, SSYS-018,
SSYS-044), and neither surface keeps a copy.

Amended 2026-10-10 (owner decision USG-1, `Plans/Decision_Log.md#DL-174`, owner `Plans/Multi-Account.md#MA-073`):
`ai.accounts.account-threshold-override` is retired. An account's own switch level is `ai.accounts.hard-switch-level`
at scope account, so every threshold resolves through one scope ladder, global, project, provider and account, the
most specific set value winning. The retired row stays in the registry marked superseded, as
`general.visual.basic-color-scheme` is, only so that a stored value can be read once and carried to
`ai.accounts.hard-switch-level` at scope account; no surface reads or writes it after that, Settings offers no control
for it and lists it, as All Settings lists every registry row, only as an older setting that points to the account's
own switch level, and the row count stays 916.

Amended 2026-10-10 (owner decision D43, `Plans/Decision_Log.md#DL-174`, owner `Plans/Settings_System.md#SSYS-044`):
an account's own `ai.accounts.hard-switch-level` at scope account is set in that account's own rows of Settings > AI >
Providers & Accounts and also on the Usage Accounts room, on the account's card and in its Details
(`Plans/usage-feature.md#UF-107`); it is the same row, written only through the Settings owner's
`cmd.settings.transaction.preview` and `cmd.settings.transaction.apply` with `scope=account` and the account id, neither
surface keeps a copy, and the row count stays 916.

### F3-442 - Project Settings Modal Reconciliation

```yaml
plan_unit_id: F3-442
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  The Project Settings modal is an exact-Project view over inventory layering.may_differ_by, not a second inventory. Eligible rows offer the Project level through SSYS-059; unoffered levels show their owner reason. General, Computer and Agent behavior are the visible groups; Environment is a retained historical label, not a new settings level or synonym for Execution Environment. Rows show effective value and origin, Project own value when set, and the same Details/Changed/Varies grammar as F3-670. Explicit Save commits the pending exact-Project transaction; Cancel discards pending changes. Copy Settings From is the detached preview/apply/rollback flow and does not link the destination to the source Project. Wider level changes reach only rows that continue to follow them. The old twelve hardcoded rows are demo lineage.
gui_related: true
gui_classification_reason: This unit defines the visible Project Settings Modal rows, tabs, search, and save model.
split_recommended: false
depends_on: [F3-439, F3-441]
unblocks: []
acceptance_criteria:
- Rows are derived from offered Project levels and exact Project identity.
- Pending batch Save/Cancel preserves origin, revisions, preview and owner readback/rollback.
- Detached copy and legitimate wider-level inheritance are distinguishable.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: project_settings_modal_reconciliation
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:1329
- Plans/FinalGUISpec.md:1363
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F01,A-F09,A-F10
preserved_exact_tokens:
- "General"
- "Environment"
- "Agent behavior"
- "Save"
- "Cancel"
negative_constraints:
- Do not hardcode modal rows or restore the inheritance ban.
- Do not interpret Computer as Execution Environment.
compatibility_only_notes:
- "Slint portability: the modal renders as an opaque precomputed surface with typed row models; no arbitrary-content backdrop blur, no SVG filters, and color styling is precomputed rather than runtime-mixed."
stale_retired_dispositions: []
owner_boundary_notes:
- "Scope vocabulary and row renderer mechanics are owned by F3-438; the instant-apply exception this Save represents is recorded in F3-439; effective-scope display rules follow the existing settings-scope clause in section 7.4.4."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-443 - Glass-Only Setting Lock Rows

```yaml
plan_unit_id: F3-443
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  SSYS-010 owns the current theme family row visibility. Glass transparency is offered only while
  Glass is active, within F3-429's clamps; no background-mode row or unsupported-reason chip
  remains. The former glass background mode setting is retired under SSYS-054, and Wallpaper is
  available in every look. Earlier locked-row wording is historical lineage.
gui_related: true
gui_classification_reason: This unit defines visible locked-row presentation for glass-only settings.
split_recommended: false
depends_on: [F3-429, F3-438]
unblocks: []
acceptance_criteria:
- Glass transparency appears only for Glass under SSYS-010; the retired background-mode row is absent
  from every look and Wallpaper is available in all looks.
- No unsupported-reason chip, live command binding or second wallpaper store survives for the retired
  row.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: glass_only_setting_lock_rows
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:1329"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "unsupported-reason chip"
- "theme family"
negative_constraints:
- "Glass-only settings must not disappear from the settings surface under non-glass themes; they render locked with a stated reason."
compatibility_only_notes:
- "Slint portability: locked rows are a disabled visual state with a chip label driven by typed theme-family state; no arbitrary-content backdrop blur, no SVG filters, and color styling is precomputed rather than runtime-mixed."
stale_retired_dispositions:
- 'Amended 2026-10-16 (PM7 pass 2): The older Glass-background and non-Glass locked rows are superseded
  by SSYS-010/SSYS-054; do not render retired controls.'
owner_boundary_notes:
- "Glass alpha clamps and slider behavior are owned by F3-429; row renderer and badge mechanics are owned by F3-438; this unit owns only the lock presentation and its theme-family derivation."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-444 - Theme And Settings Persistence Key Additions

```yaml
plan_unit_id: F3-444
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The 15.1 redb Schema key tables register four settings-driven keys. The shell and layout
  key table gains `glass_background_mode:v1` (retired compatibility input since SSYS-054's
  2026-10-15 publication, interpreted by SP-333; no active writer after that boundary) and
  `glass_alpha:v1` (user glass alpha value within the per-theme clamps; write frequency on change,
  debounced 300ms). The chat, settings, and review state key table gains `settings_recents:v1`
  (most-recent-first deduplicated settings recents list, cap 8; write frequency on change, debounced
  300ms) and `settings_suggestions_dismissed:v1` (dismissed Suggested-shelf entries with dismissal
  timestamps and signal scope, entries expiring after 90 days; write frequency on change). The
  concept localStorage names pm.theme, pm.glassBg, pm.glassAlpha, and pm.activity_bar_order:v2 are
  demo shims, not canonical keys: the canonical keys remain `theme:v1` and `activity_bar_order:v1`,
  and this addendum registers no other new storage keys. The new Wallpaper choice is an existing
  Project Settings snapshot value under SP-333, not a new local-storage family. On reading
  activity_bar_order:v1, remove ids absent from F3-042's current rail destinations, including those
  kept under More; retain the relative order of remaining ids.
gui_related: true
gui_classification_reason: This unit registers GUI persistence keys and write frequencies for theme and settings state.
split_recommended: false
depends_on: [F3-217]
unblocks: []
acceptance_criteria:
- The shell and layout key table records glass_background_mode:v1 as retired compatibility lineage since
  2026-10-15 and glass_alpha:v1 with its write frequency, and the chat, settings, and review state table
  registers settings_recents:v1 and settings_suggestions_dismissed:v1 with write frequencies.
- The concept names pm.theme, pm.glassBg, pm.glassAlpha, and pm.activity_bar_order:v2 are recorded as
  demo shims only; canonical keys remain theme:v1 and activity_bar_order:v1.
- No storage keys other than glass_background_mode:v1, glass_alpha:v1, settings_recents:v1, and settings_suggestions_dismissed:v1
  are registered by this addendum.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: theme_and_settings_persistence_key_additions
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:2286
- Plans/FinalGUISpec.md:2301
- Plans/FinalGUISpec.md:15136
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-glass-review--LANDING.md,
  SHA-256 4585c89ab98c4ee6c88f0683ac8d00244725047fe2637fe657371ec42cff17bd (source lineage; not native
  certification)
preserved_exact_tokens:
- "glass_background_mode:v1"
- "glass_alpha:v1"
- "settings_recents:v1"
- "settings_suggestions_dismissed:v1"
- "theme:v1"
- "activity_bar_order:v1"
negative_constraints:
- "Do not register any new storage keys in this addendum other than glass_background_mode:v1, glass_alpha:v1, settings_recents:v1, and settings_suggestions_dismissed:v1; canonical keys remain theme:v1 and activity_bar_order:v1."
- "Do not promote the concept localStorage names pm.theme, pm.glassBg, pm.glassAlpha, or pm.activity_bar_order:v2 as canonical keys; they are demo shims preserved as lineage only."
compatibility_only_notes:
- "Slint portability: persistence keys are backend state contracts read and written through typed state; no arbitrary-content backdrop blur, no SVG filters, and no runtime color math are implicated by key registration."
stale_retired_dispositions: []
owner_boundary_notes:
- "This unit mirrors the F3-217 registration shape; F3-217 remains the owner of the pre-existing shell and layout key list, and Plans/storage-plan.md remains the consumer doc for storage record truth."
owner_hints:
- "Plans/FinalGUISpec.md"
```
