# Shard 024: Whole-plan gap addendum - 2026-12-22

Source: `Plans/Orchestrator_Page.md`

Source lines: L3609-L3801

Source SHA256: `0e0fc04c305bdd59760ac22d9f8366c01c564ebf261634995a0ab800e4a508b6`

---

## Whole-plan gap addendum - 2026-12-22

### OP-050 - Weak Integration And States In The Seams Tab

```yaml
plan_unit_id: OP-050
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  Each seam in the Seams tab shows a summary of weak integration without being opened. It belongs to the compact
  row that F3-092 loads first.
  The summary groups the weak_integration concerns of the seam that are active or acknowledged under the headings
  Wiring, Workflow, State, GUI and Design. Each heading shows how many there are and the highest severity among
  them as a word.
  The heading comes from weak_integration_group of the concern record, which holds a value of OP-004's taxonomy
  (wiring, workflow, state, gui, design). concern_projection carries it over unchanged and never works one out. A
  concern whose record holds no group is counted under Not sorted yet, so that none is hidden.
  Opening a heading lists its concerns: what is wrong, which packages, who owns it, its lifecycle state and a way
  to the full record.
  A seam without such a concern says that there is
  none when a seam review of it is on record (OP-010). A seam that nobody reviewed says not reviewed, and never that
  there is no weak integration.
  A problem inside one package is shown at the seam only when it crosses the border from package to seam, a user
  can notice it, or it changes whether the seam is complete. Otherwise it stays with its package.
  Beside the summary stands the state of the seam, and of each package when the seam is opened, in the words of
  DP-068. The promotions Lane to Package, Package to Seam and Seam Completion stand apart from it with their own
  state of CV-315, so that nobody takes one for the other.
  Package to Seam tells three cases apart in words: waiting for the Seam Overseer, refused by the Seam Overseer with the
  reason, and approved.
  A blocked, revoked or reopened row shows what DP-068 asks for: the reason, who has to act and the recovery context.
  A weak_integration concern that is a minor advisory of DP-067 stands in its group with the label Advisory Concern
  Recorded and changes no state of a package or seam.
  When the projection is stale, degraded or unavailable, the row says so before it shows anything as current.
gui_related: true
gui_classification_reason: Describes what a person sees in the Seams tab.
split_recommended: false
depends_on: [DL-020, DP-067, DP-068, CV-315, SP-666, OP-002, OP-004, F3-092, RGV-008, OP-010]
unblocks: []
acceptance_criteria:
  - "A seam with two wiring concerns and one design concern shows Wiring 2 and Design 1 before anybody opens it. Wrong: one badge Weak integration."
  - "One of the two wiring concerns is acknowledged: Wiring still shows 2. When it is resolved, Wiring shows 1. Wrong: acknowledged counts as done."
  - "A concern without weak_integration_group stands under Not sorted yet and is counted. Wrong: it is missing from the summary, or the projection guesses a group."
  - "No concern stands on a seam and no seam review of it is on record: not reviewed. After a seam review without a finding it says that there is none. Wrong: a seam nobody looked at reads as free of weak integration."
  - "A slow build step inside one package that touches nobody else is not in the seam's summary. Wrong: every package problem is listed at the seam."
  - "A package shows Locally Complete, and beside it Package to Seam shows that its promotion is paused_hitl. Wrong: one label for both."
  - "Three packages have passed their gate. For one the Seam Overseer has not answered, one was refused and one was approved: Package to Seam reads differently for each of the three, and the refused one shows the reason. Wrong: refused and not answered both read draft."
  - "A minor advisory does not change the state of the seam. Wrong: the seam reads blocked."
  - "The severity of a heading is a word that a screen reader reads. Wrong: only a colour tells it."
  - "The projection is stale: the row says stale. Wrong: old numbers look current."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: weak_integration_hidden_behind_a_badge
reasoning_tier: standard
context_scope: seams_tab_weak_integration
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: seams_tab_weak_integration
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-020
  - "Plans/Decision_Log.md DL-017: Seam visibility, weak integration, and reopen policy (entry text)"
preserved_exact_tokens:
  - "OP-050"
  - "weak_integration"
  - "weak_integration_group"
  - "concern_projection"
  - "not reviewed"
  - "Advisory Concern Recorded"
  - "Wiring"
  - "Workflow"
  - "State"
  - "GUI"
  - "Design"
  - "Lane to Package"
  - "Package to Seam"
  - "Seam Completion"
negative_constraints:
  - "Weak integration must not be only a badge without visible seam summary and readable buckets."
  - "Do not show a promotion as the state of a package or seam."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-020, ContractName:Plans/Decision_Policy.md#DP-067, ContractName:Plans/Decision_Policy.md#DP-068, ContractName:Plans/Orchestrator_Page.md#OP-004, ContractName:Plans/storage-plan.md#SP-666, ContractName:Plans/FinalGUISpec.md#F3-092

### OP-051 - What Came From This Run

```yaml
plan_unit_id: OP-051
unit_type: requirement
status: accepted
owner_doc: Plans/Orchestrator_Page.md
canonical_text: >-
  The detail of a run, each row in History, Runs and the run and node detail of the Run Graph show the run-to-repo
  lineage: which worktree, branch, commits, PR, Actions runs, publish artifacts, deploy outputs and operation
  receipts came from this run, and from which attempt. They read it from SP-3204 and keep no copy.
  SP-3204 has one record for each attempt. The detail shows the attempts of the run in their order and the chain of
  each attempt under it, from the worktree to the deployment. Each link names its own identity and its state. A row
  in History sums the attempts up in one line of words and numbers, such as 2 commits, PR 41, 1 image.
  The chain keeps run-to-workflow and workflow-to-diff together: an Actions run names the attempt that started it
  and the commit or diff it ran on. These are two facts. When an attempt starts an older workflow again, the detail
  names this attempt and the older commit, and a newer commit of the attempt does not read as tested. It also shows the publish, runtime and template links and the Kubernetes rollout
  in the order of the publish chain (CRAU-012).
  Each link has a button to the panel that owns it: Open in Source Control, Open in Actions & Pipelines, Open in
  Docker Manager, or the Kubernetes or receipt view of OP-013. The panel opens on exactly this item. The way back
  works too: an item that names a run and an attempt has a button that opens that run at that attempt.
  A link that is unresolved stays in its place with the reason that SP-3204 names, and the chain then reads partial
  lineage. A category this attempt never tried reads not attempted. That is no gap and makes no chain partial.
  Nothing is left out silently and nothing is guessed.
  After a restart or a cleanup the chain is still there. A removed worktree says Removed with the date, and its
  button opens the tombstone detail that storage keeps for it (SP-082). The button finds it by the worktree_id of
  the link and never by its path.
  Three settings of the project change this view (SSYS-079). As long as nobody changes them, every link is shown and
  kept.
  How much detail: with Every link the view is as above. With One line for each attempt, each attempt is one line of
  words and numbers like the row in History, and a press on it opens its links. An unresolved link keeps its own line
  with its reason, so nothing that went wrong hides in a number.
  Kinds shown: the links of a kind that is not chosen are not listed. They are still counted in their place, such as 3
  hidden by your setting, and one of them that is unresolved still makes the chain read partial lineage.
  Keep links after a clean-up: when it is off, a removed item has no link and no button here, unless its receipt is
  held (SP-3204), and the attempt says how many are left out, such as 2 cleaned up, not kept by your setting.
  Nothing here changes a repository, a pipeline or an image.
