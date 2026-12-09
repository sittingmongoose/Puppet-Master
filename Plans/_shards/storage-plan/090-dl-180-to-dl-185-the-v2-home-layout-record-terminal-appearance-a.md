# Shard 090: DL-180 to DL-185 — The v2 Home layout record, terminal appearance and terminal records (2026-10-09)

Source: `Plans/storage-plan.md`

Source lines: L34395-L34885

Source SHA256: `1f33dc9351a74acad6a2e6adb2a7233e531e2f070d6f99ca2f408b48a429579f`

---

## DL-180 to DL-185 — The v2 Home layout record, terminal appearance and terminal records (2026-10-09)

This addendum compiles Jared's home and terminal decisions of 2026-10-09 into storage: `Plans/Decision_Log.md#DL-180` (one universal panel system), `Plans/Decision_Log.md#DL-181` (one terminal session per tab), `Plans/Decision_Log.md#DL-182` (terminal images) and `Plans/Decision_Log.md#DL-183` (terminal appearance). It adds SP-330 (the v2 Home layout record, its key, transaction and the migration from v1 and from the Home part of `layout:v1`), SP-331 (where terminal appearance is stored) and SP-332 (the terminal records re-scoped, with saved scrollback). SP-330 replaces the v1 record as the selected Home layout: SP-245 and the PMConcept7 Home Workspace layout passage are amended so the v1 key is a read-only migration input. SP-122 is superseded by SP-332. SP-014, SP-093, SP-100, SP-114, SP-118, SP-123, SP-124, SP-126, SP-127 and SP-273 are amended in place, and so are the terminal persistence passages and the bounded-collections table of section 2. The panel model is `Plans/FinalGUISpec.md#F3-630`, the tab kinds and their host contract are `Plans/FinalGUISpec.md#F3-635`, and the terminal as one session per tab is `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`; this document owns keys, transactions, migration, retention and failure behaviour only.

Amended 2026-10-10 (DL-186, DL-187, DL-188): Jared's answers of 2026-10-10 are compiled into these units in place, with no new unit. SP-330: the chat's pop-out is never saved (D32), named layouts keep the boards of their dashboard tabs up to 64 KB (D10 P6, lead ruling F3), the old Dashboard layout converts into no board (P1), the Debug Console is one tab with its session sub-tab as view state (D33), a terminal tab's notification mute is its state (D38) and the chat column keeps the narrow-window pin `keep_open` (`ui.chat_column.keep_open`). SP-332: well-known secret formats are scrubbed from saved scrollback (D36) and every terminal's saved copy together is capped at 512 MiB (D37). Outside this addendum, SP-249 now keeps dashboard boards per project and presets per user (D10 P4, P5, P6, D35), SP-250 is dated to match, and SP-273 records that Event Authority admitted `workspace.layout_changed` 2.0.0 (D42).

### The v2 Home layout record (SP-330)

**Key and schema.** The Home layout of a project and workspace tab is one record under `home_workspace_layout.v2:{project_id}:{workspace_tab_id}`, family `home_workspace_layout_v2`, schema `pm.home_workspace_layout.v2` 2.0.0 in `Plans/home_workspace_layout_v2.schema.json`, retention `RP-CONFIG-CURRENT`. It is the only Home layout authority. `home_workspace_layout.v1:{project_id}:{workspace_tab_id}` and the Home part of `layout:v1` (`Plans/FinalGUISpec.md` section 15.1 and `Plans/FinalGUISpec.md#F3-217`) are read-only migration inputs.

