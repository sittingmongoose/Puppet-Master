# Shard 006: Command Catalog Coverage Check

Source: `Plans/GUI_Rebuild_Requirements_Checklist.md`

Source lines: L78-L93

Source SHA256: `c5cbe8156103042beb232325aaa887e56da344e710d9cee2cbfc950ecee88599`

---

## Command Catalog Coverage Check

The following command groups introduced by the 2026-02-23 docs are now listed in the canonical command registry:

- `cmd.widget.*`
- `cmd.graph.*`
- `cmd.orchestrator.*`
- `cmd.orchestrator.preview_open`
- `cmd.orchestrator.preview_stop`
- `cmd.orchestrator.open_preview_artifact`
- `cmd.orchestrator.build_run`
- `cmd.orchestrator.open_build_artifact`
- `cmd.chat.compact_context`
- `cmd.chat.open_usage_popout`, `cmd.chat.close_usage_popout` are retired, not registered (the detached usage pop-out is retired by `Plans/assistant-chat-design.md#ACD-252` and `Plans/UI_Command_Catalog.md` holds no such rows)

REF: `Plans/UI_Command_Catalog.md` sections 2.3 through 2.6.
