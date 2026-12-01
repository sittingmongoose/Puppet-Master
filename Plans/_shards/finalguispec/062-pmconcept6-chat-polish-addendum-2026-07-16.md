# Shard 062: PMConcept6 Chat Polish Addendum - 2026-07-16

Source: `Plans/FinalGUISpec.md`

Source lines: L30153-L30330

Source SHA256: `a89676ad456032b440985114db86a241d23047d55c3e849f8286c128937f62a4`

---

## PMConcept6 Chat Polish Addendum - 2026-07-16

This addendum promotes user-approved PMConcept6 chat polish behaviors into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### F3-422 - Chat Footer Pill And Jump-To-Latest Geometry

```yaml
plan_unit_id: F3-422
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The chat stream footer renders as a floating pill centered over the message stream inside
  the stream wrap: content-sized at max-content with a max-width of the stream minus side
  margins, single-row nowrap layout with tight padding. The stream is see-through around the
  pill: the message stream extends behind the pill, stream content may scroll beneath it, and
  no opaque band or full-width strip renders around the pill. The shared chat layout owner measures the footer stack and computes a bottom inset
  from footer height plus bottom offset plus 8px clearance, reserving bottom content space inside the
  scrollport (a content inset, not a scrollport shrink) so the newest row clears the pill when
  pinned, and position the jump-to-latest control above the pill at a higher z-order. The
  jump-to-latest control stays hidden until the stream is scrolled away from the bottom by
  more than a 24 pixel threshold. When the stream is pinned to the bottom, reserve changes
  re-scroll the stream so the last row stays above the pill. Stream children opt out of flex
  shrink so floating-footer reserve changes cannot crush embedded cards. Superseded lineage
  (2026-07-16 float repair, kept findable): the initial promotion reserved scrollport space
  under the stream, which rendered an opaque band around the pill.
  Amended 2026-10-09 (DL-184): the floating footer is no longer a pill: it is a content-sized rectangle with the look's
  inner radius, never a radius of half its height or more (F3-648); its centring, see-through stream, reserve and
  jump-to-latest rules stand.
gui_related: true
gui_classification_reason: This unit defines visible chat footer pill geometry and jump-to-latest placement.
split_recommended: false
depends_on: [F3-131, F3-189, F3-420, DL-184]
unblocks: []
acceptance_criteria:
- "The footer floats centered over the stream as a content-sized rectangle with the look's inner radius, sized to its content with no fixed side gutters, in both the docked panel and the floating window; the stream is visible around and beneath the footer, with no opaque band or full-width strip."
- "The bottom content inset tracks measured footer height through the shared chat layout owner (footer height plus bottom offset plus 8px clearance) inside the scrollport, and stream content may scroll beneath the footer."
- "The jump-to-latest control renders above the footer at a higher z-order, appears only when scrolled more than 24px away from the bottom, and returns the stream to the latest message."
- "Pinned-to-bottom reserve changes re-scroll so the newest content stays visible above the footer; stream children do not flex-shrink."
- "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
- "The footer has no capsule shape in any look (amended 2026-10-09, DL-184; F3-648)."
validation_surfaces:
- "scripts/pm-plan-migration.py"
- "scripts/pm-plan-index.py"
risk_class: finalgui_drift
reasoning_tier: standard
context_scope: finalgui_standardization
implementation_surfaces:
- "Plans/FinalGUISpec.md"
node_compile_hint:
  mode: chat_footer_pill_and_jump_to_latest_geometry
  create_worknodes: false
source_lineage:
- "DL-260/DL-280 source lineage only (no product CSS or exact-token obligation): --chat-footer-stack-height and --chat-footer-inset were concept measurement/paint bridges; F3-422 retains the footer reserve arithmetic and scroll behavior through the shared chat layout owner."
- "Plans/FinalGUISpec.md:13639"
- "Plans/assistant-chat-design.md:4086"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "max-content"
- "24"
- "8px"
negative_constraints:
- "The footer pill must not use fixed side gutters or full-width footer bars; it is content-sized and centered."
compatibility_only_notes:
- "Slint portability: the pill and jump control are anchored overlay surfaces expressed as layout constraints rather than measure-then-write style passes; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-184): the footer's pill shape is retired (F3-648)."
owner_boundary_notes:
- "Plans/assistant-chat-design.md owns footer content semantics (ACD-435); this unit records geometry and scroll-reserve behavior only."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-423 - Composer Layout, Selector Row Layout, And Floating Chat Width Floor

```yaml
plan_unit_id: F3-423
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The chat composer lays out with attach plus the ELI5, YOLO, and CREW toggles on the left
  rail, and the rewind FAB followed by icon-only send and stop controls (inline SVG glyphs)
  on the right with an extra gap between rewind and send. The header selector row renders
  Persona, Model, and Mode as equal-shrink slots whose labels ellipsize when narrow. The desktop app’s popped-out chat window enforces a minimum and default width floor of 380px so the selector row is not clipped on first open. The docked Assistant Chat side panel and the popped-out window render both layouts from the unified chat component’s shared template (F3-420/F3-637).
  Amended 2026-10-09 (DL-180): the chat no longer floats inside the window or the page. This 380px floor now holds only
  for the chat's popped-out window in the desktop app (F3-504, F3-637), which the user sizes and places above it; the
  chat column's own width is F3-637's.
