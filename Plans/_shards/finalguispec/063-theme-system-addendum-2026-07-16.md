# Shard 063: Theme System Addendum - 2026-07-16

Source: `Plans/FinalGUISpec.md`

Source lines: L30780-L31886

Source SHA256: `46d7fb6a0b556133993123ac071129c65233c6f0c024c1c2a6fa0744f235aef9`

---

## Theme System Addendum - 2026-07-16

This addendum promotes the user-approved PMConcept6 ten-theme system into canonical PlanUnits and carries the exact per-variant token tables as spec data. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F3-425 - Ten Built-In Themes And Basic Dark Factory Default

```yaml
plan_unit_id: F3-425
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  The built-in theme set is exactly ten variants across five families, ordered Basic, Friendly, Glass, Retro and NieR: basic-dark, basic-light, friendly-dark, friendly-light, glass-dark, glass-light, retro-dark, retro-light, nier-dark and nier-light. Basic Dark is the bundled factory fallback only when the Settings resolver has no applicable explicit value; a new Project follows applicable Everywhere/Computer values until it sets its own. Existing explicit saved Project selections and detached copied snapshots survive startup and Project switches. Light, Dark and Auto remain the presentation-mode dimension; Auto follows OS appearance live, including for family nier. SSYS-059 resolves the atomic theme_pair; SP-348 owns level snapshots. The existing theme:v1 Project reader is compatibility input, never a second theme writer or cross-context paint hint. general.visual.nier-mode is a retired migration-only key, removed from the active inventory. On load, stored true selects the NieR theme in the stored presentation mode (Light, Dark or Auto, resolving Auto through the OS), preserving parts and background; false or absent preserves the existing family/mode. The old boolean is then cleared, and repeating migration has no further effect. No second underlying family is saved to restore later. The selected NieR family resolves to nier-light or nier-dark and one corresponding precomputed palette; the shared brand kit consumes that resolved family/scheme. Implementation paint markers are source lineage, never an independent appearance state (DL-257/Q22; DL-260). NieR uses its existing precomputed palette and local fonts; its accent/font ownership while selected is unchanged, and stored general appearance overrides resume where applicable after another family is selected. Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family supersedes independent-override wording; SSYS-043 owns migration and retained Adjust controls. Retained historical/source tokens (not active overrides): prefers-color-scheme, Light, Dark, Auto. SSYS-002/059 and F3-670 supply the single effective result for Default → Everywhere → Computer (Device for screen rows) → Project → existing owner/chat/run/tab levels, with Managed constraints and the declared more-careful/Computer-ceiling exceptions. App contexts omit Project. Own values remain sparse; detached copied own values do not follow their source Project. Resolve the atomic look pair before the first visible frame, including No project. Preserve Q22 migration, retired general.visual.nier-mode, the five-family/ten-variant set and all existing look/animation behavior.
gui_related: true
gui_classification_reason: This unit defines the user-visible built-in theme set and the default theme selection.
split_recommended: false
depends_on: [F3-073, F3-217]
unblocks: []
acceptance_criteria:
- Five families and ten variants remain available; atomic look resolution precedes first paint in app and Project
  contexts.
- Existing explicit values survive; wider values feed only following contexts.
- No extra paint hint or independent look writer; Q22 migration is idempotent.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: ten_built_in_variants_five_families_basic_dark_factory_default
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:166
- Plans/FinalGUISpec.md:177
- Plans/FinalGUISpec.md:964
- Plans/FinalGUISpec.md:1035
- Plans/FinalGUISpec.md:2632
- Plans/FinalGUISpec.md:7441
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- 'DL-257/Q22 paint implementation lineage only: data-theme=''basic-<scheme>'' plus html[data-o55-nier=''on''] derives
  from family nier; PMLogo.look() returns nier-<scheme>. These CSS/JavaScript names are not product identity, storage
  or native API contracts (DL-260).'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F01,A-F09,C-F11
preserved_exact_tokens:
- "friendly-dark"
- "friendly-light"
- "glass-dark"
- "glass-light"
- "theme:v1"
- "prefers-color-scheme"
- "Light, Dark, Auto"
negative_constraints:
- No retired NieR toggle, second theme store or first-frame Basic Dark flash when another effective look exists.
compatibility_only_notes:
- "Slint portability: all ten built-in variants resolve (Q22) to deterministic precomputed token sets; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- "The three-family / Retro-Dark-default selector adjudication is superseded per dec-2026-07-16-pm6-theme-settings-canon-promotion-seal and preserved as migration lineage prose."
- "The later Friendly-Dark-default promotion is itself superseded by the Basic Dark untouched first-open/fresh-project factory contract; it remains historical lineage only."
owner_boundary_notes:
- "The Project-scoped theme:v1/layout:v1 snapshot and write behavior remain owned by 15.1 redb Schema and F3-217; this unit defines factory selection and visible restoration/copy behavior."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-426 - Per-Family Theme Token Contract

```yaml
plan_unit_id: F3-426
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Each of the ten built-in theme variants ships a complete precomputed token table covering surfaces, text
  colors, borders, the six named accents plus the primary accent and its RGB triple, the six graph-state colors,
  elevation shadows, radius and border-width geometry, motion easing resolution and durations, the per-variant
  diff-tint variable set, and typography. The exact values are spec data carried in the Theme Token Tables of
  this addendum; they are canonical, not illustrative. Token values that the concept derives at runtime through
  color-mix() or alpha-scaling calc() expressions are resolved to precomputed per-variant constants at build
  time, and the application performs no runtime color derivation. Amended Q22, Jared 2026-10-30 (DL-257): the
  fifth NieR family supersedes independent-override wording; SSYS-043 owns migration and retained Adjust
  controls.
gui_related: true
gui_classification_reason: This unit defines the visible color, typography, and geometry token values for every built-in theme variant.
split_recommended: false
depends_on: [F3-425, F3-074, F3-078]
unblocks: []
acceptance_criteria:
  - "A finished step of the node graph is #3DD68C in Basic Dark and #0B6B38 in Basic Light, where its words reach 4.5:1 on the background #EAECEF. Wrong: #4CAF50 in both, which reaches 2.35:1 on light."
  - "Every one of the ten built-in variants has a complete token table in the owner doc covering surfaces, text, borders, accents with the primary accent and RGB triple, graph-state colors, elevation, geometry, motion, diff tints, and typography."
  - "The addendum token table values are treated as canonical spec data, and per-variant values marked runtime-derived in the concept are precomputed constants in the product."
  - "No token value is derived at runtime through color-mix() or alpha-scaling calc() expressions."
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
  mode: per_family_theme_token_contract
  create_worknodes: false
source_lineage:
- 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 13 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a finished step has one green for dark and one for light in the Basic look.'
- "DL-260 source lineage only (no product API or implementation obligation): --pm6-rb-shadow-hard was the concept CSS alias for the Retro hard offset shadow in the Theme Token Tables. The per-variant shadow values remain spec data, with no CSS-property-name obligation."
- "Plans/FinalGUISpec.md:978"
- "Plans/FinalGUISpec.md:7491"
- "Plans/FinalGUISpec.md:7699"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens: []
negative_constraints:
- "Do not derive theme token values at runtime; per-variant tables carry precomputed constants."
compatibility_only_notes:
- "Slint portability: precomputed per-variant token tables replace the concept's color-mix() and alpha-scaling calc() derivation at build time; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- "The concept's runtime color-mix() and calc()-alpha token derivation is demo technique only; canon carries precomputed per-variant values."
owner_boundary_notes:
- "The section 6.2 table remains the Retro/Basic variant matrix; the Friendly and Glass variant tables and the original eight-variant spec data live in this addendum, extended to five families and ten variants by DL-257/Q22."
owner_hints:
- "Plans/FinalGUISpec.md"
```

Amended Q22, Jared 2026-10-30 (DL-257; superseding the 2026-09-28 override model): F3-425 owns ten variants in five families. NieR Light and NieR Dark retain their literal precomputed constants from the source theme file named in `Plans/Settings_System.md` section 4.4; no NieR value is derived at runtime. The shared brand and appearance owners consume the selected NieR family and resolved scheme. A chooser thumbnail paints those same constants within its own bounds and changes no selected or stored theme (F3-598). Source CSS layering is lineage only (DL-260).

Amended 2026-10-08 (DL-151, the 5.6 Pro chat tweaks): the retro-dark and retro-light tables take PMConcept7's final
retro values from `Concepts/PMConcept7.html`, as measured in
`/mnt/Cursor/PuppetMaster-Evidence/scratch/chat56-tweaks-20261007/PMCONCEPT7-RETRO-VALUES.md` (SHA-256 `4268674a786a33f938d43a5c91c32ba8324c78d883070e13e5aaab7b030ebdec`).
Retro Dark becomes PMConcept7's olive "Atlas" palette, whose primary is its own lime-yellow `#b8d066`, replacing
PMConcept6's acid-lime values; Retro Light keeps its paper palette and takes PMConcept7's green `#2F7A3D` for
`--accent-lime` and `--graph-passed`. One Retro Light value deliberately differs from PMConcept7 (decision card 3):
`--accent-warning` is `#A65800`, PMConcept7's `#F57C00` darkened to read at about 4.6:1 on the paper, and the chat's
user turn, a block in `--accent-lime`, takes the paper `--surface` (`#F5F0E8`) as its text (F3-597); the PMConcept7
thread is told so PMConcept7 can match. Retro focus follows F3-201: lime on Retro Dark, accent-blue on Retro Light.
These remain the app's only Retro tables (DR-043); the chat paints them through F3-597. Geometry, motion and type
size rows already matched PMConcept7 and are unchanged.