**What it holds.** The panel split tree (splits with an axis, children and sizes as proportions; panels with their ordered tab ids, active tab, preview tab, pinned count, collapsed and locked flags), the tab records keyed by tab id (kind, user label, pinned, kept or preview, the kind's serialized state of at most 16 KB, the domain reference), a view-state block (focused panel, maximized panel or none, recent-tab order), the chat column (width or the window default, History pinned, shown; amended 2026-10-10, DL-187: the pop-out is never saved, so the column no longer holds "popped out"), the user's saved named layouts (shape, sizes and the kinds each slot holds, and since 2026-10-10 the boards of their dashboard tabs, below), a closed-tab stack of at most 20, `revision`, `updated_at` and the migration stamp. The schema's `$comment` lists the invariants it cannot express (sizes sum to 1, one tab in exactly one panel, pinned tabs first, one preview tab per panel, no two terminal tabs showing the same session, the 16 KB cap and the rest); the owner checks them before every write. The shipped named layouts are canon in `Plans/FinalGUISpec.md#F3-630` and are not stored.

**What it never holds.** Editor buffers and dirty state, terminal sessions, PTYs and scrollback, browser history and sessions, chat messages, credentials and a dashboard's widget layout. Each dashboard board keeps its own widget layout per project under `widget_layout:v1:<project_id>:<board_id>` (`Plans/Widget_System.md#WS-030`, SP-249; amended 2026-10-10, DL-186: the key `widget_layout:v1:dashboard:<board_id>` this sentence named was never written), apart from the snapshot a saved named layout keeps (below). Narrow-window states, overlays, open menus, hover and drag state are never written.

**Transaction and receipt.** Every committed structural change is one admitted command (`Plans/UI_Command_Catalog.md#UCC-200`) that validates the candidate against the schema and the invariants, writes the canonical key, reads it back, and only then advances `revision` by exactly one, publishes its result and one dispatch receipt, and appends one `workspace.layout_changed` whose `change` names what happened (`Plans/Contracts_V0.md#CV-361`). A write or readback failure restores the exact prior record and commits a failed receipt with `rolled_back=true` and no event. An open that only reveals an existing tab, and a release that changes nothing, return `no_change` with no write and no event; a reveal whose tab sits in a collapsed panel expands that panel as one committed `panel_expanded` change under the open's command id (`Plans/Contracts_V0.md#CV-360`). View state (`ui.panel_tab.activate`, `ui.workspace_layout.focus_panel`, `ui.workspace_layout.maximize`, the recent-tab order, History pinned and the chat column's `shown`) is written with the record but never advances `revision`, never takes a receipt and never appends an event. So are the chat column's `popped_out`, whose pop-out and return append only their own `panel.undocked` or `panel.redocked`, and a terminal tab's domain reference moving to a new session after Restart or a restore, which keeps the tab id (SP-332). (Amended 2026-10-10, DL-187: the pop-out is never written at all, D32; the pop-out and return still append only `panel.undocked` or `panel.redocked`. A terminal tab's notification mute and a Debug Console tab's chosen session sub-tab, both kept in the tab's state, are written like view state too.) SP-273's custody carries over to v2 writes: the transaction slot holds the prior and candidate v2 bytes while a change is unresolved, the operation receipt holds the content-free result, and the reader checkpoint stays disposable. The existing slot and receipt schemas (`Plans/home_layout_pending_receipt.schema.json` and its siblings) are typed for v1 layouts and v1 event semantics and stay the v1 readers. The successor slot and receipt schema for v2 writes is not written in this addendum: it must reference `pm.home_workspace_layout.v2` and the CV-361 payload by `$ref` instead of copying them inline, and until it exists no native v2 writer is admitted through those families. Amended 2026-11-04 (DL-045): SP-400 writes that successor, `Plans/home_layout_v2_slot_receipt.schema.json` (slot and receipt schema version 4.0.0, "Home4"), which references both by `$ref`; a native v2 writer is admitted through those families once its 4.0.0 family edges are installed as SP-400 says.

**First read and migration.** The first read for a project and workspace tab that has no v2 record converts its layout into one. The sources are read in this order: the v1 record (its dotted key, then its compatibility colon keys, as SP-245 reads them), else the Home part of `layout:v1`, else nothing, which creates the default Home layout of `Plans/FinalGUISpec.md#F3-630` (stamp `created_default`, revision 0, no event). The conversion runs through the StorageMigrationCoordinator in one verified transaction: convert, check the schema and every invariant, write the v2 key, read it back. The source is never written, reset or deleted: it stays where it was, read-only, as input and lineage. A converted record's `revision` is the v1 `layout_revision` plus one (1 for a `layout:v1` source), and the conversion appends one `workspace.layout_changed` with `change` `migrated_from_v1` and actor `system`. A user's layout is never lost on upgrade.

Amended 2026-10-10 (lead ruling L7): the chat column's `popped_out` is current-run state, so a chat popped out into its own window comes back in its fixed column after a restart; the chat row of the table below said it stayed popped out, and that rule no longer holds.

The conversion table:

| v1 source | v2 result |
|---|---|
| A shown editor panel (`editor_panel_1` to `editor_panel_4`) | A panel holding that editor group's open tabs, in order, as kept `file:<path>` tabs, its active tab kept; the tabs come from the editor's own workspace state (`editor_workspace_state.v1:{project_id}`). When the panel has a `browser_session_id`, a browser tab bound to it joins the panel after the editor tabs: the active tab when `browser_active` was true, else a background tab, so no browser session is dropped. |
| A hidden editor panel (`visible: false`) that holds tabs or a browser session | A collapsed panel holding them, by the row above. |
| A hidden editor panel with no tabs and no browser session | Nothing: it holds nothing to keep. |
| The dashboard surface | A panel holding `dashboard:home`, pinned; its widgets stay where `Plans/Widget_System.md#WS-030` puts the Home board. A hidden dashboard becomes the same panel, collapsed. Amended 2026-10-10 (DL-186): the old Home widgets leave Home (P1), so the old Dashboard layout `widget_layout:v1:dashboard` is converted into no board; it stays a read-only record (SP-249) and the Home board starts from its own default set. |
| Each terminal section | A panel in the bottom row, in slot order. Each workgroup pane becomes its own terminal tab `terminal:<terminal_session_id>` bound to its existing session, in workgroup and pane order, read from the section, workgroup, pane, leaf-pane and session records (SP-332). The tab of the section's active session is active. A pane's own tab title becomes the tab's user label; section and workgroup titles are not carried. A pane with no attached session makes no tab. A hidden terminal section becomes the same panel, collapsed, and one with no attached session makes no panel. The conversion never starts, ends or restarts a session; the terminal runtime checks liveness later (SP-125). |
| A docked or floating chat | The fixed chat column, shown as it was shown, at the window's default width; its host, slot and floating bounds are dropped. A chat popped out into its own window comes back in its fixed column (popped_out is current-run state, lead ruling L7). |
| A floating editor panel or dashboard | Docked: it joins the top row at its end. |
| Geometry | The top row holds the non-terminal surfaces in host order (`dock_left`, `home_main` by slot index, `dock_right`, `dock_top`, then floating ones); the bottom row holds the terminal sections; the column is 0.6 over 0.4, the Home layout's proportions, because v1 stores the bottom dock's thickness in pixels without the window height. A row's shares are its surfaces' `flex_weight` normalized to sum to 1, and the row uses equal shares when every weight is 0 or any normalized share would be at or below 0.02. A row with one panel is that panel; with no terminal sections the top row is the root. |
| Collapsed, focus and recent order | A collapsed v1 surface stays collapsed. The surface with the highest `last_focus_seq` becomes the focused panel; the recent-tab order is each surface's active tab, newest `last_focus_seq` first. |
| Ids | A converted panel keeps its v1 surface instance id as its panel id; splits get new ids. |
| `layout:v1` Home part | The same table: `layout:v1` gives geometry only (centre splits and terminal section split ratios become row shares); tabs come from the editor and terminal records; a detached Home surface's geometry is dropped and the surface docks. `layout:v1` keeps its other part, side-panel dock state and the popped-out chat window's geometry (`Plans/FinalGUISpec.md#F3-217`); a popped-out chat comes back in its fixed column after a restart, regardless of that retained geometry; only its Home part is conversion input. |

**An unreadable source.** When the v1 record (or the `layout:v1` blob) fails its schema, its identity is ambiguous or its conversion breaks an invariant, the conversion writes the default Home layout with stamp `default_after_unreadable_source` (revision 0 and no event, like a newly created default), keeps the old record unchanged where it was, and Home shows a notice that the saved layout could not be read and the old one is kept (`Plans/FinalGUISpec.md#F3-630` owns its words). The editor's and the terminal's own records are untouched, so their tabs can still be opened.

**A corrupt v2 record.** Corrupt, duplicate, future-version and malformed v2 records follow SP-245's quarantine path: the bad record is set aside, the default Home layout is written and disclosed, and a second reload is clean. Restored background tabs mount only when first shown; a restored terminal tab whose session did not survive keeps its tab id, starts a new session in the same folder and profile and says so (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`).

**Concept lineage.** The panels concept saves its layout under `pm.home.panels:v1:<project>` and sets unreadable records aside under a quarantine key. Both are concept lineage only, never product keys.

**Saved named layouts belong to the person (amended 2026-10-17, DL-230, Jared).** A saved named layout belongs to the person across projects: it lives in one per-person record, `home_named_layouts:v1` (family `home_named_layouts`, registered like `widget_presets`), not in the per-project v2 record, and Home's Layouts menu offers it in every project. The dashboard boards inside it stay per project: each saved layout records the project it was saved in, and applying it in another project applies the layout and skips its boards, a board saved as null included, so a null removes a board's stored layout only in the project the layout was saved in. On the first read the named layouts of every project's v2 records are copied in once, two with one name both kept and the later one numbered; the v2 field `named_layouts` stays a read-only legacy input. Saving writes the layout to the per-person record, and `cmd.workspace_layout.save_named` still advances the v2 record's revision by one, as before, with its receipt and its one `workspace.layout_changed` (`named_layout_saved`, `Plans/Contracts_V0.md#CV-361`); the v2 record keeps no copy of the layout. The rest of this section's board rules stand.

**Named layouts keep their dashboards' boards (amended 2026-10-10, DL-186, D10 P6, lead ruling F3).** Saving a named layout (`cmd.workspace_layout.save_named`) also keeps a snapshot of the boards of the dashboard tabs open in the layout: `boards`, keyed by board id, each the board's stored envelope (SP-249) or null when the board had nothing stored. The snapshot is capped at 64 KB per named layout, held in the BLAKE3 payload store with the family value keeping its reference, hash and byte size (SP-337, SP-340): when the canonical JSON of `boards` would pass 65,536 bytes, the save keeps the layout without them and writes `boards_skipped_bytes`, the size it left out, and the save's announcement says the dashboards were not saved with it (`Plans/FinalGUISpec.md#F3-638` owns the words). Applying the layout (`cmd.workspace_layout.apply_named`) writes each saved board back to that board's own key in the current project, a null removes what the board had stored, and shown boards reload; these board writes belong to the apply and append no event of their own (`Plans/Contracts_V0.md#CV-361`). A named layout saved before 2026-10-10 has neither field and applies as it did. The schema's invariant S13 holds the cap. The Agents board is drawn by the dashboard kind and stores nothing (SP-249, lead ruling F7), so `boards` never names `agents`; the schema accepts only `home`, `metrics`, `monitoring` and `dash-<n>` keys. Amended 2026-10-31 (DL-270): home_named_layouts and home_workspace_layout_v2 declare a 16 KiB maximum value size (SP-340), so each board snapshot lives in the payload store (SP-337) and the family value keeps its reference, hash and byte size. The 64 KB cap stays as a payload budget, with the skipped-bytes rule unchanged. Payload garbage collection follows layout deletion.

**The chat's pop-out is never saved (amended 2026-10-10, DL-187, D32).** Jared answered that a popped-out chat starts back in its column after a restart, so the v2 record has no `popped_out` field: a pop-out lasts while the app runs, its pop-out and return append only `panel.undocked` or `panel.redocked`, and nothing about it is written. The chat column keeps its width, History pinned and shown.

**What a tab's state keeps for the 2026-10-10 answers (DL-187).** The Debug Console is one tab, `debug-console`, with a sub-tab per debug session (D33): its domain reference is empty, and the chosen session sub-tab is view state in the tab's state (lead ruling F6); an older `debug-console:<session>` id read from anywhere folds into that one tab and is never written again. A terminal tab's notification mute (D38) is that tab's state, set by `ui.terminal.mute_notifications` (lead ruling F5), so it moves and reopens with the tab. Both are written like view state: no revision advance, no receipt and no event.

**Keep the chat open in narrow windows (amended 2026-10-10, DL-187).** The pin that `ui.chat_column.keep_open` sets from the chat header's menu and the Home options menu (`Plans/UI_Command_Catalog.md#UCC-203`; it is no longer a Settings row) is kept in the chat column as `keep_open`, beside `history_pinned`, and is off while absent. It is the person's choice, not a narrow-window state: the narrow ladder reads it, and the ladder's own steps are still never written. It is written like view state: no revision advance, no receipt and no event. The concept keeps it beside the chat's width and History choice in one record (`chat.pinOpen` in `Concepts/home-redesign/src/panels/js/04-settings.js` at c4e32ec0b7, SHA-256 07bdcadf218484acbd1be0c290911707fd21f06aa777e213d2f9f9e121ec5e8a; concept lineage only).

### SP-330 - The v2 Home Layout Record, Its Transaction And The Migration From v1

```yaml
plan_unit_id: SP-330
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  The Home layout of a project and workspace tab is one record, pm.home_workspace_layout.v2 2.0.0 (Plans/home_workspace_layout_v2.schema.json), under home_workspace_layout.v2:{project_id}:{workspace_tab_id} in family home_workspace_layout_v2 with RP-CONFIG-CURRENT; it is the only Home layout authority (DL-180). It holds the panel split tree, the tab records, a view-state block, the chat column, the user's saved named layouts, a closed-tab stack of at most 20, revision, updated_at and a migration stamp, and never buffers, sessions, scrollback, browser history, chat messages, credentials or a dashboard's widget layout, which each board keeps per project under widget_layout:v1:<project_id>:<board_id> (WS-030, SP-249). Narrow, overlay, menu, hover and drag state is never written. Every committed structural change validates, writes, reads back, then advances revision by one, publishes one result and receipt and appends one workspace.layout_changed (CV-361); failure rolls back with rolled_back=true and no event; a reveal-only open is no_change, and a reveal into a collapsed panel is one panel_expanded. View state, the chat column's shown and history_pinned, and a terminal tab's ref moving to a new session are written with the record without a revision advance, receipt or event. The first read without a v2 record converts the v1 record, else the Home part of layout:v1, through the StorageMigrationCoordinator by the conversion table of this section: editor panels become panels holding their editor tabs, the dashboard a panel with dashboard:home, each terminal section a bottom-row panel whose workgroup panes become terminal tabs bound to their existing sessions, a docked or floating chat returns to the fixed column (a popped-out chat starts in its column after restart), floating surfaces dock, an editor panel's inactive browser session becomes a background browser tab there, and a hidden surface that holds anything becomes a collapsed panel. The source stays read-only and is never reset; an unreadable source yields the default Home layout, the old record kept and a notice. The concept's pm.home.panels keys are lineage only. The chat column's popped_out is current-run state; after a restart the chat starts in its column (F3-504, F3-637). Amended 2026-10-17 (DL-230, Jared): the user's saved named layouts belong to the person across projects and live in one per-person record, home_named_layouts:v1 in family home_named_layouts, not in this record; the dashboard boards inside a layout stay per project: each saved layout records the project it was saved in, and outside that project its boards, a null board included, are skipped. The first read copies every project's v2 named_layouts in once, two layouts with one name both kept and the later one numbered, and named_layouts becomes a read-only legacy field. cmd.workspace_layout.save_named writes the layout to the per-person record and, as before, advances this record's revision by one with its receipt and its one workspace.layout_changed (named_layout_saved, CV-361); this record keeps no copy of the layout. Amended 2026-10-10 (DL-186, DL-187): the pop-out is never saved, so the chat column holds width_px, history_pinned, shown and keep_open (D32). A saved named layout also keeps the boards of its dashboard tabs (boards: board id to the board's envelope or null), capped at 64 KB (65,536 bytes) of canonical JSON; a bigger save keeps the layout, writes boards_skipped_bytes instead and says so; applying it writes each included board back to its key only when the saved envelope belongs to the current project (null removes), skips another project's envelope, and leaves a custom board not held by the applied layout unchanged with no event of its own; a layout saved before applies as it did (D10 P6, lead ruling F3). The old Dashboard layout widget_layout:v1:dashboard is converted into no board (P1). The Debug Console is one tab, debug-console, whose chosen session sub-tab is view state in its state (D33, lead ruling F6), and a terminal tab's notification mute is that tab's state (D38, lead ruling F5); both are written like view state. A named layout's boards never name agents, which stores nothing (lead ruling F7). The chat column also keeps keep_open, the narrow-window pin ui.chat_column.keep_open sets (UCC-203), off while absent; it is the person's choice, not a narrow-window state, and is written like view state. The chat_column fields width_px, history_pinned and keep_open default to null, false and false; width_px is the message area's width, rounded to an integer of at least 400 px without a fixed upper cap (G3), an undersized finite value stored at the minimum bound and null the window's default. They are layout values, never Settings values. A changed width is one cmd.workspace_layout.resize_surface { surface: 'chat', width } structural commit, with one receipt, one layout event and a new revision; a changed drag commits once on release, Escape or no movement commits nothing, and double-click resets with width null. Both pins are view state with no receipt, event or revision; their typed actions ui.chat_column.pin_history and ui.chat_column.keep_open accept the named boolean and toggle when it is absent. A named layout and Restore home layout keep all three; a project switch loads that project's own chat column, or the defaults. Once at boot, the former chat.width (finite, rounded and clamped), chat.history value pinned and chat.pinOpen true are carried into this project's layout and every other project's saved layout only where the corresponding field is still at its default. Existing non-default values survive. The old keys are dropped only after this project's layout is written, never while an unreadable record waits to be set aside; old defaults null, flyout and false are just dropped. Amended 2026-10-29 (G1–G3; DL-254): chat message width has no fixed 760 px maximum; store finite integer width ≥400 or null for default and dynamically clamp rendering to current centre/page floors. Keep History pin/user width and narrow ladder. Activity Detail has no saved Pin/unpin state; full-height overlay is the constrained fallback. G1 B, Jared 2026-10-30: Activity Detail’s restored Pin/unpin is session-only view state. It survives thread switches while the data follows the selected thread; unpinned detail closes on a switch. It adds no persisted field, Settings row, receipt or event; history_pinned remains solely History’s saved pin. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Amended 2026-10-31 (DL-270): a redb value is at most 16 KiB (SP-340), so a layout record larger than that is split per key or stored by reference, as the storage registry records. The stated Project key/schema/codec is the preserved Project edition. For an owner-admitted app record, SP-349/351/352 and CV-366 select a distinct application family/key/source graph; they do not relax this edition or imply that every family named here is app-capable. Actual Project-native SCM, WorkNode, PRD, Wizard and Orchestrator records remain Project-bound. Same canonical-versus-derived classification, limits, holds, writer/maintenance leases and coherent backup apply; no empty Project or focus/main fallback. App Home layout is a separate application sibling with the same invariants and 16 KiB/64 KB payload limits; original Project v2 records and migration ordering stay exact. App named-layout board snapshots apply only back into their exact saved app Server, never to every null context or any Project.
gui_related: true
gui_classification_reason: The persisted record decides the visible panels, tabs, chat column and what survives an upgrade.
split_recommended: false
depends_on: [DL-180, DL-181, DL-186, DL-187, DL-188, SP-245, SP-273, F3-630, F3-635, WS-030, SMPFS-180]
unblocks: [SP-332, CV-361]
acceptance_criteria:
- home_workspace_layout_v2 is the only family a Home layout write targets; the v1 family and layout:v1 are read only
  as conversion input.
- Every valid record in Plans/home_workspace_layout_v2_fixtures.json validates against the schema and the semantic invariants,
  and every invalid case is rejected by the schema or by the invariant it names.
- A structural change writes, reads back and only then advances revision by one and appends one workspace.layout_changed;
  a failure leaves the prior record byte-identical with a rolled_back=true receipt and no event; a reveal-only open writes
  nothing.
- View-state writes, the chat column's shown and history_pinned, and a terminal tab's ref moving to a new session never
  advance revision, take a receipt or append an event.
- A newly created default layout, and the default written after an unreadable source, are at revision 0 with no event.
- The fixture's v1 record (four editor panels, a dashboard, two terminal sections with workgroups and a floating chat)
  converts to exactly its expected_v2 record, the v1 record is unchanged afterwards and one migrated_from_v1 event is
  appended.
- 'No v1 surface that holds a tab, a browser session or a terminal session is dropped: an inactive browser session becomes
  a background browser tab in its panel, and a hidden editor panel, dashboard or terminal section becomes a collapsed
  panel.'
- An unreadable v1 record yields the default Home layout with stamp default_after_unreadable_source, the old record kept
  unchanged and a notice; no source record is ever reset or deleted by the conversion.
- No v2 record holds a buffer, scrollback, browser history, chat message, credential, dashboard widget layout, narrow
  state, overlay, menu or drag state.
- No WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, or production build tasks are created
  by this unit.
- A popped-out chat comes back in its fixed column after restart; retained legacy pop-out geometry does not reopen a
  separate chat window.
- 'No v2 record holds the chat''s pop-out: Plans/home_workspace_layout_v2.schema.json rejects popped_out (fixture chat_popped_out_saved).'
- A named layout saved with dashboard tabs keeps boards (each board's envelope or null) when their canonical JSON is
  at most 65,536 bytes, and otherwise keeps only boards_skipped_bytes with the save's announcement saying so; never both;
  applying it restores each included board's key only for the project the envelope was saved in, a null removing it only
  in the project the layout was saved in (DL-230), skips another project's envelope and leaves a custom board not held
  by the layout unchanged, with no event of its own; a named layout saved before 2026-10-10 applies unchanged.
- A Debug Console tab is the one tab debug-console with an empty domain reference, its chosen session sub-tab in its
  state; an older debug-console:<session> id folds into it and is never written; a terminal tab's notification mute is
  in its state; neither write advances revision, takes a receipt or appends an event.
- The old Dashboard layout widget_layout:v1:dashboard converts into no board and is never written.
- A named layout's boards never name agents (fixture named_layout_boards_names_agents), and the chat column's keep_open,
  set by ui.chat_column.keep_open, is written like view state with no revision advance, receipt or event.
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
  - Plans/home_workspace_layout_v2.schema.json
  - Plans/home_workspace_layout_v2_fixtures.json
  - Plans/storage_value_registry.json
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/home_workspace_layout_v2.schema.json
  - Plans/home_workspace_layout_v2_fixtures.json
  - Plans/storage_value_registry.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-180
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D1, D2, D3, D10)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-CONTRACT-v1-778c8494e6.md,
  SHA-256 aa16fc080f44f6824b0ef32a2b568bfcae81277b6962caaba1b441015d68dae9 (sections 2, 3 and 12; concept lineage
  only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-NUMBERS-407e6fb6fe.md,
  SHA-256 019721f5215d95c80b999d5b61e1ee4bf79b29afc5b229a12bccde6f738c5162 (layout model, named layouts, the 16
  KB cap; concept lineage only)
- '/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/terminal-SPEC-ac63b1f467.md,
  SHA-256 4e3b5aabb4e41fed43d338a1b8c852b752b5860277f2058332575ba3953dbc8b (section 7: the reopen stack holds 20)'
- Plans/storage-plan.md#SP-245
- Plans/Decision_Log.md#DL-186
- Plans/Decision_Log.md#DL-187
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-3.md,
  SHA-256 ecd18c2f2d8ac8f714f9578170d321584fb871e3d19601a68061898ffd6759a9 (D32, D33, D35, D38)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/D10-DESIGN-per-instance-boards.md,
  SHA-256 927d0ed893c513f2f20efa3ff678f19ba785ac43cf84d690412038daa5d41796 (P1, P6; Jared's answers relayed by the
  planning thread, pm-mail 1010191613-9ce1)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/panels-NUMBERS-339203bd76.md,
  SHA-256 2e2c2a95819842cd5cbcc108ed302460ddea3ed0a98be7dfe4f1b78507660ce6 (the Debug Console's one tab and its
  folded ids; concept lineage only)
- Concepts/home-redesign/src/panels/js/04-settings.js at c4e32ec0b7, SHA-256 07bdcadf218484acbd1be0c290911707fd21f06aa777e213d2f9f9e121ec5e8a
  (chat.pinOpen, kept beside the chat width and History choice; concept lineage only)
- Concepts/home-redesign/src/panels/js/14-layouts.js at c4e32ec0b7, SHA-256 50a4cd1600bcb921430b5f96c1719bdea60703b6815722fa699cbb8cfe2e061a
  (the 64 KB board snapshot of a named layout and the skipped size; concept lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/small-round/panels-NUMBERS-51c316e18b.md,
  SHA-256 a9c42b88e5cb50706ff1716a254cb68e026a538bb7a0c840905779a9a482cff2 (small-round concept lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/small-round/panels-CONTRACT-2926ad987e.md,
  SHA-256 c579d0dfef41fd1fc7327d14c2adb9e2b101c24b216ff64a9db5fc19895ad989 (small-round concept lineage only)
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build-decisions/README.md — Jared's answers (2026-10-30)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F08,B-F06,B-F07,B-F08,B-F09,B-F10,B-F11,C-F01,C-F04,C-F05,C-F06,C-F07,C-F08,C-F09,C-F10,E-F11,D-F06
preserved_exact_tokens:
  - "pm.home_workspace_layout.v2"
  - "home_workspace_layout.v2:{project_id}:{workspace_tab_id}"
  - "home_workspace_layout_v2"
  - "home_workspace_layout.v1:{project_id}:{workspace_tab_id}"
  - "layout:v1"
  - "widget_layout:v1:dashboard:<board_id>"
  - "widget_layout:v1:<project_id>:<board_id>"
  - "boards"
  - "boards_skipped_bytes"
  - "keep_open"
  - "ui.chat_column.keep_open"
  - "debug-console"
  - "dashboard:home"
  - "migrated_from_v1"
  - "default_after_unreadable_source"
  - "rolled_back=true"
  - "RP-CONFIG-CURRENT"
negative_constraints:
  - "Do not reset, overwrite or delete a v1 record or layout:v1 during or after the conversion."
  - "Do not write a Home layout anywhere but home_workspace_layout.v2."
  - "Do not save narrow, overlay, menu, hover or drag state, a buffer, scrollback, a dashboard's widget layout or a chat position."
  - "Do not save the chat's pop-out, or a named layout's boards past 64 KB."
  - "Do not treat keep_open as a narrow-window state, or write the narrow ladder's steps."
  - "Do not use the concept's pm.home.panels keys as product keys."
  - "Do not start, end or restart a terminal session during the conversion."
compatibility_only_notes:
  - "The v1 record, its compatibility colon keys and the Home part of layout:v1 are read-only conversion inputs and lineage."
  - "Earlier text, lineage only (until 2026-10-10, DL-186): a dashboard's widget layout was kept 'under widget_layout:v1:dashboard:<board_id> (WS-030)', a key never written."
  - "Earlier text, lineage only (until 2026-10-10, DL-187): the chat column held 'popped out', written with the record like view state."
  - "Earlier text, lineage only (until 2026-10-10, DL-187): 'View state, the chat column's shown, history_pinned and popped_out, and a terminal tab's ref moving to a new session are written with the record without a revision advance, receipt or event.' and the criterion 'View-state writes, the chat column's shown and popped_out, and a terminal tab's ref moving to a new session never advance revision, take a receipt or append an event.'"
stale_retired_dispositions:
  - "Amended 2026-10-10 (DL-186): boards live per project under widget_layout:v1:<project_id>:<board_id>; named layouts keep their dashboards' boards up to 64 KB (boards_skipped_bytes past it); the old Dashboard layout converts into no board."
  - "Amended 2026-10-10 (DL-187): the chat's pop-out is never saved (popped_out removed from the record, and from the view-state sentence and its criterion, which now name shown and history_pinned); the Debug Console is one tab with its session sub-tab as view state; a terminal tab's notification mute is its state; the chat column keeps keep_open, the narrow-window pin, as view state; a named layout's boards never name agents (lead ruling F7)."
  - "Amended 2026-10-10 (lead ruling L7): Clarifies conversion-table geometry does not restore popped-out chat after restart."
  - "Amended 2026-10-10 (lead ruling L9, corrected to view state with no event): Explicitly includes History pin among saved view fields that emit no layout event."
  - "Amended 2026-10-10 (lead ruling L7): The chat popped_out field is current-run state and restart starts the chat in its column."
  - "Supersedes the v1 record as the selected Home layout (SP-245 amended 2026-10-09, DL-180)."
  - "Amended 2026-10-11 (wave 2, panels NUMBERS 51c316e18b): The chat column stores width_px and the two pins, carries former preferences once, and preserves project-bound named-board contents."
owner_hints:
  - Plans/storage-plan.md
  - Plans/home_workspace_layout_v2.schema.json
  - Plans/storage_value_registry.json
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/FinalGUISpec.md#F3-630, ContractName:Plans/Contracts_V0.md#CV-361, ContractName:Plans/storage-plan.md#SP-245, ContractName:Plans/storage-plan.md#SP-273, ContractName:Plans/home_workspace_layout_v2.schema.json, SchemaID:pm.home_workspace_layout.v2

### Terminal appearance storage (SP-331)

The terminal's appearance is one model resolved field by field: the look's defaults ("Follow look"), then the app default, then the project default, then this terminal (`Plans/FinalGUISpec.md#F3-642`, `Plans/DRY_Rules.md#DR-068`). The look's defaults ship with the product and are never stored. Until an app-wide Settings store is admitted (`Plans/Settings_System.md#SSYS-028`), the app default and the project default share one stored value per field, so today two values are stored, not three:

| Layer | Where it is stored | Written by |
|---|---|---|
| App default and project default (one shared value) | The Settings rows of `Plans/Settings_System.md#SSYS-051`, held like every Settings value in the open Project's settings snapshot (`pm.project_settings_snapshot.v1`, Settings custody `scd.settings.durable.v1`): one stored value per row over the row's bundled default. "All terminals" therefore reaches the terminals of the open Project only, and there is no separate app-level value for a project-level value to fall through to. | Settings > Terminal, and the Customize screen (F3-650)'s "All terminals", only through Settings transactions |
| This terminal | The terminal tab's serialized state in the v2 Home record (SP-330), inside its 16 KB | The Customize screen (F3-650)'s "This terminal" |

Each stored value holds only the fields the user set there; an unset field is absent and falls through, never a copy: the tab override to the shared Settings value, and that to the look's defaults. When an app-wide store is admitted, the app default moves into it as its own level, the project default stays in the Project's settings snapshot, and a project field that is cleared falls through to the app default; until then that step does not exist. The field list is `Plans/FinalGUISpec.md#F3-642`'s. Every field applies live; nothing stored carries a restart flag. A terminal tab moved to another panel keeps its override, because the override is part of the tab; a terminal reopened from the closed-tab stack keeps it too. An imported scheme (`Plans/FinalGUISpec.md#F3-642` lists the formats) is stored as its parsed colour table in Settings custody, never as the imported file.

**Background images.** A custom background image is never stored inline in a settings row or in a tab's state. Amended 2026-10-31 (DL-270): the image bytes live in the SP-337 payload store (BLAKE3 id, reference count, garbage collection honouring holds and backups). SP-222's pattern supplies only the manifest and scope fields (media type, byte size, scope), and the layer stores only the asset reference. Dim and blur are fields of the layer; the blur is baked once into the image when the terminal draws it, never a backdrop blur (`Plans/FinalGUISpec.md#F3-642`), and no pre-blurred copy is stored. An asset no layer or retained preset references any more drops its reference, and SP-337 collects it (SP-331). Backup follows the layer: an image the app or project default references is backed up with Settings; an image only a tab override references follows the Home record, which is resettable UI state and is not backed up, and when it is missing the tab falls through to the next layer's background. The assets' physical family is registered with Settings custody, whose physical registration is still pending in `Plans/storage_value_registry.json` (`physical_family_registration_pending`).

This replaces SP-122's global `terminal_font.v1:global` and `terminal_color.v1:global` and fills SP-127's "per-tab overrides, font and color references".

### SP-331 - Terminal Appearance Storage

```yaml
plan_unit_id: SP-331
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  The terminal's appearance resolves field by field from the look's defaults, which are never stored, through only the own levels each field offers and then the tab override (DL-183, F3-642, DR-068). SSYS-002/059 now admits sparse own levels offered by each field: Everywhere, Computer or Device, and optional Project under SP-348. Each field falls through from the tab override to its offered optional Project, offered Computer or Device, Everywhere and the look’s bundled defaults per SSYS-059; No project omits Project. All terminals writes Everywhere through the same Settings transaction and names any narrower masking value. The previous shared app/Project-value workaround and q-035 hold are retired. The per-tab override lives inside the terminal tab's serialized state in the v2 Home record (SP-330), within its 16 KB. Each stored value holds only the fields set there; an unset field falls through to the next value down. The Everywhere record is a distinct stored level; offered Computer or Device own values are independent sparse overrides. Every field applies live and nothing stored carries a restart flag. An imported scheme is stored as its parsed colour table, never the file. A custom background image is stored once in the SP-337 payload store (BLAKE3 id, reference count) and referenced by the layer, SP-222's pattern supplying only the manifest and scope fields (Amended 2026-10-31, DL-270); dim and blur are fields applied when drawing; an asset with no layer or retained preset reference is deleted. Images an app or project layer references are backed up with Settings; an image only a tab override references follows the Home record, is not backed up, and when missing the tab falls through to the next layer. This replaces SP-122's terminal_font.v1:global and terminal_color.v1:global. The editor's scheme choice is stored as SSYS-050's code.editing.color-scheme row beside the terminal's scheme row, at its selected offered level through Settings transactions. The code colour-scheme catalog is built in and never stored; each surface stores only its own choice. The Customize screen’s All terminals targets Everywhere; a narrower target must be explicitly selected and its exact origin shown. The two Customize screens share F3-650's scope/preview rules. SP-333 adds the editor's per-tab appearance and wallpaper binding without changing this terminal model or creating a fifth stored layer. The reusable terminal preset library is computer-local per user, under terminal_appearance_presets:v1 (logical family terminal_appearance_presets; Plans/terminal_appearance_presets.schema.json). It is beside the imported-scheme library, not in a Project or an appearance inheritance layer. The versioned envelope keeps at most 40 newest-first entries with stable id, normalized name, saved time and sparse canonical appearance fields. Store asset references and parsed scheme references only, never image bytes, terminal output or original import files. A preset reference keeps its custom image alive under SP-222 even when no current terminal uses it; deletion releases only unreferenced assets. ui.terminal.preset.save, rename, delete and undo are typed local library mutations with atomic write/readback, no UICommand receipt or domain event; a failure leaves the prior library and current appearance intact and reports one declared local failure code: storage_full (a new code drafted here) when the store has no room, write_failed when the atomic write fails, readback_failed when the readback does not match what was written. These codes and unresolved_reference (Apply, below) have no carrier yet: provenance: gap; gap_note: Plans/terminal_appearance_presets.schema.json declares only schema_version and presets, so no typed local result holds them, and adding one is a schema task for this owner. Undo is available for the most recent deletion in the open Customize session and restores the same entry/position. Apply reads a snapshot and uses the existing This/All writers, with no ongoing link to the preset. Missing/corrupt library data is disclosed and quarantined rather than being used as a Settings default. The logical contract does not claim an installed physical family: storage_value_registry.json records its native custody as deferred. The concept key pm.home.terminal:v1:presets is source lineage only, not a native migration key. Backup/export follows the eventual admitted local-library custody, never implicit Project backup or sync. The local preset library's ownership is this unit and its explicit storage_value_registry family, not an inference from the imported-scheme sentence. Preset and open-session Undo references participate in image reachability, so a deleted preset remains recoverable while Undo is offered. The eventual coherent local-library backup includes the assets it references; this remains distinct from Project Settings backup. A missing imported-scheme id or image reference is retained and disclosed in the library, with Look's own used only for its illustrative preview; Apply refuses that unresolved reference with the declared code unresolved_reference, without replacing any current fields. Storage-full or write/readback failure reports failure (storage_full, write_failed or readback_failed) and preserves the prior library. The 40-character base-name rule is deliberately terminal-specific; it does not change widget-preset naming. Amended 2026-10-17 (DL-228): a custom background picture is PNG, JPEG or WebP under 4 MB (F3-642), kept once by its content hash; besides the pictures a layer or a retained preset references, the four most recently chosen stay so they can be picked again, and an older picture with no reference is deleted. Full Server Backup includes Everywhere/Computer canonical level records and referenced assets; Project Backup includes Project own values/assets. Device preferences use their own Client writer. Computer-local terminal preset custody stays deferred and does not become a synchronized Settings default.
gui_related: true
gui_classification_reason: Decides where each terminal look choice is kept and what survives a move, a reopen and a restore.
split_recommended: false
depends_on: [DL-183, DR-068, SSYS-051, SSYS-028, SP-330, SP-222]
unblocks: []
acceptance_criteria:
- Sparse appearance levels resolve once with app omitting Project and All terminals targeting Everywhere.
- Existing per-tab state, imports, preset limits/trust, image reachability and deferred local-library admission
  remain.
- Current level/scope/write presentation follows SSYS-002/059, F3-670 and SP-348; old q-035 and universal inheritance/no-app-write
  bans are superseded. Detached copies remain independent of their source Project. Exact owner/trust/permission/currentness
  rules remain.
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/Settings_System.md
  - Plans/home_workspace_layout_v2.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-NUMBERS-6026fa8432.md,
  SHA-256 27ddd358f2c98848e424d7802e753435e09568a9555330884a84c725a844f2c7 (concept lineage only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-2.md,
  SHA-256 1eecc96b03a1a774f52d06420c913553d5f5d1917e1bd5705e2f6e0bbc11fad6 (D30)
- Plans/Decision_Log.md#DL-183
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D15)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/terminal-SPEC-ac63b1f467.md,
  SHA-256 4e3b5aabb4e41fed43d338a1b8c852b752b5860277f2058332575ba3953dbc8b (section 6, the appearance model; concept
  lineage only)
- Plans/storage-plan.md#SP-222
- /mnt/Cursor/share/puppet-master/2026-10-14-editor-customizer/PROPOSAL-canon.md, SHA-256 8b8f3179c3970cb165e4fb4722eb02381f0456faad235c4330207d2bec5f5431
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-terminal-round3--LANDING.md, SHA-256
  4d6556ff98168f22719c5d401c4e677d5d380d2ef370b67a838cb3aa45301c2d (source lineage; not native certification)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/Concepts--home-redesign--src--terminal--js--42-appearance.js,
  SHA-256 60379cc762cb98e4fbc4d6fb0a44751cbc7447da3c1e9ff4a04589c8186fefc9 (source lineage; not native certification)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/COORDINATOR-PRESET-CUSTODY-1016001056-4c95.md,
  SHA-256 ad3b14eebf173550efe88a594b4a869588e3175e7e1277120e86405753bc7f3f (source lineage; not native certification)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F08,A-F09,B-F03,C-F11
preserved_exact_tokens:
  - "scd.settings.durable.v1"
  - "pm.project_settings_snapshot.v1"
  - "terminal_font.v1:global"
  - "terminal_color.v1:global"
negative_constraints:
  - "Do not store the look's defaults or a copy of a lower layer's value."
  - "Do not inline a background image in a settings row or a tab's state."
  - "Do not store an imported scheme file."
  - "Do not mark any appearance value as needing a restart."
compatibility_only_notes:
  - "terminal_font.v1:global and terminal_color.v1:global were prose-only keys (SP-122) and map to the app layer."
stale_retired_dispositions:
  - "Amended 2026-10-10 (R35, panels NUMBERS 6026fa8432): Uses Follow look consistently in the appearance-model prose and field tables."
  - "Amended 2026-10-10 (D30, DL-183): Stores the editor scheme choice beside the terminal choice as Settings values and never stores the built-in catalog."
  - "Amended 2026-10-10 (lead ruling L16): The enabled All terminals popover writes the project default through the Settings transaction and never an app-wide value until q-035 admits one."
  - "Replaces SP-122's global font and colour keys (DL-183)."
owner_hints:
  - Plans/storage-plan.md
  - Plans/Settings_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-183, ContractName:Plans/FinalGUISpec.md#F3-642, ContractName:Plans/DRY_Rules.md#DR-068, ContractName:Plans/Settings_System.md#SSYS-051, ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/storage-plan.md#SP-222

### Terminal records re-scoped, and saved scrollback (SP-332)

Amended 2026-10-10 (lead ruling L1): the session record references its home panel tab as panel_tab_id.

**One session per tab.** A terminal tab shows one session at a time. Its tab id is `terminal:<session>`, minted from the session it was first opened with, and it never changes; its domain reference names the session it shows now, which differs from the id's suffix after Restart or after a restore whose session did not survive (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`). `terminal_session_record` moves to value `pm.storage_value.terminal_session_record.v2` 2.0.0 at its unchanged key `terminal_session_record.v1:{project_id}:{terminal_session_id}`: its required `terminal_leaf_pane_id` becomes an optional `panel_tab_id`: the id of the terminal tab that shows the session, or that last showed it once the session has ended, or null. It is the tab's id, never derived from the session's own id, so a session survives every view change and a tab keeps its id across sessions. When Restart, a restore or a reopen starts a new session in a tab, the new session's record takes that tab's id, and the ended session's record keeps it as history. Moving, collapsing, maximizing or hiding the tab never touches the session record; closing the tab ends the session (SMPFS-180), and the record keeps its history under its retention. The StorageMigrationCoordinator converts every row: `terminal_leaf_pane_id` moves to `legacy_terminal_leaf_pane_id`, and `panel_tab_id` is the id of the terminal tab SP-330's conversion placed the session in (minted from that session, so `terminal:<terminal_session_id>`), else null. The exact v1 value schema stays under `$defs.legacy_v1` for old-store admission, conversion and backup inspection, as the command-block migration does.

