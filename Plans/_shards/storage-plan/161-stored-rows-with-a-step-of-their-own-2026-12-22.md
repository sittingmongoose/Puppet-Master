# Shard 161: Stored rows with a step of their own - 2026-12-22

Source: `Plans/storage-plan.md`

Source lines: L80491-L80728

Source SHA256: `b4cf4050ffd530e6a6eb803d3792fe38c17ca46818f82f396e05804a58fa2be0`

---

## Stored rows with a step of their own - 2026-12-22

### SP-3205 - The Stored Row Of The Home Layout

```yaml
plan_unit_id: SP-3205
unit_type: schema_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  The stored row of the Home layout is its own step, so that every unit that writes or reads the layout can rest on
  it. This unit materializes the family home_workspace_layout_v2 with the key
  home_workspace_layout.v2:{project_id}:{workspace_tab_id}, the schema Plans/home_workspace_layout_v2.schema.json and
  the retention RP-CONFIG-CURRENT, in the form SP-231 sets. What the record means, when it is written and how a v1
  layout becomes a v2 layout stays with SP-330, its event and receipts stay with SP-273.
gui_related: false
gui_classification_reason: Defines a stored row; F3-630 owns the panels and SP-330 the behaviour of the record.
split_recommended: false
depends_on: [DL-180, SP-231]
unblocks: []
acceptance_criteria:
  - "The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row."
  - "Every valid record in Plans/home_workspace_layout_v2_fixtures.json passes the stored value schema, and every case the file marks as rejected by the schema is refused."
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plan-index.py validate
risk_class: home_layout_written_before_its_row
reasoning_tier: high
context_scope: home_workspace_layout_v2_row
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
  - Plans/home_workspace_layout_v2.schema.json
node_compile_hint:
  mode: storage_value_row
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/storage-plan.md#SP-330
  - Plans/storage-plan.md#SP-231
preserved_exact_tokens:
  - "home_workspace_layout_v2"
  - "home_workspace_layout.v2:{project_id}:{workspace_tab_id}"
  - "RP-CONFIG-CURRENT"
negative_constraints:
  - "Do not write a Home layout from this unit."
owner_hints:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
```

ContractRef: ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/storage-plan.md#SP-273, ContractName:Plans/Decision_Log.md#DL-180

### SP-3206 - Every Required Storage Row Is There

```yaml
plan_unit_id: SP-3206
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  This unit closes the register of stored values. SP-231 sets the form, and each required row is materialized by the
  unit that owes it. Here, after all of them, every row in critical_family_ids and mvp_required_family_ids exists, and
  the list of missing rows that SP-231's check gives in the app is empty.
gui_related: false
gui_classification_reason: Checks that stored rows are complete; it has no screen.
split_recommended: false
depends_on: [SP-231, ACD-445, EP-099, EP-103, MI-040, PNC-010, PNC-013, PNC-014, PWIZ-014, PWIZ-021, SP-214, SP-288, SP-655, SP-3205, UF-091]
unblocks: []
acceptance_criteria:
  - "Every required family has exactly one machine registry row, canonical key, closed materialized value schema, owner, producer/consumer, migration, recovery, retention, and redaction disposition."
  - "Every critical family exists, is materialized, and is launch-critical; no mixed-owner bundled row remains."
  - "In the app SP-231's check of the register names no missing row. Wrong: a row is missing and the check passes."
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-implementation-readiness.py self-test
risk_class: required_storage_row_missing
reasoning_tier: high
context_scope: storage_value_register_closing
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
node_compile_hint:
  mode: storage_value_register_closing
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/storage-plan.md#SP-231
  - Plans/storage-plan.md#SP-243
preserved_exact_tokens:
  - "critical_family_ids"
  - "mvp_required_family_ids"
negative_constraints: []
owner_hints:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
```

ContractRef: ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-243, ContractName:Plans/storage-plan.md#SP-3205

### SP-3207 - The Stored Import Of A Taken-Over Session

