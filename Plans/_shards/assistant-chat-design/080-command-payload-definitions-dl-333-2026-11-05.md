# Shard 080: Command payload definitions (DL-333, 2026-11-05)

Source: `Plans/assistant-chat-design.md`

Source lines: L29681-L33620

Source SHA256: `bfe0cf9a9c455a72ed3da8dcb738eea0c78d46c0ff153ff5ccfcdefde10e1cdc`

---

## Command payload definitions (DL-333, 2026-11-05)

Typed payload definitions for the assistant chat command families that `Plans/UI_Command_Catalog.md#UCC-230` routes to this document (DL-333). Each unit below is a `command_contract` PlanUnit; the fenced `command_payload_definitions` block after it gives each active command its args, owner result and narrowed error and disabled-reason codes in `pm.command_payload_definitions.v1`. The catalog keeps ids, labels, availability and aliases; the strict schema overlay keeps the common envelope and the closed code sets.

### ACD-637 - Chat Thread Lifecycle, Context Lens, Thread Worktree And Context Detail Command Payload Definitions

```yaml
plan_unit_id: ACD-637
unit_type: command_contract
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Typed payload definitions for the chat thread lifecycle and discovery, Context Lens, assistant
  thread worktree, and thread context-detail commands that UI_Command_Catalog UCC-056..UCC-060
  register (DL-333). The definitions block below gives each active command its args, owner result
  and narrowed error and disabled-reason codes in pm.command_payload_definitions.v1. The catalog
  keeps ids, labels, availability and aliases; the strict schema overlay keeps the common envelope
  and the closed code sets. Every command wired through ChatOwnerCommandRequestV2 carries its typed
  args as that request's owner input, named by owner_input_schema_ref and carried by owner_input_ref
  and owner_input_sha256; a local result named here is the domain payload that ChatOwnerCommandResultV2
  carries by owner_result_ref. cmd.chat.new carries the ChatNewRequestScopeV2 draft identity
  (UCC-230 identity exemption, DL-333 resolution 8). The three thread context-detail commands carry
  CV-360's placement fields where, mode, by and background, as UCC-200's table of routes that open or
  reveal a tab and their production wiring rows require, and open and focus return CV-360's open result.
  Judgments the definitions make are in each definition's judgments list (DL-341).
  cmd.chat.worktree.bind_existing is a retired non-alias (DL-335) and gets no definition or alias here.
  The six thread worktree commands take their disabled states from CV-159's backend-aware admission, not
  from the older Git-only base clause, and cmd.chat.worktree.pr records the CV-160 compatibility alias
  cmd.chat.worktree.create_pr.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible chat thread, Context Lens, thread worktree and context-detail commands.
depends_on: [UCC-230, UCC-056, UCC-057, UCC-058, UCC-059, UCC-060, UCC-200, CV-360, CV-159, CV-160, ACD-191, ACD-192, ACD-193, ACD-194, ACD-460, ACD-461, DL-333, DL-335, DL-341]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to ACD-637 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/assistant-chat-design.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.chat.new, cmd.chat.archive, cmd.chat.delete, cmd.chat.rename, cmd.chat.pin, cmd.chat.export, cmd.chat.search, cmd.chat.context_lens.toggle, cmd.chat.context_lens.set_mode, cmd.chat.context_lens.turn_off, cmd.chat.context_lens.toggle_message_selection, cmd.chat.context_lens.clear_selection, cmd.chat.context_lens.apply_subcompact, cmd.chat.context_lens.revert_subcompact, cmd.chat.worktree.create, cmd.chat.worktree.unbind, cmd.chat.worktree.remove, cmd.chat.worktree.merge, cmd.chat.worktree.pr, cmd.chat.worktree.info, cmd.chat.compact_context, cmd.chat.open_thread_context_details, cmd.chat.focus_thread_context_details, cmd.chat.close_thread_context_details]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token (the grouped cmd.chat.{new,archive,delete,rename,pin,export,search} token, the cmd.chat.worktree.* family token, the compatibility alias cmd.chat.worktree.create_pr per CV-160, retired cmd.chat.worktree.bind_existing per DL-335).
  - Do not define the project-scope cmd.git.worktree.* family here; UCC-230 routes it to W-095.
owner_boundary_notes:
  - "Registration of cmd.chat.delete: Plans/UI_Command_Catalog.md#UCC-056. This unit refers to that registration and makes no second one."
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Prompt_Pipeline.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: ACD-637
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.chat.new
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        draft_id:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required draft_id (string, minLength 1, maxLength 256); the draft identity UCC-230's identity exemption names (DL-333 resolution 8)"
        place_kind:
          type: enum
          values: [no_project, project]
          required: true
          default: none
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 place_kind enum [no_project, project]"
        project_id:
          type: id
          required: false
          default: none
          required_when: {field: place_kind, in: [project]}
          forbidden_when: {field: place_kind, in: [no_project]}
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required project_id (string 1..256 or null); UCC-230 envelope common optional project_id (type id) restated"
        initial_message_ref:
          type: ref
          required: true
          nullable: true
          default: none
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required initial_message_ref (string 1..256 or null); the first user message whose commit mints thread_id (UI_Command_Catalog.md:734)"
        initial_message_sha256:
          type: sha256
          required: true
          nullable: true
          default: none
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required initial_message_sha256 (pattern ^[0-9a-f]{64}$ or null), the digest beside initial_message_ref"
        expected_context_revision:
          type: integer
          required: true
          default: none
          constraints: {minimum: 0}
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required expected_context_revision (integer, minimum 0)"
        return_context_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2 required return_context_ref (string 1..256)"
      identity_exemptions:
        - {field: thread_id, decision: DL-333, reason: "UCC-230 identity_exemptions: cmd.chat.new runs before a thread exists; thread_id is minted when the first user message commits (DL-333 resolution 8)"}
      owner_request: Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewRequestScopeV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/assistant_chat_contracts.schema.json#/$defs/ChatNewResultScopeV2
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:734) states no command_kind. New Thread mints draft identity and later the durable thread, a state change rather than a view toggle."
        - key: disabled_reason_codes
          choice: [not_configured]
          gap_note: "The row's only precondition is chat_available (UI_Command_Catalog.md:734); canon names no disabled code for it, so chat_available false is read as not_configured."
        - key: field:project_id
          choice: optional, required when place_kind is project and forbidden when place_kind is no_project
          gap_note: "ChatNewRequestScopeV2 lists project_id in required as string 1..256 or null and states no if/then tying it to place_kind; ACD-508 (assistant-chat-design.md:28737) makes project_id null for the No project place, which supports the forbidden_when branch. UCC-230 refuses nullable: true on a restated common optional field, and project_id is one (UCC-230 envelope common_optional), so the definition cannot carry it as required and nullable. Choice: the UICommand arg is absent for a no-Project thread and present for a Project thread, and the handler writes project_id null into the owner request when it is absent. Alternative, once the overlay allows it: required: true, nullable: true, null exactly when place_kind is no_project. Canon disagrees here: the owner request requires the field and the overlay forbids marking the restated common field nullable."
        - key: omitted:initiating_client_id
          choice: omitted
          gap_note: "ChatNewRequestScopeV2 requires initiating_client_id; canon does not say whether the caller or the dispatcher supplies it. Left to the handler, which takes it from the dispatch envelope (source_surface, actor_ref)."
        - key: omitted:server_id
          choice: omitted
          gap_note: "ChatNewRequestScopeV2 requires server_id; canon does not say who supplies it. Left to the handler, which resolves the actual Server of the selected WorkflowScopeV2."
        - key: omitted:execution_host_id
          choice: omitted
          gap_note: "ChatNewRequestScopeV2 requires execution_host_id; canon does not say who supplies it. Left to the handler, which resolves it with the scope."
        - key: omitted:execution_environment_id
          choice: omitted
          gap_note: "ChatNewRequestScopeV2 requires execution_environment_id; canon does not say who supplies it. Left to the handler, which resolves it with the scope."
    - command_id: cmd.chat.archive
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:735) states no command_kind. Archiving is the lifecycle transition to archived (assistant-chat-design.md Thread Lifecycle State Machine), a durable state change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's preconditions thread_selected && !active_run_in_thread (UI_Command_Catalog.md:735) name no disabled code; both are read as blocked states."
    - command_id: cmd.chat.delete
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        confirmation_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "row precondition delete_confirmed (UI_Command_Catalog.md:736) per UCC-230 identity rule; UCC-230 envelope common optional confirmation_ref restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, unsupported]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:736) states no command_kind. Deleting persists the content-free tombstone and requests purge, a terminal lifecycle transition."
        - key: disabled_reason_codes
          choice: [blocked_state_required, unsupported]
          gap_note: "The row's preconditions (UI_Command_Catalog.md:736) name no disabled code: thread_selected, delete_confirmed and !active_run_in_thread are read as blocked states, deletion_family_available false as unsupported."
    - command_id: cmd.chat.rename
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        title:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: >-
            The field name title is canon: assistant-chat-design.md:1161 (Thread Identity Model: title is
            user-editable without changing identity) and the row renames the selected thread title
            (UI_Command_Catalog.md:737). Canon states no length bound; min_length 1 and max_length 256 are
            chosen here and stay open for the chat owner.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:737) states no command_kind. Renaming persists the thread title, a durable metadata change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's precondition thread_selected (UI_Command_Catalog.md:737) names no disabled code; it is read as a blocked state."
    - command_id: cmd.chat.pin
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        pinned:
          type: boolean
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row says "Pins or unpins the selected thread" (UI_Command_Catalog.md:738); canon does
            not state whether the command is a no-argument toggle or carries an explicit pinned
            boolean, and names no field. Choice: optional pinned boolean, absent = toggle the
            current pin state. Alternative: no argument at all, pure toggle.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:738) states no command_kind. Pin/unpin persists thread-list pin state, a durable state change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's precondition thread_selected (UI_Command_Catalog.md:738) names no disabled code; it is read as a blocked state."
    - command_id: cmd.chat.export
      ucc_units: [UCC-056]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        format:
          type: string
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row exports "to the supported local export format" (UI_Command_Catalog.md:739) but
            never names the format or formats and states no default. Choice: optional opaque format
            token, absent = the surface's default export format. Alternative: a closed enum once an
            owner names the supported formats.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadExportResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6A row (UI_Command_Catalog.md:739) states no command_kind. Exporting produces a local export artifact, an owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's precondition thread_selected (UI_Command_Catalog.md:739) names no disabled code; it is read as a blocked state."
    - command_id: cmd.chat.search
      ucc_units: [UCC-056]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        query:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: >-
            The row searches within the selected thread (UI_Command_Catalog.md:740) but names no query
            field. Choice: query, the field name the /web search schema uses (assistant-chat-design.md:341);
            min_length 1 and max_length 256 are chosen here, no canon bound exists for in-thread search.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatThreadSearchResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases:
        - {command_id: 'cmd.chat.{new,archive,delete,rename,pin,export,search}', kind: family_alias,
           source: "UCC-056 preserved_exact_tokens grouped token; UI_Command_Catalog.md:730; UCC-230 non_definition_tokens"}
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The 2.6A row (UI_Command_Catalog.md:740) states no command_kind. In-thread search reads the chat index and restores focus to matches; it changes no durable thread state."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's precondition thread_selected (UI_Command_Catalog.md:740) names no disabled code; it is read as a blocked state."
    - command_id: cmd.chat.context_lens.toggle
      ucc_units: [UCC-057]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The Context Lens row (UI_Command_Catalog.md:750) states no command_kind. Toggling only opens or closes the dropdown."
        - key: response_kind
          choice: owner_operation
          gap_note: "The row is dropdown view state, but its production wiring row (Plans/Wiring_Matrix.production.json catalog.chat_context_lens_toggle) names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts rather than a local projection."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The Lens is thread-local (assistant-chat-design.md section 17.6) and canon names no disabled code; no selected thread is read as a blocked state."
    - command_id: cmd.chat.context_lens.set_mode
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        context_lens_mode:
          type: enum
          values: [mute, focus, subcompact]
          required: true
          default: none
          provenance: canon
          source: "row 'Set active mode to mute, focus, or subcompact' (UI_Command_Catalog.md:751); overlay UCC-056..UCC-060 optional identity context_lens_mode"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensModeResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:751) states no command_kind. Setting the mode establishes the one active shaping mode, and Mute/Focus apply immediately (assistant-chat-design.md section 17.6), a shaping change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Thread-local control (section 17.6); canon names no disabled code, so no selected thread is read as a blocked state."
    - command_id: cmd.chat.context_lens.turn_off
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensTurnOffResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:752) states no command_kind. Turn Off clears selection and releases applied shaping with an attributable receipt (ACD-460), an owner state change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Thread-local control (section 17.6); canon names no disabled code, so no selected thread is read as a blocked state."
    - command_id: cmd.chat.context_lens.toggle_message_selection
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        message_id:
          type: id
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The catalog row toggles "one message" (UI_Command_Catalog.md:753) and the wiring row says
            "message ids[] selection mutation" (Plans/Wiring_Matrix.md Context Lens minimum rows):
            single message_id versus a list is not settled. Choice: one message_id per dispatch
            (the catalog row's own words); a batch list variant stays open.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensSelectionResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:753) states no command_kind. Toggling mutates the thread-local selection set, which Mute/Focus apply immediately."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; no selected thread or message is read as a blocked state."
    - command_id: cmd.chat.context_lens.clear_selection
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensSelectionResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:754) states no command_kind. Clearing mutates the thread-local selection set without touching canonical history."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Thread-local control (section 17.6); canon names no disabled code, so no selected thread is read as a blocked state."
    - command_id: cmd.chat.context_lens.apply_subcompact
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        context_projection_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row applies "from the current source-bound preview" (UI_Command_Catalog.md:755) and
            ACD-460 binds previews to exact scope, source revisions, shaping revision and summary
            identity, but canon names no preview identity field. Choice: the overlay's
            context_projection_ref carries the source-bound preview; alternative: a dedicated
            subcompact preview ref, which no canon names.
        confirmation_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "row 'Requires explicit confirmation' (UI_Command_Catalog.md:755) per UCC-230 identity rule; UCC-230 envelope common optional confirmation_ref restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensSubcompactResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:755) states no command_kind. Applying creates the local summary artifact and changes effective context assembly (ACD-460), an owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required, stale_projection]
          gap_note: "Canon names no disabled code. The row requires source/shaping currentness (UI_Command_Catalog.md:755) and ACD-460 refuses Apply on drift, read as stale_projection; no selected thread or missing confirmation is a blocked state."
    - command_id: cmd.chat.context_lens.revert_subcompact
      ucc_units: [UCC-057]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        context_projection_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            Canon names no field for the subcompacted region being restored. The row restores "a
            previously subcompacted region" using canonical source refs (UI_Command_Catalog.md:756)
            and the wiring row restores "original selected message block" (Plans/Wiring_Matrix.md
            Context Lens minimum rows). Choice: the overlay's context_projection_ref identifies the
            applied shaping projection whose region is restored; alternative: a region or message-range
            ref, which no canon names.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ContextLensSubcompactResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The Context Lens row (UI_Command_Catalog.md:756) states no command_kind. Reverting restores a subcompacted region to full effective-context state through rehydration, an owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required, stale_projection]
          gap_note: "Canon names no disabled code. Rehydration uses canonical source refs (UI_Command_Catalog.md:756), so a stale projection is read as stale_projection; no selected thread or no subcompacted region is a blocked state."
    - command_id: cmd.chat.worktree.create
      ucc_units: [UCC-058, UCC-059]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id, branch_name?, base_ref? } (W.11 cmd.chat.worktree.create row); overlay UCC-056..UCC-060 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        branch_name:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "The name branch_name? is canon (W.11 cmd.chat.worktree.create); canon states no length bound, so min_length 1 and max_length 256 are chosen here."
        base_ref:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "The name base_ref? is canon (W.11 cmd.chat.worktree.create); canon states no type beyond the name and no length bound, so a string of 1..256 is chosen here."
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreeCreateResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:766) states no command_kind. Creating binds a new worktree to the thread (W.11), a durable binding change."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. CV-159 admission (Contracts_V0.md:11194; acceptance :11201-11202; registration preamble :1878) requires an active thread bound to an actual Project/repository and the backend-supported worktree/change/review capability, current lease and permission. No active thread and no current lease are blocked states; a thread with no actual Project/repository target is not_configured, an action refusal rather than an app mode ban (:11202); a backend without the worktree/change/review capability, an unsupported remote target (projectIsRemoteNonSSH, 'worktrees unsupported', UI_Command_Catalog.md:782) and a Jujutsu route without JJ authority, which gets no direct Git fallback (Contracts_V0.md:11194), are unsupported; missing permission is permission_required. projectIsGitRepo is kept only as the original Git-reader guard (Contracts_V0.md:11194, :11203): false on a Git-reader route means no Git repository target (not_configured), and it never disables an admitted Jujutsu route. Canon conflict: the catalog's base when-clause activeThreadExists && projectIsGitRepo && !projectIsRemoteNonSSH (UI_Command_Catalog.md:762) is the older Git-only reading, which CV-159, the registration owner, retires as a universal test; this definition follows CV-159. ACD-322 (assistant-chat-design.md:18640-18641; acceptance :18649) and W.1 (:2962) still hide the Worktree button when the active project has no git repository, the same older reading; that conflict is an open ACD owner question (DL-341 open_owner_questions), and these codes do not change with it. The row's !activeThreadHasWorktree visibility (UI_Command_Catalog.md:766) is a blocked state."
    - command_id: cmd.chat.worktree.unbind
      ucc_units: [UCC-058, UCC-059]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id } (W.11 cmd.chat.worktree.unbind row); overlay UCC-056..UCC-060 required identity thread_id (always)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreeLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:767) states no command_kind. Unbinding detaches the thread from its worktree, a durable binding change."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. activeThreadHasWorktree visibility and !activeThreadHasActiveRun enablement (UI_Command_Catalog.md:767) are read as blocked states; the CV-159 admission states as for create (Contracts_V0.md:11194), not the older Git-only base clause (UI_Command_Catalog.md:762)."
    - command_id: cmd.chat.worktree.remove
      ucc_units: [UCC-058, UCC-059]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id } (W.11 cmd.chat.worktree.remove row); overlay UCC-056..UCC-060 required identity thread_id (always)"
        confirmation_ref:
          type: ref
          required: false
          default: none
          provenance: canon
          source: "row 'with confirmation if dirty' (UI_Command_Catalog.md:768); UCC-230 envelope common optional confirmation_ref, optional because confirmation is needed only for the dirty case"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreeLifecycleResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:768) states no command_kind. Removing detaches and prunes the thread worktree, a destructive owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. activeThreadHasWorktree visibility and !activeThreadHasActiveRun enablement (UI_Command_Catalog.md:768) are read as blocked states; the CV-159 admission states as for create (Contracts_V0.md:11194), not the older Git-only base clause (UI_Command_Catalog.md:762)."
    - command_id: cmd.chat.worktree.merge
      ucc_units: [UCC-058, UCC-059]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id, strategy?, target_branch?, message? } (W.11 cmd.chat.worktree.merge row); overlay UCC-056..UCC-060 required identity thread_id (always)"
        strategy:
          type: enum
          values: [squash, merge, rebase]
          required: false
          default: squash
          provenance: canon
          source: "W.11 strategy? (W.11 cmd.chat.worktree.merge row); values squash|merge|rebase in the W.8.7 structured merge action; W.8.1 Strategy row (Squash / Merge / Rebase, default Squash)"
        target_branch:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "The name target_branch? is canon (W.11 cmd.chat.worktree.merge; W.8.7 structured merge action types it string). The W.8.1 Target branch row says it must be an existing local branch and defaults from branching.assistant_worktree_base_ref or branching.base_branch, which the handler resolves, so default none here. Canon states no length bound; min_length 1 and max_length 256 are chosen here."
        message:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 4096}
          provenance: gap
          gap_note: "The W.11 cmd.chat.worktree.merge row and W.8.7 structured merge action name message?. The W.8.1 Commit message row auto-generates it per strategy and hides it for Rebase. Canon states no length bound; min_length 1 and max_length 4096 are chosen here."
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreeMergeResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:769) states no command_kind. Merge runs the user-confirmed merge-back flow (W.8), an owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. The enablement clause !activeThreadHasActiveRun && !worktreeDirty && !worktreeHasConflicts && !worktreeDetachedHead && !mergeLockHeld (UI_Command_Catalog.md:769) is read as blocked states; the CV-159 admission states as for create (Contracts_V0.md:11194), not the older Git-only base clause (UI_Command_Catalog.md:762)."
    - command_id: cmd.chat.worktree.pr
      ucc_units: [UCC-058, UCC-059]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id, title?, body?, target_branch? } (W.11 cmd.chat.worktree.pr row); overlay UCC-056..UCC-060 required identity thread_id (always)"
        title:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "The name title? is canon (W.11 cmd.chat.worktree.pr); canon states no length bound, so min_length 1 and max_length 256 are chosen here."
        body:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 65536}
          provenance: gap
          gap_note: "The name body? is canon (W.11 cmd.chat.worktree.pr); canon states no length bound, so min_length 1 and max_length 65536 are chosen here."
        target_branch:
          type: string
          required: false
          default: none
          constraints: {min_length: 1, max_length: 256}
          provenance: gap
          gap_note: "The name target_branch? is canon (W.11 cmd.chat.worktree.pr); canon states no length bound, so min_length 1 and max_length 256 are chosen here."
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreePrResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
        - {command_id: cmd.chat.worktree.create_pr, kind: compatibility_alias,
           source: "CV-160 acceptance (Contracts_V0.md:11253) and the 7.1 registration note (:1889): a compatibility alias that may route to the canonical assistant worktree commands and is no replacement for them; UCC-230 non_definition_tokens targets it to this command"}
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:770) states no command_kind. PR opens the PR creation flow for the bound branch (W.8.6), an owner interaction with the forge."
        - key: aliases
          choice: [cmd.chat.worktree.*, cmd.chat.worktree.create_pr]
          gap_note: "CV-160 lets cmd.chat.worktree.create_pr route to the canonical assistant worktree commands (Contracts_V0.md:1889, :11253) and names this command, cmd.chat.worktree.pr, as its target. It is recorded here because this is the six's Create PR command (UI_Command_Catalog.md:770; Contracts_V0.md:1886). The other CV-160 alias, cmd.chat.worktree.open_files, is recorded on cmd.git.worktree.open, through which the catalog routes Open Files (UI_Command_Catalog.md:773)."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. projectHasGitHubRemote false (UI_Command_Catalog.md:770) is read as not_configured; activeThreadHasWorktree visibility and !activeThreadHasActiveRun && !worktreeDetachedHead enablement as blocked states; the CV-159 admission states as for create (Contracts_V0.md:11194), not the older Git-only base clause (UI_Command_Catalog.md:762)."
    - command_id: cmd.chat.worktree.info
      ucc_units: [UCC-058, UCC-059]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "W.11 parameters { thread_id } (W.11 cmd.chat.worktree.info row); overlay UCC-056..UCC-060 required identity thread_id (always)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWorktreeInfoResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, not_configured, unsupported, permission_required]
      aliases:
        - {command_id: cmd.chat.worktree.*, kind: family_alias,
           source: "UCC-054 preserved_exact_tokens; UI_Command_Catalog.md:718; UCC-230 non_definition_tokens (thread-scoped family, concrete rows are UCC-058's)"}
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The 2.6.1 row (UI_Command_Catalog.md:771) states no command_kind. Info shows the binding and status without mutation, a read-only view of the owner binding store."
        - key: disabled_reason_codes
          choice: [blocked_state_required, not_configured, unsupported, permission_required]
          gap_note: "Canon names no disabled code. activeThreadHasWorktree visibility (UI_Command_Catalog.md:771) is read as a blocked state; the CV-159 admission states as for create (Contracts_V0.md:11194), not the older Git-only base clause (UI_Command_Catalog.md:762)."
    - command_id: cmd.chat.compact_context
      ucc_units: [UCC-060]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog payload { thread_id } (UI_Command_Catalog.md:790); overlay UCC-056..UCC-060 required identity thread_id (always)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatCompactContextResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, degraded]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:790) states no command_kind. Compaction runs the bounded compaction transaction whose commit emits context.compaction.completed (ACD-461), an owner write."
        - key: disabled_reason_codes
          choice: [not_configured, degraded]
          gap_note: "Canon names no disabled code. The row's result vocabulary includes degraded and unavailable (UI_Command_Catalog.md:790); a degraded compaction family is read as degraded and no available compaction family as not_configured."
    - command_id: cmd.chat.open_thread_context_details
      ucc_units: [UCC-060]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog payload { thread_id } (UI_Command_Catalog.md:791); overlay UCC-056..UCC-060 required identity thread_id (always)"
        where:
          type: string
          required: false
          default: auto
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field where: auto, tab, panel, right, down or a panel id; default auto; an id that names no panel reads as auto. The route is in UCC-200's table of routes that open or reveal a tab (UI_Command_Catalog.md:18328), and its wiring row (catalog.chat_open_thread_context_details) carries CV-360's placement fields."
        mode:
          type: enum
          values: [preview, keep]
          required: false
          default: none
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field mode: preview or keep, preview only for kinds with a preview tab; CV-360 states no default"
        by:
          type: string
          required: false
          default: user
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field by: user or agent:<name>, default user; an agent always opens in the background; wiring row catalog.chat_open_thread_context_details: by agent:<name> lands as a background tab and never takes keyboard focus (F3-634)"
        background:
          type: boolean
          required: false
          default: false
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field background, default false"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ThreadContextDetailsOpenResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:791) states no command_kind; its effect is layout/UI state: open adds or reveals the thread's context tab (UCC-200, DL-180)."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; the pane is thread-bound, so no selected thread is read as a blocked state."
    - command_id: cmd.chat.focus_thread_context_details
      ucc_units: [UCC-060]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog payload { thread_id } (UI_Command_Catalog.md:792); overlay UCC-056..UCC-060 required identity thread_id (always)"
        where:
          type: string
          required: false
          default: auto
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field where: auto, tab, panel, right, down or a panel id; default auto. The route is in UCC-200's table of routes that open or reveal a tab (UI_Command_Catalog.md:18328); a reveal of an open tab never moves it (CV-360)."
        mode:
          type: enum
          values: [preview, keep]
          required: false
          default: none
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field mode: preview or keep; CV-360 states no default"
        by:
          type: string
          required: false
          default: user
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field by: user or agent:<name>, default user"
        background:
          type: boolean
          required: false
          default: false
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field background, default false"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ThreadContextDetailsOpenResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:792) states no command_kind; its effect is layout/UI state: focus reveals the existing context tab (UCC-200, DL-180)."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; no selected thread or no open context tab is read as a blocked state."
    - command_id: cmd.chat.close_thread_context_details
      ucc_units: [UCC-060]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog payload { thread_id } (UI_Command_Catalog.md:793); overlay UCC-056..UCC-060 required identity thread_id (always)"
        where:
          type: string
          required: false
          default: auto
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field where: auto, tab, panel, right, down or a panel id; default auto. The route is in UCC-200's table of routes that open or reveal a tab (UI_Command_Catalog.md:18328), and its wiring row (catalog.chat_close_thread_context_details) carries CV-360's placement fields."
        mode:
          type: enum
          values: [preview, keep]
          required: false
          default: none
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field mode: preview or keep; CV-360 states no default"
        by:
          type: string
          required: false
          default: user
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field by: user or agent:<name>, default user"
        background:
          type: boolean
          required: false
          default: false
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 placement field background, default false"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:793) states no command_kind; its effect is layout/UI state: close closes the context tab (UCC-200, DL-180)."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; no selected thread is read as a blocked state. With no context tab open the wiring row returns a receipt and emits nothing, so that case is not disabled."
  results:
    ChatThreadLifecycleResultV1:
      fields:
        thread_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the thread acted on"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch or owner receipt"}
    ChatThreadExportResultV1:
      fields:
        export_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the produced local export artifact; no canon names the export artifact field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_export)"}
    ChatThreadSearchResultV1:
      fields:
        query_session_id: {type: id, required: false, default: none, provenance: gap, gap_note: "session id if in-thread search keeps a query session; canon does not say"}
        message_ids: {type: list, item: {type: id}, required: false, default: none, provenance: gap, gap_note: "matched message ids the surface focuses; canon names no result field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_search)"}
    ContextLensModeResultV1:
      fields:
        context_lens_mode: {type: enum, values: [mute, focus, subcompact], required: true, default: none, provenance: gap, gap_note: "the mode now active; result shape is not canon"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_context_lens_set_mode)"}
    ContextLensTurnOffResultV1:
      fields:
        released_counts: {type: integer, required: false, default: none, provenance: gap, gap_note: "the disclosed released counts (UI_Command_Catalog.md:752 'disclose released counts'); no canon names the field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the attributable receipt ACD-460 requires for releasing applied shaping"}
    ContextLensSelectionResultV1:
      fields:
        selection_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "the selection set state after the toggle/clear; canon names no field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt"}
    ContextLensSubcompactResultV1:
      fields:
        context_projection_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the applied or reverted shaping projection; canon names no field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt"}
    ChatWorktreeCreateResultV1:
      fields:
        worktree_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the created worktree binding"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_worktree_create)"}
    ChatWorktreeLifecycleResultV1:
      fields:
        worktree_id: {type: id, required: false, default: none, provenance: gap, gap_note: "the unbound/removed worktree when one was bound"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_worktree_unbind / _remove)"}
    ChatWorktreeMergeResultV1:
      fields:
        merge_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the merge-back outcome record; W.8 names the flow, not a result field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_worktree_merge)"}
    ChatWorktreePrResultV1:
      fields:
        pr_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "the created PR when creation completed; W.8.6 names the flow, not a result field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_worktree_pr)"}
    ChatWorktreeInfoResultV1:
      fields:
        worktree_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the bound worktree; W.2 owns the binding record, no result field is canon"}
        branch: {type: string, required: false, default: none, provenance: gap, gap_note: "the bound branch, when the binding records one (W.2)"}
        status: {type: string, required: false, default: none, provenance: gap, gap_note: "the binding status the row shows; opaque projection token"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_worktree_info)"}
    ChatCompactContextResultV1:
      fields:
        outcome:
          type: enum
          values: [started, already_running, cancelled, no_op, degraded, unavailable, retry_scheduled, completed, failed]
          required: true
          default: none
          provenance: canon
          source: "result/receipt projection vocabulary (UI_Command_Catalog.md:790)"
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the result/receipt projection the row requires"}
    ThreadContextDetailsOpenResultV1:
      fields:
        ok: {type: boolean, required: true, default: none, provenance: canon, source: "Plans/Contracts_V0.md#CV-360: an open returns { ok, panel_tab_id, panel_id, created, reason }"}
        panel_tab_id: {type: id, required: true, default: none, provenance: canon, source: "Plans/Contracts_V0.md#CV-360 open result panel_tab_id, the panel tab id"}
        panel_id: {type: id, required: true, default: none, provenance: canon, source: "Plans/Contracts_V0.md#CV-360 open result panel_id"}
        created: {type: boolean, required: true, default: none, provenance: canon, source: "Plans/Contracts_V0.md#CV-360 open result created: false when an open tab was revealed"}
        reason:
          type: string
          required: true
          default: none
          nullable: true
          provenance: canon
          source: "Plans/Contracts_V0.md#CV-360 open result reason: null on success, else unknown_kind, not_ready or the route's own refusal"
```

