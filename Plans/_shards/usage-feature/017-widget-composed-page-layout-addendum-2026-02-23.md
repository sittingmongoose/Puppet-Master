# Shard 017: Widget-Composed Page Layout (Addendum -- 2026-02-23)

Source: `Plans/usage-feature.md`

Source lines: L762-L867

Source SHA256: `bf8cb3f0a1e2fdf2306f99b4e5164396b5f6df024cccee1dd46e93ef0c92ffe8`

---

## Widget-Composed Page Layout (Addendum -- 2026-02-23)

### Scope of This Addendum

This section extends the Usage page from a static layout to a **fully widget-composed, grid-based page** using the Widget System defined in Plans/Widget_System.md. The Usage page is a required, dedicated top-level page. Every content area on the Usage page is a widget.

ContractRef: ContractName:Plans/Widget_System.md

### Usage Page is Widget-Composed

The Usage page MUST be composed entirely of widgets from the widget catalog (hostability: `Plans/Widget_System.md#section=2. Hostability and data contracts`; catalogue: `Plans/Widget_System.md#WS-030`). There is no static/fixed content area -- every panel, chart, and table is a widget that can be moved, resized, and configured.

Users can:
- **Move** widgets within the grid (drag-and-drop).
- **Resize** widgets by grid spans (drag widget edge, grid-snapping per `Plans/Widget_System.md#WS-017` and `#WS-019`; layout persistence per `Plans/Widget_System.md#section=3. Layout persistence`).
- **Configure** each widget individually (gear icon for time window, platform filter, chart type, etc.).
- **Add** new widgets from the catalog via the add-widget flow.
- **Remove** widgets they don't want to see.

ContractRef: ContractName:Plans/Widget_System.md#3, ContractName:Plans/Widget_System.md#4

### Default Widget Layout (4-column grid)

The Usage page ships with this default layout. No page starts empty. Users can customize after first load.

### Analytics signal contract

Usage analytics consumers interpret grep/Search acceleration through `tool.invoked.index_used`: `true` counts queries served by sparse-n-gram candidate narrowing, while `false` counts raw ripgrep fallback or another unindexed path.

| Col | Row | Widget ID | Size | What It Shows |
|-----|-----|-----------|------|---------------|
| 0 | 0 | `widget.quota_summary` | 2x1 | 5h/7d usage bars per platform with plan type |
| 2 | 0 | `widget.alert_thresholds` | 2x1 | Approaching-limit warnings and threshold status |
| 0 | 1 | `widget.analytics_chart` | 2x2 | Aggregate usage over time (bar/line/area chart) |
| 2 | 1 | `widget.budget_donuts` | 2x2 | Donut charts for budget consumption per platform |
| 0 | 3 | `widget.tool_usage` | 2x2 | Tool invocation count, latency (p50/p95), error rate, and grep/Search `index_used` fallback mix |
| 2 | 3 | `widget.multi_account` | 2x2 | Per-platform account list, active account, cooldown state |
| 0 | 5 | `widget.ledger_table` | 4x3 | Event-level usage/token/cost ledger with filtering |

### Grid-Based Resizing

- Uses the grid system of `Plans/Widget_System.md#WS-017` (tracks, width classes and size presets) with layout persistence per `Plans/Widget_System.md#section=3. Layout persistence`; the former "section 3" grid citation resolves to these anchors.
- Column count follows the board's own measured width, never the window: the board's tracks are `Plans/Widget_System.md#WS-017`'s 12, 20, 24 or 30 by that width (Superseded 2026-10-09, DL-180; amended 2026-10-10, DL-186).
- Each widget can be independently resized within its declared min/max grid constraints.
- Resizing a widget can affect what data it shows: e.g., a wider `widget.analytics_chart` shows more time granularity, a taller `widget.ledger_table` shows more rows.

ContractRef: ContractName:Plans/Widget_System.md#3, ContractName:Plans/FinalGUISpec.md#12.3

### Per-Widget Configuration

