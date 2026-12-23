# Shard 018: Whole-plan gap addendum - 2026-12-22

Source: `Plans/Decision_Policy.md`

Source lines: L3766-L3966

Source SHA256: `7fd203d1a780e1538b69d641ca5c9d1ec62d14cbae832ca5b9e311daead3d598`

---

## Whole-plan gap addendum - 2026-12-22

### DP-067 - High-Impact Claims Need Two Of Three

```yaml
plan_unit_id: DP-067
unit_type: requirement
status: accepted
owner_doc: Plans/Decision_Policy.md
canonical_text: >-
  A claim is high-impact when it would block work or become canonical truth if it were accepted. A challenge gap
  that one overseer raises against another package is such a claim.
  Three reviewers answer it, and each supports it, dissents or abstains. The rule is 2-of-3. When two of them
  support the claim, it is accepted as canonical and may block. Without two of three it is not accepted, neither as
  blocking nor as canonical truth. An abstention is no support. The outcome follows from the answers alone, so the
  same answers always give the same outcome, and a dissenting answer stays in the record.
  When neither side has two of three, the claim goes to the person as escalated and still blocks nothing. The
  person's answer is a record of its own, with panel_size 1 and required_reviewer_count 1, and it supersedes the
  escalated one. Only that answer can still accept the claim.
  The record is the corroboration record of CV-315 with panel_size 3, required_reviewer_count 2 and policy_ref
  naming this unit. CV-315 alone says when its outcome is written and works it out from the answers.
  Nobody records it by hand.
  While the record is requested or collecting, the transition that the claim challenges is paused. This is the
  corroboration pause of Contracts_V0. The claim shows Corroboration Requested and is not accepted yet.
  A confirmed claim shows Challenge Accepted. A claim that ends as denied, downgraded or escalated shows Challenge
  Not Accepted, and the pause ends. An escalated claim also says that it waits for the person.
  A lesser concern that a reviewer finds credible stays visible whatever the outcome is, and never changes it. It is
  recorded
  as a concern (OP-004) with blocking_effect_ref null and stands on the Orchestrator page as a minor advisory with
  the label Advisory Concern Recorded. It does not block.
gui_related: true
gui_classification_reason: Advisories and the outcome of a challenge are shown on the Orchestrator page.
split_recommended: false
depends_on: [DL-009, DL-019, DL-024, CV-315, OP-004, DR-019]
unblocks: []
acceptance_criteria:
  - "Two of three support a claim that takes back a promotion and one dissents: the claim is accepted and the dissent is in the record. Wrong: the one dissent holds it up."
  - "One of three supports it, and a reviewer finds a lesser concern credible: Challenge Not Accepted, the package goes on, and the concern stands on the Orchestrator page as a minor advisory. Wrong: the package is blocked, or nothing is shown."
  - "None supports it and none finds a lesser concern credible: Challenge Not Accepted, and no advisory. Wrong: an advisory for a claim nobody found credible."
  - "A promotion is challenged and the record is collecting: the promotion is not approved before the outcome is there. Wrong: it slips through while the reviewers are still reading."
  - "Two answers support the claim and the third reviewer is still reading: the record stays collecting, and the third answer is in it when the outcome is written. Wrong: the third answer comes to a record that is already final."
  - "One supports, one dissents, one abstains: no two of three, so the claim is not accepted. Wrong: the abstention counts as support."
  - "The same three answers: the claim is escalated, blocks nothing and waits for the person. The person accepts it: their record supersedes the escalated one and shows Challenge Accepted. Wrong: nobody is asked, or the claim stays escalated after the answer."
  - "Two support the claim, one dissents and names a lesser concern: Challenge Accepted, and the concern stands beside it as an advisory. Wrong: the lesser concern turns a won challenge into Challenge Not Accepted."
  - "An advisory is saved with blocking_effect_ref null. Wrong: the field is missing, or it names something that is held up."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: single_voice_blocks_or_changes_truth
reasoning_tier: high
context_scope: corroboration_two_of_three
implementation_surfaces:
  - Plans/Decision_Policy.md
  - Plans/Contracts_V0.md
  - Plans/Orchestrator_Page.md
node_compile_hint:
  mode: corroboration_two_of_three
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-009
  - Plans/Decision_Log.md#DL-024
  - "Plans/Decision_Log.md DL-007: Corroboration threshold, DL-016: Governance labels, DL-019: Corroboration disagreement (entry texts)"
  - "Plans/Contracts_V0.md, corroboration pause beside node HITL and conversational user-input pause"
preserved_exact_tokens:
  - "DP-067"
  - "2-of-3"
  - "panel_size"
  - "required_reviewer_count"
  - "policy_ref"
  - "blocking_effect_ref"
  - "Corroboration Requested"
  - "Challenge Accepted"
  - "Challenge Not Accepted"
  - "escalated"
  - "Advisory Concern Recorded"
negative_constraints:
  - "Do not let a high-impact claim block or change canonical truth without two of three, or the person's own answer after the three left it escalated."
  - "Do not drop a credible lesser concern because the claim was not accepted."
owner_hints:
  - Plans/Decision_Policy.md
  - Plans/Orchestrator_Page.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-009, ContractName:Plans/Decision_Log.md#DL-024, ContractName:Plans/Contracts_V0.md#CV-315, ContractName:Plans/Orchestrator_Page.md#OP-004, ContractName:Plans/DRY_Rules.md#DR-019

### DP-068 - Named States Of Packages And Seams

```yaml
plan_unit_id: DP-068
unit_type: requirement
status: accepted
owner_doc: Plans/Decision_Policy.md
canonical_text: >-
  Packages and seams have named states. Each is read from records and is never set by hand.
  Locally Complete: package_complete_gate (PG-021) has passed for the package. This alone makes nothing available.
  Available to Seam: the package is Locally Complete and its promotion of class package_to_seam_available is
  approved.
  Seam Complete: the promotion of class seam_complete of this seam is approved after seam_complete_gate (PG-022),
  and every source package of the seam is still Locally Complete and Available to Seam.
  Completion Blocked: a blocked reason holds back the completion of the package or seam. Promotion Blocked: a
  blocked reason holds back one of its promotions.
  Lane to Package, Package to Seam and Seam Completion name the promotions. A promotion is the step, a state is
  where the package or seam stands after it, and the two are never one value.
  Promotion Revoked: an approved promotion of class lane_to_package or package_to_seam_available has moved to
  revoked. Seam Completion Revoked: the same for class seam_complete. An approved promotion that has moved to
  superseded is read from the record its superseded_by_record_id names.
  When work in such a package or seam is open again, it is reopened, and the name says why. The source_refs of the
  compensating record carry the cause. Reopened by Patch: they name an applied graph_patch record. Reopened by New
  Evidence: they name evidence from after the approval. Reopened: they name neither.
  A revoked record is final (CV-315). A reopened package or seam passes its gate again and gets a new promotion
  record, whose source_refs name the revoked one.
  When a source package loses Locally Complete, or its package_to_seam_available promotion is revoked, the approved
  seam_complete promotion of the seam is revoked as well, with that loss as its cause.
  The transitions of a promotion are those of CV-315. A challenge to an approved promotion is a high-impact claim,
  so DP-067 comes before the revocation. A worker nominates a concern and changes no promotion (OP-004).
  The Seam Overseer (DL-006) of the seam that receives the package approves package_to_seam_available. Jared decided
  this on 2026-12-22. The answer, yes or no, is a review record (OP-010) that names this Seam Overseer as its reviewer,
  and the promotion names the newest one in seam_overseer_review_ref (CV-315). The Seam Overseer gives only this answer,
  and the Runtime moves the promotion (DL-006). Only with a record that approves does the promotion
  become eligible: the gate that passed opens nothing by itself. The package's own Package Overseer and the agents that
  worked on the package cannot give it.
  While nobody has answered, the package reads Locally Complete and its promotion waits for the Seam Overseer. When the
  Seam Overseer refuses, the promotion stays draft, the package reads Promotion Blocked, and the reason is the one in
  the review record. A newer review record takes the place of the older one. A person approves as well only where
  hitl_required is true.
  A blocked state shows the blocked reason, the blocked owner and the recovery context. The blocked owner is one of
  the eight kinds by which OP-008 routes, and the recovery context names the allowed_action_ids and the safe point.
  Blocked, revoked and reopened states are never shown or stored as a plain failure.
