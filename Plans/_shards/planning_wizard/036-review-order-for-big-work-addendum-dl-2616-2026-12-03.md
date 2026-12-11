# Shard 036: Review order for big work addendum (DL-2616, 2026-12-03)

Source: `Plans/Planning_Wizard.md`

Source lines: L6437-L6563

Source SHA256: `7dcb3cd403dc4f2d64c5fb8c74341bb3c1eef5588346f46995e7b8ffdc013674`

---

## Review order for big work addendum (DL-2616, 2026-12-03)

On the evening of 2026-12-02, Jared set the order of the last review for big work in his agent process and added "And I want to make sure nits dont block us." He then chose that the plans the Planning Wizard writes for users carry the same order, by roles, and wrote "The user can specify what models review for these rounds." On 2026-12-04 he chose on card WF21 that the reviewer that finds a lot reads big work once and a different reviewer confirms that its findings were fixed. Plans/Decision_Log.md#DL-2616 records his words. This unit adds that order to the verification the plan records under DL-2615 and changes no earlier unit.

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

  A finding matters when it shows a wrong result, a crash, lost work, a security hole, a decision of the user's
  broken, the feature unfinished, or the feature or its look made worse. Only a finding that is shown under PWIZ-126
  and matters can start a fix, the check of the wide reader's findings, a fresh start or a hold. A fault older than
  the commit the work started from, that no acceptance item and no journey needs, is listed once under PWIZ-126 and
  never matters here; a failed acceptance item or journey matters whatever its cause.

  First, the wide reader reads the whole feature once, starting from the journey's result where there is one, and
  hunts for faults. It returns findings and gives no verdict. Its read is not one of the final review's rounds and
  never repeats, also not after a fresh start. Beside it, the better-way reader reads the feature once for better ways
  to build it. It gives no verdict, never blocks and never starts the check of the wide reader's findings. A
  suggestion that is taken becomes work of its own, and a big one reaches the user as a choice before the fixes and
  the final review. Where an acceptance item claims speed or memory, the better-way reader also looks for speed and
  memory gains there and gives each one as numbers measured before and after on the same workload and the same
  computer. A speed or memory number that an acceptance item states is held by that item's own check, not by this
  read.

  Second, the check of the wide reader's findings runs only when its read left a finding that is shown and matters.
  Otherwise this part is skipped whole and the final review starts next. Those findings become fixes first, and the
  model that did the wide read never makes a fix for one of them. After those fixes, two reads start together. The
  confirmer is given only the wide reader's findings and the fixes made for them. For each finding it answers fixed or
  not fixed with PWIZ-126 evidence, or marks it not shown, and it raises nothing else; anything else it hands in is
  listed and starts no fix. A finding marked not shown closes nothing and starts no fix. Beside it, one of the two
  verdict reviewers reads the whole feature fresh and hunts for faults. A finding answered not fixed, or a finding
  from the fresh read that is shown and matters, becomes a fix the same way. Neither read repeats.

  Third, the final review gives the verdict. The two verdict reviewers each read the whole feature. It runs for up to
  three rounds. Rounds after the first read only the fix, and a round that ends with no finding that matters open from
  either reviewer ends it. Its first round also confirms the fixes the check asked for and any finding the confirmer
  marked not shown.

  Small findings never block. Findings about style, naming or structure and unproven what-ifs are listed once under
  PWIZ-126. What an earlier reader of the feature listed as not blocking is handed to later readers as already listed,
  and they do not raise it again. A repeat starts no fix and no round.

  At the final review's round limit, if every open finding needs made-up or impossible input, the feature passes and
  each finding is recorded with its reason. If a real finding is still open, the fixes for the open findings are
  rebuilt from one combined brief and the final review starts over once with fresh rounds, without the wide read or
  the check. If a real finding is open after that, the feature is reported blocked with its open findings under
  PWIZ-128, never done. Only a reviewer's pass is limited this way: the user's own decision to accept the feature with
  findings open ends the review, and the feature's summary records that decision in the user's words and lists each
  open finding.

  A feature that crosses a risky contract under PWIZ-111 waits for the user's yes to the final review's result only
  where the user has turned on an approval of Plans/human-in-the-loop.md that covers it, and it waits at that
  approval's decision point. Approvals stay off by default, as Plans/human-in-the-loop.md#HITL-014 says, so by default
  the feature is finished without the user's yes, and its summary says so in plain words: "This feature touched
  something risky. It was finished without your yes because approvals are turned off." No part of this order depends
  on a person deciding mid-run, as Plans/Decision_Policy.md section 4 requires.

  No model gives a verdict on its own work. In the final review, every unit of the feature, fixes included, is read by
  at least one verdict reviewer that built none of it. Nobody confirms a fix it built. The model chosen as wide reader
  never takes the confirmer's seat, though a stand-in that did the wide read in its place may still confirm. No model
  holds both seats of a pair: the confirmer and the fresh reader in the check, or the two verdict reviewers in one
  round. Each role has a stand-in that takes its seat when the role's model is unavailable or barred by these rules,
  as when the user picks one model for both verdict reviewers. When the user's models are too few for these rules, as
  with a single model, fresh sessions of the available models take the seats and the feature's summary says which rule
  could not be met.

  The plan names the roles, the wide reader, the better-way reader, the confirmer and the two verdict reviewers, and a
  stand-in for each, never a model. The user chooses the model for each of them in the one Default models list of
  Plans/Settings_System.md#SSYS-077, and Plans/Settings_System.md owns how that list offers them. A role the user
  leaves blank uses the model of the Checking finished work job of MS-109, and that job, if blank too, follows
  MS-109's own rule. The Planning Wizard asks no question about them under PWIZ-115. Plans/Models_System.md owns how
  each role resolves to a model, under the Auditor Model of MS-110, and the Auditor's audit-to-repair loop that runs
  this order. A role left with no usable model leaves the work blocked as MS-109 says, never passed. The gates for
  user projects in Plans/Progression_Gates.md own the check that each part ran in order. The plan's verification
  section records this order with Stage 4 of PWIZ-123. The Planning Wizard's own audits of plan text keep the bounded
  review of PWIZ-028.