**Read-only migration inputs.** `terminal_workspace_state`, `terminal_section_record`, `terminal_workgroup_record` and `editor_terminal_panel_state` become read-only migration inputs; so do `terminal_tab_record`, `terminal_pane_record` and `terminal_leaf_pane_record`, because one session per tab and no splits inside a terminal leave them nothing to hold (DL-181: terminal layout records are converted or retired). SP-330's conversion reads them once; nothing writes them again. `terminal_session_record`, `terminal_command_block` and `dev_session_record` stay current. The terminal's place in the layout lives only in the v2 Home record.

**SP-122's nine keys.** They were prose-only and never registered (section 2.3.1). Each now maps to a registered family or an owner:

| SP-122 key | Now |
|---|---|
| `terminal_session.v1:{terminal_session_id}` | `terminal_session_record.v1:{project_id}:{terminal_session_id}` |
| `terminal_layout.v1:{project_id}` | The v2 Home layout record (SP-330); there is no separate terminal layout |
| `terminal_history.v1:{terminal_session_id}` | `terminal_command_block.v1:{project_id}:{terminal_session_id}:{command_block_id}` |
| `terminal_profile.v1:{profile_name}` | Shell profiles in Settings (`Plans/Settings_System.md#SSYS-051`) |
| `terminal_env.v1:{project_id}` | The Project's Settings (`pm.project_settings_snapshot.v1`) |
| `terminal_cwd.v1:{terminal_session_id}` | `cwd_ref` of `terminal_session_record` |
| `terminal_scroll.v1:{terminal_session_id}` | Saved scrollback, below |
| `terminal_font.v1:global`, `terminal_color.v1:global` | The appearance layers of SP-331 |

