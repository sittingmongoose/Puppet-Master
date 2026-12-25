# Shard 161: Stored rows with a step of their own - 2026-12-22

Source: `Plans/storage-plan.md`

Source lines: L80491-L80767

Source SHA256: `a119ecb29dea50b141c3e08a5100bcc403605fb1f53f9a5bffb5112b2abe62e9`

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

### SP-3208 - Stored Records That Are Still Too Narrow Or Missing (Open)

```yaml
plan_unit_id: SP-3208
unit_type: schema_contract
status: draft
owner_doc: Plans/storage-plan.md
canonical_text: >-
  OPEN. Some buttons wait for a stored record that cannot hold what they need, or that does not exist yet. The table below this unit has one row
  for each. All of these records change in one plan change of its own, after the seven new editions of stored records (DL-2625
  to DL-2631), because the hashes of their files stand in other contracts and are renewed there in the same change. The
  change of these records is Jared's to allow.
  Each new record gets a family of its own in Plans/storage_value_registry.json in that step, with its key, its writer and how long
  it is kept. One that can grow past the value limit of its family, such as a list of imported entries, is stored in parts.
  Until a row is done, its buttons are greyed out with handler_unavailable and save nothing. A row
  that says not greyed out is the exception, and it names what works before. The units that own the
  buttons say what a person sees before and after.
gui_related: false
gui_classification_reason: Holds the open stored records; the units named in its table own what a person sees.
split_recommended: false
depends_on: [SP-231]
unblocks: []
acceptance_criteria:
  - "A hold of kind manual_keep on one artifact passes the schema, one named unit is its writer, and cleaning up after the artifact's last day leaves that artifact. Wrong: the pin stands on the run and keeps every artifact of it."
  - "A legal hold on a run and a hold of kind recent_run read and write as before. Wrong: an old hold no longer passes the schema."
  - "The kinds of ConnectionDraftRecord and of IntegrationConnectionCommandRequest are the same list, and a draft of each kind passes the schema. Wrong: a kind that the request takes and the draft refuses."
  - "A draft of kind provider_service without a key and without a project is saved, tested and turned on. Wrong: a made-up project_id or profile_ref is needed to pass the schema, in the draft, the request or the result."
  - "An existing registry is tested and gets a new address before and after this change. Wrong: it stops working because of the new kinds."
  - "The proof of a folder of the person's own says no_publisher, and the same proof for a package from a publisher is refused. Wrong: it says verified, or an unsigned package from a publisher passes."
  - "A crew with member_claim and test_results starts in a chat without a project, and its run shows both. Wrong: only the definition of a project takes them."
  - "A saved crew and the time of one artifact are there after a restart and after every projection was rebuilt. Wrong: they stand only in a projection or in settings meant for something else."
  - "An artifact with 2 days left is deleted on day 1 and brought back on day 6: it has its content and 2 days left. On day 8 of another one the content is gone and the row stays, also after the index was rebuilt. Wrong: the content goes on day 1, or the removal is forgotten with the index."
  - "Recordings go to a second folder: after a restart and after the index was rebuilt each recording is still found there. Wrong: it is looked for in the usual store and shown as gone."
  - "A draft of kind forge that was saved before the change is still read. Wrong: it must be typed again."
  - "Every contract that names the hash of one of the changed files names the new one. Wrong: a check passes on the old file."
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
  - Plans/storage_value_registry.json
  - Plans/application_workflow_contracts.schema.json
  - Plans/collaborative_workflows_contracts.schema.json
  - Plans/plugin_package_contracts.schema.json
  - Plans/plugin_contracts.schema.json
  - Plans/settings_system_contracts.schema.json
  - Plans/server_system_contracts.schema.json
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Runtime_Artifacts_Panel.md#RAP-150
  - Plans/Shared_Integration_Runtime.md#SIR-077
  - Plans/Models_System.md#MS-221
  - Plans/Settings_System.md#SSYS-082
  - Plans/Containers_Registry_and_Unraid.md#CRAU-141
  - Plans/Plugins_System.md#PLUG-139
  - Plans/UI_Command_Catalog.md#UCC-254
  - Plans/Models_System.md#MS-223
  - Plans/Settings_System.md#SSYS-081
  - Plans/Runtime_Artifacts_Panel.md#RAP-153
  - Plans/Runtime_Artifacts_Panel.md#RAP-154
  - Plans/Runtime_Artifacts_Panel.md#RAP-152
preserved_exact_tokens:
  - "retention_hold_record"
  - "manual_keep"
  - "ConnectionDraftRecord"
  - "connection_kind"
  - "saved_crew_record"
  - "device_open_view_record"
  - "artifact_lifecycle_record"
  - "artifact_location_record"
  - "handler_unavailable"
negative_constraints:
  - "Do not give SP-288 this work; only legal_hold belongs to its producer."
  - "Do not mark a row done while RAP-150, RAP-152, RAP-153, RAP-154, SIR-077, SSYS-082, MS-221, MS-223, SSYS-081, PLUG-139, UCC-254 or CRAU-141 still says that its record cannot hold it."
owner_hints:
  - Plans/storage-plan.md
  - Plans/Shared_Integration_Runtime.md
```

