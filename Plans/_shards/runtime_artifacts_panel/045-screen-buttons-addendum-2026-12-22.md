# Shard 045: Screen buttons addendum (2026-12-22)

Source: `Plans/Runtime_Artifacts_Panel.md`

Source lines: L4531-L4607

Source SHA256: `f5feacf570a926c0f3b338319efd26f0a99532824c8a3753a802dfe5dd1696a0`

---

## Screen buttons addendum (2026-12-22)

### RAP-150 - Pin An Artifact

```yaml
plan_unit_id: RAP-150
unit_type: command_contract
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  Pin on an artifact keeps it past the day its retention would end. Unpin lets it go again. Both send
  cmd.artifacts.pin with the artifact_id and pinned true or false.
  Storage does the work: pinned true sets one hold of kind manual_keep on that artifact in
  retention_hold_record, and pinned false clears that hold. Other holds, a legal hold among them, are never
  set or cleared by this button.
  A pinned artifact shows Pinned in place of its expires-in line. After Unpin the line shows what the
  retention rule says now.
  Unpin on an artifact whose time is already over asks first: This artifact is past its time and will be
  removed. Keep it or let it go. Let it go opens the question of Delete and sends cmd.artifacts.delete with the pin that the
  person saw (RAP-152). So the artifact stands under Recently removed for 7 days, and Bring back gives it its pin again.
  cmd.artifacts.pin with pinned false is refused for such an artifact, unless another hold keeps it, because this button never
  removes anything.
  Pinning twice gives one hold. Unpinning an artifact that is not pinned changes nothing and says so.
  The buttons are not offered on a row that has no expiry, on a usage row and on a row whose content is gone.
  In viewer mode and when storage cannot be written they are greyed out with storage_read_only. An artifact
  that is gone by the time of the press answers: This artifact is no longer there.
  Not yet: a hold in retention_hold_record cannot name an artifact, and no unit writes manual_keep. SP-3208 is the
  step that brings both. Until it is done, Pin and Unpin are greyed out with handler_unavailable and save nothing.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-010, RAP-051, RAP-052, SP-288]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Pin is greyed out with handler_unavailable, no hold is written, and the expires-in line stays. A legal hold on a run is set and cleared as before. Wrong: the row says Pinned and nothing keeps the artifact."
  - "After SP-3208 is done: an artifact with 2 days left is pinned and is there after 30 days. Wrong: the row says Pinned and the content is gone on day 3."
  - "Unpin on an artifact with a legal hold: the legal hold stays and so does the artifact. Wrong: both holds are cleared."
  - "Two presses on Pin give one hold, and one Unpin clears it. Wrong: the artifact stays because a second hold is left."
  - "Unpin after the time is over asks before anything is removed. Wrong: it is removed at once."
  - "Let it go is pressed there: the artifact is under Recently removed, and Bring back on day 3 pins it again. Wrong: the pin is cleared and the next clean-up removes it without a way back."
  - "A usage row shows no Pin. Wrong: it shows one that is greyed out for ever."
  - "Viewer mode: greyed out with storage_read_only. Wrong: the row says Pinned until the page is loaded again."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: pinned_artifact_is_removed
reasoning_tier: high
context_scope: artifact_pin
implementation_surfaces:
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 24"
  - "Concepts/PMConcept7.html, Pinned, Unpinned (concept page)"
preserved_exact_tokens:
  - "RAP-150"
  - "cmd.artifacts.pin"
  - "artifact_id"
  - "pinned"
  - "manual_keep"
  - "retention_hold_record"
  - "storage_read_only"
  - "handler_unavailable"
  - "SP-3208"
negative_constraints:
  - "Do not use cmd.storage.legal_hold.manage for this button."
  - "Do not store a pin on a run or a receipt because a hold cannot name an artifact."
owner_hints:
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-052, ContractName:Plans/storage-plan.md#SP-288, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-252