gui_related: false
gui_classification_reason: Defines states and transitions; OP-050 owns how they are shown.
split_recommended: false
depends_on: [DL-007, DL-021, DP-067, PG-021, PG-022, CV-068, CV-315, OP-003, OP-004, OP-008, OP-010, DL-006]
unblocks: []
acceptance_criteria:
  - "Three packages of a seam have passed their own gate and the seam has not: they are Locally Complete and the seam is not Seam Complete. Wrong: the seam counts as complete because all its packages are."
  - "A package has passed its gate and the Seam Overseer of the receiving seam has not answered: its promotion is draft and it is not Available to Seam. The Seam Overseer approves: approved, with that review record named, and no person was asked. Wrong: the gate alone opens it, or it waits for a person although hitl_required is false."
  - "The package's own Package Overseer approves instead: the promotion stays draft. Wrong: the side that built it opens it."
  - "The gate has passed and the Seam Overseer refuses with a reason: the promotion stays draft and the package reads Promotion Blocked with the reason of that review record. Wrong: the gate approves it all the same, it reads failed, or it reads as if nobody had answered."
  - "After a refusal the package is repaired and the Seam Overseer approves in a newer review record: the package becomes Available to Seam, and both review records stay. Wrong: the old refusal still holds it, or it is deleted."
  - "A package is Locally Complete and its promotion is paused_hitl: it is not Available to Seam. Wrong: the seam already builds on it."
  - "An applied graph patch opens a node in a finished package: Promotion Revoked, then Reopened by Patch with the patch named. Wrong: failed."
  - "A test result from after the approval contradicts it: Reopened by New Evidence with that evidence named. Wrong: Reopened without a cause although the record names one."
  - "A package under a complete seam stays Locally Complete and only its package_to_seam_available promotion is revoked: the seam reads Seam Completion Revoked. Wrong: the seam stays Seam Complete because all packages are finished."
  - "The reopened package passes again: a new approved promotion record names the revoked one in its source_refs, and the revoked one is unchanged. Wrong: the old record is set back to approved, or a link is written into it."
  - "An approved promotion was superseded: the state is read from the record that replaced it. Wrong: it reads Promotion Revoked."
  - "A blocked seam reads Completion Blocked with reason, owner and recovery context. Wrong: only Blocked."
  - "A worker reports a gap in a finished package: the finding is nominated and the promotion is unchanged. Wrong: the report itself revokes it."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: completion_and_reopen_states_collapse