### ACD-638 - Chat Message, Code-Block, Rewind Revert And Message Details Command Payload Definitions

```yaml
plan_unit_id: ACD-638
unit_type: command_contract
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Typed payload definitions for the chat message action, code-block, rewind/revert and
  message-details commands that UI_Command_Catalog UCC-073..UCC-076 register (DL-333). The
  definitions block below gives each active command its args, owner result and narrowed error and
  disabled-reason codes in pm.command_payload_definitions.v1. The catalog keeps ids, labels,
  availability and aliases; the strict schema overlay keeps the common envelope and the closed code
  sets. cmd.chat.revert keeps the FileSafe whole-turn manifest semantics of UCC-075 and ACD-217 and
  cmd.chat.rewind stays conversation-only; the two are never conflated. cmd.chat.add_file_reference
  is a file-only compatibility alias of cmd.chat.attachment.add (UCC-156, outside this range) and
  gets no definition here.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible chat message, code-block, rewind/revert and details commands.
depends_on: [UCC-230, UCC-073, UCC-074, UCC-075, UCC-076, ACD-217, ACD-012, ACD-013, DL-333, DL-341]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to ACD-638 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - cmd.chat.revert's result keeps the exact FileSafe outcome vocabulary plus Chat's no_eligible_mutating_turn refusal; restored_with_conflicts and partial multi-file success stay invalid.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/assistant-chat-design.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
  - "Plans/Decision_Log.md#DL-2601"
preserved_exact_tokens: [cmd.chat.copy_message, cmd.chat.retry_message, cmd.chat.rewind, cmd.chat.revert, cmd.chat.edit_last_user_message, cmd.chat.resend_last_user_message, cmd.chat.copy_code_block, cmd.chat.insert_code_block, cmd.chat.apply_code_block, cmd.chat.toggle_message_details]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias or source-lineage token (cmd.chat.add_file_reference is a file-only compatibility alias of cmd.chat.attachment.add, UCC-156).
  - cmd.chat.rewind must not be used as a file-restore alias and cmd.chat.revert must not rewind conversation state (UCC-075, ACD-217).
owner_boundary_notes:
  - "Registration of cmd.chat.copy_message, cmd.chat.revert: Plans/UI_Command_Catalog.md#UCC-073. This unit refers to that registration and makes no second one."
owner_hints: [Plans/UI_Command_Catalog.md, Plans/FileSafe.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: ACD-638
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.chat.copy_message
      ucc_units: [UCC-073]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, message_id } (UI_Command_Catalog.md:972); overlay UCC-073..UCC-076 required identity thread_id (always)"
        message_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, message_id } (UI_Command_Catalog.md:972); overlay UCC-073..UCC-076 optional identity message_id made required by the row precondition message_selected (UI_Command_Catalog.md:990)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The rows (UI_Command_Catalog.md:972, :990) state no command_kind. Copy puts the rendered message content on the clipboard and changes no owner state."
        - key: response_kind
          choice: owner_operation
          gap_note: "A clipboard copy needs no owner result, but the production wiring row catalog.chat_copy_message names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && message_selected (UI_Command_Catalog.md:990) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.retry_message
      ucc_units: [UCC-073]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, message_id } (UI_Command_Catalog.md:973); overlay UCC-073..UCC-076 required identity thread_id (always)"
        message_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, message_id } (UI_Command_Catalog.md:973); overlay UCC-073..UCC-076 optional identity message_id made required by the row's selected-turn subject"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatRetryMessageResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:973) states no command_kind. Retry re-runs the selected failed or cancelled assistant turn, an owner run action."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; no selected failed or cancelled assistant turn is read as a blocked state."
    - command_id: cmd.chat.rewind
      ucc_units: [UCC-073, UCC-075, UCC-076]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, target_message_id } (UI_Command_Catalog.md:974); overlay UCC-073..UCC-076 required identity thread_id (always)"
        target_message_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters { thread_id, target_message_id } (UI_Command_Catalog.md:974)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatRewindResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:974) states no command_kind. Rewind performs the conversation-only soft history mutation (assistant-chat-design.md section 4) and never restores files."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; no eligible conversation restore point is read as a blocked state."
    - command_id: cmd.chat.revert
      ucc_units: [UCC-073, UCC-075, UCC-076]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); UCC-230 envelope common optional project_id restated required"
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); overlay UCC-073..UCC-076 required identity thread_id (always)"
        target_message_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "catalog parameters target_message_id? (UI_Command_Catalog.md:975); omitted resolves to the latest eligible mutating assistant turn"
        repo_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); UCC-230 envelope common optional repo_id restated required (the resolved turn record must match repo_id before mutation, UI_Command_Catalog.md:999)"
        worktree_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); UCC-230 envelope common optional worktree_id restated required (the resolved turn record must match worktree_id before mutation, UI_Command_Catalog.md:999)"
        expected_turn_manifest_sha256:
          type: sha256
          required: true
          default: none
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); the resolved turn record must match it before mutation (UI_Command_Catalog.md:999)"
        idempotency_key:
          type: string
          required: true
          default: none
          constraints: {max_length: 256}
          provenance: canon
          source: "catalog parameters (UI_Command_Catalog.md:975); UCC-230 envelope common optional idempotency_key restated required at its canonical max_length 256"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatRevertResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:975) states no command_kind. Revert exact-replaces the whole-turn mutation manifest through FileSafe (ACD-217), an owner write."
        - key: disabled_reason_codes
          choice: [blocked_state_required, stale_projection]
          gap_note: "Canon names no disabled code. no_eligible_mutating_turn refuses without a FileSafe transaction (UI_Command_Catalog.md:999) and is read as a blocked state; a stale manifest or identity mismatch is read as stale_projection."
    - command_id: cmd.chat.edit_last_user_message
      ucc_units: [UCC-074, UCC-076]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && has_user_messages (UI_Command_Catalog.md:988); the row resolves the last user message itself and names no message argument"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatSoftHistoryMutationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:988) states no command_kind. Edit restores the last user message into the composer and soft-mutates later history (assistant-chat-design.md section 4), an owner state change."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && has_user_messages (UI_Command_Catalog.md:988) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.resend_last_user_message
      ucc_units: [UCC-074, UCC-076]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && has_user_messages (UI_Command_Catalog.md:989); the row resolves the last user message itself and names no message argument"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatSoftHistoryMutationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:989, :1003) states no command_kind. Resend replays the latest user-authored input and discards later generated history (assistant-chat-design.md section 4), an owner run action."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && has_user_messages (UI_Command_Catalog.md:989) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.copy_code_block
      ucc_units: [UCC-074]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && code_block_selected (UI_Command_Catalog.md:991)"
        code_block_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 optional identity code_block_id made required by the row precondition code_block_selected (UI_Command_Catalog.md:991) per UCC-230 identity rule; the three code-block rows operate on a resolved code-block sub-selection (UI_Command_Catalog.md:1004)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:991) states no command_kind. Copy puts the resolved code-block content on the clipboard and changes no owner state."
        - key: response_kind
          choice: owner_operation
          gap_note: "A clipboard copy needs no owner result, but the production wiring row catalog.chat_copy_code_block names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && code_block_selected (UI_Command_Catalog.md:991) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.insert_code_block
      ucc_units: [UCC-074]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && code_block_selected && editor_active && code_block_fence_closed (UI_Command_Catalog.md:992); the row's target is the active editor cursor"
        code_block_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 optional identity code_block_id made required by the row precondition code_block_selected (UI_Command_Catalog.md:992) per UCC-230 identity rule"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:992) states no command_kind. Insert places the code-block content at the active editor cursor, a local editor action."
        - key: response_kind
          choice: owner_operation
          gap_note: "An editor insertion needs no owner result, but the production wiring row catalog.chat_insert_code_block names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && code_block_selected && editor_active && code_block_fence_closed (UI_Command_Catalog.md:992) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.apply_code_block
      ucc_units: [UCC-074]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && code_block_selected && code_block_fence_closed (UI_Command_Catalog.md:993)"
        code_block_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 optional identity code_block_id made required by the row precondition code_block_selected (UI_Command_Catalog.md:993) per UCC-230 identity rule"
        target_file:
          type: path
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row applies the block "as an edit to the relevant file" (UI_Command_Catalog.md:993)
            but names neither the target-file field nor the rule that resolves it (code-block
            filename binding, /open-in-editor's resolved path, or an explicit choice).
            Choice: optional FileSafe-normalized target_file, absent = the resolved binding;
            alternatives: make it required, or name the resolution rule owner.
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatApplyCodeBlockResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The row (UI_Command_Catalog.md:993) states no command_kind. Apply edits the relevant file with the code-block content, an owner write through the file pipeline."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && code_block_selected && code_block_fence_closed (UI_Command_Catalog.md:993) name no disabled code; they are read as blocked states."
    - command_id: cmd.chat.toggle_message_details
      ucc_units: [UCC-074]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 required identity thread_id (always); row preconditions chat_active && message_selected (UI_Command_Catalog.md:994)"
        message_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-073..UCC-076 optional identity message_id made required by the row precondition message_selected (UI_Command_Catalog.md:994) per UCC-230 identity rule"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The row (UI_Command_Catalog.md:994) states no command_kind. Toggle only shows or hides message metadata."
        - key: response_kind
          choice: owner_operation
          gap_note: "A view-state toggle needs no owner result, but the production wiring row catalog.chat_toggle_message_details names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The preconditions chat_active && message_selected (UI_Command_Catalog.md:994) name no disabled code; they are read as blocked states."
  results:
    ChatRetryMessageResultV1:
      fields:
        assistant_turn_id: {type: id, required: false, default: none, provenance: gap, gap_note: "the new assistant turn the retry starts; no canon names the result field"}
        run_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "the run the re-run belongs to, when one is started"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_retry_message)"}
    ChatRewindResultV1:
      fields:
        target_message_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the conversation restore point rewound to"}
        superseded_by_message_id: {type: id, required: false, default: none, provenance: gap, gap_note: "the soft-mutation marking assistant-chat-design.md section 4 names; canon does not say the result carries it"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_rewind)"}
    ChatRevertResultV1:
      fields:
        outcome:
          type: enum
          values: [restored_clean, restore_skipped, restore_refused, restore_failed, restore_recovery_required, no_eligible_mutating_turn]
          required: true
          default: none
          provenance: canon
          source: "FileSafe restore outcomes the command consumes, restored_clean | restore_skipped | restore_refused | restore_failed | restore_recovery_required (UI_Command_Catalog.md:1000), plus Chat's refusal no_eligible_mutating_turn (UI_Command_Catalog.md:999; ACD-217, assistant-chat-design.md:14074: no eligible turn returns no_eligible_mutating_turn without a restore transaction)"
        manifest_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "the restored whole-turn mutation manifest; no canon names the result field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_revert)"}
    ChatSoftHistoryMutationResultV1:
      fields:
        superseded_by_message_id: {type: id, required: false, default: none, provenance: gap, gap_note: "the soft-mutation marking of later messages (assistant-chat-design.md section 4); result shape is not canon"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_edit_last_user_message / _resend_last_user_message)"}
    ChatApplyCodeBlockResultV1:
      fields:
        target_file: {type: path, required: false, default: none, provenance: gap, gap_note: "the file actually edited; mirrors the target_file gap"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_apply_code_block)"}
```