**Saved scrollback.** A terminal's saved scrollback is the terminal restore record's transcript chunks (SP-125), not a new store. What is saved: the main screen's retained lines, at most the 10,000-line scrollback plus the screen, their styles and links, command records with `by`, and every image placement anchored in them. Never saved, `transient_only`: the alternate screen, the command line being typed, selections and find highlights. The quota is 64 MiB stored per terminal tab, text and images together. Images are stored as PNG frames in the BLAKE3 payload store (SP-337), written once and reused by later saves, and the transcript chunk keeps only the reference, so no redb value or record holds image bytes inline (Amended 2026-10-31, DL-270). PNG is already compressed and is stored as is, and the quota counts referenced image bytes. Text is bounded by the scrollback limit and never gives way to images; images that do not fit are dropped oldest first (highest in the scrollback), and a frame that cannot be read back is treated the same. An evicted image leaves a placeholder record in its cells naming it, with its width and height, which the tab draws as `[<name> <W>×<H> · not kept]` (`Plans/FinalGUISpec.md#F3-645`). A terminal tab has one saved copy, keyed by project and by the tab's id, like the layout. The copy and its 64 MiB quota belong to the tab, whichever session wrote them: the session the tab shows now writes it, and each save replaces the tab's previous copy, because the copy is always the tab's scrollback as it stands, restored lines included. After Restart or a restore the new session's first save takes the copy over, so an ended session never leaves a copy of its own and a tab never holds more than one. A restored or reopened tab loads the copy under its own tab id. An ended session's `terminal_session_record` keeps the tab's id as history only; it locates no copy.