gui_related: true
gui_classification_reason: This unit defines visible composer, selector row, and floating chat width layout.
split_recommended: false
depends_on: [F3-135, F3-131, F3-253, F3-420, ACD-437, DL-180]
unblocks: []
acceptance_criteria:
- "Composer left rail renders attach plus ELI5, YOLO, and CREW toggles; the right side renders the rewind FAB with an extra gap before icon-only inline-SVG send and stop controls."
- "The selector row renders Persona, Model, and Mode as equal-shrink slots with label ellipsis when narrow, in both mounts."
- "The desktop app's popped-out chat window is never narrower than 380px and the selector row is not clipped on first open; the expression max(380px, min(var(--floating-chat-w), 40vw)) is lineage of the retired in-page float (amended 2026-10-09, DL-180)."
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
  mode: composer_selector_row_and_floating_width_floor
  create_worknodes: false
source_lineage:
- "DL-260 source lineage only (no product API or implementation obligation): #chatPanel and #floatingChat were browser concept mount selectors; max(380px, min(var(--floating-chat-w), 40vw)) was its retired in-page width expression. Native presentation retains the 380px desktop-window floor and the shared chat component."
- "Plans/FinalGUISpec.md:10800"
- "Plans/FinalGUISpec.md:10582"
- "Plans/assistant-chat-design.md:186"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "380px"
- "ELI5"
- "YOLO"
- "CREW"
negative_constraints:
- "Send and stop controls are icon-only inline SVG glyphs; no emoji glyphs and no text-labeled send button."
compatibility_only_notes:
- "Slint portability: the width floor maps to a min-width constraint on the floating window; toggles and FABs are opaque precomputed surfaces with no arbitrary-content backdrop blur, no SVG filters, and precomputed color math."
stale_retired_dispositions:
- "Amended 2026-10-09 (DL-180): the floating chat floor no longer applies to the chat in the window; F3-637 owns the column's width."
- "Amended 2026-10-09 (DL-180): the floor applies to the desktop app's popped-out chat window, not to a web float; the web client floats no chat."
owner_boundary_notes:
- "Plans/assistant-chat-design.md owns selector-row behavior semantics (ACD-437); this unit records layout geometry."
owner_hints:
- "Plans/FinalGUISpec.md"
```

### F3-424 - Chat Overlay Portals And Motion Contract

```yaml
plan_unit_id: F3-424
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: |-
  Chat mode popouts and the one combined model/depth picker render as body-portaled overlays above stream overflow clipping so they are never clipped by the scrollport; the persona dropdown remains inline with an overflow flip when it would exit the viewport. Footer FAB items reveal with a spring-stagger motion treatment. Under reduced motion all popout and FAB reveals render as instant show and hide with no animation.
gui_related: true
gui_classification_reason: This unit defines visible chat overlay layering and motion behavior.
split_recommended: false
depends_on: [F3-422, ACD-438]
unblocks: []
acceptance_criteria:
- Mode popouts and the combined model/depth picker render above stream overflow clipping in both chat mounts and are never clipped by the scrollport.
- The persona dropdown remains inline and flips its opening direction when it would overflow the viewport.
- FAB items reveal with a spring stagger; reduced motion renders instant show and hide.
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
  mode: chat_overlay_portals_and_motion_contract
  create_worknodes: false
source_lineage:
- "Plans/FinalGUISpec.md:27404"
- "Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)"
preserved_exact_tokens:
- "spring"
- "reduced motion"
negative_constraints:
- "Popout overlays must not be clipped by stream overflow; body-portal layering (or the native popup equivalent) is required."
compatibility_only_notes:
- "Slint portability: body-portaled popouts map to native PopupWindow surfaces, which replaces the portal-plus-reposition-on-scroll machinery entirely; no arbitrary-content backdrop blur, no SVG filters, and color math is precomputed."
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- "Plans/FinalGUISpec.md"
```