### ACD-639 - Chat Web Family And Stop Command Payload Definitions

```yaml
plan_unit_id: ACD-639
unit_type: command_contract
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Typed payload definitions for the cmd.chat.web.* web command family and cmd.chat.stop that
  UI_Command_Catalog UCC-077..UCC-083 register (DL-333). The definitions block below gives each
  active command its args, owner result and narrowed error and disabled-reason codes in
  pm.command_payload_definitions.v1. The catalog keeps ids, labels, availability and aliases; the
  strict schema overlay keeps the common envelope and the closed code sets. The /web UI-command
  schemas mirror the normalized web inputs (assistant-chat-design.md section 5.2), with the bounds of
  web_operation_contracts.schema.json WebActionInput; UCC-081 provider options are Settings/help
  visibility, and whether they are per-call args stays open: cmd.chat.web.search records each one it
  leaves out in its judgments list, and every web command records that invocation_source and
  agent_reason are left to the dispatcher pending the web owner. Legacy cmd.web.* spellings are compatibility-only retirement evidence and get no definition;
  retired slash labels (/webfetch, /webresearch, /cancel toward /stop) normalize before dispatch.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible chat web-operation and stop commands.
depends_on: [UCC-230, UCC-078, UCC-079, UCC-080, UCC-081, UCC-082, UCC-083, ACD-014, ACD-015, ACD-019, DL-333, DL-341]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to ACD-639 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets; the legacy web error names invalid_url, fetch_failed, provider_unavailable and credit_cap_exceeded are not used.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/assistant-chat-design.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.chat.web.search, cmd.chat.web.fetch, cmd.chat.web.extract, cmd.chat.web.research, cmd.chat.web.crawl, cmd.chat.web.map, cmd.chat.web.help, cmd.chat.stop]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for a legacy or retired token (cmd.web.* spellings are compatibility-only retirement evidence; bare /web is help-only and dispatches cmd.chat.web.help; /cancel resolves internally to cmd.chat.stop before dispatch).
  - Do not flatten /web into separate top-level command families; the six operations stay one family.
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Tools.md, Plans/Commands_System.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: ACD-639
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.chat.web.search
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        query:
          type: string
          required: true
          default: none
          constraints: {min_length: 1}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: search uses { query }); /web search <query> consumes the remaining text verbatim (assistant-chat-design.md:342); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput search branch query (string, minLength 1, no maximum)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Search runs the websearch operation through the shared dispatcher with an activity/provenance result, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows. No configured web provider is read as not_configured (capability-unavailable branch, assistant-chat-design.md section 13.2), missing provider credentials as unauthorized, no network as unreachable, and an ask-gated web permission posture (UI_Command_Catalog.md:1038) as permission_required."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance enum slash, palette, nl_user, agent_initiated, goal, prd, planning_wizard, subagent). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason (string, minLength 1) when invocation_source is agent_initiated, goal, prd, planning_wizard or subagent (Plans/web_operation_contracts.schema.json; UI_Command_Catalog.md:1028 'optional agent_reason'). Canon does not say whether the agent passes it as a UICommand arg or the dispatcher records it from the agent's turn; left out pending the web owner, candidate an optional agent_reason arg."
        - key: omitted:max_results
          choice: omitted
          gap_note: "UCC-081 lists max_results among the advanced provider controls shown in /web help and settings (UI_Command_Catalog.md:1035) and WebActionInput's search branch carries max_results (integer, minimum 1; Tools.md:716, default 8 at Tools.md:764). Canon does not say these are per-call UICommand args rather than settings; left out pending the web owner."
        - key: omitted:categories
          choice: omitted
          gap_note: "UCC-081 lets provider category help expose categories?: string[] with github, research, pdf when the provider supports them (UI_Command_Catalog.md:1036; WebActionInput search branch categories). Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:include_domains
          choice: omitted
          gap_note: "UCC-081 lists include_domains among the advanced provider controls (UI_Command_Catalog.md:1035; WebActionInput search branch). Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:exclude_domains
          choice: omitted
          gap_note: "UCC-081 lists exclude_domains among the advanced provider controls (UI_Command_Catalog.md:1035; WebActionInput search branch). Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:time_range
          choice: omitted
          gap_note: "UCC-081 lists time_range among the advanced provider controls (UI_Command_Catalog.md:1035), and WebActionInput's search branch carries time_range (string). Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:start_date
          choice: omitted
          gap_note: "UCC-081 lists start_date among the advanced provider controls shown in /web help and settings (UI_Command_Catalog.md:1035); WebActionInput's search branch has no start_date field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:end_date
          choice: omitted
          gap_note: "UCC-081 lists end_date among the advanced provider controls shown in /web help and settings (UI_Command_Catalog.md:1035); WebActionInput's search branch has no end_date field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:search_depth
          choice: omitted
          gap_note: "UCC-081 lists search_depth among the advanced provider controls, with the depth labels ultra-fast, fast, basic and advanced (UI_Command_Catalog.md:1035); WebActionInput's search branch has no search_depth field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:include_images
          choice: omitted
          gap_note: "UCC-081 lists include_images among the advanced provider controls shown in /web help and settings (UI_Command_Catalog.md:1035); WebActionInput's search branch has no include_images field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:include_raw_content
          choice: omitted
          gap_note: "UCC-081 lists conservative include_raw_content among the advanced provider controls (UI_Command_Catalog.md:1035); WebActionInput's search branch has no include_raw_content field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:chunks_per_source
          choice: omitted
          gap_note: "UCC-081 lists chunks_per_source among the advanced provider controls shown in /web help and settings (UI_Command_Catalog.md:1035); WebActionInput's search branch has no chunks_per_source field. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:sources
          choice: omitted
          gap_note: "WebActionInput's search branch carries sources (array of strings; Plans/web_operation_contracts.schema.json#/$defs/WebActionInput; Tools.md:716 sources?), but section 5.2 fixes the /web search UI-command schema as { query } (assistant-chat-design.md:341) and UCC-081 does not list it among the provider controls. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:adapter_hint
          choice: omitted
          gap_note: "WebActionInput's search branch carries adapter_hint (string; Plans/web_operation_contracts.schema.json#/$defs/WebActionInput; Tools.md:716 adapter_hint?), but section 5.2 fixes the /web search UI-command schema as { query } (assistant-chat-design.md:341) and UCC-081 does not list it among the provider controls. Whether it is a per-call arg is not stated; left out pending the web owner."
        - key: omitted:cache_policy
          choice: omitted
          gap_note: "WebActionInput's search branch carries cache_policy ($ref CachePolicy; Plans/web_operation_contracts.schema.json#/$defs/WebActionInput), but section 5.2 fixes the /web search UI-command schema as { query } (assistant-chat-design.md:341) and UCC-081 does not list it among the provider controls. Whether it is a per-call arg is not stated; left out pending the web owner."
    - command_id: cmd.chat.web.fetch
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        url:
          type: url
          required: true
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: fetch uses { url }); <url> normalizes to an absolute URL before dispatch (assistant-chat-design.md:342, UCC-082)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Fetch reads the URL through webfetch or the PM-native Site Reader path, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows; read as for cmd.chat.web.search. Reading intents are host-scoped permission asks (UI_Command_Catalog.md:1038)."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason for agent-side invocation sources (Plans/web_operation_contracts.schema.json). Canon does not say whether it is a UICommand arg; left out pending the web owner, candidate an optional agent_reason arg."
    - command_id: cmd.chat.web.extract
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        url:
          type: url
          required: true
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: extract uses { url }); <url> normalizes to an absolute URL before dispatch (assistant-chat-design.md:342, UCC-082)"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Extract runs the provider-level structured page pull, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows; read as for cmd.chat.web.search. Extract is a host-scoped permission ask (UI_Command_Catalog.md:1038)."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason for agent-side invocation sources (Plans/web_operation_contracts.schema.json). Canon does not say whether it is a UICommand arg; left out pending the web owner, candidate an optional agent_reason arg."
    - command_id: cmd.chat.web.research
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        task:
          type: string
          required: true
          default: none
          constraints: {min_length: 1}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: research uses { task }); <task> consumes the remaining text verbatim (assistant-chat-design.md:342); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput research branch task (string, minLength 1, no maximum)"
        research_mode:
          type: enum
          values: [standard, deep]
          required: false
          default: none
          provenance: canon
          source: "UCC-083 routes compare, investigate, research and deep-research requests to cmd.chat.web.research with research_mode (UI_Command_Catalog.md:1028); Plans/runtime_artifact_api_web_call.schema.json research_mode enum [standard, deep]; Plans/web_operation_contracts.schema.json#/$defs/WebActionInput research branch research_mode standard and deep_research branch research_mode deep"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Research runs the webresearch operation with research_mode, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows; read as for cmd.chat.web.search. Research uses the * wildcard approval scope because the host is not known upfront (UI_Command_Catalog.md:1038)."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason for agent-side invocation sources (Plans/web_operation_contracts.schema.json). Canon does not say whether it is a UICommand arg; left out pending the web owner, candidate an optional agent_reason arg."
    - command_id: cmd.chat.web.crawl
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        root_url:
          type: url
          required: true
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: crawl/map use { root_url, max_pages?, max_depth?, same_origin_only? }); surfaced as a command-help field; URL normalization applies (UCC-082)"
        max_pages:
          type: integer
          required: false
          default: none
          constraints: {minimum: 1}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput crawl branch max_pages (integer, minimum 1); Plans/Tools.md:764 gives the webcrawl tool's own default execution limit max_pages = 25, owned by Tools.md (UI_Command_Catalog.md:1039)"
        max_depth:
          type: integer
          required: false
          default: none
          constraints: {minimum: 0}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput crawl branch max_depth (integer, minimum 0); Plans/Tools.md:764 gives the webcrawl tool's own default execution limit max_depth = 2"
        same_origin_only:
          type: boolean
          required: false
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput crawl branch same_origin_only (boolean); Plans/Tools.md:764 gives the webcrawl tool's own default execution limit same_origin_only = true"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Crawl runs the site traversal operation, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows; read as for cmd.chat.web.search. Crawl is host-scoped (UI_Command_Catalog.md:1038)."
        - key: field:max_pages
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webcrawl tool's default execution limit max_pages = 25, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: 25 on the arg, which would send the tool default as a caller-supplied value."
        - key: field:max_depth
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webcrawl tool's default execution limit max_depth = 2, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: 2 on the arg, which would send the tool default as a caller-supplied value."
        - key: field:same_origin_only
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webcrawl tool's default execution limit same_origin_only = true, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: true on the arg, which would send the tool default as a caller-supplied value."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason for agent-side invocation sources (Plans/web_operation_contracts.schema.json). Canon does not say whether it is a UICommand arg; left out pending the web owner, candidate an optional agent_reason arg."
    - command_id: cmd.chat.web.map
      ucc_units: [UCC-083, UCC-079, UCC-080, UCC-081, UCC-082]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
        root_url:
          type: url
          required: true
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2: crawl/map use { root_url, max_pages?, max_depth?, same_origin_only? }); URL normalization applies (UCC-082)"
        max_pages:
          type: integer
          required: false
          default: none
          constraints: {minimum: 1}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput map branch max_pages (integer, minimum 1); Plans/Tools.md:764 gives the webmap tool's own default execution limit max_pages = 50"
        max_depth:
          type: integer
          required: false
          default: none
          constraints: {minimum: 0}
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput map branch max_depth (integer, minimum 0); Plans/Tools.md:764 gives the webmap tool's own default execution limit max_depth = 3"
        same_origin_only:
          type: boolean
          required: false
          default: none
          provenance: canon
          source: "assistant-chat-design.md:341 (section 5.2 crawl/map parameters); Plans/web_operation_contracts.schema.json#/$defs/WebActionInput map branch same_origin_only (boolean); Plans/Tools.md:764 gives the webmap tool's own default execution limit same_origin_only = true"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatWebOperationResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, unauthorized, unreachable, permission_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "UCC-083's intent taxonomy (UI_Command_Catalog.md:1028) states no command_kind. Map runs the site topology operation, an owner operation."
        - key: disabled_reason_codes
          choice: [not_configured, unauthorized, unreachable, permission_required]
          gap_note: "Canon names no disabled code for the web rows; read as for cmd.chat.web.search. Map is host-scoped (UI_Command_Catalog.md:1038)."
        - key: field:max_pages
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webmap tool's default execution limit max_pages = 50, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: 50 on the arg, which would send the tool default as a caller-supplied value."
        - key: field:max_depth
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webmap tool's default execution limit max_depth = 3, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: 3 on the arg, which would send the tool default as a caller-supplied value."
        - key: field:same_origin_only
          choice: optional, no default
          gap_note: "Plans/Tools.md:764 gives the webmap tool's default execution limit same_origin_only = true, unless a caller or provider capability contract supplies a narrower effective limit, and detailed crawl limits stay owned by Plans/Tools.md (UI_Command_Catalog.md:1039). Choice: the UICommand arg has no default; when the caller leaves it out, the tool applies its own limit. Alternative: default: true on the arg, which would send the tool default as a caller-supplied value."
        - key: omitted:invocation_source
          choice: omitted
          gap_note: "Every web route persists invocation_source (UI_Command_Catalog.md:1028; Plans/web_operation_contracts.schema.json#/$defs/InvocationProvenance). Canon does not say whether it is a UICommand arg; left to the dispatcher, which derives it from source_surface and actor_ref."
        - key: omitted:agent_reason
          choice: omitted
          gap_note: "InvocationProvenance requires agent_reason for agent-side invocation sources (Plans/web_operation_contracts.schema.json). Canon does not say whether it is a UICommand arg; left out pending the web owner, candidate an optional agent_reason arg."
    - command_id: cmd.chat.web.help
      ucc_units: [UCC-078, UCC-081, UCC-082]
      command_kind: shell_view
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "overlay UCC-077..UCC-083 required identity thread_id (always); UCC-230 envelope common optional thread_id restated required"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandResultV2
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: command_kind
          choice: shell_view
          gap_note: "The rows (UI_Command_Catalog.md:1026; assistant-chat-design.md:339) state no command_kind. Bare /web is a non-executing help entry."
        - key: response_kind
          choice: owner_operation
          gap_note: "A help entry needs no owner result, but the production wiring row catalog.chat_web_help names request ChatOwnerCommandRequestV2 and result ChatOwnerCommandResultV2, so the definition follows the wired owner contracts."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code; the help entry is chat-surface bound, so no selected thread is read as a blocked state."
    - command_id: cmd.chat.stop
      ucc_units: [UCC-083, UCC-076, UCC-080]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        thread_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "FABLE row payload (UI_Command_Catalog.md:8664); overlay UCC-077..UCC-083 required identity thread_id (always)"
        run_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "FABLE row payload run_id? (UI_Command_Catalog.md:8664); UCC-230 envelope common optional run_id"
        assistant_turn_id:
          type: id
          required: false
          default: none
          provenance: canon
          source: "FABLE row payload assistant_turn_id? (UI_Command_Catalog.md:8664)"
        stop_reason_code:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 64}
          provenance: gap
          gap_note: >-
            The FABLE row requires stop_reason_code (UI_Command_Catalog.md:8664) but does not say which
            vocabulary it takes. Plans/Permissions_System.md:9378 (Permission Snapshot Reason-Code Enums)
            defines a closed stop_reason_code enum: user_stopped, policy_denied, budget_exhausted,
            safe_point_required, permission_snapshot_stale, indeterminate_remote_outcome. Whether chat Stop
            uses that enum is not stated, so the field stays an opaque string of 1..64 (bounds chosen here)
            with that enum as the candidate.
        idempotency_key:
          type: string
          required: true
          default: none
          constraints: {max_length: 256}
          provenance: canon
          source: "FABLE row payload idempotency_key (UI_Command_Catalog.md:8664); UCC-230 envelope common optional idempotency_key restated required at its canonical max_length 256"
      owner_request: Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:ChatStopResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection]
      aliases: []
      judgments:
        - key: command_kind
          choice: domain_action
          gap_note: "The FABLE row (UI_Command_Catalog.md:8664) states no command_kind. Stop records chat_run.cancel_requested and cancels the active model, tool and subagent leases (assistant-chat-design.md section 4), an owner run action; /cancel resolves internally to it (UI_Command_Catalog.md:1105)."
  results:
    ChatWebOperationResultV1:
      fields:
        web_operation_id: {type: id, required: true, default: none, provenance: gap, gap_note: "the operation id the activity/provenance cards key on (UCC-079 operation cards); canon names no result field"}
        sources_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "large sources material dereferenced on demand (UI_Command_Catalog.md:1030)"}
        content_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "large content material dereferenced on demand (UI_Command_Catalog.md:1030)"}
        map_ref: {type: ref, required: false, default: none, provenance: gap, gap_note: "map material for crawl/map results (UI_Command_Catalog.md:1030)"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_web_* rows)"}
    ChatStopResultV1:
      fields:
        thread_id: {type: id, required: true, default: none, provenance: canon, source: "FABLE row result fields (UI_Command_Catalog.md:8664)"}
        stopped_ref: {type: ref, required: false, default: none, provenance: canon, source: "FABLE row result stopped_ref? (UI_Command_Catalog.md:8664)"}
        resumable: {type: boolean, required: true, default: none, provenance: canon, source: "FABLE row result resumable (UI_Command_Catalog.md:8664)"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the chat.response_stop_requested receipt the FABLE row binds (UI_Command_Catalog.md:8664)"}
```

