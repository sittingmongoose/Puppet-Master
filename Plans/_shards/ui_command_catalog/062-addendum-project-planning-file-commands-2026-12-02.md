# Shard 062: Addendum — Project planning file commands (2026-12-02)

Source: `Plans/UI_Command_Catalog.md`

Source lines: L22215-L22224

Source SHA256: `d34924fd320476de1a9dfbc69d8cc468ce18278a19b0a0369874d0d00ee8ccc2`

---

## Addendum — Project planning file commands (2026-12-02)

| Command ID | Label | Description | Payload -> result | Preconditions / state selector | Disabled reasons | Sole handler | command_kind | normalization.kind | normalizes_to_contract | alias_of_command_id |
|---|---|---|---|---|---|---|---|---|---|---|
| `cmd.source_control.stop_tracking_managed_plans` | Stop tracking Puppet Master's plan files | Stages only the reviewed tracking removals in the selected worktree and preserves the working files. | `Plans/git_adapter_command_contracts.schema.json#/$defs/stop_tracking_managed_plans_request` → `Plans/git_adapter_command_contracts.schema.json#/$defs/stop_tracking_managed_plans_result` | W-096 requires the exact pending selection on an admitted Git writer route, current worktree/index preview, permission, FileSafe and explicit human confirmation. | `stale_projection`, `preview_substituted`, `preview_expired`, `confirmation_required`, `permission_denied`, `invalid_path`, `file_safe_denied`, `blocked_conflict`, `diverged_head_index_disk`, `unsupported`, `handler_unavailable` | `handlers::source_control::stop_tracking_managed_plans` | `domain_action` | `none` | `Plans/git_adapter_command_contracts.schema.json#/$defs/stop_tracking_managed_plans_request` | null |
| `cmd.project.plan_package.export` | Export Project Plan Package | Delivers the selected plan, requirements or package to the person's chosen destination. | `Plans/project_system_contracts.schema.json#/$defs/project_plan_package_export_request` → `Plans/project_system_contracts.schema.json#/$defs/project_plan_package_export_result` | POA-052 requires an explicit selection, the exact approved revision, a chosen destination and current permission. | Approved-revision or destination refusal, permission denial, `handler_unavailable` | `handlers::project_artifacts::export_plan_package` | `domain_action` | `none` | `Plans/project_system_contracts.schema.json#/$defs/project_plan_package_export_request` | null |

W-096 owns stop tracking for desktop, remote Clients and authorized headless callers. POA-052 owns the export. Each command has a typed owner outcome in CV-333, one production wiring row and an exact initiating return context. The Source Control preflight owns confirmation and projects current availability, including path-specific refusal when the three reviewed versions differ. The artifact owner projects approved-revision and destination availability and reports the export outcome. Both remain `handler_unavailable` until native dispatcher and owner proof exists. No new EventRecord is registered.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/Contracts_V0.md#CV-333
