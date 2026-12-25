# Shard 040: What waits for what in a build (2026-12-23)

Source: `Plans/Planning_Wizard.md`

Source lines: L7269-L7358

Source SHA256: `131c82d0bab75c67d2e72b4469a2fddcdffc8aaa4f07c1091006b8d3a23efaec`

---

## What waits for what in a build (2026-12-23)

### PWIZ-156 - Strands Side By Side And A File Of Its Own For Shared Code

In a rehearsal of December 23 eight pieces of work stood in one line, because each changed the same style sheet. Most of
them needed nothing from the one before. This unit says when one piece may wait for another, and where code goes that
two pieces need.

```yaml
plan_unit_id: PWIZ-156
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says which unit of work waits for which, and whether it waits to start or only to complete. Every wait makes
  the build longer, so each one needs a cause.

  A unit waits to start for another one for four causes and no other. It calls code that the other makes. It changes a
  result that the other promised. A standing rule puts the other before it, such as the setup of the basic checks
  (Plans/Automated_Testing_System.md#ATS-407) or a driver (PWIZ-117). Or both change one file that cannot be divided;
  where a file can be divided, a unit waits for one of the other causes, never only because both change the same file.
  A unit that can be built beside another one, but has a check or a journey that needs the result of that one, waits
  only to complete. Beside every WorkNode that waits, the plan names the cause: the function, the promise, the rule or
  the file for a wait to start, the check or the journey for a wait to complete. A wait without such a name comes out
  before the plan freezes.

  Where two groups of units need nothing from each other beyond what already stands, the plan makes them two strands,
  gives each its own files and joins them in one later unit. A file that both strands would change, such as a style
  sheet or a list of packages, is planned away: what both need in it is made in one unit before them, what one strand
  needs goes into a file of that strand, and what fits only into the common file goes into the unit that joins them.

  Two units that change one file are put in order without another cause only where that file cannot be divided. There
  are two such files. One is an old file of an existing project that cannot be divided without moving old code, which
  PWIZ-118 allows only for a failing example. The other is a file the user asked for as one file, such as a script:
  there the file is the product. The plan names the file as the reason, and for the second kind the user's words too. A
  file the product only happens to have, such as the style sheet of a website, is neither.

  Code that two parts need gets a file of its own, and the plan names the file, the exact function and the unit that
  makes it. It is made once, before every unit that uses it. The first unit that needs it makes it when each of the
  others waits to start for that unit for another cause too. Otherwise a unit of its own makes it before all of them,
  so that no strand waits for another one because of it. The units that use it never change what it does, and each
  lists it on its must-call list (PWIZ-130). The file of one part's own rules is no place for it, because then the
  other part hangs on every change there. A later unit that needs the function to do something else changes a promise of the unit
  that made it, so it waits to start for that unit and for every other unit that calls the function as it was, and
  the plan names the promise.
  A wall of PWIZ-118 stays a wall: the file lies where both parts may call it, and the place that holds only types and
  contracts holds no function. Where no such place exists, one side asks the other at run time.

  The planning run settles all this without a question to the user (PWIZ-115). How a wait becomes an order between
  requests is owned by Plans/Plan_To_Node_Compilation.md#PNC-016.
gui_related: false
gui_classification_reason: Order and files of the units are planning output shown in the existing plan review.
split_recommended: false
depends_on: [PWIZ-115, PWIZ-117, PWIZ-118, PWIZ-130]
unblocks: []
acceptance_criteria:
  - "The list of goods stands. The rules for an order have one file and one page, the rules for the goods another file and page, and neither calls the other. The plan shows two strands that start together and one later unit that joins them. Wrong: a unit of the goods waits to start for a unit of the orders and calls nothing of it, because both change one style sheet."
  - "The member page is built beside the list and the form, each in files of its own. Its journey goes through all three, so it completes after both, and the plan names that journey. Wrong: the page starts only after both, or its wait is struck because it calls none of their code."
  - "A unit that calls another unit's function waits to start for it, and the plan names the function with its file beside it. A unit that changes a refusal another unit promised waits to start for that unit, and the plan names the promise. Wrong: the plan says only that the one comes after the other."
  - "Orders and goods both refuse a text of more than 80 characters. The plan names one file for this, the function and the unit that makes it, before both. Wrong: the function lies in the file with the rules for the goods, so the orders read a file that is being changed beside them, or each part writes its own."
  - "The page that changes an order opens it with a function of the page that takes orders, so its unit waits for that one anyway. Both also write a price in the same way. The unit of the page that takes orders makes the file with that function, and no unit is added for it. When the page of the goods, which waits for neither, writes prices too, a unit of its own makes the file before all three. Wrong: the page of the goods waits for the orders only because the price is written there."
  - "Orders and goods each need one more package in the project's list of packages. One unit before them adds both, and they start together. Wrong: the second waits to start for the first because of the list."
  - "Two faults of an existing project sit in one old file. The two units are put in order and the plan names the file. Wrong: both change the file at the same time, or the file is divided for this without a failing example."
  - "The user asks for one script in one file, with two subcommands that need nothing from each other. The script stays one file, its two units stand in order, and the plan names the file and the user's words. Wrong: the plan makes more files that nobody asked for, or names a function as the reason that neither of them calls. The style sheet of a website is no such file, and each strand gets its own."
  - "A later unit raises the limit of 80 characters in the shared function and calls that function itself. It waits to start for the unit that made it and for the orders and the goods, which call it too. Wrong: it waits for every unit that calls the function, itself included, and never starts."
  - "The first feature unit waits to start for the setup of the basic checks although it calls nothing of it, and the plan names that rule. Wrong: they start together."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: needless_chain_or_shared_file_race
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Two rules for cutting work from the rehearsal of the second kit, 2026-12-23 (pm-mail 1223112839-406f, /mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/kit2-two-rules.txt). Both come from reading that plan. No build has yet shown how much time they save."
  - "Second reading of plan change B, 2026-12-23, points 11 and 16 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "never only because both change the same file"
  - "strands"
  - "a file of its own"
negative_constraints:
  - Do not let a unit wait to start for another one without the name of the function, the promise, the standing rule or the one file that cannot be divided.
  - Do not let a unit wait to complete for another one without the name of the check or the journey that needs its result.
  - Do not let two units that may run at the same time change one file.
  - Do not put code that two parts need into the file of one part's own rules.
  - Do not ask the user about strands or files.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-130, ContractName:Plans/Automated_Testing_System.md#ATS-407, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042
