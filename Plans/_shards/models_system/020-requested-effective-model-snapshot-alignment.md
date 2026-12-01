# Shard 020: Requested / Effective Model Snapshot Alignment

Source: `Plans/Models_System.md`

Source lines: L1298-L1326

Source SHA256: `70f7e4a77a7c2265e6b34f0857eb584a58db229fa586c70d5df7be69c7704d10`

---

## Requested / Effective Model Snapshot Alignment


Requested and effective model/runtime fields must stay visible for child runs, crew members, and surfaced planning/runtime decisions.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md

Child effort resolution order:
1. explicit child effort request
2. child task preference (a Persona supplies no effort source under DL-476)
3. weak parent hint
4. target-surface default

Rules:
- PM resolves canonical effort intent first, then translates it per target surface.
- remapped effort values remain visible as requested versus effective.
- explicit runtime surface requests do not silently fallback.
- implicit orchestrator-selected runtime surfaces may fallback, but the fallback reason must be visible.

Default Crew configuration belongs under the model/runtime settings surface.

Minimum Default Crew settings model:
- enable or disable Default Crew
- ordered list of crew members
- per-member model selector
- per-member provider/runtime surface selector
- immediate normalization of the whole crew to `Copilot` when any member selects Copilot, because Copilot is a crew-level provider selection constraint and is not a per-member freely mixed provider in the default crew editor

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/CLI_Bridged_Providers.md