gui_related: false
gui_classification_reason: The roles reach the user only in the existing plan review and the feature's summary; the model for each role is chosen in Settings' Default models list, which Plans/Settings_System.md owns.
depends_on: [DL-2616, PWIZ-111, PWIZ-114, PWIZ-115, PWIZ-123, PWIZ-125, PWIZ-126, PWIZ-128, HITL-014]
unblocks: []
acceptance_criteria:
  - "For each feature whose journey crosses more than one compiled unit or that crosses a risky contract under PWIZ-111, the plan records the order after each unit's own review and any PWIZ-125 replay the feature needs: the wide reader's single read with the better-way reader once beside it, the check of its findings only when it left a shown finding that matters, and a final review by two verdict reviewers in up to three rounds that gives the verdict."
  - "In the check, the confirmer answers only on the wide reader's findings and their fixes, with fixed, not fixed or not shown, while one verdict reviewer reads the whole feature fresh, and neither read repeats."
  - "The plan names the wide reader, the better-way reader, the confirmer, the two verdict reviewers and a stand-in for each, and names no model; the models come from the one Default models list of SSYS-077, a blank role uses the model of the Checking finished work job of MS-109, which follows MS-109's own rule when it is blank too, and the wizard asks the user nothing about them."
  - "Only a finding with PWIZ-126 evidence that shows a wrong result, a crash, lost work, a security hole, a decision of the user's broken, the feature unfinished, or the feature or its look made worse starts a fix; findings about style, naming or structure, unproven what-ifs, an old fault that no acceptance item and no journey needs, which PWIZ-126 lists once, findings already listed as not blocking and the better-way reader's suggestions never block or start a round, while a failed acceptance item or journey stays open whatever its cause."
  - "No model gives a verdict on work it built or confirms a fix it built, the model chosen as wide reader never takes the confirmer's seat, no model holds both seats of a pair, and too few models leave fresh sessions in the seats with the summary naming the unmet rule."
  - "At the round limit, made-up-input findings alone let the feature pass with their reasons recorded; a real open finding gets one fresh start of the final review and, if still open, the feature is reported blocked, never done, unless the user accepts it with the findings open and the summary records that decision in the user's words."
  - "A feature that crosses a risky contract waits for the user's yes to the final review's result only where the user has turned on an approval under Plans/human-in-the-loop.md that covers it; with approvals off, the default, it is finished without one and its summary says in plain words that it touched something risky and was finished without the user's yes."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2616
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, section 2 bullets \"The review order for big work\" and \"Less Astra, and one review rule everywhere\" (card WF21), section 4 (level two for Feature and Risky work) and section 4b, rule 5 (what matters); SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161"
  - "/mnt/Cursor/agent-reports/v1/writers/vm.t3-97774136/cards/vm.t3-97774136--WIZ-REVIEW-ORDER.json (Jared answered option A); SHA-256 245852e05fc0b60fb28b2b4e6151a55604c78376a31673f67f13e3faadcb355f"
  - "pm-mail 1209172123-a802 (opus-typed-decisions, 2026-12-09): option B for the yes that ends risky work, decided under Plans/Decision_Policy.md section 2"
preserved_exact_tokens:
  - "wide reader"
  - "better-way reader"
  - "confirmer"
  - "verdict reviewers"
negative_constraints:
  - Do not name a model in the plan's review order or ask the user which model reviews.
  - Do not repeat the wide reader's read or the confirmation, or count either as a round of the final review.
  - Do not give the confirmer's seat to the model chosen as wide reader or to a model that built one of the fixes it confirms.
  - Do not let a finding already listed as not blocking, or a suggestion of the better-way reader, block a later round.
  - Do not make a risky feature wait for a person while the user's approvals are off.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2616, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Settings_System.md#SSYS-077, ContractName:Plans/Models_System.md#MS-109, ContractName:Plans/Models_System.md#MS-110, ContractName:Plans/human-in-the-loop.md#HITL-014, PolicyRule:Decision_Policy.md§4
