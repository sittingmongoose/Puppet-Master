# Shard 160: Whole-plan gap addendum - 2026-12-22

Source: `Plans/storage-plan.md`

Source lines: L80369-L80489

Source SHA256: `b4cf4050ffd530e6a6eb803d3792fe38c17ca46818f82f396e05804a58fa2be0`

---

## Whole-plan gap addendum - 2026-12-22

### SP-3204 - Run-To-Repo Lineage Join

```yaml
plan_unit_id: SP-3204
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  run_repo_lineage joins, for each attempt of a run, what the receipts of that attempt say about the world outside
  of Puppet Master. It is a redb_projection with the key run_repo_lineage.v1:{project_id}:{run_id}:{attempt_id}. It
  owns no fact and is built again from its sources at any time.
  Its sources are the receipts of the attempt (the attempt_receipt value of EP-103, found by orchestrator.receipt.{run_id}.{attempt_id},
  SP-043) with their workflow_refs, docker_refs and kubernetes_refs, the SCM lineage of SP-079 and the attempt record
  of SP-081 with the repo, worktree, branch, head and PR refs, the publish chain of CRAU-012, and for a removed
  worktree its tombstone (SP-082). What a commit, a pipeline run, an image or a rollout is stays with them.
  The record names project_id, run_id, attempt_id, and node_id, package_id, lane_id and worktree_id where they
  exist, and holds an ordered list of links.
  A link has a category, the ref of the record or outside object it names, the receipt_ref that proves it, a state
  and observed_at. The categories are SCM (worktree, branch, commits and PR), Actions, publish (build, publish result and
  template repository), runtime, and Kubernetes. The link of an Actions run also names the commit or diff it ran on.
  That is the tested_revision_ref of its receipt and never the newest commit of the attempt that started it. A rerun
  keeps the commit of the older run (GI-010).
  The states are resolved, unresolved, not_attempted and removed. An unresolved link has one reason: failed, blocked,
  not_found, no_permission, not_reachable or result_unknown. failed and blocked are the words of the publish chain
  (CRAU-012): the step was tried and brought no result, or it was held back. An Actions run whose tests failed is
  there, so its link is resolved.
  The chain of an attempt is complete when each category that the attempt tried is resolved or removed, and partial
  otherwise. A category that is not_attempted makes no chain partial. SP-079 keeps the same two words for its own part.
  A receipt that names no run and attempt is joined to none. Time, branch name and author are never used to guess one.
  After a restart the join is built from the saved receipts, so it knows exactly what they know.
  Cleanup of a worktree, a run directory or an artifact turns its link to removed with the time and keeps the
  identities. The time is the one that the record of the cleanup holds, for a worktree its tombstone, so a join that
  is built again has it too. A worktree is found by its worktree_id and never by its path. The record lives as long as its receipts do, under their retention and their holds, and goes with them.
  When a source cannot be reached, its links keep their last observed_at and read unresolved. The rest of the chain
  stays usable. After the join was built again, observed_at is the time of the receipt until the source answers.
  Lineage detail level, derived artifact category visibility and retain after cleanup are the three values that
  shape the view, and SSYS-079 owns their rows. The first two change only what is shown and never the record.
  Retain after cleanup is on by default, and then a removed link stays as above. When it is off, a link that is
  removed leaves the record, and the record keeps for each category the number of links that left. A category that has
  only such links counts as removed, so no chain becomes partial by the setting. The record is always what its sources and this
  value give. So a join that is built again leaves the same links out, and when the value is on again they come back
  from the receipts and tombstones. A link whose receipt is held stays in either case.
  That is all the setting reaches. No setting shortens or deletes an event, a receipt, a tombstone, an attempt record
  or any other proof that a gate or a finished WorkNode needs.
  The family is registered in Plans/storage_value_registry.json in the form SP-231 sets before the first record is
  written. It holds no token, no address with a secret and no file content.
gui_related: false
gui_classification_reason: Defines a stored join; OP-051 owns how it is shown.
split_recommended: false
depends_on: [FL-021, SP-043, SP-079, SP-038, SP-231, SP-251, CRAU-012, C-042, RAP-024, SP-081, SP-082, EP-103, GI-010, SSYS-079]
unblocks: []
acceptance_criteria:
  - "An attempt makes a commit, opens a PR and starts an Actions run on that commit: one record with three resolved links in that order, each with its receipt, and the Actions link names the commit. Wrong: three records nobody has joined."
  - "The program stops after the receipt is saved and before the join is: after the restart the join is built from the receipt and has the link. Wrong: the link is missing for good."
  - "The join is deleted and built again: the same links are there. Wrong: it held something that no receipt holds."
  - "The rebuilt view is deleted and the program restarted: the same history is there, with commits, PR, Actions run and the commit it tested, image and rollout, also for an attempt whose worktree was cleaned up before. That worktree reads removed with the same time. Wrong: a workflow, an image or a rollout is missing."
  - "Attempt 2 makes a new commit and starts the workflow of attempt 1 again: the Actions link stands under attempt 2 and names the commit of attempt 1. Wrong: the new commit of attempt 2 reads as tested."
  - "The path of a removed worktree is used again by another worktree: the link keeps the worktree_id and the tombstone of the removed one. Wrong: it points to the worktree that uses the path today."
  - "A push from outside has no run in its receipt: no record names it. Wrong: it is joined to the run that used this branch last."
  - "An attempt makes a commit and never publishes: publish is not_attempted and the chain is complete. Wrong: partial."
  - "A push was attempted and its result is not known: unresolved with result_unknown, and the chain is partial. Wrong: complete."
  - "A publish failed and the rollout after it was blocked: both links are unresolved, one with failed and one with blocked, and the chain is partial. Wrong: not_attempted, or complete."
  - "The worktree is cleaned up: its link reads removed with the time, and commits and PR are still named. Wrong: the record is deleted with the worktree."
  - "The forge cannot be reached: the PR reads unresolved with not_reachable and its last observed_at, and the commits stay resolved. Wrong: the whole chain is empty."
  - "The receipts of a run are held: its join is kept as long as they are. Wrong: deleting the project removes the join under a hold."
  - "Nobody has changed the three values: every link is in the record and shown, also after a clean-up. Wrong: a default hides or removes one."
  - "A category is hidden and shown again: the record did not change and the same links are there. Wrong: they were deleted."
  - "Retain after cleanup is off and the worktree of an attempt is cleaned up: its link leaves the record, the number of links that left SCM is 1, commits and PR are still named and the chain is complete. The value is switched on: the worktree link is back and reads removed with the time of its tombstone. Wrong: it is lost for good, or the chain reads partial."
  - "The join is deleted and built again while retain after cleanup is off: the same links are left out. Wrong: they are back although nobody changed the value."
  - "Retain after cleanup is off and the receipt of a removed link is held: the link stays. Wrong: a hold is bypassed by a setting."
  - "The same run is cleaned up once with retain after cleanup on and once with it off: its events, receipts, tombstones, attempt records and the proof its gates name are byte for byte the same. Wrong: the setting deleted one of them."
  - "A write before the family is registered is refused. Wrong: an unregistered record is saved."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: run_lineage_lost_or_invented
reasoning_tier: high
context_scope: run_repo_lineage_record
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
node_compile_hint:
  mode: run_repo_lineage_record
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 22: B, three settings now"
  - "Plans/feature-list.md#FL-021, section State and commands"
preserved_exact_tokens:
  - "SP-3204"
  - "run_repo_lineage"
  - "run_repo_lineage.v1:{project_id}:{run_id}:{attempt_id}"
  - "redb_projection"
  - "lineage detail level"
  - "derived artifact category visibility"
  - "Retain after cleanup"
  - "receipt_ref"
  - "unresolved"
  - "not_attempted"
  - "not_found"
  - "no_permission"
  - "not_reachable"
  - "result_unknown"
  - "failed"
  - "blocked"
  - "tested_revision_ref"
  - "removed"
negative_constraints:
  - "Do not hide known lineage because the chain is not complete."
  - "Do not let a setting shorten or delete an event, a receipt, a tombstone, an attempt record or a proof."
  - "Do not call a chain complete while an attempted step has no known result."
  - "Do not make this join the owner of a receipt, a commit, an image or a rollout."
owner_hints:
  - Plans/storage-plan.md
  - Plans/Orchestrator_Page.md
  - Plans/Settings_System.md
```

ContractRef: ContractName:Plans/feature-list.md#FL-021, ContractName:Plans/storage-plan.md#SP-043, ContractName:Plans/storage-plan.md#SP-079, ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-251, ContractName:Plans/Orchestrator_Page.md#OP-051, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-012, ContractName:Plans/Crosswalk.md#C-042