**Secrets are left out of the saved copy (amended 2026-10-10, DL-187, D36).** Before a copy is written, well-known secret formats are replaced in it: vendor API keys (`sk-...`, `AKIA...`, `ghp_...`, `github_pat_...`, `glpat-...`, `xox?-...`, `AIza...`, Stripe `sk_live_...`), bearer tokens and JWTs, `KEY=value` assignments whose name says key, secret, token or password, and the body of a private-key block. The live screen keeps the original. A secret's cells are rewritten in place, so the line keeps its width and every image anchor and mark stays put: the label `[API key · not saved]` (with `token`, `secret` or `private key` in place of `API key`) followed by blank cells, or `•` when the secret is shorter than the label. A private key keeps its BEGIN and END lines; its first body line carries the label and the rest of the body is empty. Command lines and link targets in the copy are scrubbed the same way. A restored tab's notice ends "N secrets were left out of the saved copy." (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`). This is a floor for the common formats, not a promise that no secret is ever saved.

**A total cap across terminals (amended 2026-10-10, DL-187, D37, lead ruling F4).** Every terminal's saved copy together is capped at 512 MiB on this machine, a fixed value and not a setting; the 64 MiB per terminal tab stays. When a save would pass the total, the oldest saved scrollback gives way first: the saved copies of terminals that are not running now (closed tabs, and the terminals of other projects), least recently saved first, are deleted until a full per-terminal quota fits again; if that is still not enough, the terminal being saved keeps fewer of its images (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-181`). A small index of each copy's bytes and save time keeps the total without reading the copies. The total is reached by this trimming order, not held as a hard ceiling: only copies of terminals not running now are deleted, and text never gives way to images, so enough running terminals with long text can still pass 512 MiB, and the SPEC names no step past that (an open item below).