reasoning_tier: high
context_scope: package_and_seam_states
implementation_surfaces:
  - Plans/Decision_Policy.md
  - Plans/Contracts_V0.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
node_compile_hint:
  mode: package_and_seam_states
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 24: A, the agent that oversees the receiving part, and a person only where the plan already asks for one"
  - Plans/Decision_Log.md#DL-007
  - Plans/Decision_Log.md#DL-021
  - "Plans/Decision_Log.md DL-005: Completion and promotion model, DL-016: Governance labels, DL-017: Seam visibility, weak integration, and reopen policy (entry texts)"
preserved_exact_tokens:
  - "DP-068"
  - "Locally Complete"
  - "Available to Seam"
  - "Seam Complete"
  - "Completion Blocked"
  - "Promotion Blocked"
  - "Lane to Package"
  - "Package to Seam"
  - "Seam Completion"
  - "Promotion Revoked"
  - "Seam Completion Revoked"
  - "Reopened"
  - "Reopened by Patch"
  - "Reopened by New Evidence"
  - "superseded_by_record_id"
  - "source_refs"
  - "package_to_seam_available"
  - "Seam Overseer"
  - "seam_overseer_review_ref"
  - "hitl_required"
  - "seam_complete"
negative_constraints:
  - "Package completion alone is insufficient."
  - "Do not let a package be approved for a seam by the side that built it."
  - "Do not collapse blocked, revoked or reopened into a generic failure."
owner_hints:
  - Plans/Decision_Policy.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-007, ContractName:Plans/Decision_Log.md#DL-021, ContractName:Plans/Progression_Gates.md#PG-021, ContractName:Plans/Progression_Gates.md#PG-022, ContractName:Plans/Contracts_V0.md#CV-315, ContractName:Plans/Orchestrator_Page.md#OP-004, ContractName:Plans/Orchestrator_Page.md#OP-008, ContractName:Plans/Orchestrator_Page.md#OP-010
