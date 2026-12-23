# Shard 036: Whole-plan gap addendum - 2026-12-22

Source: `Plans/WorktreeGitImprovement.md`

Source lines: L8142-L8231

Source SHA256: `e67a9969a2170fdc202016596ab15156f2dea637f542c9ec4b5e00260bf8fc46`

---

## Whole-plan gap addendum - 2026-12-22

### W-097 - When A Finished Lane Is Kept

```yaml
plan_unit_id: W-097
unit_type: requirement
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: >-
  When the work in a lane ends, the lane and its worktree or Jujutsu workspace are retained and are not cleaned up
  as long as one of these four reasons holds.
  retained and cleanup_eligible are words of the cleanup, like archived and removed (M-077). The cleanup state is a
  field of its own beside the lifecycle state, which keeps exactly the five values of W-076. A worktree that is
  released can be retained.
  First: the work is finished and its review is open or its promotion is draft, eligible or paused_hitl (CV-315).
  Second: a weak_integration concern about the lane's package or seam is active or acknowledged.
  Third: another concern that is active or acknowledged, or a corroboration that is requested, collecting or
  escalated, names an output of this lane, such as a commit, a file or a receipt. An escalated corroboration has no
  decision yet, so it still counts until another record supersedes it. That record is the person's answer (DP-067),
  and the lane says that it waits for it.
  Fourth: a person keeps it. That is the user lock of W-077 (cmd.git.worktree.lock), and it holds until they unlock
  it. They can set it while the run still works, beside the lock of the run. A Jujutsu workspace is kept in the same
  way as a Git worktree. Jared decided this on 2026-12-22.
  The reasons of PS-054 and M-076 hold beside these four, such as an active run, a needed safe point or an open
  conflict.
  A run-owned lock is none of these reasons. When the reaper of W-077 releases it at the end of the run, a user lock
  stays, and the lane stays retained as long as one of the reasons holds.
  A retained lane shows every reason that holds, with a way to that review, promotion, concern or corroboration.
  When the last reason ends, the lane becomes cleanup_eligible. That deletes nothing: archiving and removing stay
  their own steps with their own preview (M-077, W-069).
  Age is no reason to clean up a retained lane (PS-054). When the projection a reason comes from is stale, degraded
  or unavailable, the reason counts as holding until the record itself is read again (CV-315, SP-233).
  A cleanup reads the reasons again from their records right before it removes something, and a reason that came up
  since the preview stops it for that lane. This unit only says what is kept. The Workspace Cleanup Manager of M-084
  alone cleans up.
gui_related: true
gui_classification_reason: The reasons and the way to each of them are shown on the lane and in the cleanup preview.
split_recommended: false
depends_on: [DL-026, W-070, W-069, W-077, PS-054, M-076, M-077, SP-009, SP-233, OP-004, CV-315, DP-067, DP-068, W-076, M-084]
unblocks: []
acceptance_criteria:
  - "The lane is finished and its review is open: retained, with that review named. Wrong: cleanup_eligible because nothing runs."
  - "The promotion is approved and no other reason holds: cleanup_eligible, and the worktree is still there. Wrong: the approval deletes it."
  - "A weak integration concern of the seam is acknowledged and not resolved: retained. Wrong: acknowledged counts as done."
  - "A corroboration about a commit of this lane is collecting: retained. It ends as escalated: still retained, and the lane says that it waits for the person. The person answers, or it ends as confirmed or denied: this reason is over. Wrong: escalated counts as decided and the worktree is gone."
  - "The run has ended and the reaper has released its run-owned lock while the review is open: retained. Wrong: the released lock makes the lane cleanup_eligible."
  - "A person has locked the Git worktree, and it is 90 days old: retained. Wrong: an age limit removes it."
  - "A person has locked a Jujutsu workspace: retained, with the same reason and the same button as a Git worktree. They unlock it and no other reason holds: cleanup_eligible. Wrong: Keep is missing there, or the workspace is only kept as long as nobody confirms its removal."
  - "A person locks the Git worktree while the run works, and the run ends: the lock of the run goes, the lock of the person stays and the lane is retained. Wrong: the lock command is refused because the run holds a lock, or the end of the run takes both."
  - "The lifecycle state of a worktree is released and its promotion is still open: it reads released and retained, and no cleanup offers it. Wrong: retained stands as a sixth lifecycle state, or released counts as free to remove."
  - "A finished lane in a Jujutsu workspace with an open review: retained like one in a Git worktree. Wrong: only Git worktrees are kept."
  - "Two reasons hold and one ends: retained with the other one. Wrong: cleanup_eligible after the first."
  - "The list of concerns is unavailable: retained, and the lane says that this reason could not be read. Wrong: no concern found, so it is cleaned."
  - "A concern is recorded between the preview and the removal: this lane is not removed. Wrong: the old preview decides."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: lane_cleaned_before_its_work_is_judged
reasoning_tier: high
context_scope: lane_cleanup_retained_reasons
implementation_surfaces:
  - Plans/WorktreeGitImprovement.md
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: lane_cleanup_retained_reasons
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 26: A, Keep works for Jujutsu folders the same way as for Git folders"
  - Plans/Decision_Log.md#DL-026
  - "Plans/Decision_Log.md DL-019: Identity migration, help clusters, and retained cleanup (entry text)"
preserved_exact_tokens:
  - "W-097"
  - "retained"
  - "cleanup_eligible"
  - "weak_integration"
  - "cmd.git.worktree.lock"
  - "run-owned"
  - "escalated"
negative_constraints:
  - "Lane cleanup must not be immediate when retained conditions are active."
  - "Do not treat the end of retained as permission to remove."
owner_hints:
  - Plans/WorktreeGitImprovement.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-026, ContractName:Plans/WorktreeGitImprovement.md#W-070, ContractName:Plans/WorktreeGitImprovement.md#W-077, ContractName:Plans/Permissions_System.md#PS-054, ContractName:Plans/MiscPlan.md#M-077, ContractName:Plans/Contracts_V0.md#CV-315, ContractName:Plans/Decision_Policy.md#DP-067