### ACD-640 - Chat Vision Bridge Command Payload Definitions

```yaml
plan_unit_id: ACD-640
unit_type: command_contract
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Typed payload definitions for the cmd.chat.vision_bridge.* commands that UI_Command_Catalog
  UCC-101 registers (DL-333 resolution 9b; ACD-425 is the control-surface requirement). The
  definitions block below gives each active command its args, owner result and narrowed error and
  disabled-reason codes in pm.command_payload_definitions.v1. The catalog keeps ids, labels,
  availability, command_kind and aliases; the strict schema overlay keeps the common envelope and
  the closed code sets. The seven rows state no payload fields anywhere: every argument and result
  field below is provenance gap. image_ref is the overlay's UCC-101..UCC-105 identity name
  (UI_Command_Catalog.md:8860), but no row binds it to these commands. The source-class
  vocabulary stays the row's five prose classes until an owner fixes canonical tokens.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible vision bridge controls in Assistant Chat.
depends_on: [UCC-230, UCC-101, ACD-425, T-165, RAP-035, PS-121, DL-333, DL-341]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to ACD-640 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - command_kind equals the catalog's UCC-101 table where it states one; error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/assistant-chat-design.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5 (resolution 9b minted the family)"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/DESIGN.md sections 2.3, 5 and 7"
preserved_exact_tokens: [cmd.chat.vision_bridge.select_source, cmd.chat.vision_bridge.pick_recent_screenshot, cmd.chat.vision_bridge.inspect, cmd.chat.vision_bridge.rerun, cmd.chat.vision_bridge.copy_description, cmd.chat.vision_bridge.attach_result, cmd.chat.vision_bridge.manage_permission]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not scrape arbitrary Desktop/Downloads/recent screenshot locations as a hidden default and never choose an ambiguous recent screenshot silently (UCC-101).
  - Do not present the non-vision model's answer as if it directly saw the image when it consumed a bridge-derived description (UCC-101, ACD-425).
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Runtime_Artifacts_Panel.md, Plans/Permissions_System.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: ACD-640
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.chat.vision_bridge.select_source
      ucc_units: [UCC-101]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        source_class:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 64}
          provenance: gap
          gap_note: >-
            The row allows five source classes - current-turn attachment, selected artifact,
            project file allowed by FileSafe, clipboard image, recent OS screenshot
            (UI_Command_Catalog.md:21757) - but no canon names the field or fixes canonical tokens
            for the classes. Choice: source_class as an opaque token of 1..64 (bounds chosen here),
            one of those five classes; alternative: a closed enum once an owner fixes the spellings.
            A project-file source still carries FileSafe and artifact permissions (UCC-101 negative
            constraints).
        image_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row chooses "the image the bridge reads" and shows the selected source
            (UI_Command_Catalog.md:21757), so a class alone cannot pick one attachment, artifact,
            FileSafe project file or clipboard image. image_ref is the overlay identity for
            UCC-101..UCC-105 (UI_Command_Catalog.md:8860 overlay row, image_ref?), typed ref by UCC-230's
            identity rule, but canon does not say that select_source carries it or for which classes.
            Choice: optional image_ref naming the chosen source; it is needed for every class except
            recent OS screenshot, whose pick goes through cmd.chat.vision_bridge.pick_recent_screenshot.
            Canon states no rule that makes it required per class.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:VisionBridgeSelectResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured]
      aliases: []
      judgments:
        - key: owner_request
          choice: none
          gap_note: "The production wiring row catalog.chat_vision_bridge_select_source names no request_schema_ref, and no typed owner request exists for the vision bridge yet."
        - key: disabled_reason_codes
          choice: [not_configured]
          gap_note: "The row's only precondition is vision_bridge_available (UI_Command_Catalog.md:21757) and canon names no disabled code; false is read as not_configured."
    - command_id: cmd.chat.vision_bridge.pick_recent_screenshot
      ucc_units: [UCC-101]
      command_kind: domain_action
      response_kind: owner_operation
      args: {}
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:VisionBridgeSelectResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [not_configured, permission_required]
      aliases: []
      judgments:
        - key: omitted:image_ref
          choice: omitted
          gap_note: "The row opens the recent OS screenshot picker and uses the screenshot the user picks; an ambiguous recent screenshot is never chosen silently (UI_Command_Catalog.md:21758). The picker chooses, so no input names the image; the overlay identity image_ref? is left out."
        - key: owner_request
          choice: none
          gap_note: "The production wiring row catalog.chat_vision_bridge_pick_recent_screenshot names no request_schema_ref, and no typed owner request exists for the vision bridge yet."
        - key: disabled_reason_codes
          choice: [not_configured, permission_required]
          gap_note: "Canon names no disabled code. vision_bridge_available false is read as not_configured and recent_screenshot_access_allowed false (UI_Command_Catalog.md:21758) as permission_required."
    - command_id: cmd.chat.vision_bridge.inspect
      ucc_units: [UCC-101]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        image_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The overlay lists image_ref? for UCC-101..UCC-105 and the row opens the description for
            the bridge result with its source image or artifact link (UI_Command_Catalog.md:21759);
            precondition vision_bridge_result_present makes the source subject mandatory per UCC-230
            identity rule, but no canon names the bridge-result identity field. Choice: image_ref
            binds the inspected result to its source image or artifact.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's only precondition is vision_bridge_result_present (UI_Command_Catalog.md:21759) and canon names no disabled code; false is read as a blocked state."
    - command_id: cmd.chat.vision_bridge.rerun
      ucc_units: [UCC-101]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        image_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row reruns "on the same source" (UI_Command_Catalog.md:21760); precondition
            vision_bridge_result_present makes the source subject mandatory per UCC-230 identity
            rule, but no canon names the field. Choice: the overlay identity image_ref carries the
            same source.
        question:
          type: string
          required: true
          default: none
          constraints: {min_length: 1, max_length: 4096}
          provenance: gap
          gap_note: >-
            The row reruns "with the user's question" (UI_Command_Catalog.md:21760) but names no
            field. Choice: question, matching the row's label 'Rerun With A Question'; the bounds
            1..4096 are chosen here, canon states none.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:VisionBridgeRerunResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, permission_required]
      aliases: []
      judgments:
        - key: owner_request
          choice: none
          gap_note: "The production wiring row catalog.chat_vision_bridge_rerun names no request_schema_ref, and no typed owner request exists for the vision bridge yet."
        - key: disabled_reason_codes
          choice: [blocked_state_required, permission_required]
          gap_note: "Canon names no disabled code. vision_bridge_result_present false (UI_Command_Catalog.md:21760) is read as a blocked state and permission_allowed false as permission_required."
    - command_id: cmd.chat.vision_bridge.copy_description
      ucc_units: [UCC-101]
      command_kind: shell_view
      response_kind: local_projection
      args:
        image_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row copies the derived description of the present bridge result
            (UI_Command_Catalog.md:21761); precondition vision_bridge_result_present makes the
            source subject mandatory per UCC-230 identity rule, but no canon names the field.
            Choice: the overlay identity image_ref binds the copied description to its source.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's only precondition is vision_bridge_result_present (UI_Command_Catalog.md:21761) and canon names no disabled code; false is read as a blocked state."
    - command_id: cmd.chat.vision_bridge.attach_result
      ucc_units: [UCC-101]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        image_ref:
          type: ref
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The row attaches the bridge result of the present source (UI_Command_Catalog.md:21762);
            precondition vision_bridge_result_present makes the source subject mandatory per UCC-230
            identity rule, but no canon names the field. Choice: the overlay identity image_ref binds
            the attached result to its source.
        thread_id:
          type: id
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row's target is "the current turn or run" (UI_Command_Catalog.md:21762) and names no
            target field. Choice: the UCC-230 envelope common optional thread_id names the thread whose
            current turn receives the result; canon does not say which target field the row uses.
        run_id:
          type: id
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row's target may be "the current ... run" (UI_Command_Catalog.md:21762), and no target
            field is named. Choice: the UCC-230 envelope common optional run_id names the run target.
            Canon states no rule on whether exactly one of thread_id and run_id must be present.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:VisionBridgeAttachResultV1
      error_codes: [invalid_args, permission_denied, blocked_state_required, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: owner_request
          choice: none
          gap_note: "The production wiring row catalog.chat_vision_bridge_attach_result names no request_schema_ref, and no typed owner request exists for the vision bridge yet."
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "Canon names no disabled code. vision_bridge_result_present and attach_target_available false (UI_Command_Catalog.md:21762) are read as blocked states. The attachment stays labelled bridge-derived (ACD-425)."
    - command_id: cmd.chat.vision_bridge.manage_permission
      ucc_units: [UCC-101]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        image_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The row opens the remembered always-accept image permission in its Permissions owner
            (PS-121, UI_Command_Catalog.md:21763) scoped by project, user/account identity, source
            class, destination provider/account, provider-family policy, tool id and
            sensitivity/redaction class (UCC-101 preserved tokens), but no canon names a payload
            field; the permission record is inspectable and revocable without passing an image.
            Choice: optional image_ref narrows the view to one source's rule.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      aliases: []
      judgments:
        - key: disabled_reason_codes
          choice: [blocked_state_required]
          gap_note: "The row's only precondition is remembered_vision_permission_present (UI_Command_Catalog.md:21763) and canon names no disabled code; false is read as a blocked state."
  results:
    VisionBridgeSelectResultV1:
      fields:
        source_class: {type: string, required: true, default: none, provenance: gap, gap_note: "the class of the source now selected and shown; mirrors the source_class gap"}
        image_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the selected source image or artifact"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_vision_bridge_select_source / _pick_recent_screenshot)"}
    VisionBridgeRerunResultV1:
      fields:
        description_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the new bridge-derived description artifact; ACD-425 requires the artifact, provider/model used and freshness state to show"}
        provider_model: {type: string, required: false, default: none, provenance: gap, gap_note: "the provider/model used, disclosed per ACD-425; no canon names the field"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_vision_bridge_rerun)"}
    VisionBridgeAttachResultV1:
      fields:
        attachment_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "the bridge-derived attachment created in the current turn or run"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "dispatch receipt (catalog.chat_vision_bridge_attach_result)"}
```


