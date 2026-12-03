# Shard 036: Review order for big work addendum (DL-2616, 2026-12-03)

Source: `Plans/Planning_Wizard.md`

Source lines: L6392-L6487

Source SHA256: `19d348cc39d0720f1a7809797e1483e2b10b330a7187f672fca88a1ec09a47d6`

---

## Review order for big work addendum (DL-2616, 2026-12-03)

On the evening of 2026-12-02, Jared set the order of the last review for big work in his agent process and added "And I want to make sure nits dont block us." He then chose that the plans the Planning Wizard writes for users carry the same order, by roles, and wrote "The user can specify what models review for these rounds." Plans/Decision_Log.md#DL-2616 records his words. This unit adds that order to the verification the plan records under DL-2615 and changes no earlier unit.

### PWIZ-129 - The Last Review Of A Big Feature: One Wide Read, Then Two Verdict Reviewers In Up To Three Rounds

```yaml
plan_unit_id: PWIZ-129
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  For a big feature, the plan records the order of its last review by roles, never by model. A feature is big when its
  journey under PWIZ-114 crosses more than one compiled unit of work, or when it crosses a contract that PWIZ-111
  records as risky. Every other feature keeps its units' own reviews and the Auditor's ordinary loop.

  Each unit of work keeps the review it gets while it is built, and that review is the first step of the order. No new
  pass of that kind runs over the finished feature. The rest runs on the finished feature, on the build that joins its
  units, after the independent replay of PWIZ-125 where the feature has a journey that needs one, in three parts.

  First, the wide reader reads the whole feature once, starting from the journey's result where there is one, and
  hunts for faults. It returns findings and gives no verdict. Its read is not one of the final review's rounds and
  never repeats.

  Second, the check of the wide reader's findings runs only when its read left a finding that is shown under PWIZ-126
  and matters. Otherwise this part is skipped and the final review starts next. The findings that matter become fixes
  first, and the model that did the wide read never makes a fix for one of them. After those fixes, two reads start
  together. The wide reader, or its stand-in, is given only its own findings and the fixes made for them. It answers
  fixed, not fixed or not shown for each one and raises nothing else. Beside it, one of the two verdict reviewers
  reads the whole feature fresh. A finding answered not fixed, or a finding from the fresh read that is shown and
  matters, becomes a fix the same way.

  Third, the final review gives the verdict. The two verdict reviewers each read the whole feature. It runs for up to
  three rounds. Rounds after the first read only the fix, and a round that ends with no finding that matters open from
  either reviewer ends it. Its first round also confirms the fixes the check asked for and any finding the wide reader
  answered not shown.

  Small findings never block. Findings about style, naming or structure and unproven what-ifs are listed once under
  PWIZ-126. What an earlier reader of the feature listed as not blocking is handed to later readers as already listed,
  and they do not raise it again. A repeat starts no fix and no round. Only a finding that carries its PWIZ-126
  evidence can block.

  At the final review's round limit, if every open finding needs made-up or impossible input, the feature passes and
  each finding is recorded with its reason. If a real finding is still open, the fixes for the open findings are
  rebuilt from one combined brief and the final review starts over once with fresh rounds, without the wide read or
  the check. If a real finding is open after that, the feature is reported blocked with its open findings under
  PWIZ-128, never done.

  No model gives a verdict on its own work. In the final review, every unit of the feature, fixes included, is read by
  at least one verdict reviewer that built none of it. Nobody confirms a fix it built, and no model holds both verdict
  seats in one round. Each role has a stand-in that takes its seat when the role's model is unavailable or barred by
  these rules, as when the user picks one model for both verdict reviewers. When the user's models are too few for
  these rules, as with a single model, fresh sessions of the available models take the seats and the feature's summary
  says which rule could not be met.

  The plan names the three roles, the wide reader and the two verdict reviewers, and a stand-in for each, never a
  model. The user chooses the model for each of them in the one Default models list of
  Plans/Settings_System.md#SSYS-077, and Plans/Settings_System.md owns how that list offers them. A role the user
  leaves blank uses the Checking finished work job of MS-109. The Planning Wizard asks no question about them under
  PWIZ-115. Plans/Models_System.md owns how each role resolves to a model, under the Auditor Model of MS-110, and the
  Auditor's audit-to-repair loop that runs this order. A role left with no usable model leaves the work blocked as
  MS-109 says, never passed. The gates for user projects in Plans/Progression_Gates.md own the check that each part
  ran in order. The plan's verification section records this order with Stage 4 of PWIZ-123. The Planning Wizard's own
  audits of plan text keep the bounded review of PWIZ-028.
gui_related: false
gui_classification_reason: The roles reach the user only in the existing plan review; the model for each role is chosen in Settings' Default models list, which Plans/Settings_System.md owns.
depends_on: [DL-2616, PWIZ-111, PWIZ-114, PWIZ-115, PWIZ-123, PWIZ-125, PWIZ-126, PWIZ-128]
unblocks: []
acceptance_criteria:
  - "For each feature whose journey crosses more than one compiled unit or that crosses a risky contract under PWIZ-111, the plan records the order after each unit's own review and any PWIZ-125 replay the feature needs: the wide reader's single read, the check of its findings only when it left a shown finding that matters, and a final review by two verdict reviewers in up to three rounds that gives the verdict."
  - "The plan names the wide reader, the two verdict reviewers and a stand-in for each, and names no model; the models come from the one Default models list of SSYS-077, a blank role uses the Checking finished work job of MS-109, and the wizard asks the user nothing about them."
  - "Findings about style, naming or structure, unproven what-ifs and findings already listed as not blocking never block or start a round, and only a finding with PWIZ-126 evidence starts a fix."
  - "No model gives a verdict on work it built, confirms a fix it built or holds both verdict seats in one round, and too few models leave fresh sessions in the seats with the summary naming the unmet rule."
  - "At the round limit, made-up-input findings alone let the feature pass with their reasons recorded; a real open finding gets one fresh start of the final review and, if still open, the feature is reported blocked, never done."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2616
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.9, section 2 bullet \"The review order for big work\" and section 4 (level two for Feature and Risky work); SHA-256 062566870cae967b849d621cc2d9d1fbcfaec8d4fde7203d15159493bf6a64b0"
  - "/mnt/Cursor/agent-reports/v1/writers/vm.t3-97774136/cards/vm.t3-97774136--WIZ-REVIEW-ORDER.json (Jared answered option A); SHA-256 245852e05fc0b60fb28b2b4e6151a55604c78376a31673f67f13e3faadcb355f"
preserved_exact_tokens:
  - "wide reader"
  - "verdict reviewers"
negative_constraints:
  - Do not name a model in the plan's review order or ask the user which model reviews.
  - Do not repeat the wide reader's read or count it as a round of the final review.
  - Do not let a finding already listed as not blocking block a later round.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2616, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Settings_System.md#SSYS-077, ContractName:Plans/Models_System.md#MS-109, ContractName:Plans/Models_System.md#MS-110