| Record | What is missing | Who is held up | What shows that it is done |
|---|---|---|---|
| `retention_hold_record` | A scope for one artifact: `scope_kind` also takes artifact, and `artifact_id` stands beside it. Both are in `HoldCoreV1` and in `ResolvedTarget`, which are repeated in the three `storage_retention_hold` files and in `run_started_retention_selection` of `Plans/event_index_consumer_adoption.schema.json`. And a unit that writes and clears `manual_keep`, which `Plans/storage_value_registry.json` then names as a producer of that family. Keep for writes it too, when it ends the pin of an artifact (RAP-153), and so do Delete, which takes it off, and Bring back, which sets it again (RAP-152) | Pin and Unpin, `Plans/Runtime_Artifacts_Panel.md#RAP-150` | A pinned artifact is there after its last day, and Unpin lets it go |
| a saved crew (new, `saved_crew_record`) | The whole record: crew_id, name, revision, `saved_crew_lineup`, assignment_strategy, parallelism and member_handoff, kept at the settings home for every project. The one writer is `handlers::models::crew_change` | New crew, Edit, Add member, Duplicate and Delete, `Plans/Models_System.md#MS-223` | A crew is in the list after a restart with all it was saved with, and a second save with an old revision is refused |
| the lifecycle of one artifact (new, `artifact_lifecycle_record`) | A durable record by artifact_id that `artifacts_index.v1` is rebuilt from, with the time this one artifact is kept. It carries `retention_revision`, which goes up with each choice and is 0 before the first one. The writers of the time are `handlers::artifacts::keep_for` and, at Bring back, `handlers::artifacts::restore`, and each of the two raises `retention_revision` | Keep for on one artifact, `Plans/Runtime_Artifacts_Panel.md#RAP-153` | The index is deleted and rebuilt, and the artifact still has its own time, and a second choice with an old revision is refused |
| `CollaborativeDefinition` of a crew, and `CollaborationDefinitionApplicationV1` of a crew in a chat without a project | `assignment_strategy` also takes `member_claim` and `same_task`, in both lists: `assignment_strategy` and `assignment_strategyApplicationV1`. `manager_directed`, `explicit_static` and `adaptive` stay as they are. Both definitions also get `member_handoff` with the four choices of the crew; left out, it counts as task_summary, so that runs of today are read as before | The choices Members claim work and Same task for everyone, and what members hand on, when a crew starts, `Plans/Models_System.md#MS-223` | A crew with each of the two choices starts in a project and in a chat without one, and its run shows that choice and what members hand on after a restart |
| `PluginUpdateDiff`, `PluginPackageSupplyChainProof` and the request of `cmd.agent_plugin.update` | In `PluginUpdateDiff`: `from_folder` and `to_folder`; `candidate_signature_verification_status` also takes no_publisher, also where `review_disposition` is approved_for_attempt; `prior_verified_generation_retained` may be false and `rollback_package_proof_ref` null, which the page shows as no way back; and `from_package_sha256` and `before_sha256` of `CollectionAxisDiff` may be null when the old hashes are gone. In the proof `signature_verification_status` also takes no_publisher, and so does `verification_status` in the `SignatureSnapshot` of a `SignatureAxisDiff`. Then `publisher_ref`, `signature_algorithm`, `key_id` and `trust_root_ref` are null, and `license_ref` and `sbom_ref` may be. So the proof record of such a folder exists and says no_publisher, and `package_proof_ref` and `supply_chain_ref` name it as they do today. In the request `rollback_ref` may be null, as it may in the result today. All of this only for a folder of the person's own. A package from a publisher needs what it needs today | Pick folder, `Plans/Plugins_System.md#PLUG-139` | A moved folder without a kept copy is taken in with what the record says of it, and an unsigned package from a publisher is still refused |
| `client_record` | `time_zone`, which each device tells when it connects | Time zone, Same as this device, for destinations outside the app; not greyed out: the choice is saved and counts for the pop-ups of the device itself from the start, and until this row is done the clock of the server counts outside the app, `Plans/Settings_System.md#SSYS-081` | The phone is off and the server restarts: Slack is still quiet by the clock of the phone |
| what a device has open (new, `device_open_view_record`) | One record for each paired device: client_id, when it was used last, and each open Goal, chat, terminal, editor and debug session by its identity, for a chat with the last message that was read and for an editor with the cursor. It holds no text. The one writer is the Server owner, from what the device tells while it is connected and only for the kinds whose switch is on there. It ends with the pairing | The five switches of Continue on another device, `Plans/Settings_System.md#SSYS-082` | The PC is switched off, and the laptop opens the two chats that were open there, where reading stopped |
| one import of a history archive (new, `import_job_record`) | The whole record: import_job_id, archive_ref, the hash of the archive, target, project_id for This project, collision_answer, preview_id with the state of the history that this preview saw, each entry that has arrived with its identity in the archive, the hash of its content there and its identity here, the messages that a merge added to a chat, when it began and whether it ended. It holds no password and stays as long as one of its entries is here. The one writer is `handlers::history::import` | Import, `Plans/UI_Command_Catalog.md#UCC-254` | An import that broke off after 5 of 12 chats is taken up after a restart with its import_job_id alone, goes into the same project, and brings the other 7 |
| the same `artifact_lifecycle_record`, and a chat of a removed cleanup group | One entry for each removal: removal_id, what was removed, who did it and when, the day it is gone, the keep-for time that was left, whether it was pinned, and the use as proof that was shown; for a chat its thread_id, expected_thread_revision and the yes with the device that gave it. The one writer is `handlers::artifacts::delete`, and `handlers::artifacts::restore` ends an entry and writes the day on which the time then ends, so that the days that were left count from the day of Bring back. Beside the entries, for each cleanup group the items that the person chose to keep, written by `handlers::artifacts::cleanup_keep` | Delete and Bring back, and Keep of a cleanup group, `Plans/Runtime_Artifacts_Panel.md#RAP-152` | A removed artifact can be brought back for 7 days with the time and the pin it had, and its row stays afterwards |
| a storage location (new, `artifact_location_record`) | The list of locations as one record with one revision, which goes up with each change and is 0 while no location was ever added; for each location location_id, name, folder, kinds and whether it still takes new artifacts; and the location_id beside the content reference of an artifact, left out for the usual store. The one writer is `handlers::artifacts::location_change` | Add location and Remove, `Plans/Runtime_Artifacts_Panel.md#RAP-154` | A recording in a second folder opens after a restart, and says that the folder cannot be reached when it is not there |
| `ConnectionDraftRecord` | The kinds of `IntegrationConnectionCommandRequest` that it does not take yet, `provider_service` and `other_registered` among them. For both kinds also: `project_id` may be null in the draft, in `IntegrationConnectionCommandRequest` and in `IntegrationConnectionCommandResult`, because they belong to the whole app and are set up without a project too. So that the result can tell when it may be null, it gets the `connection_kind` of its request. For `provider_service` also: `profile_ref` may be null in the draft in each of its states and in the mutation of the activate request, because a service without a key has no profile. What the states of such a draft are is in SIR-035 | Add a service and Enter address at Local model server, `Plans/Models_System.md#MS-221`, and Add registry, the first set-up of a container registry, `Plans/Containers_Registry_and_Unraid.md#CRAU-141`; both kinds stand in `Plans/Shared_Integration_Runtime.md#SIR-077` | A draft of each kind is saved and read back with its kind |

ContractRef: ContractName:Plans/storage-plan.md#SP-231, ContractName:Plans/storage-plan.md#SP-288, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/Shared_Integration_Runtime.md#SIR-077, ContractName:Plans/Plugins_System.md#PLUG-139, ContractName:Plans/UI_Command_Catalog.md#UCC-254, ContractName:Plans/Settings_System.md#SSYS-082, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/Settings_System.md#SSYS-081, ContractName:Plans/Models_System.md#MS-223, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-152, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-153, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-154
