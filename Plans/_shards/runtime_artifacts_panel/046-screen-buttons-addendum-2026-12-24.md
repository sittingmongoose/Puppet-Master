# Shard 046: Screen buttons addendum (2026-12-24)

Source: `Plans/Runtime_Artifacts_Panel.md`

Source lines: L4609-L4926

Source SHA256: `f5feacf570a926c0f3b338319efd26f0a99532824c8a3753a802dfe5dd1696a0`

---

## Screen buttons addendum (2026-12-24)

### RAP-151 - Download An Artifact

```yaml
plan_unit_id: RAP-151
unit_type: command_contract
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  Download on an artifact sends cmd.artifacts.save_copy. It writes a copy of its file where the person chooses, on the
  computer they sit at. The artifact, its hold and its keep-for time stay as they are, and viewer mode does not hinder it.
  The window for saving suggests the name of the artifact with its ending. The file gets that name only when it is
  whole and its hash is the hash of the artifact. A failure or Cancel leaves no file with that name, and an
  existing file is replaced only after the person said so.
  It is the record export of RAP-014. Its manifest is kept with the answer of the command and is not put beside the file.
  What the artifact shows as hidden is hidden in the copy too, and the window says so before the press.
  At an artifact whose content is gone, or that is not whole, Download is greyed out and says why. An artifact on a
  computer that cannot be reached answers unreachable.
  cmd.file.save_local_copy stays the button for a file of the project.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-014, RAP-150]
unblocks: []
acceptance_criteria:
  - "A recording of 48 MB is downloaded: the copy has the same hash and the artifact has the same keep-for time. Wrong: the artifact was moved."
  - "The connection ends at 30 MB: no file with the chosen name is there and the reason is shown. Wrong: a recording that stops in the middle."
  - "The window runs on a laptop and the artifact is on the server: the copy is on the laptop. Wrong: it is saved on the server."
  - "A picture has a hidden part: the copy has it hidden. Wrong: the copy shows what the app hides."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: saved_copy_differs_from_the_artifact
reasoning_tier: standard
context_scope: artifact_save_copy
implementation_surfaces:
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 15, the button Download"
preserved_exact_tokens:
  - "RAP-151"
  - "cmd.artifacts.save_copy"
  - "cmd.file.save_local_copy"
negative_constraints:
  - "Do not change or delete the artifact with this button."
owner_hints:
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-014, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### RAP-153 - Keep One Artifact For Another Time

```yaml
plan_unit_id: RAP-153
unit_type: command_contract
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  Keep for in the details of an artifact sets how long this one artifact is kept, and no other. It shows the rule that counts
  now, and offers Keep indefinitely, 1 year, 90 days, 30 days and 7 days.
  Keep indefinitely is the pin and sends cmd.artifacts.pin with pinned true (RAP-150). A number of days sends
  cmd.artifacts.keep_for. The days count from the time the artifact was made, and the line that says when it expires shows the
  new day at once. On a pinned artifact it ends the pin as well, and the request carries expected_hold_sha256, the pin that
  the person saw, as RAP-150 asks for Unpin.
  A choice that is shorter than the minimum its owner sets, such as the one for test evidence, is greyed out and names the
  minimum.
  Keep for never removes an artifact. A day that is already over is refused, by the page and by the server, and the artifact
  keeps the time and the pin that it has. The page says: This artifact is already older than that. Keep it or let it go. Keep it changes nothing. Let it go
  opens the question of Delete (RAP-152) and sends cmd.artifacts.delete, so the artifact stands under Recently removed for 7
  days, and Bring back gives it the days that it had before.
  A legal hold always counts for longer. A day that is still to come is saved for the time after the hold, and the page says
  so. A day that is over is refused here too: the page names the hold and says that the choice can be made when it ends.
  Changing the general rule later does not change an artifact with a choice of its own. As the rule says takes the choice away. It
  is refused in the same way when the day that the rule gives is already over.
  It is not offered on a usage row and on a row whose content is gone. In viewer mode and when storage cannot be written it is
  greyed out with storage_read_only.
  Not yet: no stored record holds a time for one artifact. SP-3208 is the step that brings it. Until it is done, Keep for shows
  the rule, and changing it is greyed out with handler_unavailable.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-010, RAP-052, RAP-150, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Keep for shows 30 days from the rule and cannot be changed. Wrong: 1 year is shown and the artifact is gone on day 31."
  - "One recording gets 1 year and the rule says 30 days: it is there on day 31 and the others are not. Wrong: the rule changed for all."
  - "7 days is chosen for an artifact that is 10 days old and has 20 days left: nothing is saved and it still has 20 days. Wrong: it is removed at once, or with the next clean-up."
  - "Another client sends the same request without the page: it is refused in the same way. Wrong: only the page looks at the day."
  - "An artifact without a project gets 90 days: the request has no project_id and the time is saved. Wrong: the button asks for a project."
  - "A pin is set anew in another window while 30 days is chosen here: the answer is stale_projection and the pin stays. Wrong: the new pin is gone."
  - "The rule is changed to 90 days afterwards: the recording still has 1 year. Wrong: 90 days."
  - "A recording has 1 year of its own, is 100 days old, and the rule says 30 days: As the rule says is refused and it keeps its year. Wrong: it is removed because the rule came back."
  - "An artifact with a legal hold that is 2 days old gets 7 days: it stays while the hold is there, also on day 8. One that is 10 days old gets 7 days: refused, and the page names the hold. Wrong: the day that is over is saved, and the artifact goes unasked when the hold ends."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: artifact_removed_earlier_than_shown