**A terminal's notification mute (amended 2026-10-10, DL-187, D38).** It is the terminal tab's own state in the v2 Home record (SP-330), set by `ui.terminal.mute_notifications` (lead ruling F5); it is not part of saved scrollback or of the session record.

Saved images follow saved scrollback's own rules, the transcript chunks': the same 64 MiB quota of the tab, the same retention after close and the same exclusion from backups, exports and sync.

**Writes, restore and retention.** The copy is written 1.5 s after output settles, at most every 5 s while output streams, and when the page hides; an unchanged terminal is not written again. Clear scrollback empties the saved copy at the next save. A tab with no live session loads its saved copy before its new session starts (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180`, `Plans/FinalGUISpec.md#F3-645`); placeholder cells on restored lines resolve only to restored images; a command still running when the page went away comes back ended and indeterminate, never done (SP-125, `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-023`). The load budget is 5 s; past it the tab starts without its scrollback and says so. A closed tab's copy is kept while the tab can be reopened (the closed-tab stack holds 20, SP-330) and for at most 7 days, then deleted. An open tab's copy is never deleted for age; the quota bounds it. A missing or unreadable chunk reads as partial or unavailable, never as empty output (SP-125).

**On this machine only.** Saved scrollback and its images stay on this machine: they are excluded from backups, exports and sync. SP-047's rule that the durable store does not persist interactive transcript or stdin by default covers the privileged-session evidence store Puppet Master keeps for its own external operations; it does not cover the user's terminal scrollback (lead ruling 2026-10-10). SP-047 itself is unchanged. Secret prompts need no rule of their own here, because their input is never echoed. The saved lines are the output as the terminal showed it, with the well-known secret formats above replaced (amended 2026-10-10, DL-187, D36; this sentence said "unredacted, like the live screen", and the live screen still keeps the original). Command blocks still point at them only by `transcript_ref` and never hold output or command text inline (the no-secret rule of `terminal_command_block` in `Plans/storage_value_registry.json`); the chunks are those refs' targets, and apart from the D36 replacements they keep the output as shown, because they never leave this machine and are deleted as above. No storage family holds an agent's write grant for a terminal (`Plans/Contracts_V0.md#CV-362`).

**Open items.** Two are left for the lead and Jared. First, SP-125's transcript chunks, and with them saved scrollback and its PNG frames, have no physical family in `Plans/storage_value_registry.json`, so no registry row yet carries their key by project and terminal tab, the 64 MiB and 7-day retention, `backup_required: false` or the export and sync exclusion. Registering them needs a value schema, a retention policy and a redaction transform, and is not done in this addendum. Second, whether saved scrollback should be scrubbed of secrets that a program itself printed (for example a file of keys shown with `cat`) is Jared's question; until he answers, it is kept unredacted on this machine only, as above.

Amended 2026-10-10 (DL-187): Jared answered the second item (D36): well-known secret formats are scrubbed from the saved copy before it is written, as "Secrets are left out of the saved copy" above says, and the live screen keeps the original. The first item stands, and the total cap's index of bytes and save times (D37) joins it: it has no registry row either. A third item is new: what a save does when the saved text of terminals still running passes 512 MiB by itself, since the SPEC's trimming order deletes only copies of terminals not running now and then images, and text never gives way.

### SP-332 - Terminal Records Re-Scoped To One Session Per Tab, And Saved Scrollback

```yaml
plan_unit_id: SP-332
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  Terminal storage follows one session per tab (DL-181, SMPFS-180). terminal_session_record moves to value pm.storage_value.terminal_session_record.v2 at its unchanged key: the required terminal_leaf_pane_id becomes an optional panel_tab_id, the id of the terminal tab that shows the session (or last showed it, once ended) or null, never derived from the session's own id, so a session survives every view change and a tab keeps its id when Restart or a restore gives it a new session, with a coordinator-only conversion and the v1 value schema kept under $defs.legacy_v1. terminal_workspace_state, terminal_section_record, terminal_workgroup_record and editor_terminal_panel_state, and with them terminal_tab_record, terminal_pane_record and terminal_leaf_pane_record, are read-only migration inputs read once by SP-330. SP-122's nine prose-only keys map to terminal_session_record, the v2 Home record, terminal_command_block, Settings, the Project's Settings, cwd_ref, saved scrollback and SP-331. Saved scrollback is the terminal restore record's transcript chunks (SP-125), not a new store: the main screen's retained lines (at most the 10,000-line scrollback plus the screen), styles, links, command records with by and anchored image placements, never the transient_only alternate screen, typed line, selections or find highlights; 64 MiB per terminal tab for text and images, images as PNG with one record per frame written once; text never gives way to images, images drop oldest first and leave a placeholder record naming them; written 1.5 s after output settles, at most every 5 s while streaming and when the page hides; Clear scrollback empties it at the next save; kept for a closed tab while the 20-tab stack can reopen it and at most 7 days; a 5 s load budget; one copy per terminal tab, keyed by project and tab id whichever session wrote it, each save replacing the tab's previous copy, so after Restart or a restore the new session's first save takes the copy over and a restored or reopened tab loads the copy under its own tab id. Saved images follow saved scrollback's storage, retention and exclusion rules. Saved scrollback is excluded from backups, exports and sync and holds the output as shown apart from the secret replacements below, which command blocks reach only by transcript_ref; its physical family registration is an open item. SP-047's no-transcript rule covers the privileged-session evidence store, not terminal scrollback. No storage family holds an agent's terminal write grant (CV-362). Amended 2026-10-10 (DL-187): before a copy is written, well-known secret formats are replaced in it (vendor API keys sk-..., AKIA..., ghp_..., github_pat_..., glpat-..., xox?-..., AIza..., Stripe sk_live_...; bearer tokens and JWTs; KEY=value assignments whose name says key, secret, token or password; a private-key block's body), cell for cell in place with the label [API key · not saved] (or token, secret, private key) and blank cells, or • when the secret is shorter; a private key keeps its BEGIN and END lines; command lines and link targets the same; the live screen keeps the original, and a restored tab's notice ends "N secrets were left out of the saved copy." (D36). Every terminal's saved copy together is capped at 512 MiB, fixed and not a setting, with 64 MiB per terminal tab kept: past it the saved copies of terminals not running now (closed tabs, other projects), least recently saved first, are deleted until a full per-terminal quota fits, and then the terminal being saved keeps fewer images, with an index of bytes and save times keeping the total (D37, lead ruling F4); the total is reached by that order, not held as a hard ceiling, and what a save does when running terminals' text alone passes it is open. The scrub question is answered; the physical registration, now with the total's index, stays open. A terminal tab's notification mute is its state in the v2 Home record (D38, SP-330). Amended 2026-10-17 (DL-228): the scrub floor also covers AWS session keys (ASIA...), GitHub's gho_, ghu_, ghs_ and ghr_ tokens, Anthropic and OpenAI project keys (sk-ant-..., sk-proj-...), Stripe test and restricted keys (sk_test_..., rk_live_..., rk_test_...), "Token <value>" authorization headers and names containing PASSWD; a secret split by a soft wrap is still found and replaced. The stated Project key/schema/codec is the preserved Project edition. For an owner-admitted app record, SP-349/351/352 and CV-366 select a distinct application family/key/source graph; they do not relax this edition or imply that every family named here is app-capable. Actual Project-native SCM, WorkNode, PRD, Wizard and Orchestrator records remain Project-bound. Same canonical-versus-derived classification, limits, holds, writer/maintenance leases and coherent backup apply; no empty Project or focus/main fallback.
gui_related: true
gui_classification_reason: Decides what a terminal tab keeps across moves, restarts and reopen, and what its restored scrollback shows.
split_recommended: false
depends_on: [DL-181, DL-182, DL-187, SMPFS-180, SMPFS-181, SP-125, SP-128, SP-330, SP-331, CV-362]
unblocks: []
acceptance_criteria:
  - "A terminal tab moved, collapsed, maximized or hidden leaves its terminal_session_record unchanged; panel_tab_id is the tab that shows the session (or last showed it) or null, and it may differ from terminal:<this session id> after Restart or a restore."
  - "A terminal tab has at most one saved copy, keyed by project and tab id; the first save of a new session after Restart or a restore replaces the earlier copy, an ended session keeps no copy of its own, and a restored or reopened tab loads the copy under its own tab id."
  - "terminal_session_record v1 values convert only through the StorageMigrationCoordinator, with the v1 schema kept under $defs.legacy_v1."
  - "The seven terminal layout families have no writer after the conversion and are read only by SP-330."
  - "Each of SP-122's nine keys maps to exactly one registered family, owner or rule, and none is written as a key."
  - "Saved scrollback stores the main screen's lines, styles, links, command records and anchored images within 64 MiB per terminal tab, never the alternate screen, the typed line, selections or find highlights."
  - "Text never gives way to images; images drop oldest first and an evicted image leaves a placeholder record with its name and size."
  - "Writes follow the 1.5 s, 5 s and page-hide cadence and skip unchanged terminals; Clear scrollback empties the saved copy at the next save."
  - "A closed tab's copy is deleted when the tab leaves the 20-tab stack or after 7 days, whichever comes first; an open tab's copy is bounded by its quota and never deleted for age; past the 5 s load budget the tab starts without its scrollback and says so."
  - "No backup, export or sync carries saved scrollback or its images, and no stored value holds an agent's terminal write grant."
  - "A saved copy written from a screen that shows a key of each listed format, a bearer token, a JWT, a KEY=value secret and a private-key block holds none of them: each is its label in place with the line's width, image anchors and marks unchanged (or • when shorter), a private key keeps its BEGIN and END lines, command lines and link targets are scrubbed too, the live screen still shows the originals, and the restored tab's notice ends N secrets were left out of the saved copy."
  - "When every terminal's saved copy together would pass 512 MiB, copies of terminals not running now are deleted least recently saved first until a full 64 MiB quota fits, and only then does the terminal being saved drop images; the total is kept from the index without reading the copies; no setting changes the 512 MiB."
  - "No WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, or production build tasks are created by this unit."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
  - Plans/storage_value_registry.json
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-181
- Plans/Decision_Log.md#DL-182
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D11, D14)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/terminal-SPEC-ac63b1f467.md,
  SHA-256 4e3b5aabb4e41fed43d338a1b8c852b752b5860277f2058332575ba3953dbc8b (section 7, saved scrollback; concept
  lineage only)
- Plans/storage-plan.md#SP-122
- Plans/storage-plan.md#SP-125
- Plans/Decision_Log.md#DL-187
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/DECISIONS-ADDENDUM-3.md,
  SHA-256 ecd18c2f2d8ac8f714f9578170d321584fb871e3d19601a68061898ffd6759a9 (D36, D37, D38)
- '/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/terminal-SPEC-01c5e78c42.md,
  SHA-256 a0723f6663990723fc8bd879610c8dedcf2ef6b19a467a2d5c1e1c6d183aabfc (section 7: the secret formats, labels
  and notice, and the total cap''s trimming order; concept lineage only)'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F08,B-F06,B-F07,B-F08,B-F09,B-F10,B-F11,C-F01,C-F04,C-F05,C-F06,C-F07,C-F08,C-F09,C-F10,E-F11,D-F06
preserved_exact_tokens:
  - "pm.storage_value.terminal_session_record.v2"
  - "512 MiB"
  - "[API key · not saved]"
  - "N secrets were left out of the saved copy."
  - "terminal_session_record.v1:{project_id}:{terminal_session_id}"
  - "panel_tab_id"
  - "legacy_terminal_leaf_pane_id"
  - "transient_only"
  - "64 MiB"
  - "terminal_workspace_state"
  - "terminal_section_record"
  - "terminal_workgroup_record"
  - "editor_terminal_panel_state"
negative_constraints:
  - "Do not tie a session's lifetime to a view: no move, collapse, maximize or hide changes the session record."
  - "Do not write the seven terminal layout families after the conversion."
  - "Do not save the alternate screen, the typed line, selections or find highlights."
  - "Do not let images push out text, and do not show an evicted image as empty cells."
  - "Do not put saved scrollback or its images in a backup, an export or sync."
  - "Do not store an agent's terminal write grant."
  - "Do not write a saved copy before the well-known secret formats are replaced, or change the live screen's text when scrubbing."
  - "Do not write a save that brings every terminal's saved copy together past 512 MiB without first applying the trimming order (copies of terminals not running now, least recently saved first, then the saving terminal's images), and do not make the total a setting."
compatibility_only_notes:
  - "terminal_leaf_pane_id survives only as legacy_terminal_leaf_pane_id on converted values."
  - "Earlier text, lineage only (until 2026-10-10, DL-187): saved scrollback held 'the output unredacted', and whether to scrub secrets a program printed was an open item; there was no total cap across terminals."
stale_retired_dispositions:
  - "Amended 2026-10-10 (DL-187): well-known secret formats are scrubbed from the saved copy (D36); a fixed 512 MiB total across terminals with its trimming order (D37, lead ruling F4); a terminal tab's notification mute is its state (D38)."
  - "Amended 2026-10-10 (lead ruling L1): Home panel tab references are named panel_tab_id."
  - "Supersedes SP-122's nine-key decomposition (DL-181)."
  - "Retires the section, workgroup, tab, pane, leaf-pane, workspace and editor-terminal-panel families as writable records (DL-181)."
owner_hints:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
  - Plans/Section15_MVP_Promoted_Features_Spec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-181, ContractName:Plans/Decision_Log.md#DL-182, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-181, ContractName:Plans/storage-plan.md#SP-125, ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/Contracts_V0.md#CV-362, SchemaID:pm.storage_value.terminal_session_record.v2

### SP-333 - Editor Appearance And Wallpaper Settings Levels

```yaml
plan_unit_id: SP-333
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  Editor appearance overrides are optional appearance fields inside the existing editor tab state of SP-330, within its 16 KB serialized-state bound; no new physical family or buffer copy is created. Absent fields fall through to SSYS-059’s effective code.editing result for the actual field-offered Everywhere, Computer or Device, and optional Project context per SSYS-059 and then F3-651’s defaults. The token-colors map is keyed by scheme/kind and overlays the effective base map per entry; null in a field patch clears that override, never copies all effective defaults into the tab. A tab-scoped appearance command returns a bounded receipt and saves/readbacks this nonstructural state without a layout revision advance or workspace.layout_changed event. All editors and All terminals target Everywhere through the same Settings transactions; explicitly chosen narrower edits use their exact offered level. Compatibility editor/terminal keys authorize no independent writer. The customizer's remembered tab scope is view state separate from the appearance fields; entering from Settings is temporary and does not overwrite it. No preview, sample, dock position or hover color is stored. Wallpaper is the same resolver-owned general.visual.wallpaper value at its offered level; assets are immutable packaged catalog assets, not copied into settings. Preserve actual owner-committed wallpaper choices and Settings inheritance. Discovered concept preferences cannot seed a product Project or another Settings level. Import remains SP-331's parsed scheme/asset custody; this unit adds no secret, session, event family or governance authority. SSYS-054’s most-recent-change rule uses the actual level/setting transaction revision as its order: a NieR background edit commits its background value and wallpaper=look together; a later gallery edit commits the chosen wallpaper id. The existing NieR background preference is retained beneath an explicit gallery choice. No timestamp record, extra inheritance layer or second wallpaper store is created. SP-348 owns current level custody. App tab appearance uses SP-349 without another buffer or wallpaper store.
gui_related: true
gui_classification_reason: Storage binding across offered Settings levels; visible presentation remains FinalGUISpec-owned.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- One resolver/transaction owns level values; tab map overlay and reset semantics remain.
- No-Project app writes require the actual offered level/writer, not a Project.
- Wallpaper choices preserve actual owner-committed values, source and readback; discovered concept preferences cannot seed product settings.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: high
context_scope: editor_appearance_and_wallpaper_remain_project_owned
implementation_surfaces:
- Plans/storage-plan.md
node_compile_hint:
  mode: doc_standardized_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-10-14-editor-customizer/PROPOSAL-canon.md, SHA-256 8b8f3179c3970cb165e4fb4722eb02381f0456faad235c4330207d2bec5f5431
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- Plans/storage-plan.md#SP-330
- Plans/storage-plan.md#SP-331
- Plans/Settings_System.md#SSYS-009
- Plans/FinalGUISpec.md#F3-651
- Plans/Settings_System.md#SSYS-054
- /mnt/Cursor/share/puppet-master/2026-10-14-plans-canon/sources/NIER-WALLPAPER-DECISION-20261014.md, SHA-256 56a7389f1fa9e6f6e0535f09525945f590b6ef44dfd8f72d1f3c844a7e21b816
  (decision/source lineage; not native implementation evidence)
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F08,A-F09,C-F11
preserved_exact_tokens: []
negative_constraints:
- No theme/wallpaper shadow store, implicit concept migration, second writer or stale Project-only ban.
owner_hints:
- Plans/storage-plan.md
```

ContractRef: ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/storage-plan.md#SP-331, ContractName:Plans/Settings_System.md#SSYS-009, ContractName:Plans/FinalGUISpec.md#F3-651, ContractName:Plans/Settings_System.md#SSYS-054
