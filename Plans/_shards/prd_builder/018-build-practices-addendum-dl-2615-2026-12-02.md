# Shard 018: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/PRD_Builder.md`

Source lines: L2146-L2196

Source SHA256: `00ee765b3a113c81321ab7b9a72f2e54d7ddea42f555decc20ff8df4d84d32ca`

---

## Build practices addendum (DL-2615, 2026-12-02)

Plans/Decision_Log.md#DL-2615 records Jared's 2026-12-02 request that the build practices be Puppet Master defaults for the software it builds for users. Plans/Planning_Wizard.md#PWIZ-113, #PWIZ-115 and #PWIZ-116 carry the planning side. This unit is PRD Builder's part of the same practices. It creates no WorkNodes, NodeSeeds, executable queues or implementation files.

### PRDB-025 - The User's Words, Acceptance In The User's Terms, No Technical Choices And No Requirement From Exploration

```yaml
plan_unit_id: PRDB-025
unit_type: requirement
status: accepted
owner_doc: Plans/PRD_Builder.md
canonical_text: >-
  PRD Builder keeps the user's request in the user's exact words. Each chat message and each imported source keeps its
  text unchanged in the PRD ledger with its source identity and SHA-256, and PRD atoms point to that text instead of
  replacing it. The same request given by chat and given by import yields the same preserved text and the same hash,
  and the Approved PRD Pack carries the preserved text to Planning Wizard (Plans/Planning_Wizard.md#PWIZ-113). PRD
  acceptance criteria (AC-001 and the like, PRDB-004) state, in the user's terms, what a user does and what they see
  when it works; Planning Wizard completes them into PWIZ-113's four-part acceptance items. Discovery questions
  (PRDB-003) are product questions: PRD Builder never asks the user to make a technical choice, which Planning Wizard
  settles without the user (PWIZ-115), and a technical constraint the user states is recorded in the user's words.
  Wonderer's leads and other exploratory output become PRD requirements only when the user accepts them in the PRD
  conversation, recorded as that user's answer (PWIZ-116); a requirement whose only source is exploratory output is
  not carried into the Approved PRD Pack.
gui_related: false
gui_classification_reason: Ledger and handoff rules behind the existing PRD Builder workspace; no new control or GUI state.
depends_on: [DL-2615, PRDB-002, PRDB-003, PRDB-004, PRDB-005, PWIZ-113, PWIZ-115, PWIZ-116]
unblocks: []
acceptance_criteria:
  - "Each chat message and imported source is kept unchanged with its source identity and SHA-256, and the same request given by chat and by import has equal preserved text and hash, carried into the Approved PRD Pack."
  - "No PRD Builder discovery question asks the user to make a technical choice; a technical constraint the user states is recorded in the user's words."
  - "A requirement whose only source is exploratory output is not in the Approved PRD Pack; a lead the user accepted carries that user answer as its source."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/PRD_Builder.md, Plans/Planning_Wizard.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
preserved_exact_tokens:
  - "exact words"
negative_constraints:
  - Do not replace the user's words with a paraphrase in the PRD ledger.
  - Do not ask the user to make a technical choice in PRD Builder.
  - Do not carry a requirement whose only source is exploratory output into the Approved PRD Pack.
owner_hints: [Plans/PRD_Builder.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/PRD_Builder.md#PRDB-003, ContractName:Plans/PRD_Builder.md#PRDB-004, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-116
