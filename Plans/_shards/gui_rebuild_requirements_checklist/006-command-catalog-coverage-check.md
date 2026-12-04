# Shard 006: Command Catalog Coverage Check

Source: `Plans/GUI_Rebuild_Requirements_Checklist.md`

Source lines: L78-L94

Source SHA256: `9f912a47bf4a991c143bd47fafd6247debf58c48362053d65729a43002d587c0`

---

## Command Catalog Coverage Check

Verify the following current command groups and IDs in the canonical command registry.

- `cmd.widget.*`
- `cmd.graph.*`
- `cmd.orchestrator.*`
- `cmd.orchestrator.preview_open`
- `cmd.orchestrator.preview_stop`
- `cmd.orchestrator.open_preview_artifact`
- `cmd.orchestrator.build_run`
- `cmd.orchestrator.open_build_artifact`
- `cmd.chat.compact_context`

`Plans/assistant-chat-design.md#ACD-252` retires the detached usage pop-out and its former `cmd.chat.open_usage_popout` and `cmd.chat.close_usage_popout` command IDs.

REF: `Plans/UI_Command_Catalog.md` sections 2.3 through 2.6.