Amended 2026-10-09 (DL-161, the owner's code-face follow-up): the root contract's `--mono-font`, which the Basic,
Glass and Friendly tables inherit, leads with `'JetBrains Mono'`, the code face the home redesign's D17 designates for
every look, embedded under that name (F3-430). The Retro tables' `--mono-font` rows are unchanged: Retro's code text
stays IBM Plex Mono, the face of its whole interface (owner, 2026-10-10, "Keep IBM Plex Mono"), and NieR Mode keeps
its own PM NieR Mono, the same letters as JetBrains Mono. These are the code-text tokens; the home redesign's editor
and terminal faces are decided separately (its D17, which its Plans thread records).

### F3-427 - Glass Composition Single-Blur Contract

```yaml
plan_unit_id: F3-427
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Glass material is owned by F3-652, which replaces the earlier one-shell-blur slab and cloudscape
  requirements since the coordinated 2026-10-15 Glass/wallpaper publication. The preceding
  PMConcept7 appearance remains historical comparison evidence, not an alternative native material
  contract. F3-653 owns the wallpaper; F3-654 owns readability.
gui_related: true
gui_classification_reason: This unit defines the visible glass slab composition, blur budget, and transparency structure of glass themes.
split_recommended: false
depends_on: [F3-425]
unblocks: []
acceptance_criteria:
- The replacement consumes F3-652/F3-653 and SSYS-054 since the combined 2026-10-15 publication; obsolete
  Glass blur/background checks are not alternative requirements.
- Concept publication is complete at ad37be9a23; source availability is not native implementation proof.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: glass_composition_single_blur_contract
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:964
- Plans/FinalGUISpec.md:2632
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/share/puppet-master/2026-10-13-glass-v3/README.md, SHA-256 0e424cba2f2d03932159b6e25977959f23d8f65cbcca57ca1d067b505f61db54
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-11-liquid-glass-v2/README.md, SHA-256 ed0f7ebed280627aba47197a0c8a9273bb4b17373f79cd3fcb6c0b44344f6fb9
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-glass-review--LANDING.md,
  SHA-256 4585c89ab98c4ee6c88f0683ac8d00244725047fe2637fe657371ec42cff17bd (source lineage; not native
  certification)
preserved_exact_tokens: []
negative_constraints:
- "No nested backdrop-filter; no runtime wallpaper blur."
compatibility_only_notes:
- "Slint portability: the two permitted blurs map to frosted slabs composited over the known pre-blurred wallpaper asset; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- The concept's per-zone glass tint casts were retired in the concept itself; the one-pane composition with transparency
  steps is the promoted model.
- 'Amended 2026-10-14: F3-652 supersedes the fixed 34 px shell-only blur, old k-factor fills and cloudscape background;
  publication is still pending Jared''s review.'
owner_boundary_notes: []
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-428 - Glass Background Modes

```yaml
plan_unit_id: F3-428
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The Glass Mesh, Depth and Minimal background modes and glass_background_mode:v1 are compatibility
  lineage. F3-653 and SSYS-054 replace them with one Project Wallpaper choice since the combined
  2026-10-15 Glass/wallpaper publication. They are historical lineage, not extra native choices or
  an alternative material contract. SP-333 owns migration and cleanup.
gui_related: true
gui_classification_reason: This unit retires the former Glass background modes and points to the shared Wallpaper replacement and migration.
split_recommended: false
depends_on: [F3-427, F3-444]
unblocks: []
acceptance_criteria:
- The replacement consumes F3-652/F3-653 and SSYS-054 since the combined 2026-10-15 publication; obsolete
  Glass blur/background checks are not alternative requirements.
- Concept publication is complete at ad37be9a23; source availability is not native implementation proof.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: glass_background_modes
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:964
- Plans/FinalGUISpec.md:2292
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-14-plans-canon/sources/COORDINATOR-LOG.md, SHA-256 82267ce22bcc9c7d17d9f19ad806902718e1978555ada3559d24558baabbdd4f
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-glass-review--LANDING.md,
  SHA-256 4585c89ab98c4ee6c88f0683ac8d00244725047fe2637fe657371ec42cff17bd (source lineage; not native
  certification)
preserved_exact_tokens: []
negative_constraints:
- "Do not run drift or parallax animation under reduced motion."
compatibility_only_notes:
- "Slint portability: each background mode renders from pre-blurred baked bitmaps, with depth layers baked separately so parallax offsets remain applicable; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- The concept localStorage name pm.glassBg is a demo persistence shim; the canonical key is glass_background_mode:v1.
- 'Amended 2026-10-14: W5 is approved but coordinated with Glass publication; the old three-mode background is not
  the new product wallpaper model.'
owner_boundary_notes:
- "Registration of glass_background_mode:v1 in the 15.1 redb Schema storage tables is owned by F3-444; this unit consumes the key."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-429 - Glass Alpha Transparency Slider

```yaml
plan_unit_id: F3-429
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Glass themes expose a user-facing transparency control bound to the shared Glass transparency scalar. Defaults are
  .60 for glass-dark and .55 for glass-light. Values clamp per theme: .35 through .85 for
  glass-dark and .45 through .88 for glass-light. Changes apply live to every alpha-driven
  glass fill and persist at glass_alpha:v1. The slider is a glass-only setting and renders
  only while a glass theme is active.
  Amended 2026-10-17 (DL-228): this unit is superseded by SSYS-010 and the inventory row
  general.visual.glass-transparency: one default of .55 in both modes, a floor of .35 in Dark and .45 in
  Light, a ceiling of 1 (100 %), shown as a percentage with a typed number beside the stepper, applying to the
  current Project only; F3-652 says what it does to the Liquid Glass sheets. The .60 default and the .85 and
  .88 ceilings above are lineage.
gui_related: true
gui_classification_reason: This unit defines a user-facing transparency control and its visible effect on glass surfaces.
split_recommended: false
depends_on: [F3-427, F3-444]
unblocks: []
acceptance_criteria:
- "The Glass transparency control defaults to .60 on glass-dark and .55 on glass-light."
- "Values clamp to .35 through .85 on glass-dark and .45 through .88 on glass-light."
- "Slider changes apply live to alpha-driven glass fills and persist at glass_alpha:v1."
- "The slider is glass-only."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
validation_surfaces:
- "scripts/pm-plan-migration.py"
- "scripts/pm-plan-index.py"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: glass_alpha_transparency_slider
  create_worknodes: false
source_lineage:
- "DL-260/DL-280 source lineage only (no product CSS or exact-token obligation): --glass-alpha was the concept paint scalar; current Glass transparency remains owned by SSYS-010 and F3-652, with existing storage compatibility names unchanged."
- "Plans/FinalGUISpec.md:964"
- "Plans/FinalGUISpec.md:2292"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- ".60"
- ".55"
- ".35"
- ".85"
- ".45"
- ".88"
- "glass_alpha:v1"
negative_constraints:
- "Do not accept alpha values outside the per-theme clamps, and do not render the slider for non-glass themes as an editable control."
compatibility_only_notes:
- "Slint portability: alpha-driven fills resolve to a bounded set of precomputed fill values sampled across the clamp range or to a native alpha-composited constant tint; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
- "The concept localStorage name pm.glassAlpha is a demo persistence shim; the canonical key is glass_alpha:v1."
- 'Amended 2026-10-17 (DL-228): defaults, clamps and display follow SSYS-010 and general.visual.glass-transparency (one .55 default, floors .35 and .45, ceiling 1). It read: .60 for glass-dark, .55 for glass-light, ceilings .85 and .88.'
owner_boundary_notes:
- "Registration of glass_alpha:v1 in the 15.1 redb Schema storage tables is owned by F3-444; the locked non-glass presentation row is owned by F3-443."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-430 - Friendly Family Ingredients And Font Rules

```yaml
plan_unit_id: F3-430
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The theme families ship Inter for Basic and Glass, Poppins for Friendly with Nunito fallback, and IBM Plex
  Mono for Retro only, bundled locally with the application; no runtime font CDN is used (DL-138). The Friendly
  ground is a warm paper texture with an 18px dot grid and static pastel corner glows. Frosted chrome backdrop
  blur of 14px is limited to the title bar, status bar, and bottom panel. Five category pastels (mint, sky,
  coral, lavender, butter) tint category surfaces through the cozy hook tokens. Theme switches involving
  Friendly or Retro fonts are live: same-family switches stay live; cross-family switches that change font
  families between Retro (IBM Plex Mono) and Friendly (Poppins, Nunito) are live under the look's cover (F3-077,
  DL-230); and switches between the Inter Glass and Basic families stay live. Superseded lineage (kept
  findable): until 2026-10-17 such cross-family switches required restart. The selected NieR family supplies
  body and display with PM NieR Sans, the M PLUS 1 variable face at weights 100-900 in mplus1-latin-var.woff2, a
  free stand-in for the commercial Fontworks FOT-Rodin, and mono with PM NieR Mono, the JetBrains Mono variable
  face at weights 100-800 in jetbrains-mono-latin-var.woff2. Both are bundled under SIL OFL with their licences;
  the regular theme faces and Nunito fallback are bundled too. The source font declarations are
  Concepts/onboarding/opus-5.5/src/settings/styles.d/13-nier.css and its nier/fonts/OFL-*.txt licences. The
  concepts carry the theme faces the same way (DL-161): PMConcept7 embeds Inter (variable, upright and italic),
  Poppins 400-800 with italic 400 and 600, Nunito (variable) and IBM Plex Mono 400-700 with italic 400 and 600
  as Latin woff2 data: URIs, declared in Concepts/onboarding/opus-5.5/src/css/01-webfonts.css from its src/fonts
  files and OFL-*.txt licences, and Gelasio, an SIL OFL face drawn to Georgia's metrics, stands in under the
  family name Georgia for the info-badge glyph because Georgia cannot be embedded. Its Inter, Poppins and IBM
  Plex Mono files are the bytes the 5.6 Pro chat concept embeds (DR-050). Since 2026-10-09 (DL-161 amended) each
  embedded family also carries the other scripts it supports, as unicode-range slices declared before its
  unchanged Latin file: Inter Latin Extended, Vietnamese, Cyrillic and Greek with their extended blocks; Poppins
  Latin Extended and Devanagari; Nunito and IBM Plex Mono Latin Extended, Vietnamese and Cyrillic; PM NieR Sans
  Latin Extended and Vietnamese; PM NieR Mono those and Cyrillic and Greek. Scripts no family carries use the
  computer's fonts. Code text follows the look's code face, the --mono-font token: JetBrains Mono, embedded
  under that name with the shared non-Latin PM NieR Mono slices and, in PMConcept7, the full-axis Latin upright
  and own italic governed by F3-644 (DR-050 records the dated shared-file exception), in Basic, Glass and
  Friendly (the home redesign's D17), IBM Plex Mono in Retro, its whole face (owner, 2026-10-10), and PM NieR
  Mono in NieR Mode; both concepts set their code blocks, inline code, file paths and logs through that token.
  The home redesign's editor and terminal faces are decided separately (its D17, which its Plans thread
  records). The page's symbol characters (arrows, check and cross marks, triangles, the warning sign, dots, math
  signs, the command key and box lines) are PM Symbols in proportional and monospace variable-font forms,
  attached to every embedded text face for those characters only and matching each face's own family, style and
  weight; form controls take the look's face. While selected, the NieR family owns the effective accent and font
  (F3-441), retaining other stored appearance preferences for applicable families. It is the fifth family, with
  NieR Light and NieR Dark (Q22); Basic CSS reuse is an implementation detail. Amended 2026-10-17 (DL-228):
  Japanese is not embedded. M PLUS 1 carries it upstream, but PM NieR Sans ships only its Latin, Latin Extended
  and Vietnamese slices, so Japanese text uses the computer's fonts, and DL-161's "scripts it supports" does not
  require it. The cross-family switching rule is F3-077's; Jared chose on 2026-10-17 that a family switch is
  live under the look's cover (DL-230). Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family supersedes
  independent-override wording; SSYS-043 owns migration and retained Adjust controls. Retained historical/source
  tokens (not active overrides): general.visual.app-font, general.visual.accent-color.