```yaml
plan_unit_id: SP-3207
unit_type: schema_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  The import of a session from another AI tool (ACD-665) has its own stored row from Take over on, because at that
  time there is no thread that could hold it. This unit materializes two families in the form SP-231 sets:
  chat_draft_import_project with the key
  chat_draft_import.project.v1:{hex(storage_instance_id)}:{hex(project_id)}:{hex(draft_id)} for a chat of a Project, and
  chat_draft_import_application with the key
  chat_draft_import.application.v1:{hex(storage_instance_id)}:{hex(server_id)}:{hex(draft_id)} for a chat without a
  Project. Both hold the same record of Plans/chat_draft_import.schema.json.
  The record holds the draft_id, what GRS-039 asks for, the messages and the transcript as text without keys and other
  secrets, and the parts that could not be read. The secrets are taken out before the first write, so no earlier
  version of the row holds one. When the row would be larger than 16 KiB, its texts are references of SP-337.
  The row alone brings the draft back: at the start of the program every row without a thread_id gives its draft with
  the import in it. A draft without an import has no row.
  thread_id is null until the person's first own message commits (ACD-614). The same transaction that makes the thread
  sets thread_id, once. A repeat of that commit finds it set and joins nothing a second time. From then on the thread
  reads its imported messages from this row, and the row goes when the thread is deleted.
  When the person throws the draft away, the row and the texts only it refers to are deleted, and no tombstone is made
  (ACD-614). The rows write no event of their own.
  A chat that moves takes its import along like its other conversation records (SP-350).
gui_related: false
gui_classification_reason: Defines a stored row; ACD-665 owns what a person sees.
split_recommended: false
depends_on: [SP-231, SP-337, SP-349, SP-350, GRS-039]
unblocks: []
acceptance_criteria:
  - "The program is closed after Take over and before a message: the row is there with thread_id null, and at the next start the draft shows the same import. Wrong: the draft is there and empty."
  - "The draft is thrown away: no row and no text of the import is left, and no event was written. Wrong: a row without a draft stays."
  - "The first message is sent, and its commit is repeated after a crash: one thread, and the import is joined to it once. Wrong: the import stands in it twice, or thread_id changes."
  - "A record with a key or a token in a message is refused by the schema before it is written."
  - "An ordinary draft is opened and closed again without a message: neither family has a row for it."
  - "The same draft_id in a Project and without one gives two different keys."
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plan-index.py validate
risk_class: outside_session_lost_or_kept_without_a_chat
reasoning_tier: high
context_scope: outside_session_take_over
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
  - Plans/chat_draft_import.schema.json
node_compile_hint:
  mode: storage_value_row
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 21: A, it is only read and goes on in a new thread here"
  - Plans/assistant-chat-design.md#ACD-665
  - Plans/storage-plan.md#SP-231
preserved_exact_tokens:
  - "chat_draft_import_project"
  - "chat_draft_import_application"
  - "chat_draft_import.project.v1:{hex(storage_instance_id)}:{hex(project_id)}:{hex(draft_id)}"
  - "chat_draft_import.application.v1:{hex(storage_instance_id)}:{hex(server_id)}:{hex(draft_id)}"
  - "RP-CHAT-THREAD-LIFETIME"
negative_constraints:
  - "Do not store a key or another secret of the imported session."
  - "Do not write an event for an import."
  - "Do not store a draft that holds no import."
owner_hints:
  - Plans/storage-plan.md
  - Plans/storage_value_registry.json
  - Plans/assistant-chat-design.md
```

ContractRef: ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-337, ContractName:Plans/storage-plan.md#SP-349

### SP-3208 - Two Stored Records That Are Still Too Narrow (Open)

```yaml
plan_unit_id: SP-3208
unit_type: schema_contract
status: draft
owner_doc: Plans/storage-plan.md
canonical_text: >-
  OPEN. Two buttons wait for a stored record that cannot hold what they need. The table below this unit has one row
  for each. Both records change in one plan change of its own, after the seven new editions of stored records (DL-2625
  to DL-2631), because the hashes of their files stand in other contracts and are renewed there in the same change. The
  change of the two records is Jared's to allow.
  Until a row is done, its buttons are greyed out with handler_unavailable and save nothing. The three units that own the
  buttons say what a person sees before and after.
gui_related: false
gui_classification_reason: Holds two open stored records; RAP-150, MS-221 and CRAU-141 own what a person sees.
split_recommended: false
depends_on: [SP-231]
unblocks: []
acceptance_criteria:
  - "A hold of kind manual_keep on one artifact passes the schema, one named unit is its writer, and cleaning up after the artifact's last day leaves that artifact. Wrong: the pin stands on the run and keeps every artifact of it."
  - "A legal hold on a run and a hold of kind recent_run read and write as before. Wrong: an old hold no longer passes the schema."
  - "The kinds of ConnectionDraftRecord and of IntegrationConnectionCommandRequest are the same list, and a draft of each kind passes the schema. Wrong: a kind that the request takes and the draft refuses."
  - "A draft of kind forge that was saved before the change is still read. Wrong: it must be typed again."
  - "Every contract that names the hash of one of the two files names the new one. Wrong: a check passes on the old file."
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plan-index.py validate
risk_class: button_waits_for_a_record_nobody_changes
reasoning_tier: high
context_scope: open_stored_records
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/storage_retention_hold_contracts.schema.json
  - Plans/shared_integration_runtime.schema.json
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Runtime_Artifacts_Panel.md#RAP-150
  - Plans/Shared_Integration_Runtime.md#SIR-077
  - Plans/Models_System.md#MS-221
  - Plans/Containers_Registry_and_Unraid.md#CRAU-141
preserved_exact_tokens:
  - "retention_hold_record"
  - "manual_keep"
  - "ConnectionDraftRecord"
  - "connection_kind"
  - "handler_unavailable"
negative_constraints:
  - "Do not give SP-288 this work; only legal_hold belongs to its producer."
  - "Do not mark a row done while RAP-150, SIR-077, MS-221 or CRAU-141 still says that its record cannot hold it."
owner_hints:
  - Plans/storage-plan.md
  - Plans/Shared_Integration_Runtime.md
```

| Record | What is missing | Who is held up | What shows that it is done |
|---|---|---|---|
| `retention_hold_record` | A scope for one artifact with its artifact_id, and a unit that writes and clears `manual_keep` | Pin and Unpin, `Plans/Runtime_Artifacts_Panel.md#RAP-150` | A pinned artifact is there after its last day, and Unpin lets it go |
| `ConnectionDraftRecord` | The kinds of `IntegrationConnectionCommandRequest` that it does not take yet, `provider_service` and `other_registered` among them | Add a service, `Plans/Models_System.md#MS-221`, and Add registry, the first set-up of a container registry, `Plans/Containers_Registry_and_Unraid.md#CRAU-141`; both kinds stand in `Plans/Shared_Integration_Runtime.md#SIR-077` | A draft of each kind is saved and read back with its kind |

ContractRef: ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-288, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/Shared_Integration_Runtime.md#SIR-077, ContractName:Plans/Models_System.md#MS-221
