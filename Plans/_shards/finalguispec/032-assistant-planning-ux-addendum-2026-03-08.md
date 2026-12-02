# Shard 032: Assistant Planning UX Addendum (2026-03-08)

Source: `Plans/FinalGUISpec.md`

Source lines: L4511-L4620

Source SHA256: `81a121e8abebb3a77e49980cd1ed0c8cbba60805dc9c515e4167fd2163c32a53`

---

## Assistant Planning UX Addendum (2026-03-08)

### 1. Assistant Chat planning controls

Assistant Chat planning controls must expose both **Plan** and **Deep Plan** as chat workflow choices.

Required controls:
- planning-mode selector entry for `Plan`
- planning-mode selector entry for `Deep Plan`
- plan strategy sidecar on each of the two planning entries (`Plan ▶`, `Deep Plan ▶`)

Plan strategy contract:
- control type: a submenu sidecar on the primary mode entry with fixed-width sprout rows, beside the persistent `Grill Me` check under Deep Plan (F3-531)
- Plan strategies: `Quick`, `Standard` (default), `Thorough`
- Deep Plan strategies: `Thorough` (default), `Exhaustive`, `BrainStorm`
- selecting a strategy fixes it before the Plan is created; `Light`, `Balanced` and `Comprehensive` are retired labels and survive only as migration read aliases for the three regular strategies (`Plans/Assistant_Plan_Runtime.md` sections 3 and 7)
- tooltip/help copy must explain that Deep Plan is more intensive than Plan at the same strategy

### 2. Plan vs Deep Plan visible behavior

**Plan** UI expectations:
- lightweight plan artifact in thread
- sticky plan panel remains visible in chat
- normalized TODO list is visible before approval
- users may revise TODO structure before approval
- execution begins only after explicit approval

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md

**Deep Plan** UI expectations:
- richer planning artifact opens in a preview-capable document/editor surface
- the same normalized TODO contract remains visible in the thread plan panel
- document review, annotations, and targeted revision remain available
- Deep Plan remains more intensive than Plan at the same PT

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/PRD_Builder.md#PRDB-014, ContractName:Plans/Crosswalk.md

**Shared TODO tracker rules:**
- the sticky plan panel is the authoritative TODO tracker
- inline chat updates are milestone-style, not a competing tracker
- TODO statuses support at least `pending`, `in_progress`, `completed`, `blocked`, and `skipped`
- the same TODO identity must survive single-agent, subagent, and crew execution
- plan state changes must remain visible and restorable: the one Plan card control reads `Build`, `Building…`, `Completed` or `Canceled` with no fifth label, `control_state` is `build` or `building` while a Plan is current, and `superseded` is not a state, label or relationship (APR-005, APR-007)

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

### 3. Deep Plan review in editor / Embedded Document Pane

Deep Plan documents reuse the Embedded Document Pane annotation/revision contract.

Required behavior:
- highlight text -> annotation action palette
- annotation markers in margin + annotation list/drawer
- `Resubmit with Annotations` launches targeted revision for the plan document by dispatching `cmd.prd_builder.revision.resubmit` (DL-2602)
- deterministic annotation re-anchoring after edits
- no silent annotation loss
- no automatic Multi-Pass Review requirement before plan approval/execution

The plan document may contain:
- headings
- lists / tables
- fenced code blocks
- Mermaid diagrams
- file paths / references
- validation and rollout notes

### 4. Assistant recommendation card for Planning Wizard

When Assistant Chat or Deep Plan recommends the Planning Wizard, show a visible recommendation card rather than silently switching surfaces.

Required card content:
- reason summary (for example: `This looks like a substantial feature/enhancement that would benefit from the interview + orchestrator flow.`)
- primary CTA: `Add a new Feature or Enhancement`
- secondary action: `Stay in Chat` / `Not now`

Optional supporting copy may mention:
- that Planning Wizard can prune irrelevant topics automatically
- that imported plan/chat context will be carried into the wizard

### 5. Post-acceptance wizard handoff surface

If the user accepts the recommendation:
- switch to the Planning Wizard intake/interview flow
- show a visible imported-context banner (`Imported from Assistant Chat` or `Imported from Deep Plan`)
- show whether a plan artifact was included
- show the imported goal/scope summary

Recommended imported-context panel contents:
- user goal
- scope summary
- included plan yes/no
- open questions count
- `has_gui` hint when known

If a project is already active, the wizard should open on the preloaded feature/enhancement path rather than on a blank intent picker.

### 6. Non-goals

- Do not copy external GUI layout from OpenCode, Cursor, VSCode, or other tools.
- Do not auto-create repo files for planning artifacts without explicit user action.
- Do not silently redirect the user from chat into the wizard.

### 7. Acceptance criteria

- Assistant Chat visibly exposes both Plan and Deep Plan.
- Strategy is shown for both planning overlays: `Quick`, `Standard` and `Thorough` under Plan, `Thorough`, `Exhaustive` and `BrainStorm` under Deep Plan.
- Deep Plan documents open in a preview-capable editor/document surface and support durable annotations plus targeted revision.
- When the wizard is recommended, the user sees an explicit CTA and can decline without leaving chat.
- Accepting the CTA opens the Planning Wizard intake/interview flow with visible imported context.
- Planning documents continue to use the shared markdown/mermaid rendering and source-canonical rules already defined elsewhere in the spec.