gui_related: true
gui_classification_reason: This unit defines the visible Friendly theme fonts, ground texture, frosted chrome, pastels, and switch behavior.
split_recommended: false
depends_on: [F3-425, F3-077]
unblocks: []
acceptance_criteria:
  - "Basic and Glass render Inter, Friendly Poppins with Nunito fallback, Retro IBM Plex Mono; NieR Mode renders its bundled PM NieR Sans and PM NieR Mono faces without a font network request."
  - "Inter, Poppins, Nunito and IBM Plex Mono are bundled locally and no runtime font CDN request is made."
  - "PMConcept7 draws Basic and Glass in Inter, Friendly in Poppins and Retro in IBM Plex Mono, and the info-badge glyph in the Gelasio stand-in for Georgia, from embedded data on a machine with none of those fonts installed; its Inter, Poppins and IBM Plex Mono files are byte-identical to 5.6 Pro's."
  - "PMConcept7 draws every symbol character it uses from PM Symbols in every look, and its buttons, inputs and menus in the look's face."
  - "Both concepts draw every script an embedded family carries from embedded data on a machine with no fonts installed, and code text in Basic, Glass and Friendly in the embedded JetBrains Mono."
  - "The Friendly ground renders the paper texture with an 18px dot grid, and frosted 14px chrome blur is limited to the title bar, status bar, and bottom panel."
  - "The five category pastels (mint, sky, coral, lavender, butter) drive category surface tinting."
  - "Cross-family theme switches that change Retro or Friendly font families are live under the look's cover with no restart (DL-230), and same-family and Glass/Basic Inter switches stay live."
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
  mode: friendly_family_ingredients_and_font_rules
  create_worknodes: false
source_lineage:
- "DL-260 source lineage only (no product API or implementation obligation): The former Friendly cozy CSS hooks were --pm6-cozy-mint, --pm6-cozy-sky, --pm6-cozy-coral, --pm6-cozy-lav, --pm6-cozy-butter, --pm6-cozy-card-base, --pm6-cozy-mix, --pm6-cozy-border-mix, --pm6-cozy-chrome, --pm6-cozy-chrome-border, --pm6-cozy-field, --pm6-cozy-dot, --pm6-cozy-glow-mint, --pm6-cozy-glow-lav, --pm6-cozy-glow-sky. Their colors, surface/border mix ratios, dot geometry and static corner glows remain product design values; these browser aliases and color-mix/gradient implementations are not product API or custom-property obligations."
- Plans/Decision_Log.md#DL-138 (owner answers, 2026-09-29)
- Plans/Decision_Log.md#DL-161 (owner request, 2026-10-09)
- 'Plans/Decision_Log.md#DL-161 (owner follow-ups, 2026-10-09 and 2026-10-10: scripts and the code face)'
- Plans/FinalGUISpec.md:964
- Plans/FinalGUISpec.md:7647
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/Concepts--onboarding--opus-5.5--src--fonts--SOURCE.md,
  SHA-256 76985bc806939e214326c3bfd498e377cb868bfda68ed4b641b24599e57cf97b (source lineage; not native
  certification)
preserved_exact_tokens:
  - "100-900"
  - "100-800"
  - "Fontworks FOT-Rodin"
  - "SIL OFL"
  - "general.visual.app-font"
  - "general.visual.accent-color"
  - "jetbrains-mono-latin-var.woff2"
  - "mplus1-latin-var.woff2"
  - "01-webfonts.css"
  - "Gelasio"
  - "PM Symbols"
  - "DR-050"
  - "DL-161"
  - "JetBrains Mono"
  - "unicode-range"
  - "--mono-font"
  - "M PLUS 1"
  - "PM NieR Mono"
  - "PM NieR Sans"
  - "IBM Plex Mono"
  - "Poppins"
  - "Inter"
  - "Cal Sans"
  - "Quicksand"
  - "Nunito"
  - "18px"
  - "14px"
negative_constraints:
  - "Do not load Friendly fonts from a runtime font CDN, and do not apply frosted chrome blur outside the title bar, status bar, and bottom panel."
compatibility_only_notes:
  - "Slint portability: bundled font files register with the Slint font database; the paper texture, dot grid, and corner glows render as precomputed opaque or baked surfaces; the three chrome frosts render over known shell content; no arbitrary-content backdrop blur, no SVG filters, color math is precomputed rather than runtime-mixed, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset."
stale_retired_dispositions:
  - "DL-138 retires Cal Sans, Quicksand, Orbitron and Rajdhani as current theme faces; those names remain source lineage only. Runtime font CDN loading remains forbidden."
  - "Retired 2026-10-17 (DL-230, Jared): the restart set for cross-family Friendly/Retro font changes is withdrawn; those switches are live under the look's cover (F3-077)."
owner_boundary_notes:
  - "The live switching matrix remains owned by F3-077; cross-family Friendly/Retro font changes are live under the look's cover there (DL-230)."
owner_hints:
  - "Plans/FinalGUISpec.md"