gui_related: true
gui_classification_reason: Describes what a person sees on a run and where the buttons lead.
split_recommended: false
depends_on: [FL-020, SP-3204, OP-012, OP-013, OP-015, OP-026, RGV-001, C-042, CRAU-012, RAP-024, SP-082, SSYS-079]
unblocks: []
acceptance_criteria:
  - "Attempt 1 made one commit and failed, attempt 2 made two commits and PR 41: the detail shows one commit under attempt 1, two commits and PR 41 under attempt 2, and the row in History says 3 commits, PR 41. Wrong: three commits without a word about the attempt."
  - "PR 41 opens in Source Control on PR 41. Wrong: the panel opens on its last view."
  - "PR 41 came from attempt 2: its button in Source Control opens this run at attempt 2. A PR that names no run has no such button. Wrong: the run opens at its last attempt, or there is no way back."
  - "An Actions run names the attempt that started it and the commit it ran on. Wrong: a workflow run without its diff."
  - "Attempt 2 makes a new commit and starts the workflow of attempt 1 again: the Actions run stands under attempt 2 and names the commit of attempt 1. Wrong: the new commit reads as tested."
  - "The run never tried to publish: publish reads not attempted and the chain is complete. Wrong: partial lineage."
  - "A push was tried and its result is not known: the link is unresolved with its reason and the chain reads partial lineage. Wrong: not attempted."
  - "The Run Graph shows the same chain for a node of this run, with the rollout in Kubernetes. Wrong: only History knows it."
  - "The receipt of a push names no run: no run claims that push. Wrong: the run with the nearest time gets it."
  - "The worktree was removed last week: the row still names it with Removed and the date, and its button opens the tombstone detail. Wrong: the whole chain is gone."
  - "Another worktree uses the path of the removed one today: the button still opens the tombstone detail of the removed one. Wrong: it opens the other checkout."
  - "Without permission for the repository the link says no permission, and with the forge out of reach it says not reachable. Wrong: it looks as if there were no commit."
  - "Nobody has changed the three settings: every link of every attempt is shown, and a removed worktree still says Removed with the date. Wrong: a default hides one."
  - "How much detail is One line for each attempt, and attempt 2 made two commits, PR 41 and a push whose result is not known: one line says 2 commits, PR 41, the push stands under it with its reason, and a press on the line shows all its links. Wrong: the unknown push is only a number."
  - "Kinds shown leaves out builds and published images, and the attempt made 2 of them: it reads 2 hidden by your setting. One of them failed: the chain still reads partial lineage. Wrong: the images are missing and nothing says so."
  - "Keep links after a clean-up is off, and the worktree and one image of an attempt were cleaned up: it reads 2 cleaned up, not kept by your setting, and commits and PR open as before. Wrong: they are gone without a word."
  - "The same clean-up, but the receipt of the image is held: the image keeps its link and its button, and it reads 1 cleaned up, not kept by your setting. Wrong: the setting hides a link whose proof is held."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: run_outputs_cannot_be_traced
reasoning_tier: standard
context_scope: run_to_repo_lineage_view
implementation_surfaces:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
node_compile_hint:
  mode: run_to_repo_lineage_view
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 22: B, three settings now"
  - "Plans/feature-list.md#FL-020, section Orchestration and recovery"
preserved_exact_tokens:
  - "OP-051"
  - "run-to-repo lineage"
  - "Actions runs"
  - "operation receipts"
  - "run-to-workflow"
  - "workflow-to-diff"
  - "Open in Source Control"
  - "Open in Actions & Pipelines"
  - "Open in Docker Manager"
  - "unresolved"
  - "partial lineage"
  - "hidden by your setting"
  - "not kept by your setting"
  - "not attempted"
negative_constraints:
  - "Do not join an output to a run by time or by name."
  - "Do not mint a second receipt or navigation owner."
  - "Do not call a chain partial because a step was never attempted."
owner_hints:
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/feature-list.md#FL-020, ContractName:Plans/storage-plan.md#SP-3204, ContractName:Plans/Orchestrator_Page.md#OP-013, ContractName:Plans/Orchestrator_Page.md#OP-026, ContractName:Plans/Run_Graph_View.md#RGV-001, ContractName:Plans/Crosswalk.md#C-042, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-012