reasoning_tier: standard
context_scope: artifact_keep_for
implementation_surfaces:
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-25, reading round 1: the page has Keep for on one artifact and the plan had only the pin"
preserved_exact_tokens:
  - "RAP-153"
  - "cmd.artifacts.keep_for"
  - "cmd.artifacts.pin"
  - "SP-3208"
  - "handler_unavailable"
  - "expected_hold_sha256"
negative_constraints:
  - "Do not remove an artifact with Keep for."
  - "Do not change the general rule from one artifact."
  - "Do not remove an artifact before the day that its row shows."
owner_hints:
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-010, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-052, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### RAP-152 - Delete An Artifact And Bring It Back

```yaml
plan_unit_id: RAP-152
unit_type: requirement
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  Delete on an artifact removes it before its keep-for time is over. It sends cmd.artifacts.delete after a question.
  The question names the artifact, its size, every run and every finished piece of work that uses it as proof, and the
  day its content will be gone. When the list of uses changed since, nothing happens and the new question is shown.
  The artifact then leaves the lists and stands for 7 days under Recently removed in Cleanup. During these days the place
  where it was the proof says: Removed by you, can be brought back until that day, and offers Bring back.
  Its keep-for time stands still while it is there. Bring back sends cmd.artifacts.restore, and the artifact has the days
  again that it had left when it was removed, counted from the day of Bring back. If it was pinned, it is pinned again. So nothing that is brought back goes away
  the next moment.
  After the 7 days the content is deleted and the row stays as RAP-052 says, with: Deleted by you, and the date. A run or
  piece of work that used it keeps its result and shows the same words in the place of the proof.
  Content that another artifact has too stays for that one.
  Let it go, at Keep for (RAP-153) and at Unpin (RAP-150), opens this same question and is this same Delete. No other button and no
  other command removes an artifact before its time.
  Delete is not offered on a usage row, on a receipt, and on a row whose content is gone already. An artifact without an end
  to its time can be deleted like the others.
  A legal hold stops Delete, and the answer names it. A pin does not: the question says that the artifact is pinned, and
  the yes takes the pin off for now. The request carries that pin as expected_hold_sha256, as RAP-150 asks for Unpin. While a run is reading the artifact, Delete is greyed out and says so.
  Cleanup lists what can go in three groups: Temporary artifacts, Expired visual recordings, and Stale sessions, which are
  chats that nobody touched for 60 days. Each has its size and number, Keep and Delete. Keep takes the group off the list
  until something new is in it. It sends cmd.artifacts.cleanup.keep with the items that the person saw, and
  artifact_lifecycle_record keeps their names. It removes nothing and changes no keep-for time. Delete asks once for the whole group, with the same facts as above, and sends the same command
  with every item. An item that changed, is on hold or is in use is left out and named, and the others go. The group stands
  as one entry under Recently removed, and Bring back returns it to this list.
  A chat cannot be brought back once it is deleted. So a chat of Stale sessions is not touched for the 7 days: it is neither
  archived nor deleted. The entry under Recently removed only hides it, and the lists and the search of chats leave out what
  has such an entry. A chat that was archived before stays archived. No clean-up of worktrees begins because of it (W.8).
  Bring back takes the entry away, and the chat stands where it stood. When the 7 days are over the server sends
  cmd.chat.delete with the expected_thread_revision of the entry as expected_owner_revision. The yes for the group is the
  confirmation_ref that this command asks for, and the entry keeps it with the device that gave it. Permissions are looked at anew. A chat that somebody used
  since, from a link or another device, is kept and leaves Recently removed. The folder of a worktree stays, as with Delete
  chat, keep workspace (W.7), and the question names it.
  Only a person deletes. An assistant that wants something gone asks the person.
  In viewer mode and when storage cannot be written the buttons are greyed out with storage_read_only.
  Not yet: artifacts_index.v1 is a projection that can be rebuilt, and no lasting record says that something was removed.
  SP-3208 is the step that brings artifact_lifecycle_record. Until it is done, Delete, Bring back and Keep are greyed out
  with handler_unavailable and change nothing.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-010, RAP-052, RAP-150, RAP-153, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Delete is greyed out and says why, and the artifact stays. Wrong: it leaves the list and its content is gone."
  - "A recording that is the proof of one finished piece of work: the question names that work. On day 3 its place offers Bring back, and after 7 days the work is still finished and shows Deleted by you with the date. Wrong: the work is open again, or it shows a broken picture."
  - "An artifact with 2 days left is brought back on day 6: it has 2 days left. Wrong: its time is over and it is cleaned up the same evening."
  - "7 days is chosen at an artifact that is 10 days old and has 20 days left, and Let it go is pressed: the question of Delete is shown with its uses as proof, and Bring back on day 3 gives it 20 days. Wrong: it has no day left and goes the same evening."
  - "A pinned artifact whose time was over long ago is brought back: it is pinned again. Wrong: the pin is lost and it goes."
  - "The index of artifacts is rebuilt on day 3: the artifact still stands under Recently removed. Wrong: it is back in the list, or gone."
  - "Keep is pressed at Temporary artifacts with 12 items: the group is off the list, also after a restart, and all 12 are there. With a 13th one it is back with 13. Wrong: it is back after the restart, or something was removed."
  - "The artifact was pinned in another window while the question was open: nothing is deleted and the new question names the pin. Wrong: the pin is lost without a word."
  - "An artifact with a legal hold: nothing is deleted and the answer names the hold. Wrong: it goes to Recently removed."
  - "Two artifacts have the same content and one is deleted: after 7 days the other still opens. Wrong: both are empty."
  - "A second use as proof appears while the question is open: nothing is deleted and the question names both. Wrong: the old yes counts."
  - "Temporary artifacts has 12 items and one is being read: 11 go, one is named, and Bring back returns the 11 to the list. Wrong: all or none."
  - "A stale session has a worktree whose work was merged, and the rule that cleans up archived chats is on: the folder is there on day 3. Wrong: it is gone because the chat was archived for the 7 days."
  - "A stale session was in the archive already: it goes with the group, and Bring back puts it back into the archive. Wrong: it is left out, or it comes back as an open chat."
  - "A removed chat is opened from a link on day 4 and gets a new message: on day 8 it is still there. Wrong: it is deleted with the new message."
  - "Two stale sessions are removed and brought back on day 5: both chats open with every message. Wrong: their messages were deleted on day 1."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: proof_disappears_without_a_word
reasoning_tier: standard
context_scope: artifact_delete
implementation_surfaces:
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q4; the advised way"
preserved_exact_tokens:
  - "RAP-152"
  - "cmd.artifacts.delete"
  - "cmd.artifacts.restore"
  - "cmd.artifacts.cleanup.keep"
  - "handler_unavailable"
  - "SP-3208"
  - "artifact_lifecycle_record"
  - "Recently removed"
  - "Bring back"
  - "expected_hold_sha256"
  - "expected_owner_revision"
  - "confirmation_ref"
  - "expected_thread_revision"
  - "cmd.chat.delete"
negative_constraints:
  - "Do not delete the content of an artifact or a chat before the 7 days are over."
  - "Do not clear a legal hold."
owner_hints:
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-010, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-052, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-153, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-255

### RAP-154 - Keep New Artifacts In Another Folder

```yaml
plan_unit_id: RAP-154
unit_type: requirement
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  Storage locations shows the place where the content of artifacts is kept: the usual store, and each folder that the person
  added. Add location asks for a name, a folder and what goes there: Recordings (browser_recording), Screenshots (screenshot
  and before_after_snapshot), Test results (validation_test and evidence), and Other files (every other type that has
  content), one or more of them. It sends cmd.artifacts.location.change with operation add.
  From then on the content of new artifacts of these kinds is written there. What exists already stays where it is.
  The folder is on the computer that runs the server, inside no project and not inside the store. It is tested first: it must
  exist and take a file. Puppet Master makes a folder of its own in it that only its user can open, and marks it with the
  identity of its store. A folder with the mark of another store is refused.
  One kind has one folder. The request carries the revision of the list of locations that the person saw, 0 before the first
  one, and when the list changed since, nothing is written. When a chosen kind has a folder already, the form names it, and after a yes the new folder takes
  the kind over for what comes from now on.
  Only the content goes there, in the same pack files as in the store (SP-337). The row of the artifact, its time, its pin
  and its proof stay in the store. A small content that stands in its record stays in the record. Content that is there
  already is not written a second time.
  The content is whole and safe on the disk before the row names it, as in the store. When the folder cannot be reached or is
  full, the new artifact goes to the usual store and stays there. The page says so in one line at that location, and the work
  does not stop.
  An artifact in a folder that cannot be reached keeps its row, which says: This folder can't be reached, with its name.
  Open and Download are greyed out with unreachable. It never counts as gone, and nothing is cleaned up in that folder until
  it is back. A backup takes the content of every location. When one cannot be reached, the backup is incomplete and names it.
  Remove ends the use for new artifacts. What is there stays there and opens as before, and the line says: Takes nothing new.
  It leaves the list by itself when nothing is left in it. Remove deletes nothing.
  Only a person adds or removes a location. The folder for results inside a project (media.io.artifacts-location) is another
  thing and does not change.
  In viewer mode and when storage cannot be written the buttons are greyed out with storage_read_only.
  Not yet: no stored record names a second folder, and a content reference cannot say in which one it is. SP-3208 is the
  step that brings artifact_location_record. Until it is done, Add location is greyed out with handler_unavailable.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-010, RAP-052, SP-337, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Add location is greyed out and says why. Wrong: the folder is in the list and recordings still go to the usual store."
  - "Large recordings with /mnt/media/puppet-master for Recordings: the next recording is there, the older ones open from the usual store, and a screenshot goes to the usual store. Wrong: older ones are moved, or everything goes there."
  - "No location was ever added and two windows add one for Recordings at the same time: one is in the list, and the other answers stale_projection and shows it. Wrong: both are there with the same kind."
  - "The disk is unplugged and a run records a video: the run ends as usual, the video is in the usual store, and the page says so. Wrong: the run fails or the video is lost."
  - "The disk is unplugged and an older recording is opened: its row names the folder that can't be reached, and it opens when the disk is back. Wrong: Content gone, or the row is cleaned up."
  - "A backup starts while the disk is unplugged: it is marked incomplete and names the location. Wrong: it is shown as whole."
  - "Remove at Large recordings: its 12 recordings still open and the next one goes to the usual store. Wrong: they are deleted or cannot be found."
  - "A folder that another Puppet Master marked: it is refused with the reason. Wrong: both write into it."
  - "An assistant sends the command: permission_required, and nothing changes."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: artifact_lost_with_an_unplugged_disk
reasoning_tier: standard
context_scope: artifact_storage_location
implementation_surfaces:
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q9; the advised way"
preserved_exact_tokens:
  - "RAP-154"
  - "cmd.artifacts.location.change"
  - "artifact_location_record"
  - "handler_unavailable"
  - "SP-3208"
  - "Add location"
  - "Takes nothing new"
negative_constraints:
  - "Do not move or delete an artifact because a location was added or removed."
  - "Do not show an artifact as gone because its folder cannot be reached."
owner_hints:
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-010, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-052, ContractName:Plans/storage-plan.md#SP-337, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-258