```

### F3-431 - Slint Theme Hazard Remediation

```yaml
plan_unit_id: F3-431
unit_type: constraint
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Slint theme hazard remediation retains bundled local fonts, build-time per-variant color
  derivation, and native or precomputed equivalents for effects unsupported by the toolkit. F3-652
  owns the replacement Glass material's optics budget and F3-653 its wallpaper assets; the earlier
  closed shell-only blur count, cloudscapes and Mesh/Depth parallax were superseded by the
  2026-10-15 publication. Friendly retains its title-bar, status-bar and bottom-panel blur surfaces,
  Settings its bloom scrim, and F3-566 its admitted setup-popup sheet on the Skia GPU path. The
  terminal adds no independent backdrop blur: its scheme shows the existing material beneath, and a
  terminal background image's blur is prepared on image change. Effects cannot silently create an
  unbounded nested live-blur workload; static-capability fallbacks preserve readability and
  selection. Other themes' portability constraints stay in force.
  Amended 2026-10-17 (review r1, DL-228): the left rail's chrome plates keep a frosted scroll-under outside
  Glass (F3-618, Jared's RAIL-5 answer under DL-162); this unit admits it beside its listed effects.
gui_related: true
gui_classification_reason: This unit constrains how visible theme effects are produced so every variant renders on the Slint toolkit.
split_recommended: false
depends_on: [F3-426, F3-427, F3-430, DL-183]
unblocks: []
acceptance_criteria:
- Color derivations are resolved per variant and fonts bundled locally.
- Glass consumes F3-652/F3-653; terminal tabs add no independent backdrop blur.
- Other families retain the admitted surfaces and unsupported effects have a native or precomputed readable equivalent.
validation_surfaces:
- "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
- "python3 scripts/pm-plan-index.py validate"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: slint_theme_hazard_remediation
  create_worknodes: false
source_lineage:
- Plans/FinalGUISpec.md:1035
- Plans/FinalGUISpec.md:7699
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- Plans/Decision_Log.md#DL-139 (setup-popup sheet blur admitted on the Skia GPU path, 2026-10-01)
- /mnt/Cursor/share/puppet-master/2026-10-11-liquid-glass-v2/README.md, SHA-256 ed0f7ebed280627aba47197a0c8a9273bb4b17373f79cd3fcb6c0b44344f6fb9
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-glass-v3/README.md, SHA-256 0e424cba2f2d03932159b6e25977959f23d8f65cbcca57ca1d067b505f61db54
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-glass-review--LANDING.md,
  SHA-256 4585c89ab98c4ee6c88f0683ac8d00244725047fe2637fe657371ec42cff17bd (source lineage; not native
  certification)
preserved_exact_tokens: []
negative_constraints:
- "No arbitrary-content backdrop blur except the setup-popup sheet blur that DL-139 admits on the Skia GPU path only (F3-566); no SVG filters; no runtime color math."
compatibility_only_notes:
- "Slint portability (updated for DL-139): this unit is the family-wide remediation contract. Blur, backdrop blur, masks, blend modes and filter effects are no longer banned for portability, because Puppet Master's Skia renderer extensions draw them (F3-582); this unit's closed backdrop-filter budget still limits backdrop blur. The note's other guidance (color math precomputed rather than runtime-mixed, and glass treatment as a single blur over a known wallpaper baked as a pre-blurred asset) remains a performance option."
stale_retired_dispositions:
- "DL-139 opens the closed budget by exactly one entry, the setup-popup sheet blur on the Skia GPU path, replacing the 2026-09-27 outcome of DL-114 that kept it closed."
- "Amended 2026-10-09 (DL-183): the terminal's Glass look and its background images add no backdrop blur; the budget is not widened."
owner_boundary_notes:
- "The precomputed-color constraint phrasing aligns with PWIZ-019 in Plans/Planning_Wizard.md; that unit remains owner of the embedded-chat surface it constrains."
owner_hints:
- "Plans/FinalGUISpec.md"
```

Settings appearance overrides (2026-09-27): the per-variant tables below are what every variant renders while no appearance setting has been changed. Settings appearance rows (size, text size, line spacing, animation speed, spacing, padding, border width, corner roundness, scrollbar width, app font, high contrast, focus outline, Retro textures, accent) apply as overrides over the active variant's table, write nothing while unchanged, remove exactly what they wrote on reset, and use precomputed per-mode accent values; `Plans/Settings_System.md#SSYS-041` owns that model and this unit's no-runtime-colour-derivation rule still applies.

### Theme Token Tables (F3-426 spec data)

The shared theme owner retains the token roles and literal design values below. CSS selectors, source-part
labels, root/local cascade descriptions and browser paint-expression syntax in these tables are
**source_lineage only (DL-260/DL-280)**, with no product DOM, CSS or exact-token obligation. Product renderers
resolve the corresponding roles and values through F3-426/F3-431 and the current presentation owners; later
Glass, Wallpaper, tab and editor amendments remain authoritative.

Values below are transcribed verbatim from the concept CSS: `Concepts/pm6-build/parts/02-css-tokens.part.html` (root contract :28-66, theme blocks :140-552, glass background stage :554-733), `Concepts/pm6-build/parts/03-css-glass-a.part.html` (:19-49, :59-153), `Concepts/pm6-build/parts/04-css-glass-b.part.html` (:11-56, :138-196), `Concepts/pm6-build/parts/10x-pm6-css-global.part.html` (:139-176 friendly chrome), `Concepts/pm6-build/parts/10-css-settings.part.html` (:580-590, :912-940), and `Concepts/pm6-build/parts/29-js-settings-engine.part.html` (:60-86 alpha clamps). Values containing `calc()`, `color-mix()`, or `var()` chains are runtime-derived in concept; precompute per F3-431. Since 2026-10-08 the retro-dark and retro-light tables carry PMConcept7's retro values instead (DL-151; see the dated note after F3-426).

#### Root fallback contract (`:root`, 02-css-tokens.part.html:28-66)

Variants inherit these values wherever a per-variant table row says "not defined (inherits root)".

| Token | Root value |
|---|---|
| `--radius-xs` | `2px` |
| `--radius-sm` | `6px` |
| `--radius-md` | `10px` |
| `--radius-lg` | `16px` |
| `--radius-xl` | `22px` |
| `--radius-pill` | `999px` |
| `--border-width` | `2px` |
| `--border-radius` | `0px` |
| `--accent-primary` | `var(--accent-blue)` |
| `--accent-primary-rgb` | `0,71,171` |
| `--accent-soft` | `color-mix(in srgb, var(--accent-primary) 12%, transparent)` (runtime-derived in concept; precompute per F3-431) |
| `--accent-glow` | `color-mix(in srgb, var(--accent-primary) 25%, transparent)` (runtime-derived in concept; precompute per F3-431) |
| `--elev-1` | `0 1px 2px rgba(0,0,0,.12)` |
| `--elev-2` | `0 4px 14px rgba(0,0,0,.16)` |
| `--elev-3` | `0 12px 36px rgba(0,0,0,.22)` |
| `--elev-hover` | `0 10px 30px var(--accent-glow)` (runtime-derived in concept; precompute per F3-431) |
| `--motion-fast` | `120ms` |
| `--motion-med` | `240ms` |
| `--motion-slow` | `420ms` |
| `--ease-out` | `cubic-bezier(.22,1,.36,1)` |
| `--ease-spring` | `cubic-bezier(.34,1.56,.64,1)` |
| `--ease-smooth` | `cubic-bezier(.4,0,.2,1)` |
| `--ease-snap` | `cubic-bezier(.2,0,0,1)` |
| `--ease-default` | `var(--ease-smooth)` |
| `--sheen-dur` | `.6s` |
| `--display-font` | `'IBM Plex Mono', monospace` |
| `--body-font` | `'IBM Plex Mono', monospace` |
| `--mono-font` | `'JetBrains Mono', ui-monospace, 'SF Mono', 'Cascadia Mono', Menlo, Consolas, monospace` (JetBrains Mono embedded; DL-161 amended 2026-10-09) |
| `--base-font-size` | `14px` |
| `--line-height` | `1.4` |
| `--letter-spacing` | `normal` |
| `--grid-gap` | `24px` |

#### retro-dark (02-css-tokens.part.html:140-187)

Source since 2026-10-08 (DL-151): PMConcept7's retro-dark, `Concepts/PMConcept7.html`, its "PM7 T22 Atlas" block over its earlier retro-dark block; the line range in the heading is the former PMConcept6 source.

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#10120e` |
| Surfaces | `--surface` | `#171a14` |
| Surfaces | `--surface-elevated` | `#1e2219` |
| Surfaces | `--surface-alt` | not defined (friendly-only token; no root definition) |
| Text | `--text-primary` | `#dfe6cf` |
| Text | `--text-secondary` | `#a8b394` |
| Text | `--text-muted` | `#7c866b` |
| Borders | `--border` | `#4a533a` |
| Borders | `--border-light` | `#333a28` |
| Accents | `--accent-blue` | `#9db4d0` |
| Accents | `--accent-magenta` | `#d8b93c` |
| Accents | `--accent-lime` | `#86c46a` |
| Accents | `--accent-orange` | `#e9853f` |
| Accents | `--accent-warning` | `#d8b93c` |
| Accents | `--accent-error` | `#e2694f` |
| Accents | `--accent-primary` | `#b8d066` (its own lime-yellow; not `--accent-lime`) |
| Accents | `--accent-primary-rgb` | `184,208,102` |
| Accents | `--accent-soft` | `rgba(184,208,102,.13)` (PMConcept7 writes `color-mix(in srgb,#b8d066 13%,transparent)`; precomputed) |
| Accents | `--accent-glow` | `rgba(184,208,102,.24)` (PMConcept7 writes `color-mix(in srgb,#b8d066 24%,transparent)`; precomputed) |
| Graph | `--graph-pending` | `#78806a` |
| Graph | `--graph-running` | `#e9853f` |
| Graph | `--graph-passed` | `#86c46a` |
| Graph | `--graph-failed` | `#e2694f` |
| Graph | `--graph-planning` | `#9db4d0` |
| Graph | `--graph-gating` | `#d8b93c` |
| Elevation | `--shadow` | `3px 3px 0 rgba(107,118,84,.55)` |
| Elevation | Hard offset shadow | `3px 3px 0 rgba(107,118,84,.55)` |
| Elevation | `--elev-1` | `2px 2px 0 rgba(74,83,58,.68)` |
| Elevation | `--elev-2` | `3px 3px 0 rgba(107,118,84,.56)` |
| Elevation | `--elev-3` | `5px 5px 0 rgba(107,118,84,.5)` |
| Elevation | `--elev-hover` | `4px 4px 0 var(--accent-glow)` (runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `0px` |
| Geometry | `--border-width` | `2px` |
| Geometry | `--border-width-inner` | `1px` |
| Geometry | `--radius-xs` | `2px` |
| Geometry | `--radius-sm` | `0px` |
| Geometry | `--radius-md` | `0px` |
| Geometry | `--radius-lg` | `0px` |
| Geometry | `--radius-xl` | `0px` |
| Geometry | `--radius-pill` | `2px` |
| Geometry | `--grid-gap` | `24px` |
| Motion | `--ease-default` | `var(--ease-snap)` (resolves to `cubic-bezier(.2,0,0,1)`) |
| Motion | `--motion-med` | `140ms` |
| Motion | `--sheen-dur` | `.35s` |
| Typography | `--display-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--display-font-sm` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--body-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--mono-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--base-font-size` | `15px` |
| Typography | `--line-height` | `1.55` |
| Typography | `--letter-spacing` | not defined (inherits root: `normal`) |

#### retro-light (02-css-tokens.part.html:192-239)

Source since 2026-10-08 (DL-151): PMConcept7's retro-light, `Concepts/PMConcept7.html`, its retro-light block with its later `--accent-lime` and `--graph-passed` override, and the readable `--accent-warning` of decision card 3; the line range in the heading is the former PMConcept6 source.

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#F5F0E8` |
| Surfaces | `--surface` | `#F5F0E8` |
| Surfaces | `--surface-elevated` | `#FAF7F2` |
| Surfaces | `--surface-alt` | not defined (friendly-only token; no root definition) |
| Text | `--text-primary` | `#1A1A1A` |
| Text | `--text-secondary` | `#444444` |
| Text | `--text-muted` | `#524F49` |
| Borders | `--border` | `#4A463F` |
| Borders | `--border-light` | `#D8D1C7` |
| Accents | `--accent-blue` | `#0047AB` |
| Accents | `--accent-magenta` | `#FF1493` |
| Accents | `--accent-lime` | `#2F7A3D` |
| Accents | `--accent-orange` | `#FF7F27` |
| Accents | `--accent-warning` | `#A65800` (PMConcept7's `#F57C00` darkened to about 4.6:1 on the paper; decision card 3, DL-151) |
| Accents | `--accent-error` | `#D32F2F` |
| Accents | `--accent-primary` | `var(--accent-blue)` (resolves to `#0047AB`) |
| Accents | `--accent-primary-rgb` | `0,71,171` |
| Graph | `--graph-pending` | `#ADB5BD` |
| Graph | `--graph-running` | `#FFB74D` |
| Graph | `--graph-passed` | `#2F7A3D` |
| Graph | `--graph-failed` | `#EF5350` |
| Graph | `--graph-planning` | `#42A5F5` |
| Graph | `--graph-gating` | `#AB47BC` |
| Elevation | `--shadow` | `3px 3px 0 rgba(26,26,26,.30)` |
| Elevation | Hard offset shadow | `3px 3px 0 rgba(26,26,26,.30)` |
| Elevation | `--elev-1` | `2px 2px 0 rgba(26,26,26,.22)` |
| Elevation | `--elev-2` | `3px 3px 0 rgba(26,26,26,.30)` |
| Elevation | `--elev-3` | `5px 5px 0 rgba(26,26,26,.30)` |
| Elevation | `--elev-hover` | `4px 4px 0 var(--accent-glow)` (runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `0px` |
| Geometry | `--border-width` | `2px` |
| Geometry | `--border-width-inner` | `1px` |
| Geometry | `--radius-xs` | `2px` |
| Geometry | `--radius-sm` | `0px` |
| Geometry | `--radius-md` | `0px` |
| Geometry | `--radius-lg` | `0px` |
| Geometry | `--radius-xl` | `0px` |
| Geometry | `--radius-pill` | `2px` |
| Geometry | `--grid-gap` | `24px` |
| Motion | `--ease-default` | `var(--ease-snap)` (resolves to `cubic-bezier(.2,0,0,1)`) |
| Motion | `--motion-med` | `140ms` |
| Motion | `--sheen-dur` | `.35s` |
| Typography | `--display-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--display-font-sm` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--body-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--mono-font` | `'IBM Plex Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace` |
| Typography | `--base-font-size` | `15px` |
| Typography | `--line-height` | `1.55` |
| Typography | `--letter-spacing` | not defined (inherits root: `normal`) |

#### basic-light (02-css-tokens.part.html:244-286)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#EAECEF` |
| Surfaces | `--surface` | `#EAECEF` |
| Surfaces | `--surface-elevated` | `#FFFFFF` |
| Surfaces | `--surface-alt` | not defined (friendly-only token; no root definition) |
| Text | `--text-primary` | `#1A1A1A` |
| Text | `--text-secondary` | `#3B3B3B` |
| Text | `--text-muted` | `#5C6470` |
| Borders | `--border` | `#C4C4C4` |
| Borders | `--border-light` | `#E0E0E0` |
| Accents | `--accent-blue` | `#0056B3` |
| Accents | `--accent-magenta` | `#D32F2F` |
| Accents | `--accent-lime` | `#0B8043` |
| Accents | `--accent-orange` | `#E65100` |
| Accents | `--accent-warning` | `#E65100` |
| Accents | `--accent-error` | `#C62828` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#0056B3` in this variant) |
| Accents | `--accent-primary-rgb` | `0,86,179` |
| Graph | `--graph-pending` | `#ADB5BD` |
| Graph | `--graph-running` | `#FF9800` |
| Graph | `--graph-passed` | `#0B6B38` |
| Graph | `--graph-failed` | `#F44336` |
| Graph | `--graph-planning` | `#2196F3` |
| Graph | `--graph-gating` | `#9C27B0` |
| Elevation | `--shadow` | `none` |
| Elevation | `--elev-1` | `0 1px 2px rgba(0,0,0,.08)` |
| Elevation | `--elev-2` | `0 2px 8px rgba(0,0,0,.10)` |
| Elevation | `--elev-3` | `0 6px 20px rgba(0,0,0,.14)` |
| Elevation | `--elev-hover` | `0 6px 18px var(--accent-glow)` (runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `4px` |
| Geometry | `--border-width` | `1px` |
| Geometry | `--radius-xs` | `2px` |
| Geometry | `--radius-sm` | `4px` |
| Geometry | `--radius-md` | `6px` |
| Geometry | `--radius-lg` | `8px` |
| Geometry | `--radius-xl` | `10px` |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `24px` |
| Motion | `--ease-default` | `var(--ease-smooth)` (resolves to `cubic-bezier(.4,0,.2,1)`) |
| Motion | `--motion-med` | `200ms` |
| Motion | `--sheen-dur` | not defined (inherits root: `.6s`) |
| Typography | `--display-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--body-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--base-font-size` | `15px` |
| Typography | `--line-height` | `1.6` |
| Typography | `--letter-spacing` | `0.02em` |

#### basic-dark (02-css-tokens.part.html:291-333)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#121212` |
| Surfaces | `--surface` | `#1E1E1E` |
| Surfaces | `--surface-elevated` | `#2D2D2D` |
| Surfaces | `--surface-alt` | not defined (friendly-only token; no root definition) |
| Text | `--text-primary` | `#E8E8E8` |
| Text | `--text-secondary` | `#A0A0A0` |
| Text | `--text-muted` | `#6B7280` |
| Borders | `--border` | `#424242` |
| Borders | `--border-light` | `#333333` |
| Accents | `--accent-blue` | `#64B5F6` |
| Accents | `--accent-magenta` | `#FF69B4` |
| Accents | `--accent-lime` | `#3DD68C` |
| Accents | `--accent-orange` | `#FFA347` |
| Accents | `--accent-warning` | `#FFB74D` |
| Accents | `--accent-error` | `#EF5350` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#64B5F6` in this variant) |
| Accents | `--accent-primary-rgb` | `100,181,246` |
| Graph | `--graph-pending` | `#6C757D` |
| Graph | `--graph-running` | `#FF9800` |
| Graph | `--graph-passed` | `#3DD68C` |
| Graph | `--graph-failed` | `#F44336` |
| Graph | `--graph-planning` | `#2196F3` |
| Graph | `--graph-gating` | `#9C27B0` |
| Elevation | `--shadow` | `none` |
| Elevation | `--elev-1` | `0 1px 2px rgba(0,0,0,.20)` |
| Elevation | `--elev-2` | `0 2px 8px rgba(0,0,0,.24)` |
| Elevation | `--elev-3` | `0 6px 20px rgba(0,0,0,.30)` |
| Elevation | `--elev-hover` | `0 6px 18px var(--accent-glow)` (runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `4px` |
| Geometry | `--border-width` | `1px` |
| Geometry | `--radius-xs` | `2px` |
| Geometry | `--radius-sm` | `4px` |
| Geometry | `--radius-md` | `6px` |
| Geometry | `--radius-lg` | `8px` |
| Geometry | `--radius-xl` | `10px` |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `24px` |
| Motion | `--ease-default` | `var(--ease-smooth)` (resolves to `cubic-bezier(.4,0,.2,1)`) |
| Motion | `--motion-med` | `200ms` |
| Motion | `--sheen-dur` | not defined (inherits root: `.6s`) |
| Typography | `--display-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--body-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--base-font-size` | `15px` |
| Typography | `--line-height` | `1.6` |
| Typography | `--letter-spacing` | `0.02em` |

#### glass-dark (02-css-tokens.part.html:342-383)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#241B36` |
| Surfaces | `--surface` | `rgba(var(--glass-tint-rgb), var(--glass-alpha))` (runtime-derived in concept; precompute per F3-431) |
| Surfaces | `--surface-elevated` | `rgba(58,44,88, calc(var(--glass-alpha) + .08))` (runtime-derived in concept; precompute per F3-431) |
| Surfaces | `--surface-alt` | not defined at theme scope (glass sets `--surface-alt: transparent` locally on `.left-panel`; no root definition) |
| Text | `--text-primary` | `#EDE7F8` |
| Text | `--text-secondary` | `#CFC5E6` |
| Text | `--text-muted` | `rgba(237,231,248,.55)` |
| Borders | `--border` | `rgba(255,255,255,.14)` |
| Borders | `--border-light` | `rgba(255,255,255,.08)` |
| Accents | `--accent-blue` | `#B79CFF` |
| Accents | `--accent-magenta` | `#E58BC8` |
| Accents | `--accent-lime` | `#8FD9A5` |
| Accents | `--accent-orange` | `#F3B266` |
| Accents | `--accent-warning` | `#F6C888` |
| Accents | `--accent-error` | `#F0879B` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#B79CFF` in this variant) |
| Accents | `--accent-primary-rgb` | `183,156,255` |
| Graph | `--graph-pending` | `rgba(207,197,230,.55)` |
| Graph | `--graph-running` | `#F3B266` |
| Graph | `--graph-passed` | `#8FD9A5` |
| Graph | `--graph-failed` | `#F0879B` |
| Graph | `--graph-planning` | `#93A2F2` |
| Graph | `--graph-gating` | `#E58BC8` |
| Elevation | `--shadow` | `0 8px 24px rgba(10,5,25,.45)` |
| Elevation | `--elev-1` | `0 2px 8px rgba(10,5,25,.35)` |
| Elevation | `--elev-2` | `0 8px 24px rgba(10,5,25,.45)` |
| Elevation | `--elev-3` | `0 16px 44px rgba(10,5,25,.55)` |
| Elevation | `--elev-hover` | not defined (inherits root: `0 10px 30px var(--accent-glow)`; runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `14px` |
| Geometry | `--border-width` | `0px` |
| Geometry | `--radius-xs` | not defined (inherits root: `2px`) |
| Geometry | `--radius-sm` | not defined (inherits root: `6px`) |
| Geometry | `--radius-md` | not defined (inherits root: `10px`) |
| Geometry | `--radius-lg` | not defined (inherits root: `16px`) |
| Geometry | `--radius-xl` | not defined (inherits root: `22px`) |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `24px` |
| Motion | `--ease-default` | `var(--ease-out)` (resolves to `cubic-bezier(.22,1,.36,1)`) |
| Motion | `--motion-med` | `320ms` |
| Motion | `--sheen-dur` | `.7s` |
| Typography | `--display-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--body-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--base-font-size` | `14px` |
| Typography | `--line-height` | `1.5` |
| Typography | `--letter-spacing` | `0.01em` |

#### glass-light (02-css-tokens.part.html:385-426)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#E4CDE4` |
| Surfaces | `--surface` | `rgba(var(--glass-tint-rgb), var(--glass-alpha))` (runtime-derived in concept; precompute per F3-431) |
| Surfaces | `--surface-elevated` | `rgba(var(--glass-tint-rgb), calc(var(--glass-alpha) + .18))` (runtime-derived in concept; precompute per F3-431) |
| Surfaces | `--surface-alt` | not defined at theme scope (glass sets `--surface-alt: transparent` locally on `.left-panel`; no root definition) |
| Text | `--text-primary` | `#453A5C` |
| Text | `--text-secondary` | `rgba(69,58,92,.75)` |
| Text | `--text-muted` | `rgba(69,58,92,.55)` |
| Borders | `--border` | `rgba(69,58,92,.16)` |
| Borders | `--border-light` | `rgba(69,58,92,.09)` |
| Accents | `--accent-blue` | `#8B6ED9` |
| Accents | `--accent-magenta` | `#C167B4` |
| Accents | `--accent-lime` | `#3E7D4E` |
| Accents | `--accent-orange` | `#B26A2A` |
| Accents | `--accent-warning` | `#8F6410` |
| Accents | `--accent-error` | `#C0566B` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#8B6ED9` in this variant) |
| Accents | `--accent-primary-rgb` | `139,110,217` |
| Graph | `--graph-pending` | `rgba(69,58,92,.40)` |
| Graph | `--graph-running` | `#B26A2A` |
| Graph | `--graph-passed` | `#3E7D4E` |
| Graph | `--graph-failed` | `#C0566B` |
| Graph | `--graph-planning` | `#7E8BE0` |
| Graph | `--graph-gating` | `#C167B4` |
| Elevation | `--shadow` | `0 8px 24px rgba(93,63,133,.16)` |
| Elevation | `--elev-1` | `0 2px 8px rgba(93,63,133,.10)` |
| Elevation | `--elev-2` | `0 8px 24px rgba(93,63,133,.16)` |
| Elevation | `--elev-3` | `0 16px 44px rgba(93,63,133,.22)` |
| Elevation | `--elev-hover` | not defined (inherits root: `0 10px 30px var(--accent-glow)`; runtime-derived in concept; precompute per F3-431) |
| Geometry | `--border-radius` | `14px` |
| Geometry | `--border-width` | `0px` |
| Geometry | `--radius-xs` | not defined (inherits root: `2px`) |
| Geometry | `--radius-sm` | not defined (inherits root: `6px`) |
| Geometry | `--radius-md` | not defined (inherits root: `10px`) |
| Geometry | `--radius-lg` | not defined (inherits root: `16px`) |
| Geometry | `--radius-xl` | not defined (inherits root: `22px`) |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `20px` |
| Motion | `--ease-default` | `var(--ease-out)` (resolves to `cubic-bezier(.22,1,.36,1)`) |
| Motion | `--motion-med` | `320ms` |
| Motion | `--sheen-dur` | `.7s` |
| Typography | `--display-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--body-font` | `'Inter', system-ui, sans-serif` |
| Typography | `--base-font-size` | `14px` |
| Typography | `--line-height` | `1.5` |
| Typography | `--letter-spacing` | `0.01em` |

#### friendly-dark (historical source label `default` is superseded by the Basic Dark factory contract; 02-css-tokens.part.html:436-493)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#211E26` |
| Surfaces | `--surface` | `#2A2731` |
| Surfaces | `--surface-elevated` | `#322E3A` |
| Surfaces | `--surface-alt` | `#262330` |
| Text | `--text-primary` | `#F0EDF4` |
| Text | `--text-secondary` | `#B4AEBE` |
| Text | `--text-muted` | `#8A8494` |
| Borders | `--border` | `rgba(240,237,244,.10)` |
| Borders | `--border-light` | `rgba(240,237,244,.06)` |
| Accents | `--accent-blue` | `#6FC6E8` |
| Accents | `--accent-magenta` | `#C3B1E4` |
| Accents | `--accent-lime` | `#6FDABC` |
| Accents | `--accent-orange` | `#FFAD93` |
| Accents | `--accent-warning` | `#FFD97F` |
| Accents | `--accent-error` | `#FF8A73` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#6FC6E8` in this variant) |
| Accents | `--accent-primary-rgb` | `111,198,232` |
| Graph | `--graph-pending` | `#8A8494` |
| Graph | `--graph-running` | `#FFAD93` |
| Graph | `--graph-passed` | `#6FDABC` |
| Graph | `--graph-failed` | `#FF8A73` |
| Graph | `--graph-planning` | `#6FC6E8` |
| Graph | `--graph-gating` | `#C3B1E4` |
| Elevation | `--shadow` | `0 2px 6px rgba(0,0,0,.30), 0 10px 24px rgba(0,0,0,.22)` |
| Elevation | `--elev-1` | `0 1px 3px rgba(0,0,0,.26)` |
| Elevation | `--elev-2` | `0 2px 6px rgba(0,0,0,.30), 0 10px 24px rgba(0,0,0,.22)` |
| Elevation | `--elev-3` | `0 14px 40px rgba(0,0,0,.34)` |
| Elevation | `--elev-hover` | `0 12px 30px rgba(111,198,232,.20)` |
| Geometry | `--border-radius` | `14px` |
| Geometry | `--border-width` | `1px` |
| Geometry | `--radius-xs` | not defined (inherits root: `2px`) |
| Geometry | `--radius-sm` | not defined (inherits root: `6px`) |
| Geometry | `--radius-md` | `14px` |
| Geometry | `--radius-lg` | `20px` |
| Geometry | `--radius-xl` | not defined (inherits root: `22px`) |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `20px` |
| Motion | `--ease-default` | `var(--ease-spring)` (resolves to `cubic-bezier(.34,1.56,.64,1)`) |
| Motion | `--motion-med` | `260ms` |
| Motion | `--sheen-dur` | `.55s` |
| Typography | `--display-font` | `'Poppins', 'Nunito', system-ui, sans-serif` |
| Typography | `--body-font` | `'Poppins', 'Nunito', system-ui, sans-serif` |
| Typography | `--base-font-size` | `14.5px` |
| Typography | `--line-height` | `1.55` |
| Typography | `--letter-spacing` | `normal` |

#### friendly-light (02-css-tokens.part.html:495-552)

| Group | Token | Value |
|---|---|---|
| Surfaces | `--background` | `#FBF7F3` |
| Surfaces | `--surface` | `#FFFFFF` |
| Surfaces | `--surface-elevated` | `#FFFFFF` |
| Surfaces | `--surface-alt` | `#F5EFEA` |
| Text | `--text-primary` | `#4A4550` |
| Text | `--text-secondary` | `#6B6473` |
| Text | `--text-muted` | `#9A93A0` |
| Borders | `--border` | `#E4DCEA` |
| Borders | `--border-light` | `#EFEAF3` |
| Accents | `--accent-blue` | `#3F9CC7` |
| Accents | `--accent-magenta` | `#9678C9` |
| Accents | `--accent-lime` | `#2FA183` |
| Accents | `--accent-orange` | `#F07A55` |
| Accents | `--accent-warning` | `#D9A62A` |
| Accents | `--accent-error` | `#E8654C` |
| Accents | `--accent-primary` | not defined (inherits root: `var(--accent-blue)`; resolves to `#3F9CC7` in this variant) |
| Accents | `--accent-primary-rgb` | `63,156,199` |
| Graph | `--graph-pending` | `#9A93A0` |
| Graph | `--graph-running` | `#F07A55` |
| Graph | `--graph-passed` | `#2FA183` |
| Graph | `--graph-failed` | `#E8654C` |
| Graph | `--graph-planning` | `#3F9CC7` |
| Graph | `--graph-gating` | `#9678C9` |
| Elevation | `--shadow` | `0 4px 16px rgba(122,109,140,.12)` |
| Elevation | `--elev-1` | `0 2px 8px rgba(122,109,140,.10)` |
| Elevation | `--elev-2` | `0 4px 16px rgba(122,109,140,.12)` |
| Elevation | `--elev-3` | `0 14px 40px rgba(122,109,140,.20)` |
| Elevation | `--elev-hover` | `0 10px 26px rgba(90,185,224,.25)` |
| Geometry | `--border-radius` | `14px` |
| Geometry | `--border-width` | `1px` |
| Geometry | `--radius-xs` | not defined (inherits root: `2px`) |
| Geometry | `--radius-sm` | not defined (inherits root: `6px`) |
| Geometry | `--radius-md` | `14px` |
| Geometry | `--radius-lg` | `20px` |
| Geometry | `--radius-xl` | not defined (inherits root: `22px`) |
| Geometry | `--radius-pill` | not defined (inherits root: `999px`) |
| Geometry | `--grid-gap` | `20px` |
| Motion | `--ease-default` | `var(--ease-spring)` (resolves to `cubic-bezier(.34,1.56,.64,1)`) |
| Motion | `--motion-med` | `260ms` |
| Motion | `--sheen-dur` | `.55s` |
| Typography | `--display-font` | `'Poppins', 'Nunito', system-ui, sans-serif` |
| Typography | `--body-font` | `'Poppins', 'Nunito', system-ui, sans-serif` |
| Typography | `--base-font-size` | `14.5px` |
| Typography | `--line-height` | `1.55` |
| Typography | `--letter-spacing` | `normal` |

#### Diff-tint variables per variant (04-css-glass-b.part.html:138-192)

The concept shows seven diff-tint custom properties per variant for six variants. Friendly variants define none; Friendly editors use the Basic Dark fallback values.

| Token | retro-dark | retro-light | basic-light | basic-dark | glass-dark | glass-light | friendly-dark | friendly-light |
|---|---|---|---|---|---|---|---|---|
| `--diff-added-bg` | `rgba(0,255,65,0.06)` | `rgba(0,200,50,0.08)` | `rgba(11,128,67,0.06)` | `rgba(61,214,140,0.07)` | `rgba(143,217,165,0.08)` | `rgba(62,125,78,0.06)` | not defined (consumer fallback `rgba(61,214,140,0.07)`) | not defined (consumer fallback `rgba(61,214,140,0.07)`) |
| `--diff-modified-bg` | `rgba(0,71,171,0.10)` | `rgba(0,71,171,0.06)` | `rgba(0,86,179,0.05)` | `rgba(100,181,246,0.07)` | `rgba(147,162,242,0.08)` | `rgba(126,139,224,0.08)` | not defined (consumer fallback `rgba(100,181,246,0.07)`) | not defined (consumer fallback `rgba(100,181,246,0.07)`) |
| `--diff-deleted-bg` | `rgba(255,20,147,0.06)` | `rgba(255,20,147,0.06)` | `rgba(211,47,47,0.05)` | `rgba(255,105,180,0.06)` | `rgba(229,139,200,0.06)` | `rgba(193,103,180,0.06)` | not defined (consumer fallback `rgba(255,105,180,0.06)`) | not defined (consumer fallback `rgba(255,105,180,0.06)`) |
| `--diff-conflict-bg` | `rgba(255,127,39,0.08)` | `rgba(255,127,39,0.07)` | `rgba(230,81,0,0.06)` | `rgba(255,163,71,0.08)` | `rgba(243,178,102,0.08)` | `rgba(178,106,42,0.06)` | not defined (consumer fallback `rgba(255,163,71,0.08)`) | not defined (consumer fallback `rgba(255,163,71,0.08)`) |
| `--diff-added-flash-bg` | `rgba(0,255,65,0.18)` | `rgba(0,200,50,0.2)` | `rgba(11,128,67,0.16)` | `rgba(61,214,140,0.18)` | `rgba(143,217,165,0.22)` | `rgba(62,125,78,0.16)` | not defined (consumer fallback `rgba(61,214,140,0.18)`) | not defined (consumer fallback `rgba(61,214,140,0.18)`) |
| `--diff-modified-flash-bg` | `rgba(0,71,171,0.22)` | `rgba(0,71,171,0.16)` | `rgba(0,86,179,0.14)` | `rgba(100,181,246,0.18)` | `rgba(147,162,242,0.22)` | `rgba(126,139,224,0.18)` | not defined (consumer fallback `rgba(100,181,246,0.18)`) | not defined (consumer fallback `rgba(100,181,246,0.18)`) |
| `--diff-conflict-flash-bg` | `rgba(255,127,39,0.2)` | `rgba(255,127,39,0.18)` | `rgba(230,81,0,0.16)` | `rgba(255,163,71,0.2)` | `rgba(243,178,102,0.22)` | `rgba(178,106,42,0.16)` | not defined (consumer fallback `rgba(255,163,71,0.2)`) | not defined (consumer fallback `rgba(255,163,71,0.2)`) |

Companion editor treatments carried in the same span (04-css-glass-b.part.html:144-196), for completeness of the :138-196 extraction:

This is a concept selector/declaration inventory. The shared appearance owner retains the matching minimap,
change-mark, viewport-indicator and current-line design values; the selector and CSS declaration spellings are
source lineage only. F3-505/F3-631/F3-639/F3-647 govern current tab and editor presentation.

| Family scope | Source selector (lineage only) | Design value / source declaration |
|---|---|---|
| glass-dark | `.editor-minimap` | `background: rgba(16,10,32,0.5); border-left: 1px solid rgba(255,255,255,0.04);` |
| glass-dark | `.minimap-heat-strip` | `box-shadow: none;` |
| glass-dark | `.minimap-viewport` | `background: rgba(183,156,255,0.06); border-color: rgba(183,156,255,0.15);` |
| glass-dark | `.cursor-line-highlight` | `background: rgba(183,156,255,0.04);` |
| glass-light | `.editor-minimap` | `background: rgba(255,255,255,0.6); border-left: 1px solid rgba(69,58,92,0.08);` |
| glass-light | `.minimap-heat-strip` | `opacity: 0.7;` |
| glass-light | `.minimap-viewport` | `background: rgba(139,110,217,0.08); border-color: rgba(139,110,217,0.18);` |
| retro (both) | `.editor-minimap` | `background: var(--surface); border-left: 2px solid var(--border-light);` |
| retro (both) | `.minimap-viewport` | `border: 1px solid var(--accent-lime); background: rgba(0,255,65,0.04); border-radius: 0;` |
| retro (both) | `.minimap-heat-strip` | `border-radius: 0; width: 4px;` |
| retro (both) | `.editor-tabs .tab.active::after` | `background: var(--accent-lime);` |
| basic (both) | `.editor-minimap` | `background: var(--surface-elevated);` |
| basic (both) | `.minimap-viewport` | `background: rgba(100,181,246,0.06); border-color: rgba(100,181,246,0.15);` |
| basic (both) | `.minimap-heat-strip` | `border-radius: 2px;` |

#### Glass composition constants (03-css-glass-a.part.html:19-49; 04-css-glass-b.part.html:11-56; 29-js-settings-engine.part.html:60-63, 80-86)

Lineage (amended 2026-10-17, DL-228): this table records the 2026-07 PM6 parts. F3-652 owns the current Glass material and SSYS-010 the transparency, so its alpha default, clamp and violet identity tokens are not current requirements.

| Constant | glass-dark | glass-light |
|---|---|---|
| `--glass-tint-rgb` | `46, 34, 72` | `246, 240, 255` |
| `--glass-alpha` default | `.60` | `.55` |
| Alpha clamp (settings engine `alphaBounds()`) | lo `0.35`, hi `0.85` | lo `0.45`, hi `0.88` |
| Alpha parse fallback when persisted value is not a number | `0.55` | `0.55` |
| `--glass-edge` | `rgba(255, 255, 255, .40)` | `rgba(255, 255, 255, .95)` |
| `--glass-hairline` | `rgba(255, 255, 255, .16)` | `rgba(255, 255, 255, .55)` |
| `--pm6-glass-a-rgb` | `183, 156, 255` (violet identity) | `139, 110, 217` (violet identity) |
| `--pm6-glass-b-rgb` | `229, 139, 200` (dusk-pink identity) | `193, 103, 180` (orchid identity) |
| `--pm6-glass-sat` | `1.6` | `1.6` |
| `--pm6-glass-floor` | `rgba(255, 255, 255, .10)` | `rgba(255, 255, 255, .45)` |
| `--pm6-glass-drop` | `0 12px 30px rgba(10, 5, 25, .45)` | `0 10px 28px rgba(93, 63, 133, .18)` |
| `--pm6-glass-pane-edge` | `rgba(255, 255, 255, .28)` | `rgba(255, 255, 255, .75)` |
| `--pm6-glass-pane-k1` | `.73` | `.62` |
| `--pm6-glass-pane-k2` | `.57` | `.36` |
| `--pm6-glass-pane-k3` | `.67` | `.47` |
| `--pm6-glass-pane-shadow` | `rgba(10, 5, 25, .60)` | `rgba(93, 63, 133, .35)` |
| `--pm6-glass-pane-shadow2` | `rgba(10, 5, 25, .40)` | `rgba(93, 63, 133, .22)` |
| `--pm6-glass-pane-sheen` | `rgba(255, 255, 255, .16)` | `rgba(255, 255, 255, .50)` |
| `--pm6-glass-pane-sheen2` | `rgba(255, 255, 255, .08)` | `rgba(255, 255, 255, .25)` |
| `--pm6-glass-inset` (sky ring around the pane; family-scoped) | `5px` | `5px` |
| `--pm6-glass-step-1` | `rgba(255, 255, 255, calc(var(--glass-alpha) * .10))` (runtime-derived in concept; precompute per F3-431) | `rgba(255, 255, 255, calc(var(--glass-alpha) * .25))` (runtime-derived in concept; precompute per F3-431) |
| `--pm6-glass-step-2` | `rgba(255, 255, 255, calc(var(--glass-alpha) * .16))` (runtime-derived in concept; precompute per F3-431) | `rgba(255, 255, 255, calc(var(--glass-alpha) * .55))` (runtime-derived in concept; precompute per F3-431) |
| `--pm6-glass-step-3` | `rgba(255, 255, 255, calc(var(--glass-alpha) * .28))` (runtime-derived in concept; precompute per F3-431) | `rgba(255, 255, 255, calc(var(--glass-alpha) * 1.1))` (runtime-derived in concept; precompute per F3-431) |
| `--pm6-glass-plate` | `rgba(16, 10, 32, calc(.35 + var(--glass-alpha) * .78))` (runtime-derived in concept; precompute per F3-431) | `rgba(255, 255, 255, calc(.42 + var(--glass-alpha) * .87))` (runtime-derived in concept; precompute per F3-431) |
| Pane fill gradient | `linear-gradient(165deg, rgba(var(--glass-tint-rgb), calc(var(--glass-alpha) * var(--pm6-glass-pane-k1))), rgba(var(--glass-tint-rgb), calc(var(--glass-alpha) * var(--pm6-glass-pane-k2))) 40%, rgba(var(--glass-tint-rgb), calc(var(--glass-alpha) * var(--pm6-glass-pane-k3))))` (runtime-derived in concept; precompute per F3-431) | same formula with the glass-light tint, alpha, and k-factors (runtime-derived in concept; precompute per F3-431) |
| In-viewport backdrop blur (app shell and floating chat) | `blur(34px) saturate(160%)` | `blur(34px) saturate(160%)` |

#### Backdrop-filter budget (F3-431 enumeration)

Concept selectors and filter syntax in this inventory are source lineage for F3-431's renderer remediation,
not required product markup or paint APIs. The stated surface/material values and native popup capability
boundary remain with F3-431/F3-582 and the later F3-652 Glass owner.

| Scope | Surface / concept selector (lineage only) | Material value / source filter | Source or product owner |
|---|---|---|---|
| Glass themes | `.app-shell` | `blur(34px) saturate(160%)` | 03-css-glass-a.part.html:71-72 |
| Glass themes | `.floating-chat` | `blur(34px) saturate(160%)` | 03-css-glass-a.part.html:148-149 |
| Friendly themes | `.title-bar` | `blur(14px)` | 10x-pm6-css-global.part.html:155-156 |
| Friendly themes | `.status-bar` | `blur(14px)` | 10x-pm6-css-global.part.html:164-165 |
| Friendly themes | `.bottom-panel` | `blur(14px)` | 10x-pm6-css-global.part.html:172-173 |
| Settings modal (all themes) | `.s4-bloom-backdrop` scrim | `blur(6px)` | 10-css-settings.part.html:585-586 |
| Settings modal (glass themes) | `.s4-panel`, `.s4-psm` slabs | `blur(34px) saturate(160%)` | 10-css-settings.part.html:933-934 |
| Setup popups (all themes, Skia GPU path only) | wand-module configuration sheets (F3-566) | backdrop blur drawn by the Skia renderer extensions (F3-582); not drawn on the Skia CPU raster, where the sheet is solid; the scrim is never blurred | DL-139 (no PMConcept6 source) |

#### Retired Glass background mode layer inventory (2026-10-15 source lineage; 02-css-tokens.part.html:554-733)

Mesh/Depth/Minimal, including the former mesh default below, are historical source lineage only. SSYS-054 and SP-333 own current shared Wallpaper and compatibility migration; this table supplies no active mode, default, parallax obligation or writer.

| Mode | Layers | Layer blur | Drift and parallax | Baked per F3-431 |
|---|---|---|---|---|
| `mesh` (default) | One cloudscape layer `.pm6-gbg-mesh-layer` (inset `-8%`): base sky gradient stack plus one billow `::before` layer | `blur(14px) saturate(1.15)` dark, `blur(14px) saturate(1.12)` light | One transform-only drift, `pm-sky-drift 140s ease-in-out infinite alternate` to `translate3d(-1.6%, 1.1%, 0) scale(1.05)` | One pre-blurred bitmap per variant |
| `depth` | Container carries the base sky plus blur; two parallax wrappers `.pm6-par-far` and `.pm6-par-near` (inset `-8%`); far wrapper `::before` billow layer; six cloud puffs `.pm6-gbg-shape` (three far, three near) | `blur(14px) saturate(1.15)` dark, `blur(14px) saturate(1.12)` light (on the container) | Far billow drift `pm-sky-drift 160s`; puff float `pm-float` with per-shape `--float-dur` of `100s`, `84s`, `72s` (far) and `68s`, `76s`, `64s` (near); pointer parallax `translate3d(calc(var(--par-x, 0) * 4px), calc(var(--par-y, 0) * 2px), 0)` far and `translate3d(calc(var(--par-x, 0) * 10px), calc(var(--par-y, 0) * 6px), 0)` near; all killed under reduced motion | Base sky, far billow layer, and near puff layer baked as separate pre-blurred bitmaps so `--par-x`/`--par-y` offsets still apply per layer |
| `minimal` | Base gradient sky only (`.pm6-gbg-minimal`), no billow layers | none (static gradients, no filter) | none (static) | One flat gradient bitmap per variant |

#### Friendly category palette and material values (F3-426/F3-430)

| Presentation role | friendly-dark | friendly-light |
|---|---|---|
| Mint category pastel | `#6FDABC` | `#5FD0B0` |
| Sky category pastel | `#6FC6E8` | `#5AB9E0` |
| Coral category pastel | `#FFAD93` | `#FF9E80` |
| Lavender category pastel | `#C3B1E4` | `#B39DDB` |
| Butter category pastel | `#FFD97F` | `#FFD166` |
| Category surface base | `#2A2731` | `#FFFFFF` |
| Category surface mix | `14%` | `11%` |
| Category border mix | `34%` | `30%` |
| Frosted chrome fill | `rgba(40,36,48,.60)` | `rgba(255,255,255,.65)` |
| Frosted chrome border | `rgba(255,255,255,.08)` | `rgba(255,255,255,.85)` |
| Field fill | `rgba(255,255,255,.06)` | `rgba(255,255,255,.70)` |
| Dot-grid ink | `rgba(190,180,210,.06)` | `rgba(122,109,140,.10)` |
| Mint corner glow | `rgba(95,208,176,.10)` | `rgba(95,208,176,.16)` |
| Lavender corner glow | `rgba(179,157,219,.12)` | `rgba(179,157,219,.18)` |
| Sky corner glow | `rgba(90,185,224,.09)` | `rgba(90,185,224,.14)` |

The Friendly ground has 1 px ink dots fading to transparent by 1.5 px, repeated on an 18px by 18px grid over three static pastel corner glows and the background. The dot-grid tile size `18px` remains F3-430's preserved token. Category surfaces and borders combine the category pastel with the surface base using the table's surface and border mix percentages. All resulting per-variant colors are precomputed through F3-431; the native theme owner chooses its implementation tokens.
