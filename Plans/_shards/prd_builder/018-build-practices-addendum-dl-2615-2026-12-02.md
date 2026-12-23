# Shard 018: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/PRD_Builder.md`

Source lines: L2222-L2276

Source SHA256: `874746115bcad70619a88f8f249553c4e25a5f392a331f1ece31a7789126bf89`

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
  PRD Builder keeps the user's request in the user's exact words. It stores the text of each chat message and imported
  source unchanged in the PRD ledger, with its source identity and SHA-256. PRD atoms point to the preserved text. Each
  sentence gets its account under Plans/Planning_Wizard.md#PWIZ-113 while the PRD is written. The
  same text supplied by chat and by import has the same preserved text and hash. The Approved PRD Pack carries the
  preserved text to the Planning Wizard under Plans/Planning_Wizard.md#PWIZ-113.

  Acceptance criteria in the PRD, such as AC-001 under PRDB-004, say in the user's terms what a user does and what
  they see when it works. The Planning Wizard completes each as an acceptance item with the four parts in PWIZ-113.
  PRD Builder's discovery questions under PRDB-003 are about the product. PRD Builder never asks the user to make a
  technical choice. The Planning Wizard settles technical choices without the user under PWIZ-115. If the user states
  a technical constraint, PRD Builder records it in the user's words.

  Wonderer's leads and other exploratory output become PRD requirements only if the user accepts them during the PRD
  conversation. Record that acceptance as the user's answer under PWIZ-116. The Approved PRD Pack excludes
  requirements sourced only from exploratory output.
gui_related: false
gui_classification_reason: Ledger and handoff rules behind the existing PRD Builder workspace; no new control or GUI state.
depends_on: [DL-2615, PRDB-002, PRDB-003, PRDB-004, PRDB-005, PWIZ-113, PWIZ-115, PWIZ-116]
unblocks: []
acceptance_criteria:
  - "Each chat message and imported source is kept unchanged with its source identity and SHA-256, and the same text given by chat and by import has equal preserved text and hash, carried into the Approved PRD Pack."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "exact words"
negative_constraints:
  - Do not replace the user's words with a paraphrase in the PRD ledger.
  - Do not ask the user to make a technical choice in PRD Builder.
  - Do not carry a requirement whose only source is exploratory output into the Approved PRD Pack.
owner_hints: [Plans/PRD_Builder.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/PRD_Builder.md#PRDB-003, ContractName:Plans/PRD_Builder.md#PRDB-004, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-116
