# Shard 062: Addendum — Project planning file commands (2026-12-02)

Source: `Plans/UI_Command_Catalog.md`

Source lines: L22215-L22224

Source SHA256: `de27a11bcd2753be0842f0cbecc34c5d5d0dea4ccf529e7c1d8ebb1dc531eb5b`

---

## Addendum — Project planning file commands (2026-12-02)

| Command ID | Label | Preconditions and producer | Owner and sole handler | Typed payload and result |
| --- | --- | --- | --- | --- |
| `cmd.source_control.stop_tracking_managed_plans` | Stop tracking Puppet Master's plan files | Source Control's exact pending selection on an admitted Git writer route, current worktree/index and explicit human confirmation. Desktop, remote Clients and authorized headless callers use the same route. | `Plans/WorktreeGitImprovement.md#W-096`, `handlers::source_control::stop_tracking_managed_plans`. | `Plans/git_adapter_command_contracts.schema.json#/$defs/stop_tracking_managed_plans_request` → `Plans/git_adapter_command_contracts.schema.json#/$defs/stop_tracking_managed_plans_result`. |
| `cmd.project.plan_package.export` | Export Project Plan Package | Project artifact export for an explicit plan, requirements or package selection with approved revision, destination and permission. | `Plans/Project_Output_Artifacts.md#POA-052`, `handlers::project_artifacts::export_plan_package`. | `Plans/project_system_contracts.schema.json#/$defs/project_plan_package_export_request` → `Plans/project_system_contracts.schema.json#/$defs/project_plan_package_export_result`. |

These are `domain_action` rows with typed owner outcomes in CV-333, one production wiring row per command and an exact initiating return context. The Source Control preflight owns confirmation and projects current availability, including path-specific refusal when the three reviewed versions differ. The artifact owner projects approved-revision and destination availability and reports the export outcome. Both remain `handler_unavailable` until native dispatcher and owner proof exists. No new EventRecord is registered.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/Contracts_V0.md#CV-333