### ACD-610 — bundle.selection_forward_blocked

Newly authored owner contract under DL-045 for `bundle.selection_forward_blocked` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Document review selection-forward handler. A privacy/sensitivity, expired or scrubbed handoff is blocked. Keep the pending chip visible with its exact reason; never clear it or claim a successful handoff. No message or annotation is created. For bundle.selection_forward_blocked, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["bundle.selection_forward_blocked", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-630; persistence/read route: SP-610.

Current membership (2026-11-18) — bundle.selection_forward_blocked@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-610
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-610 — bundle.selection_forward_blocked


  Newly authored owner contract under DL-045 for `bundle.selection_forward_blocked` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Document review selection-forward handler. A privacy/sensitivity, expired or
  scrubbed handoff is blocked. Keep the pending chip visible with its exact reason; never clear it or claim a successful
  handoff. No message or annotation is created. For bundle.selection_forward_blocked, freeze operation_id from the
  original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The
  semantic identity tuple is ["bundle.selection_forward_blocked", "1.0.0", storage_instance_id, scope, computer_id,
  thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-630; persistence/read route: SP-610.

  Current membership (2026-11-18) — bundle.selection_forward_blocked@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- bundle.selection_forward_blocked
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-611 — bundle.selection_sent_to_chat

Newly authored owner contract under DL-045 for `bundle.selection_sent_to_chat` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Document review selection-to-chat handler. Resolve the requested target once: explicit selection, owning page surface, then explicit new-thread creation when necessary. After creating the visible pending chip, record the effective target. This event is chip handoff success, not sending a message; sending later clears the chips only on success. For bundle.selection_sent_to_chat, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["bundle.selection_sent_to_chat", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-631; persistence/read route: SP-611.

Current membership (2026-11-18) — bundle.selection_sent_to_chat@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-611
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-611 — bundle.selection_sent_to_chat


  Newly authored owner contract under DL-045 for `bundle.selection_sent_to_chat` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Document review selection-to-chat handler. Resolve the requested target once:
  explicit selection, owning page surface, then explicit new-thread creation when necessary. After creating the
  visible pending chip, record the effective target. This event is chip handoff success, not sending a message;
  sending later clears the chips only on success. For bundle.selection_sent_to_chat, freeze operation_id from the
  original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The
  semantic identity tuple is ["bundle.selection_sent_to_chat", "1.0.0", storage_instance_id, scope, computer_id,
  thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-631; persistence/read route: SP-611.

  Current membership (2026-11-18) — bundle.selection_sent_to_chat@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- bundle.selection_sent_to_chat
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-612 — chat.message

Newly authored owner contract under DL-045 for `chat.message` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat transcript commit handler. Commit a canonical typed message once at a durable message boundary; streamed display deltas are not independent messages. Keep edit/supersession lineage under the transcript owner. First user-message commit also creates the durable thread; an unsent draft has no durable thread event. For chat.message, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.message", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-632; persistence/read route: SP-612.

Current membership (2026-11-18) — chat.message@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-612
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-612 — chat.message


  Newly authored owner contract under DL-045 for `chat.message` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration.
  Exact producer: Assistant Chat transcript commit handler. Commit a canonical typed message once at a durable message
  boundary; streamed display deltas are not independent messages. Keep edit/supersession lineage under the transcript
  owner. First user-message commit also creates the durable thread; an unsent draft has no durable thread event.
  For chat.message, freeze operation_id from the original accepted operation before its effect (fresh entropy for
  a new operation, retained across retries). The semantic identity tuple is ["chat.message", "1.0.0", storage_instance_id,
  scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple).
  Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~"
  + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or
  read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id))
  + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family''s original operation_id,
  frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No
  additional optional effect component is defined for this family; distinct event types retain separate Storage
  lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins
  remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result
  and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable
  with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord
  semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339
  full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and
  read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal
  success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original
  evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation.
  This text defines no new user command or feature. The event cannot emit until its own admission and all required
  owner source graphs are complete. Semantic/payload route: CV-632; persistence/read route: SP-612.

  Current membership (2026-11-18) — chat.message@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Send one message and let the answer stream in. Exactly one stored chat.message exists for each of the two. Kill the program right after the commit and start it again. The same two are there. Send different words under a used operation number. They are refused, the first text stays and no agent starts. The same words again return the first record."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.message
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-614 — chat.thread_created

Newly authored owner contract under DL-045 for `chat.thread_created` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.thread.commit_first_message handler. Mint thr_{ulid} only when the first user message commits. creating to active occurs once; discard_empty_draft emits no durable creation and creates no tombstone. Closing the program keeps an unsent draft that holds an import (ACD-665), throwing that draft away deletes the import, and a draft without an import stores nothing. Commit the message and canonical thread together before append. For chat.thread_created, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_created", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-634; persistence/read route: SP-614.

Current membership (2026-11-18) — chat.thread_created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-614
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-614 — chat.thread_created


  Newly authored owner contract under DL-045 for `chat.thread_created` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration.
  Exact producer: cmd.chat.thread.commit_first_message handler. Mint thr_{ulid} only when the first user message
  commits. creating to active occurs once; discard_empty_draft emits no durable creation and creates no tombstone.
  Closing the program keeps an unsent draft that holds an import (ACD-665), throwing that draft away deletes the import, and a draft without an import stores nothing.
  Commit the message and canonical thread together before append. For chat.thread_created, freeze operation_id from
  the original accepted operation before its effect (fresh entropy for a new operation, retained across retries).
  The semantic identity tuple is ["chat.thread_created", "1.0.0", storage_instance_id, scope, computer_id, thread_id,
  operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-634; persistence/read route: SP-614.

  Current membership (2026-11-18) — chat.thread_created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Send a first message. The chat, the message and one chat.thread_created appear together. Close an unsent draft without an import, and in a second case name an unknown Project. Nothing is stored in either. Repeat the creation with changed content under the same operation number. It is refused and the first content stays."
- "Close the program while an unsent draft holds an import: at the next start the draft and the import are there, and no chat.thread_created was written. Throw that draft away: the import is deleted. Wrong: closing the program loses the import, or throwing the draft away leaves it stored."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_created
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-615 — chat.thread_deleted

Newly authored owner contract under DL-045 for `chat.thread_deleted` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.thread.delete handler. Delete from active, suspended or archived only. Write the storage-owned content-free deletion record and hide immediately. Unheld content purges within 24 hours; backup bytes at most 30 days unless held, with tombstone replay before visibility. No undo and no resurrection; worktree keep/remove is independent. For chat.thread_deleted, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_deleted", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-635; persistence/read route: SP-615.

Current membership (2026-11-18) — chat.thread_deleted@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-615
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-615 — chat.thread_deleted


  Newly authored owner contract under DL-045 for `chat.thread_deleted` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration.
  Exact producer: cmd.chat.thread.delete handler. Delete from active, suspended or archived only. Write the storage-owned
  content-free deletion record and hide immediately. Unheld content purges within 24 hours; backup bytes at most
  30 days unless held, with tombstone replay before visibility. No undo and no resurrection; worktree keep/remove
  is independent. For chat.thread_deleted, freeze operation_id from the original accepted operation before its effect
  (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_deleted",
  "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8,
  event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage
  exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact
  Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:"
  + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is
  exactly this family''s original operation_id, frozen with the accepted source before any effect; no retry, timestamp,
  focus or result component is added. No additional optional effect component is defined for this family; distinct
  event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original
  Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic
  digest returns the original result and first receipt without a new effect; a different digest conflicts; missing
  authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch:
  recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict,
  never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending
  input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first
  receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed
  external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal
  is checked before starting a new operation. This text defines no new user command or feature. The event cannot
  emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-635;
  persistence/read route: SP-615.

  Current membership (2026-11-18) — chat.thread_deleted@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Delete a chat that holds a known sentence. The chat disappears at once and one chat.thread_deleted exists. After the purge the sentence is found nowhere in the store, and restoring an older backup leaves the chat deleted. Delete it again under a new operation number, and create a chat under its old id. Both are refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_deleted
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-616 — chat.thread_worktree_bound

Newly authored owner contract under DL-045 for `chat.thread_worktree_bound` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat WorktreeManager create/bind completion handler. After successful creation and canonical worktree_record write, bind the thread and reverse key atomically, enforcing 1:1. Changes during an in-flight turn are refused; next turn freezes the new binding. For chat.thread_worktree_bound, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_bound", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-636; persistence/read route: SP-616.

Current membership (2026-11-18) — chat.thread_worktree_bound@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-616
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-616 — chat.thread_worktree_bound


  Newly authored owner contract under DL-045 for `chat.thread_worktree_bound` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat WorktreeManager create/bind completion handler. After successful creation
  and canonical worktree_record write, bind the thread and reverse key atomically, enforcing 1:1. Changes during
  an in-flight turn are refused; next turn freezes the new binding. For chat.thread_worktree_bound, freeze operation_id
  from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries).
  The semantic identity tuple is ["chat.thread_worktree_bound", "1.0.0", storage_instance_id, scope, computer_id,
  thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-636; persistence/read route: SP-616.

  Current membership (2026-11-18) — chat.thread_worktree_bound@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_bound
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-617 — chat.thread_worktree_create_failed

Newly authored owner contract under DL-045 for `chat.thread_worktree_create_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat WorktreeManager create failure handler. A failed or timed-out creation records its sanitized error and origin without claiming a binding. Preserve any unresolved external effect for reconciliation; do not retry git on replay. For chat.thread_worktree_create_failed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_create_failed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-637; persistence/read route: SP-617.

Current membership (2026-11-18) — chat.thread_worktree_create_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-617
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-617 — chat.thread_worktree_create_failed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_create_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat WorktreeManager create failure handler. A failed or timed-out
  creation records its sanitized error and origin without claiming a binding. Preserve any unresolved external effect
  for reconciliation; do not retry git on replay. For chat.thread_worktree_create_failed, freeze operation_id from
  the original accepted operation before its effect (fresh entropy for a new operation, retained across retries).
  The semantic identity tuple is ["chat.thread_worktree_create_failed", "1.0.0", storage_instance_id, scope, computer_id,
  thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-637; persistence/read route: SP-617.

  Current membership (2026-11-18) — chat.thread_worktree_create_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Let Git start a creation and fail, for example because it may not write to the target folder. One chat.thread_worktree_create_failed with its reason exists after a restart, and the chat has no worktree binding. A request that is refused before Git is called, such as one for an unknown starting point, returns its reason and leaves no such record (ACD-332). Repeat the first request under the same operation number. The first record comes back and Git is not called again. A failure record that also claims a working worktree is refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_create_failed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-618 — chat.thread_worktree_merge_failed

Newly authored owner contract under DL-045 for `chat.thread_worktree_merge_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.worktree.merge failure completion handler. Under the existing merge lock, capture failed merge/guard or hook result and conflicts. Rebase conflicts auto-abort under W.8.5. No success result or automatic unbind is published. For chat.thread_worktree_merge_failed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_merge_failed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-638; persistence/read route: SP-618.

Current membership (2026-11-18) — chat.thread_worktree_merge_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-618
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-618 — chat.thread_worktree_merge_failed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_merge_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.worktree.merge failure completion handler. Under the existing merge
  lock, capture failed merge/guard or hook result and conflicts. Rebase conflicts auto-abort under W.8.5. No success
  result or automatic unbind is published. For chat.thread_worktree_merge_failed, freeze operation_id from the original
  accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic
  identity tuple is ["chat.thread_worktree_merge_failed", "1.0.0", storage_instance_id, scope, computer_id, thread_id,
  operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-638; persistence/read route: SP-618.

  Current membership (2026-11-18) — chat.thread_worktree_merge_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Merge a branch that conflicts. The target branch does not move, one chat.thread_worktree_merge_failed names the conflicting files, and the worktree stays bound. Repeat the request after a crash. Git does not run twice. A failure record that also holds a merge result is refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_merge_failed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-619 — chat.thread_worktree_merged

Newly authored owner contract under DL-045 for `chat.thread_worktree_merged` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.worktree.merge success completion handler. After W.8 guards, tests and actual completed git strategy, record result commit. Rebase includes worktree rebase and main-repository ff-merge under one lock. Keep binding until explicit user cleanup. For chat.thread_worktree_merged, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_merged", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-639; persistence/read route: SP-619.

Current membership (2026-11-18) — chat.thread_worktree_merged@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-619
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-619 — chat.thread_worktree_merged


  Newly authored owner contract under DL-045 for `chat.thread_worktree_merged` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.worktree.merge success completion handler. After W.8 guards, tests and actual
  completed git strategy, record result commit. Rebase includes worktree rebase and main-repository ff-merge under
  one lock. Keep binding until explicit user cleanup. For chat.thread_worktree_merged, freeze operation_id from
  the original accepted operation before its effect (fresh entropy for a new operation, retained across retries).
  The semantic identity tuple is ["chat.thread_worktree_merged", "1.0.0", storage_instance_id, scope, computer_id,
  thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-639; persistence/read route: SP-619.

  Current membership (2026-11-18) — chat.thread_worktree_merged@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Merge a clean branch. The target branch holds the new commit, one chat.thread_worktree_merged names exactly that commit, and the worktree stays bound. Repeat the request. The first record comes back and no second merge runs. A merge record with an unknown commit is refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_merged
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-620 — chat.thread_worktree_pr_created

Newly authored owner contract under DL-045 for `chat.thread_worktree_pr_created` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat Create PR API success handler. After auto-push succeeds and PR API returns the actual PR, record URL and number. Keep worktree bound; create no cleanup modal. For chat.thread_worktree_pr_created, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pr_created", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-640; persistence/read route: SP-620.

Current membership (2026-11-18) — chat.thread_worktree_pr_created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-620
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-620 — chat.thread_worktree_pr_created


  Newly authored owner contract under DL-045 for `chat.thread_worktree_pr_created` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat Create PR API success handler. After auto-push succeeds and
  PR API returns the actual PR, record URL and number. Keep worktree bound; create no cleanup modal. For chat.thread_worktree_pr_created,
  freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation,
  retained across retries). The semantic identity tuple is ["chat.thread_worktree_pr_created", "1.0.0", storage_instance_id,
  scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple).
  Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~"
  + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or
  read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id))
  + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family''s original operation_id,
  frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No
  additional optional effect component is defined for this family; distinct event types retain separate Storage
  lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins
  remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result
  and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable
  with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord
  semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339
  full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and
  read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal
  success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original
  evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation.
  This text defines no new user command or feature. The event cannot emit until its own admission and all required
  owner source graphs are complete. Semantic/payload route: CV-640; persistence/read route: SP-620.

  Current membership (2026-11-18) — chat.thread_worktree_pr_created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Open a pull request. The host has one, one chat.thread_worktree_pr_created holds its number and address, and the worktree stays bound. Repeat the request. There is still one of each. Let the host refuse in a second case. No created record exists. The same record with another number is refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_pr_created
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-621 — chat.thread_worktree_pr_failed

Newly authored owner contract under DL-045 for `chat.thread_worktree_pr_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat Create PR failure handler. Push failure records phase push; an API failure after successful push records phase api. Neither opens the PR panel. A retry has a new operation identity only if the original external effect has been reconciled. For chat.thread_worktree_pr_failed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pr_failed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-641; persistence/read route: SP-621.

Current membership (2026-11-18) — chat.thread_worktree_pr_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-621
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-621 — chat.thread_worktree_pr_failed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_pr_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat Create PR failure handler. Push failure records phase push;
  an API failure after successful push records phase api. Neither opens the PR panel. A retry has a new operation
  identity only if the original external effect has been reconciled. For chat.thread_worktree_pr_failed, freeze
  operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained
  across retries). The semantic identity tuple is ["chat.thread_worktree_pr_failed", "1.0.0", storage_instance_id,
  scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple).
  Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~"
  + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or
  read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id))
  + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family''s original operation_id,
  frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No
  additional optional effect component is defined for this family; distinct event types retain separate Storage
  lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins
  remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result
  and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable
  with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord
  semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339
  full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and
  read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal
  success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original
  evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation.
  This text defines no new user command or feature. The event cannot emit until its own admission and all required
  owner source graphs are complete. Semantic/payload route: CV-641; persistence/read route: SP-621.

  Current membership (2026-11-18) — chat.thread_worktree_pr_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Refuse the push. One chat.thread_worktree_pr_failed says push and the host has no branch. Refuse at the host in a second case. The record says api and names the branch already pushed. Retry that one. The earlier push is found and not repeated. A failure record that also holds a pull request number is refused."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_pr_failed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-622 — chat.thread_worktree_pre_merge_test_failed

Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_failed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test completion handler. After the matching started operation, record failure, duration and actual exit status. Respect W.8 test gate and existing explicit override rules; replay cannot authorize an override or merge. For chat.thread_worktree_pre_merge_test_failed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_failed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-642; persistence/read route: SP-622.

Under W.9.2/W.9.3, bind started_event_id to the actual retained chat.thread_worktree_pre_merge_test_started EventRecord for the same original operation, scope/Server, Computer, thread, worktree, exact command and strategy; the actual terminal outcome must join that started identity and original duration. The closed failure payload adds test_outcome=exit|timeout|process_error and error_ref. For exit, actual and payload exit_code are the same nonzero integer and error_ref=null; ordinary exit 0 is Pass and cannot emit this failure even with user_override. For timeout or process_error, actual and payload exit_code=null (never invented 0 or an invented exit status); process_error requires the same original scrubbed error_ref. Timeout and process-error handling reuse the existing W.9.3 failure/override UI and cleanup, with no new behavior. Missing/mismatched started operation or actual terminal evidence refuses the event. Native process execution/custody remains NOT_RUN.

The terminal-to-started join first resolves the retained started EventRecord in its independently read actual Storage instance, validates its supported original envelope and Project/application payload edition, and verifies the exact original Storage commitment and current retention, authorization, deletion, hold and withdrawal facts. Resolve inline or verified SP-337 referenced bodies before comparing operation, scope, Computer, thread, worktree, command, strategy and actual outcome. Accept starts that were valid when written, including retained projector_replay_only compatibility history and a valid second Storage instance after live-state changes; a current-writer guard must never gate this historical original. Forged, withdrawn, foreign, unsupported or unavailable starts refuse. No caller-supplied started payload or fixture default supplies authority.

The retained started record, its inline or SP-337 body and original Storage commitment all use record_number_rule() under CV-642–644/SP-624 protected write provenance, including raw-v1 and normalized-v2 history. Only the new terminal payload and current outcome/observation use strict-v4. A current writer/type/format guard never reaches the historical start; independently forged recipes, original bytes, withdrawal and access still refuse.

Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-622
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-622 — chat.thread_worktree_pre_merge_test_failed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_failed` only, revision
  1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test completion handler. After
  the matching started operation, record failure, duration and actual exit status. Respect W.8 test gate and
  existing explicit override rules; replay cannot authorize an override or merge. For chat.thread_worktree_pre_merge_test_failed,
  freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation,
  retained across retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_failed", "1.0.0",
  storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id
  = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage
  exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded
  exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:"
  + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id
  is exactly this family''s original operation_id, frozen with the accepted source before any effect; no retry,
  timestamp, focus or result component is added. No additional optional effect component is defined for this
  family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same
  operation and semantic digest returns the original result and first receipt without a new effect; a different
  digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application
  must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity
  with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt
  custody by name: persist original intent/pending input before effect; commit and read back actual canonical
  outcome/body refs before appending; recover the first receipt before publishing terminal success. For started,
  append/receipt precedes test launch; for already completed external effects, reconcile original evidence
  after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation.
  This text defines no new user command or feature. The event cannot emit until its own admission and all required
  owner source graphs are complete. Semantic/payload route: CV-642; persistence/read route: SP-622.


  Under W.9.2/W.9.3, bind started_event_id to the actual retained chat.thread_worktree_pre_merge_test_started
  EventRecord for the same original operation, scope/Server, Computer, thread, worktree, exact command and
  strategy; the actual terminal outcome must join that started identity and original duration. The closed failure
  payload adds test_outcome=exit|timeout|process_error and error_ref. For exit, actual and payload exit_code
  are the same nonzero integer and error_ref=null; ordinary exit 0 is Pass and cannot emit this failure even
  with user_override. For timeout or process_error, actual and payload exit_code=null (never invented 0 or
  an invented exit status); process_error requires the same original scrubbed error_ref. Timeout and process-error
  handling reuse the existing W.9.3 failure/override UI and cleanup, with no new behavior. Missing/mismatched
  started operation or actual terminal evidence refuses the event. Native process execution/custody remains
  NOT_RUN.


  The terminal-to-started join first resolves the retained started EventRecord in its independently read actual Storage instance, validates its supported original envelope and Project/application payload edition, and verifies the exact original Storage commitment and current retention, authorization, deletion, hold and withdrawal facts. Resolve inline or verified SP-337 referenced bodies before comparing operation, scope, Computer, thread, worktree, command, strategy and actual outcome. Accept starts that were valid when written, including retained projector_replay_only compatibility history and a valid second Storage instance after live-state changes; a current-writer guard must never gate this historical original. Forged, withdrawn, foreign, unsupported or unavailable starts refuse. No caller-supplied started payload or fixture default supplies authority.


  The retained started record, its inline or SP-337 body and original Storage commitment all use record_number_rule() under CV-642–644/SP-624 protected write provenance, including raw-v1 and normalized-v2 history. Only the new terminal payload and current outcome/observation use strict-v4. A current writer/type/format guard never reaches the historical start; independently forged recipes, original bytes, withdrawal and access still refuse.

  Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- Review-round-2 acceptance rejects the independently mutated forbidden policy, body, retry, source and outcome
  cases applicable to this exact family; native evidence remains NOT_RUN.
- "Merge in a project whose test fails. The target branch does not move and one chat.thread_worktree_pre_merge_test_failed holds the exit status and duration. Replay that record together with a merge request. It is refused. The person's own Merge Anyway is accepted once and recorded."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_pre_merge_test_failed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-623 — chat.thread_worktree_pre_merge_test_passed

Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_passed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test completion handler. After matching started operation, record successful test and duration for this strategy. It does not prove post-hook state or permit replay to run a merge. For chat.thread_worktree_pre_merge_test_passed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_passed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-643; persistence/read route: SP-623.

Under W.9.2/W.9.3, started_event_id resolves the actual matching started EventRecord for the same original operation, scope/Server, Computer, thread, worktree, exact command and strategy. Original terminal evidence has kind=exit and exit_code=0 and the same duration; a nonzero exit, timeout, process error or another started operation cannot emit this passed family. This is a binding of existing Pass semantics, not authority to rerun tests or merge during replay.

The terminal-to-started join first resolves the retained started EventRecord in its independently read actual Storage instance, validates its supported original envelope and Project/application payload edition, and verifies the exact original Storage commitment and current retention, authorization, deletion, hold and withdrawal facts. Resolve inline or verified SP-337 referenced bodies before comparing operation, scope, Computer, thread, worktree, command, strategy and actual outcome. Accept starts that were valid when written, including retained projector_replay_only compatibility history and a valid second Storage instance after live-state changes; a current-writer guard must never gate this historical original. Forged, withdrawn, foreign, unsupported or unavailable starts refuse. No caller-supplied started payload or fixture default supplies authority.

The retained started record, its inline or SP-337 body and original Storage commitment all use record_number_rule() under CV-642–644/SP-624 protected write provenance, including raw-v1 and normalized-v2 history. Only the new terminal payload and current outcome/observation use strict-v4. A current writer/type/format guard never reaches the historical start; independently forged recipes, original bytes, withdrawal and access still refuse.

Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_passed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-623
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-623 — chat.thread_worktree_pre_merge_test_passed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_passed` only, revision
  1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test completion handler. After
  matching started operation, record successful test and duration for this strategy. It does not prove post-hook
  state or permit replay to run a merge. For chat.thread_worktree_pre_merge_test_passed, freeze operation_id
  from the original accepted operation before its effect (fresh entropy for a new operation, retained across
  retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_passed", "1.0.0", storage_instance_id,
  scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" +
  SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition
  = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity
  before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase
  hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly
  this family''s original operation_id, frozen with the accepted source before any effect; no retry, timestamp,
  focus or result component is added. No additional optional effect component is defined for this family; distinct
  event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original
  Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic
  digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the
  Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed
  semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody
  by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body
  refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt
  precedes test launch; for already completed external effects, reconcile original evidence after uncertain
  append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines
  no new user command or feature. The event cannot emit until its own admission and all required owner source
  graphs are complete. Semantic/payload route: CV-643; persistence/read route: SP-623.


  Under W.9.2/W.9.3, started_event_id resolves the actual matching started EventRecord for the same original
  operation, scope/Server, Computer, thread, worktree, exact command and strategy. Original terminal evidence
  has kind=exit and exit_code=0 and the same duration; a nonzero exit, timeout, process error or another started
  operation cannot emit this passed family. This is a binding of existing Pass semantics, not authority to
  rerun tests or merge during replay.


  The terminal-to-started join first resolves the retained started EventRecord in its independently read actual Storage instance, validates its supported original envelope and Project/application payload edition, and verifies the exact original Storage commitment and current retention, authorization, deletion, hold and withdrawal facts. Resolve inline or verified SP-337 referenced bodies before comparing operation, scope, Computer, thread, worktree, command, strategy and actual outcome. Accept starts that were valid when written, including retained projector_replay_only compatibility history and a valid second Storage instance after live-state changes; a current-writer guard must never gate this historical original. Forged, withdrawn, foreign, unsupported or unavailable starts refuse. No caller-supplied started payload or fixture default supplies authority.


  The retained started record, its inline or SP-337 body and original Storage commitment all use record_number_rule() under CV-642–644/SP-624 protected write provenance, including raw-v1 and normalized-v2 history. Only the new terminal payload and current outcome/observation use strict-v4. A current writer/type/format guard never reaches the historical start; independently forged recipes, original bytes, withdrawal and access still refuse.

  Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_passed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- Review-round-2 acceptance rejects the independently mutated forbidden policy, body, retry, source and outcome
  cases applicable to this exact family; native evidence remains NOT_RUN.
- "Merge in a project whose test passes. One chat.thread_worktree_pre_merge_test_passed comes before the merge record and both name the same content. Pass the test, add a commit and merge. The test runs again. The old passed record alone never admits the merge."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_pre_merge_test_passed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-624 — chat.thread_worktree_pre_merge_test_started

Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_started` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test launch handler. Acquire merge lock then re-check dirty/conflict/active-run/detached-HEAD guards. Capture target and strategy and safe-point worktree snapshot before mutation-capable tests. Started precedes exactly one terminal test outcome; no test on earlier rebase conflict. For chat.thread_worktree_pre_merge_test_started, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_started", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-644; persistence/read route: SP-624.

Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_started@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-624
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-624 — chat.thread_worktree_pre_merge_test_started


  Newly authored owner contract under DL-045 for `chat.thread_worktree_pre_merge_test_started` only, revision 1.0.0,
  prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat pre-merge test launch handler. Acquire merge lock then
  re-check dirty/conflict/active-run/detached-HEAD guards. Capture target and strategy and safe-point worktree snapshot
  before mutation-capable tests. Started precedes exactly one terminal test outcome; no test on earlier rebase conflict.
  For chat.thread_worktree_pre_merge_test_started, freeze operation_id from the original accepted operation before
  its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_pre_merge_test_started",
  "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8,
  event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage
  exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact
  Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:"
  + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is
  exactly this family''s original operation_id, frozen with the accepted source before any effect; no retry, timestamp,
  focus or result component is added. No additional optional effect component is defined for this family; distinct
  event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original
  Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic
  digest returns the original result and first receipt without a new effect; a different digest conflicts; missing
  authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch:
  recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict,
  never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending
  input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first
  receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed
  external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal
  is checked before starting a new operation. This text defines no new user command or feature. The event cannot
  emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-644;
  persistence/read route: SP-624.

  Current membership (2026-11-18) — chat.thread_worktree_pre_merge_test_started@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Merge with a test that writes a file. One chat.thread_worktree_pre_merge_test_started and the safe point exist before that file does, and exactly one test result follows. Start the test with unsaved edits in the worktree. It is refused and no test process runs. Send the same start twice. One test process runs."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_pre_merge_test_started
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-625 — chat.thread_worktree_renamed

Newly authored owner contract under DL-045 for `chat.thread_worktree_renamed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat title-generated worktree rename completion handler. After successful title-driven branch rename, update records and emit old/new branch names; keep worktree identity/path and original temp name. Failure retains the temporary branch and emits no renamed success. For chat.thread_worktree_renamed, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_renamed", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-645; persistence/read route: SP-625.

Current membership (2026-11-18) — chat.thread_worktree_renamed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-625
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-625 — chat.thread_worktree_renamed


  Newly authored owner contract under DL-045 for `chat.thread_worktree_renamed` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat title-generated worktree rename completion handler. After successful
  title-driven branch rename, update records and emit old/new branch names; keep worktree identity/path and original
  temp name. Failure retains the temporary branch and emits no renamed success. For chat.thread_worktree_renamed,
  freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation,
  retained across retries). The semantic identity tuple is ["chat.thread_worktree_renamed", "1.0.0", storage_instance_id,
  scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple).
  Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~"
  + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or
  read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id))
  + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family''s original operation_id,
  frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No
  additional optional effect component is defined for this family; distinct event types retain separate Storage
  lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins
  remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result
  and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable
  with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord
  semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339
  full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and
  read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal
  success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original
  evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation.
  This text defines no new user command or feature. The event cannot emit until its own admission and all required
  owner source graphs are complete. Semantic/payload route: CV-645; persistence/read route: SP-625.

  Current membership (2026-11-18) — chat.thread_worktree_renamed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_renamed
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-626 — chat.thread_worktree_unbound

Newly authored owner contract under DL-045 for `chat.thread_worktree_unbound` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat unbind/remove/delete cleanup or lazy path revalidation handler. After explicit unbind, guarded removal/delete cleanup or verified path_missing, remove binding and reverse key atomically. Archive/completion/failure and Project switch are not unbind. Never recreate a missing worktree silently. For chat.thread_worktree_unbound, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_unbound", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-646; persistence/read route: SP-626.

DL-2629 selects the 2.0.0 payload for `chat.thread_worktree_unbound`. Preserve the original identity recipe and replay readers. The cleanup handler verifies the enabled rule and the actual guarded removal before recording `cleanup_rule` and removing both keys atomically. A trigger alone never unbinds. For every reason the record names the workspace that the state holds before and after the change. For `cleanup_rule` no other chat is bound to that workspace before or after the removal (W.7, step 4). The original chat.thread_worktree_unbound@1.0.0, now a kept reader, was individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-626
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-626 — chat.thread_worktree_unbound


  DL-2629 adds cleanup_rule in 2.0.0 for an actual guarded removal by an enabled Workspace cleanup rule. The original identity recipe and atomic reverse-key deletion remain unchanged.
  Newly authored owner contract under DL-045 for `chat.thread_worktree_unbound` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: Assistant Chat unbind/remove/delete cleanup or lazy path revalidation handler. After
  explicit unbind, guarded removal/delete cleanup or verified path_missing, remove binding and reverse key atomically.
  Archive/completion/failure and Project switch are not unbind. Never recreate a missing worktree silently. For
  chat.thread_worktree_unbound, freeze operation_id from the original accepted operation before its effect (fresh
  entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_worktree_unbound",
  "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8,
  event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage
  exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact
  Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:"
  + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is
  exactly this family''s original operation_id, frozen with the accepted source before any effect; no retry, timestamp,
  focus or result component is added. No additional optional effect component is defined for this family; distinct
  event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original
  Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic
  digest returns the original result and first receipt without a new effect; a different digest conflicts; missing
  authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch:
  recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict,
  never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending
  input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first
  receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed
  external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal
  is checked before starting a new operation. This text defines no new user command or feature. The event cannot
  emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-646;
  persistence/read route: SP-626.

  DL-2629 selects the 2.0.0 payload for `chat.thread_worktree_unbound`. Preserve the original identity recipe and replay readers. The cleanup handler verifies the enabled rule and the actual guarded removal before recording `cleanup_rule` and removing both keys atomically. A trigger alone never unbinds. For every reason the record names the workspace that the state holds before and after the change. For `cleanup_rule` no other chat is bound to that workspace before or after the removal (W.7, step 4). The original chat.thread_worktree_unbound@1.0.0, now a kept reader, was individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
preserved_exact_tokens:
- chat.thread_worktree_unbound
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-613 — chat.thread_archived

Newly authored owner contract under DL-045 for `chat.thread_archived` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration. Exact producer: cmd.chat.thread.archive lifecycle handler for the existing manual Archive action, dispatched by cataloged cmd.chat.archive; the lifecycle spelling is an owner interface, not a new command registration. Adopt DL-280/DL-287, ACD-071/074/508 and the catalog guard thread_selected && !active_run_in_thread. No chat auto-archives, in Project or application scope. Only active or suspended may commit to archived; creating, already archived and deleted refuse a new transition. Revalidate current permission, exact selected thread/Server/Computer, expected lifecycle revision and absence of an active run at commit. CAS the canonical thread revision once and read back archived before append. Preserve thread id, transcript, lineage, citations, attachments, audit metadata and existing folder/worktree; hide from active lists and prune only existing transient composer/queue/cache state under ACD-074/075. Archive performs no folder/worktree cleanup, purge, delete or automatic retention action. A later explicit unarchive keeps the same identity; replay cannot override it or a deletion tombstone. For chat.thread_archived, freeze operation_id from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries). The semantic identity tuple is ["chat.thread_archived", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id)); validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366: idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)). Here owner_operation_id is exactly this family's original operation_id, frozen with the accepted source before any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key). Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts; missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending; recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch; for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect. Admission refusal is checked before starting a new operation. This text defines no new user command or feature. The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload route: CV-633; persistence/read route: SP-613.

Current membership (2026-11-18) — chat.thread_archived@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

```yaml
plan_unit_id: ACD-613
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-613 — chat.thread_archived


  Newly authored owner contract under DL-045 for `chat.thread_archived` only, revision 1.0.0, prepared without admission before the 2026-11-18 registration.
  Exact producer: cmd.chat.thread.archive lifecycle handler for the existing manual Archive action, dispatched by
  cataloged cmd.chat.archive; the lifecycle spelling is an owner interface, not a new command registration. Adopt
  DL-280/DL-287, ACD-071/074/508 and the catalog guard thread_selected && !active_run_in_thread. No chat auto-archives,
  in Project or application scope. Only active or suspended may commit to archived; creating, already archived and
  deleted refuse a new transition. Revalidate current permission, exact selected thread/Server/Computer, expected
  lifecycle revision and absence of an active run at commit. CAS the canonical thread revision once and read back
  archived before append. Preserve thread id, transcript, lineage, citations, attachments, audit metadata and existing
  folder/worktree; hide from active lists and prune only existing transient composer/queue/cache state under ACD-074/075.
  Archive performs no folder/worktree cleanup, purge, delete or automatic retention action. A later explicit unarchive
  keeps the same identity; replay cannot override it or a deletion tombstone. For chat.thread_archived, freeze operation_id
  from the original accepted operation before its effect (fresh entropy for a new operation, retained across retries).
  The semantic identity tuple is ["chat.thread_archived", "1.0.0", storage_instance_id, scope, computer_id, thread_id,
  operation_id]; use RFC 8785 canonical JSON UTF-8, event_id = "evt_dch_" + SHA-256(tuple). Project idempotency_key
  = "dch:" + that same hex digest, with CV-365/Storage exact scope_partition = "project~" + unpadded base64url(UTF-8(project_id));
  validate encoding and decoded exact Project identity before append or read. Application explicitly adopts CV-366:
  idempotency_key = "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)).
  Here owner_operation_id is exactly this family''s original operation_id, frozen with the accepted source before
  any effect; no retry, timestamp, focus or result component is added. No additional optional effect component is
  defined for this family; distinct event types retain separate Storage lifetime tuples (scope_partition,event_type,idempotency_key).
  Exact original Server/Computer/thread/source joins remain mandatory, including on same-key retries. Same operation
  and semantic digest returns the original result and first receipt without a new effect; a different digest conflicts;
  missing authoritative dedupe yields dedupe_unavailable with zero new effect. Application must never use the Project
  dch: recipe. Capture original payload and EventRecord semantic digest; same identity with changed semantics is
  a conflict, never an overwrite. Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name: persist
  original intent/pending input before effect; commit and read back actual canonical outcome/body refs before appending;
  recover the first receipt before publishing terminal success. For started, append/receipt precedes test launch;
  for already completed external effects, reconcile original evidence after uncertain append, never rerun the effect.
  Admission refusal is checked before starting a new operation. This text defines no new user command or feature.
  The event cannot emit until its own admission and all required owner source graphs are complete. Semantic/payload
  route: CV-633; persistence/read route: SP-613.

  Current membership (2026-11-18) — chat.thread_archived@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: true
gui_classification_reason: Owns visible chat outcome and existing presentation.
depends_on:
- DL-045
- ACD-071
- ACD-074
- ACD-508
- DL-287
unblocks: []
acceptance_criteria:
- Exact family schema, identity, scope, receipt, replay, custody and withdrawal checks pass; membership is registered and all existing append/checkpoint checks still apply.
- "Archive an idle chat. One chat.thread_archived exists and every message is still there. Archive a chat while its agent works. It is refused and nothing is stored. Archive the archived chat again under a new operation number. It is refused with its reason and there is still one record."
validation_surfaces:
- python3 scripts/pm_dch_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-045; WAVE2 DCH 2026-11-04
- Review round 1 F3; DL-280/DL-287 current premise verified 2026-11-04
preserved_exact_tokens:
- chat.thread_archived
- cmd.chat.thread.archive
- cmd.chat.archive
- No chat auto-archives
negative_constraints:
- Preparation itself grants no event admission or native execution proof; no retention choice.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-627 — chat.response_stop_requested — request authority

Newly authored owner contract for `chat.response_stop_requested` 1.0.0 under DL-045, DL-406 and DL-427, prepared without admission. DL-406 is read on origin/plans/ea-cards1-answers-20261104; DL-427 is read on origin/plans/ea-cards2-answers-20261105. Jared's deck-2 answer is exactly "i approve all of it"; option A of item 3.a supplies this authority. This applies the answer; it is not a review repair. The existing cmd.chat.stop handler is the sole producer. Resolve its original thread and optional run/assistant-turn selector to the actual active assistant_turn_id and that reply's exact model/tool/subagent work and leases under the authenticated original Server, Computer and WorkflowScopeV2. Freeze those original targets and operation_id in the durable accepted intent, not focus or a later work-list display. ACD-470's displayed stopped state, outbox delivery acknowledgements and ObservableWork projections do not prove cancellation. ACD-471 remains: composer Stop holds this reply's queue and does not stop independent background processes.

Current membership (2026-11-18) — chat.response_stop_requested@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.

Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name. Validate current permission, actual target ownership, writer admission, complete schema/source custody and authoritative dedupe before beginning. Persist the original intent and exact request body (SP-337 if needed), append this one request-history entry and recover/read back its first receipt before delivering cancellation to those frozen leases. Freeze the original cancellation start/deadline in the existing pending-operation custody before delivery; retries and restart never start a new three-second grace period. Wait up to cancel_grace_ms = 3000 for those exact targets. Verified stopping of all targets within that grace produces cancelled; unresolved work at its deadline produces timeout, never an inferred successful cancellation. Save and read back the immutable ACD-628 outcome on the actual assistant turn before queued messages may proceed. A separate user Send, Send now, Edit or Remove under ACD-471 must still release the queue; saving an outcome never advances it automatically. Missing original request, target evidence, receipt, deadline or saved-result custody holds the queue and reconciles original evidence; it never recaptures a different turn or reruns model/tool/subagent work.

For this family only, freeze operation_id from the original accepted Stop command, unchanged on retry. The identity tuple is ["chat.response_stop_requested", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id]. RFC 8785 UTF-8 canonical JSON and SHA-256 produce event_id = "evt_dch_" plus the lowercase digest. Project keys are "dch:" plus that digest. Application keys adopt CV-366 exactly: "application@1:" + lowercase hex(UTF-8(scope.server_id)) + ":" + lowercase hex(UTF-8(operation_id)); no optional effect component. CV-365 requires project~ plus unpadded base64url of exact UTF-8 project_id, checked by reversible exact decoding and encoding; application uses app and null Project fields. Storage's lifetime tuple is (scope_partition,event_type,idempotency_key). Same key and producer-semantic body returns the original result/first receipt with no second request, new cancellation operation or changed targets; a semantic or event-ID conflict refuses, and missing authoritative dedupe is dedupe_unavailable with zero new effect. Payload/reader/persistence bindings are CV-647 and SP-627. The seventeen ACD-610–626 contracts are unchanged. No current write is admitted by this unit.

```yaml
plan_unit_id: ACD-627
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-627 — chat.response_stop_requested — request authority


  Newly authored owner contract for `chat.response_stop_requested` 1.0.0 under DL-045, DL-406 and DL-427, prepared
  without admission. DL-406 is read on origin/plans/ea-cards1-answers-20261104; DL-427 is read on origin/plans/ea-cards2-answers-20261105.
  Jared''s deck-2 answer is exactly "i approve all of it"; option A of item 3.a supplies this authority. This applies
  the answer; it is not a review repair. The existing cmd.chat.stop handler is the sole producer. Resolve its original
  thread and optional run/assistant-turn selector to the actual active assistant_turn_id and that reply''s exact
  model/tool/subagent work and leases under the authenticated original Server, Computer and WorkflowScopeV2. Freeze
  those original targets and operation_id in the durable accepted intent, not focus or a later work-list display.
  ACD-470''s displayed stopped state, outbox delivery acknowledgements and ObservableWork projections do not prove
  cancellation. ACD-471 remains: composer Stop holds this reply''s queue and does not stop independent background
  processes.

  Current membership (2026-11-18) — chat.response_stop_requested@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.


  Adopt SP-286 and CV-339 full-value first-AppendReceipt custody by name. Validate current permission, actual target
  ownership, writer admission, complete schema/source custody and authoritative dedupe before beginning. Persist
  the original intent and exact request body (SP-337 if needed), append this one request-history entry and recover/read
  back its first receipt before delivering cancellation to those frozen leases. Freeze the original cancellation
  start/deadline in the existing pending-operation custody before delivery; retries and restart never start a new
  three-second grace period. Wait up to cancel_grace_ms = 3000 for those exact targets. Verified stopping of all
  targets within that grace produces cancelled; unresolved work at its deadline produces timeout, never an inferred
  successful cancellation. Save and read back the immutable ACD-628 outcome on the actual assistant turn before
  queued messages may proceed. A separate user Send, Send now, Edit or Remove under ACD-471 must still release the
  queue; saving an outcome never advances it automatically. Missing original request, target evidence, receipt,
  deadline or saved-result custody holds the queue and reconciles original evidence; it never recaptures a different
  turn or reruns model/tool/subagent work.


  For this family only, freeze operation_id from the original accepted Stop command, unchanged on retry. The identity
  tuple is ["chat.response_stop_requested", "1.0.0", storage_instance_id, scope, computer_id, thread_id, operation_id].
  RFC 8785 UTF-8 canonical JSON and SHA-256 produce event_id = "evt_dch_" plus the lowercase digest. Project keys
  are "dch:" plus that digest. Application keys adopt CV-366 exactly: "application@1:" + lowercase hex(UTF-8(scope.server_id))
  + ":" + lowercase hex(UTF-8(operation_id)); no optional effect component. CV-365 requires project~ plus unpadded
  base64url of exact UTF-8 project_id, checked by reversible exact decoding and encoding; application uses app and
  null Project fields. Storage''s lifetime tuple is (scope_partition,event_type,idempotency_key). Same key and producer-semantic
  body returns the original result/first receipt with no second request, new cancellation operation or changed targets;
  a semantic or event-ID conflict refuses, and missing authoritative dedupe is dedupe_unavailable with zero new
  effect. Payload/reader/persistence bindings are CV-647 and SP-627. The seventeen ACD-610–626 contracts are unchanged.
  No current write is admitted by this unit.'
gui_related: true
gui_classification_reason: Governs visible reply Stop and queue behavior.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- The exact Stop request, saved outcome, custody, queue barriers and conditional retirements follow DL-406/DL-427.
  SP-627 assigns RP-CHAT-THREAD-LIFETIME@1.0.0 to both request editions and separately to the saved
  assistant_turn_stop_outcome. Original sources and coherent backups retain their independent owner policies.
  Native verification remains required.
validation_surfaces:
- python3 scripts/pm_dch_stop.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch_stop
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-406 on origin/plans/ea-cards1-answers-20261104
- DL-427 on origin/plans/ea-cards2-answers-20261105; E-CARDS-2 item 3.a option A
preserved_exact_tokens:
- chat.response_stop_requested
- DL-406
- DL-427
negative_constraints:
- No event admission, Decision Log entry or native durability claim.
- No new retention policy or automatic queue release.
owner_hints:
- Plans/assistant-chat-design.md
```


### ACD-628 — saved assistant-turn Stop outcome

DL-406 and DL-427 authorize this newly authored saved result on the actual assistant reply and its work. The record is assistant_turn_stop_outcome, schema Plans/dch_stop_outcome.schema.json, with separate closed Project/application IDs pm.dch_stop.outcome.project.v1 and pm.dch_stop.outcome.application.v1, version 1.0.0. It is the assistant turn's own canonical Stop result, not a derived work-list entry, delivery receipt, display marker, legacy run alias or second outcome EventRecord. The record has exactly schema_id, schema_version, storage_instance_id, scope, computer_id, thread_id, assistant_turn_id, stop_request_event_id, target_work, outcome and outcome_at_utc. Each target_work item has exactly kind (model, tool or subagent), work_ref and lease_ref from the actual accepted reply/work snapshot; list order and exact identities are preserved. stop_request_event_id links the original verified chat.response_stop_requested; scope/Computer/thread/assistant turn and exact targets equal that request and its original accepted source. outcome is cancelled or timeout and outcome_at_utc is the actual owner-observed decision time, not acknowledgement, display or Storage persistence time. No per-target result, new run state, automatic queue-release field or new user action is introduced.

The record is immutable per (actual Storage instance, Server, scope partition, Computer, thread, assistant turn, Stop request). SP-627 defines its exact key and physical custody. Commit absent-to-present by whole-value CAS and verified durable readback; an identical repeat returns the saved result, differing result bytes conflict and never overwrite it. cancelled requires verified all-target stopping within the original three-second grace; timeout requires the original grace to have expired with targeted work unresolved. Stop delivery alone proves neither. The canonical outcome and pending-operation first-receipt/source custody survive restart and coherent backup recovery; never reconstruct an outcome from the request event, partial reply, live state or missing row. A missing or unresolved outcome holds the queue. Historical reads validate the written schema/recipe and exact original request/source/Storage custody with current authorization, deletion and hold checks, irrespective of later turn state. They cannot cancel anything, release the queue or make a partial reply complete.

DL-427 requires the replacement to be fully specified and verified to survive restart and recovery before old outcome names retire. ATS-306 specifies these verification obligations; static models are contract evidence only and native execution remains NOT_RUN. SP-628 records the three separate conditional retirement applications and preserves original readable bytes. The saved record's Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «retention_policy_ref is PENDING_RETENTION_DECISION»; the preparation question was recorded in SP-627 and Plans/dch_stop_contracts.json. The `status` field in `Plans/dch_stop_contracts.json` is the phase-1 fixture discriminator. Its `prepared_without_admission` value records the fixture phase. `Plans/event_family_registry.json` (family ordinal 323) records the exact `chat.response_stop_requested` Project and Application 1.0.0 editions registered by `Plans/Decision_Log.md#DL-2240`. SP-627 records the signed E8-2 assignment of RP-CHAT-THREAD-LIFETIME@1.0.0 for the saved value. Original sources and coherent backups retain their independent policies.

```yaml
plan_unit_id: ACD-628
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '### ACD-628 — saved assistant-turn Stop outcome


  DL-406 and DL-427 authorize this newly authored saved result on the actual assistant reply and its work. The record
  is assistant_turn_stop_outcome, schema Plans/dch_stop_outcome.schema.json, with separate closed Project/application
  IDs pm.dch_stop.outcome.project.v1 and pm.dch_stop.outcome.application.v1, version 1.0.0. It is the assistant
  turn''s own canonical Stop result, not a derived work-list entry, delivery receipt, display marker, legacy run
  alias or second outcome EventRecord. The record has exactly schema_id, schema_version, storage_instance_id, scope,
  computer_id, thread_id, assistant_turn_id, stop_request_event_id, target_work, outcome and outcome_at_utc. Each
  target_work item has exactly kind (model, tool or subagent), work_ref and lease_ref from the actual accepted reply/work
  snapshot; list order and exact identities are preserved. stop_request_event_id links the original verified chat.response_stop_requested;
  scope/Computer/thread/assistant turn and exact targets equal that request and its original accepted source. outcome
  is cancelled or timeout and outcome_at_utc is the actual owner-observed decision time, not acknowledgement, display
  or Storage persistence time. No per-target result, new run state, automatic queue-release field or new user action
  is introduced.


  The record is immutable per (actual Storage instance, Server, scope partition, Computer, thread, assistant turn,
  Stop request). SP-627 defines its exact key and physical custody. Commit absent-to-present by whole-value CAS
  and verified durable readback; an identical repeat returns the saved result, differing result bytes conflict and
  never overwrite it. cancelled requires verified all-target stopping within the original three-second grace; timeout
  requires the original grace to have expired with targeted work unresolved. Stop delivery alone proves neither.
  The canonical outcome and pending-operation first-receipt/source custody survive restart and coherent backup recovery;
  never reconstruct an outcome from the request event, partial reply, live state or missing row. A missing or unresolved
  outcome holds the queue. Historical reads validate the written schema/recipe and exact original request/source/Storage
  custody with current authorization, deletion and hold checks, irrespective of later turn state. They cannot cancel
  anything, release the queue or make a partial reply complete.


  DL-427 requires the replacement to be fully specified and verified to survive restart and recovery before old
  outcome names retire. ATS-306 specifies these verification obligations; static models are contract evidence only
  and native execution remains NOT_RUN. SP-628 records the three separate conditional retirement applications and
  preserves original readable bytes. The saved record''s Historical preparation snapshot (2026-11-19, received 2bda6aeed0):
  «retention_policy_ref is PENDING_RETENTION_DECISION»; the preparation question was recorded in SP-627 and Plans/dch_stop_contracts.json. The status field in Plans/dch_stop_contracts.json is the phase-1 fixture discriminator.
  Its prepared_without_admission value records the fixture phase. Plans/event_family_registry.json (family ordinal 323)
  records the exact chat.response_stop_requested Project and Application 1.0.0 editions registered by Plans/Decision_Log.md#DL-2240.
  SP-627 records the signed E8-2 assignment of RP-CHAT-THREAD-LIFETIME@1.0.0 for the saved value.
  Original sources and coherent backups retain their independent policies.'
gui_related: true
gui_classification_reason: Governs visible reply Stop and queue behavior.
depends_on:
- DL-045
unblocks: []
acceptance_criteria:
- The exact Stop request, saved outcome, custody, queue barriers and conditional retirements follow DL-406/DL-427.
  SP-627 assigns RP-CHAT-THREAD-LIFETIME@1.0.0 to both request editions and separately to the saved
  assistant_turn_stop_outcome. Original sources and coherent backups retain their independent owner policies.
  Native verification remains required.
validation_surfaces:
- python3 scripts/pm_dch_stop.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_dch_stop
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- DL-406 on origin/plans/ea-cards1-answers-20261104
- DL-427 on origin/plans/ea-cards2-answers-20261105; E-CARDS-2 item 3.a option A
preserved_exact_tokens:
- chat.response_stop_requested
- DL-406
- DL-427
negative_constraints:
- No event admission, Decision Log entry or native durability claim.
- No new retention policy or automatic queue release.
owner_hints:
- Plans/assistant-chat-design.md
```


Current selected assignment (2026-11-19): chat.response_stop_requested@1.0.0 is registered for application_or_project in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2240. Its event history selects Application = RP-CHAT-THREAD-LIFETIME@1.0.0 (anchor_kind=explicit_delete, cardinality_scope=thread), Project = RP-CHAT-THREAD-LIFETIME@1.0.0 (anchor_kind=explicit_delete, cardinality_scope=thread); exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
### ACD-571 - Bundle Revision Requested Event Semantics

```yaml
plan_unit_id: ACD-571
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '`bundle.revision_requested` has current semantic ownership here under ACD-049/050, not retired
  Chain Wizard ownership. The document review owner accepts Resubmit with Annotations for open durable annotations,
  after validating the selected document/bundle version, annotation eligibility and current permission snapshot.
  A request does not apply patches or auto-run Multi-Pass Review. The request has no predecessor; predecessor_event_id
  is null. Source references resolve the exact immutable request/result/interruption recovery evidence, without
  embedding document or annotation bodies. Existing revision_run.v1 state remains governed by Storage; these event
  additions do not install a new runner, command or state store. The family adopts CV-590 for its exact closed payload/joins
  and SP-575 for original append custody and passive history. Current writes remain disabled until individual admission.
  This contracts only already specified Deep Plan targeted revision, not PRD/PlanningRun ledger mutation or a new
  cross-workflow event producer.'
gui_related: false
gui_classification_reason: Defines event semantics and persistence, without changing presentation.
depends_on:
- ACD-049
- ACD-050
unblocks: []
acceptance_criteria:
- 'Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «This exact family remains unadmitted until
  individual admission; no sibling inference».'
- Static contract fixtures pass; native execution remains NOT_RUN.
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/assistant-chat-design.md#ACD-049
- Plans/assistant-chat-design.md#ACD-050
preserved_exact_tokens:
- bundle.revision_requested
negative_constraints:
- No event admission, new UI behavior, retention choice, native execution proof or governance seal.
```


Current selected assignment (2026-11-19): bundle.revision_requested@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2229. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
### ACD-572 - Bundle Revision Started Event Semantics

```yaml
plan_unit_id: ACD-572
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '`bundle.revision_started` has current semantic ownership here under ACD-049/050, not retired Chain
  Wizard ownership. The targeted revision runner starts only after the exact requested event has its first successful
  AppendReceipt. predecessor_event_id names that request for the same project/thread/bundle/revision. On resume
  the predecessor is instead the exact interrupted event for this revision. Start is recorded before running the
  revision; requested/effective capabilities remain distinct. Source references resolve the exact immutable request/result/interruption
  recovery evidence, without embedding document or annotation bodies. Existing revision_run.v1 state remains governed
  by Storage; these event additions do not install a new runner, command or state store. The family adopts CV-591
  for its exact closed payload/joins and SP-576 for original append custody and passive history. Current writes
  remain disabled until individual admission. This contracts only already specified Deep Plan targeted revision,
  not PRD/PlanningRun ledger mutation or a new cross-workflow event producer.'
gui_related: false
gui_classification_reason: Defines event semantics and persistence, without changing presentation.
depends_on:
- ACD-049
- ACD-050
unblocks: []
acceptance_criteria:
- 'Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «This exact family remains unadmitted until
  individual admission; no sibling inference».'
- Static contract fixtures pass; native execution remains NOT_RUN.
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/assistant-chat-design.md#ACD-049
- Plans/assistant-chat-design.md#ACD-050
preserved_exact_tokens:
- bundle.revision_started
negative_constraints:
- No event admission, new UI behavior, retention choice, native execution proof or governance seal.
```


Current selected assignment (2026-11-19): bundle.revision_started@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2230. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
### ACD-573 - Bundle Revision Completed Event Semantics

```yaml
plan_unit_id: ACD-573
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '`bundle.revision_completed` has current semantic ownership here under ACD-049/050, not retired
  Chain Wizard ownership. The targeted revision runner reports completion only after the validated output document
  versions and annotation outcomes have committed under FileSafe and the existing revision recovery owner. predecessor_event_id
  names the exact started event. Completion neither starts execution nor runs Multi-Pass Review. Source references
  resolve the exact immutable request/result/interruption recovery evidence, without embedding document or annotation
  bodies. Existing revision_run.v1 state remains governed by Storage; these event additions do not install a new
  runner, command or state store. The family adopts CV-592 for its exact closed payload/joins and SP-577 for original
  append custody and passive history. Current writes remain disabled until individual admission. This contracts
  only already specified Deep Plan targeted revision, not PRD/PlanningRun ledger mutation or a new cross-workflow
  event producer.'
gui_related: false
gui_classification_reason: Defines event semantics and persistence, without changing presentation.
depends_on:
- ACD-049
- ACD-050
unblocks: []
acceptance_criteria:
- 'Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «This exact family remains unadmitted until
  individual admission; no sibling inference».'
- Static contract fixtures pass; native execution remains NOT_RUN.
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/assistant-chat-design.md#ACD-049
- Plans/assistant-chat-design.md#ACD-050
preserved_exact_tokens:
- bundle.revision_completed
negative_constraints:
- No event admission, new UI behavior, retention choice, native execution proof or governance seal.
```


Current selected assignment (2026-11-19): bundle.revision_completed@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2227. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
### ACD-574 - Bundle Revision Interrupted Event Semantics

```yaml
plan_unit_id: ACD-574
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: '`bundle.revision_interrupted` has current semantic ownership here under ACD-049/050, not retired
  Chain Wizard ownership. The targeted revision runner records an actual interruption after start, preserving revision_id,
  safe-point metadata and already validated annotation outcomes under ACD-050. predecessor_event_id names the exact
  started event. This event does not convert interruption into successful completion or silently retry effects.
  Source references resolve the exact immutable request/result/interruption recovery evidence, without embedding
  document or annotation bodies. Existing revision_run.v1 state remains governed by Storage; these event additions
  do not install a new runner, command or state store. The family adopts CV-593 for its exact closed payload/joins
  and SP-578 for original append custody and passive history. Current writes remain disabled until individual admission.
  This contracts only already specified Deep Plan targeted revision, not PRD/PlanningRun ledger mutation or a new
  cross-workflow event producer.'
gui_related: false
gui_classification_reason: Defines event semantics and persistence, without changing presentation.
depends_on:
- ACD-049
- ACD-050
unblocks: []
acceptance_criteria:
- 'Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «This exact family remains unadmitted until
  individual admission; no sibling inference».'
- Static contract fixtures pass; native execution remains NOT_RUN.
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw
implementation_surfaces:
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/assistant-chat-design.md#ACD-049
- Plans/assistant-chat-design.md#ACD-050
preserved_exact_tokens:
- bundle.revision_interrupted
negative_constraints:
- No event admission, new UI behavior, retention choice, native execution proof or governance seal.
```

Current selected assignment (2026-11-19): bundle.revision_interrupted@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2228. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