Each Usage widget has a gear icon in its header for per-widget configuration. Examples:

| Widget | Config Options |
|--------|---------------|
| `widget.quota_summary` | Time window (5h/7d), platforms to display |
| `widget.analytics_chart` | Time window (5h/7d/24h/custom), chart type (bar/line/area), platforms to include |
| `widget.budget_donuts` | Time window, chart style (donut/bar) |
| `widget.tool_usage` | Time window, sort by (count/latency/errors/index_used fallback rate) |
| `widget.ledger_table` | Visible columns, page size, default sort, event type filter |
| `widget.multi_account` | Platforms to show, show cooldown timers (on/off) |

Configuration is persisted alongside the widget layout: each settled layout record carries `configuration_refs` (`Plans/Widget_System.md#WS-020`, `UsageWidgetLayoutRecord`), each resolving to that widget's configuration record governed by `Plans/Widget_System.md#WS-004` and this unit, and placement follows app default with project override per `Plans/Widget_System.md#section=3. Layout persistence`. On a dashboard board the configuration is kept in that board's envelope (`Plans/Widget_System.md#WS-030`). Widget_System has no section 5 or section 7: the former "section 7" citation and the `#5` ContractRef below are retired numeric aliases that resolve to these anchors.

ContractRef: ContractName:Plans/Widget_System.md#5, ContractName:Plans/Widget_System.md#WS-020, ContractName:Plans/Widget_System.md#WS-004, ContractName:Plans/Widget_System.md#WS-030

### Multi-Account Widget as First-Class Catalog Entry
The multi-account widget remains a first-class catalog entry, but it is now a status and observability widget rather than the canonical setup surface.

ContractRef: ContractName:Plans/Widget_System.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/FinalGUISpec.md

Required content:
- provider entry or server-profile row label
- active/effective marker
- plain-language status (`Working` or a concrete reason)
- internal readiness may still record an `Operational` layer, but the GUI keeps that layer separate from the user-facing status
- pressure/cooldown summary
- source-confidence / stale label where needed
- direct link/action into Agent-Config for setup, validation, or repair

Rules:
- the widget does not replace Agent-Config for account management, billing/entity selection, instruction control, skills, or MCP setup.
- one GitHub Copilot auth-backed row may show a selected organization/billing entity beneath it rather than rendering duplicate top-level rows.
- OpenCode server profiles appear alongside account-backed rows with explicit profile-mode labels.
- the widget must not imply that every provider row has literal installed-local-state semantics; some rows are account-backed, some are server-profile-backed.

ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md
### Reuse on Dashboard via Add-Widget Flow

All widgets that appear on the Usage page are **also hostable on the Dashboard**. Users can add any Usage widget to the Dashboard through the add-widget flow (`Plans/Widget_System.md#WS-030`, Catalogue; Widget_System's section 4 is the Orchestrator Progress catalog, so the former "section 4" citation and the `#4` ContractRef below resolve to WS-030):

1. On the Dashboard, click "Add Widget".
2. The catalog overlay shows all Dashboard-compatible widgets, including all Usage widgets.
3. Select a widget (e.g., `widget.quota_summary`) and click "Add".
4. The widget appears on the Dashboard grid with its default size.
5. Configure and resize as needed.

This means users can build a Dashboard that includes usage information alongside orchestrator status and other widgets, without needing to navigate to the Usage page.

ContractRef: ContractName:Plans/Widget_System.md#4

### Cross-References

- Plans/Widget_System.md -- grid, sizes and gestures (WS-017, WS-019), hostability (`#section=2. Hostability and data contracts`), widget catalogue and add-widget flow (WS-030), layout persistence (`#section=3. Layout persistence`, WS-020), widget configuration (WS-004); numeric section aliases are retired
- Plans/Multi-Account.md -- multi-account data model and GUI requirements
- Plans/FinalGUISpec.md -- responsive grid (section 12.3), existing Usage view (section 7.8)
- Plans/storage-plan.md -- redb rollup keys for usage data
