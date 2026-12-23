# Shard 083: Screen buttons addendum (2026-12-22)

Source: `Plans/assistant-chat-design.md`

Source lines: L33955-L34019

Source SHA256: `210b9f090c0fe326d0d61b7fe5b29aaa7ebbffe5370269bdc6d316a798ccdf38`

---

## Screen buttons addendum (2026-12-22)

### ACD-664 - Duplicate A Thread

```yaml
plan_unit_id: ACD-664
unit_type: command_contract
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Duplicate thread in the chat's more-options menu makes a second thread with the same messages. It sends
  cmd.chat.duplicate with the thread_id and the revision of the thread the person saw.
  The copy holds the finished messages up to that moment, with their attachments, citations and the chosen
  model, Persona and working folder. A reply that is still being written is left out and the copy says so.
  The copy starts paused. Nothing in it runs, and queued messages, open questions, permission answers, Goals,
  plans in work and running commands stay with the first thread.
  The copy is a thread of its own and not a branch: it has no link to a message of the first one, and restore
  points are not copied. Its name is the old name with (copy).
  The first thread does not change. The copy opens with the text field ready, and the first message sent there
  starts it.
  A thread without a finished message is greyed out and says: Nothing to copy yet. A thread that changed since
  is refused and the menu shows the new state. When storage cannot be written the row is greyed out with that
  reason. A failure in the middle leaves no half copy.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [ACD-443, ACD-087]
unblocks: []
acceptance_criteria:
  - "A thread with 40 messages while the 41st is being written: the copy has 40 and says that the last reply is not in it. Wrong: half of the 41st is in it."
  - "The first thread runs a command: it goes on there, and the copy leaves it out because its message is not finished. Wrong: the command runs twice."
  - "A permission given for the first thread does not count in the copy. Wrong: the copy writes a file without asking."
  - "Deleting the first thread leaves the copy whole, with its attachments. Wrong: the pictures of the copy are gone."
  - "A new thread without a message: greyed out with the sentence. Wrong: an empty (copy)."
  - "The disk is full in the middle: the list shows only the first thread. Wrong: a copy with 12 of 40 messages."
  - "Two presses with one request identity give one copy. Wrong: two copies."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: copied_thread_acts_or_loses_content
reasoning_tier: high
context_scope: thread_duplicate
implementation_surfaces:
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 25"
  - "Concepts/PMConcept7.html, duplicate-thread (concept page)"
preserved_exact_tokens:
  - "ACD-664"
  - "cmd.chat.duplicate"
  - "Duplicate thread"
  - "thread_id"
negative_constraints:
  - "Do not build the copy from a restore point."
  - "Do not copy permissions or running work."
owner_hints:
  - Plans/assistant-chat-design.md
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-443, ContractName:Plans/assistant-chat-design.md#ACD-087, ContractName:Plans/UI_Command_Catalog.md#UCC-252
