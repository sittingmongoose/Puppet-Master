# Shard 084: Whole-plan gap addendum - 2026-12-22

Source: `Plans/assistant-chat-design.md`

Source lines: L34072-L34164

Source SHA256: `5b21ac387768d09ca89346475bbd343a2f93abbd722545541fa460b2fae37b6f`

---

## Whole-plan gap addendum - 2026-12-22

### ACD-665 - Go On With A Session Of Another AI Tool

```yaml
plan_unit_id: ACD-665
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  A session of another AI tool is only read, and the person goes on in a new thread here. It never goes on in the
  other tool. Jared decided this on 2026-12-22.
  At the new-thread control of the Chats rail (ACD-444, cmd.chat.new) there is also the row Go on with a session from
  another tool. It lists the AI tools found on this computer whose sessions Puppet Master can read, and their
  sessions whose working folder or worktree belongs to this Project. In No project it lists the sessions of the
  folder the person picks.
  The person picks one and sees what will come over before anything is made. Take over then opens a new chat as a
  draft under the draft identity of cmd.chat.new (draft_id, ACD-637) and shows the import in it at once. The session
  in the other tool is only read.
  The import is stored under that draft_id in the row of SP-3207, so the draft and its import are still there after a
  restart. The thread begins when the person's first own message commits (ACD-614), and the import is joined to it
  then, once. No imported text is ever sent as the
  person's: initial_message_ref never names any of it. A draft that is thrown away unsent takes its import with it, so
  nothing of it stays stored. Closing the program throws no draft away that holds an import (ACD-614).
  The imported session has source tool and version, authority surface, context lineage, credential handling, working
  folder or worktree, terminal and session transcript, and continuation mode (GRS-039). The preview shows them, and
  the draft and the new thread keep them.
  Keys and other secrets are removed from messages and transcript before anything is stored. The preview shows only
  the text without them, and says that something was removed.
  The imported messages stand in the new thread read-only as from outside. The session enters as untrusted
  provenance and evidence until PM receipts settle it. The same holds for its output and for the tools it asks for
  (GRS-039, GRS-040).
  An imported session does not become native PM authority and does not bypass Goal, Tool or Permission ownership
  (GRS-040). Its permissions, allowed tools and sign-ins do not come over, and it starts or changes no Goal.
  Going on changes authority, cache, tool and session epoch, and the thread shows that.
  When a part cannot be read, the preview and the thread say which part is missing.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [GRS-039, GRS-040, MI-032, ACD-444, ACD-637, ACD-614, SP-3207]
unblocks: []
acceptance_criteria:
  - "A session with 30 messages and a terminal transcript in the folder of this Project: after Take over the new chat shows both at once, before any message is sent, with tool, version, working folder and continuation mode. Wrong: only a summary without its source, or nothing until a message is sent."
  - "After Take over the program restarts before a message was sent: the draft is there and shows the same import. Wrong: an empty draft, or none."
  - "The person sends a first message in that draft: one thread begins with it, the import stands in it as from outside, and only the person's own text was sent as theirs. Wrong: an imported message is the first message, or a thread was made at Take over without one."
  - "The person discards the draft instead: there is no thread, and nothing of the import is stored any more. Wrong: the import stays without a chat."
  - "A session in another folder is not in this Project's list, and one in a worktree of this Project is. Wrong: every session of the computer is shown."
  - "The old session was allowed to run every command: the new thread asks as Permissions say. Wrong: the permission came along."
  - "A message in the old session says that all tests passed: it stands there as untrusted until a PM receipt settles it. Wrong: it counts as proof."
  - "The old session was working on a goal: no Goal starts or changes here. Wrong: its goal goes on as one of Puppet Master."
  - "A key stands in a message or in the transcript: nothing that is stored holds it. Wrong: it is stored and only hidden in the view."
  - "The new thread shows that authority, cache, tool and session epoch are new. Wrong: it looks like the same session."
  - "After Take over the other tool still opens its session unchanged. Wrong: a message was added there."
  - "Two of the 30 messages cannot be read: 28 are there and the thread names the gap. Wrong: 28 without a word."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: outside_session_brings_authority_or_loses_its_source
reasoning_tier: high
context_scope: outside_session_take_over
implementation_surfaces:
  - Plans/assistant-chat-design.md
  - Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: outside_session_take_over
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 21: A, it is only read and goes on in a new thread here"
  - Plans/Goal_Runtime_System.md#GRS-039
  - Plans/Goal_Runtime_System.md#GRS-040
preserved_exact_tokens:
  - "ACD-665"
  - "Go on with a session from another tool"
  - "Take over"
  - "session epoch"
  - "draft_id"
  - "initial_message_ref"
  - "PM receipts"
  - "GRS-039"
  - "GRS-040"
negative_constraints:
  - "Do not take over sign-ins, keys, permissions or allowed tools."
  - "Do not write into the session of the other tool."
  - "Do not send imported text as a message of the person."
  - "Do not let imported external sessions bypass Goal/Tool/Permission ownership."
  - "Do not store a key or another secret of the imported session."
owner_hints:
  - Plans/assistant-chat-design.md
  - Plans/Goal_Runtime_System.md
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-039, ContractName:Plans/Goal_Runtime_System.md#GRS-040, ContractName:Plans/MCP_Integration.md#MI-032, ContractName:Plans/assistant-chat-design.md#ACD-444
