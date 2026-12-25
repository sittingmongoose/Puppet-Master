# Shard 030: ConnectionDraft Candidate Closure Addendum - 2026-09-02

Source: `Plans/Shared_Integration_Runtime.md`

Source lines: L1944-L2023

Source SHA256: `a6d2aa7d5bc4051d2eb6f09abf6926fba07577bc95f80df90d503e33bc1c681f`

---

## ConnectionDraft Candidate Closure Addendum - 2026-09-02

`IntegrationConnectionRegistry` remains the canonical persistence and lifecycle owner. Packet action candidates ACT-148 through ACT-153 are compatibility inputs, not a second command namespace:

| Packet action | Candidate spelling | Canonical disposition | Sole future target |
|---|---|---|---|
| ACT-148 | `cmd.connection.draft.create` | normalize before gates to `cmd.integration.connection.add`; add persists an inactive `ConnectionDraft` | `handlers::integration_connection::add` |
| ACT-149 | `cmd.connection.activate` | normalize before gates to `cmd.integration.connection.activate` | `handlers::integration_connection::activate` |
| ACT-150 | `cmd.connection.update` | normalize before gates to `cmd.integration.connection.update` | `handlers::integration_connection::update` |
| ACT-151 | `cmd.connection.test` | normalize before gates to `cmd.integration.connection.test` | `handlers::integration_connection::test` |
| ACT-152 | `cmd.connection.remove` | normalize before gates to `cmd.integration.connection.remove` | `handlers::integration_connection::remove` |
| ACT-153 | `cmd.connection.open_details` | normalize before gates to the existing persisted-connection command `cmd.integration.connection.open_details` | `handlers::integration_connection::open_details` |

The source spellings are unregistered, receive no peer handler, availability identity, persistence identity, or EventRecord, and normalize before schema, capability/currentness, permission, policy, and dispatch gates. Only the canonical target has a sole future handler. Every target remains `handler_unavailable` until source-hashed executable dispatcher and handler proof exists. Requests bind the shared non-secret `CommandContext` by `command_context_ref`; results settle the initiating return context and record only typed receipt/projection evidence; errors carry a closed reason code, safe message, effect state, retry truth, and typed `recovery_action_ref`. The family keeps `expected_event_types=[]`.

First-time Forge, repository-automation, or Backup setup does not require a preexisting authenticated connection. `cmd.integration.connection.add` accepts `connection_kind=forge|automation|backup`, and for an AI service and a container registry `provider_service` and `other_registered` (SIR-077), a validated provider/instance identity, a typed non-secret configuration ref, and nullable profile/credential refs. It atomically persists a non-active `ConnectionDraft` before protected authentication begins and may return only an opaque `auth_continuation_ref`; auth codes, tokens, credential bytes, protected browser content, and raw provider errors never enter the record, command, receipt, projection, logs, capture, agents, or adapters. Cancellation or restart reconciles the persisted draft and removes only uncommitted draft attachments after safe cleanup; it preserves user-owned profiles and provider data. A draft of kind `provider_service` or `other_registered` is not such an uncommitted rest: a restart ends none of them, and each keeps its state and stays in the list as Not set up until the person goes on with it or removes it (SIR-077).

Activation is a separate expected-generation mutation. It fails closed unless the exact draft, provider, topology, authenticated profile (for a `provider_service` without a key there is none, and nothing has to be authenticated, SIR-077), permission snapshot, minimum non-destructive capability requirement, verification evidence, and required lease are current. Success atomically advances the registry generation and returns a non-secret active connection ref, capability snapshot, receipt, ObservableWork correlation, and exact return settlement. Test is a bounded read/projection with currentness and probe evidence and no write probe. Remove never deletes Backup or provider data by implication. FileSafe applies only if a provider-owned plan separately declares a filesystem mutation; these registry commands do not acquire ambient filesystem authority.

The non-packet draft-only spelling `cmd.connection.draft.open_details` is rejected as a domain command and is represented as `ui.integration.connection.draft.open_details`, a typed owner-local navigation action over the current non-secret draft projection. It has no command registration, semantic handler, persistence write, capability grant, ObservableWork mutation, or domain event; it returns a `navigation_receipt_ref` and restores the exact initiating focus/route. ACT-153 remains distinct because it names details for an already persisted connection and therefore continues to normalize to the existing bounded registry command.

Reverse consumers are exactly Settings integration/destination rows, Product Onboarding owner setup, Doctor deep links/remediation, connection managers, and palette/API where the canonical command is exposed. Repository automation remains a separate `AutomationBinding` consumer; Forge and Backup owners retain their provider, repository, scheduler, encryption, and data semantics. Static Plans, schemas, fixtures, catalog rows, and wiring targets prove no provider call, protected-auth execution, capability result, persistence implementation, native UI, dispatch, or runtime success.

### SIR-035 - ConnectionDraft Lifecycle And ACT-148..153 Reconciliation

```yaml
plan_unit_id: SIR-035
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  IntegrationConnectionRegistry owns one persisted inactive ConnectionDraft lifecycle. ACT-148..153 normalize to the six canonical cmd.integration.connection add/activate/update/test/remove/open_details commands before every gate, source spellings gain no peer route, first-time setup may continue through an opaque protected-auth reference, activation requires current authenticated-profile (except for a provider_service without a key, which has none, SIR-077), capability, verification, permission, and generation proof, and draft-only details remain typed owner-local navigation.
gui_related: true
gui_classification_reason: Settings integration/destination rows, Product Onboarding, Doctor deep links, connection managers, and palette/API expose the draft lifecycle, disabled reasons, progress, and exact return behavior.
depends_on: [SIR-019, SIR-029, SIR-032, SIR-034]
unblocks: []
acceptance_criteria:
  - ACT-148 through ACT-153 each have exactly one machine-validated resolution to an existing canonical command except the newly admitted canonical activation command; no source spelling is registered or receives a peer handler.
  - Draft creation persists an inactive IntegrationConnectionRegistry record before protected authentication and supports a first-time opaque auth continuation without requiring a preexisting profile.
  - Activation requires expected generation, exact identity/topology, current permission, authenticated profile (none for a provider_service without a key, SIR-077), minimum capability requirement, non-destructive verification evidence, and any required lease before atomic registry activation.
  - Update, test, remove, and persisted-connection details retain their exact current owner contracts; test is a bounded no-write read, and remove never implies provider or Backup data deletion.
  - cmd.connection.draft.open_details is not registered; ui.integration.connection.draft.open_details is presentation-only, currentness- and permission-bound, non-persistent, event-silent navigation with deterministic focus/route return.
  - The six canonical commands have one sole future integration_connection handler each, remain handler_unavailable, use receipt/projection-only effects with "expected_event_types=[]", and claim no runtime evidence.
validation_surfaces: [Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json, python3 scripts/pm-new-contracts-verify.py, python3 scripts/pm-plans-verify.py validate-wiring-matrix]
risk_class: duplicate_connection_registry_or_premature_activation
reasoning_tier: high
context_scope: connection_draft_candidate_and_canonical_lifecycle
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json, future IntegrationConnectionRegistry and SharedConnectionProfileSupervisor]
node_compile_hint: {mode: static_connection_draft_contract_and_binding_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/14_COMMAND_CONTRACTS.md:192-197"
  - "source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/machine/command_census.json:8624-8978"
  - "source_ref:packet:2026-09-01:SAUTH-005"
  - "source_ref:packet:2026-09-01:CLOUD-002"
preserved_exact_tokens: [ConnectionDraft, IntegrationConnectionRegistry, ACT-148, ACT-149, ACT-150, ACT-151, ACT-152, ACT-153, cmd.connection.draft.create, cmd.connection.activate, cmd.connection.update, cmd.connection.test, cmd.connection.remove, cmd.connection.open_details, cmd.connection.draft.open_details, ui.integration.connection.draft.open_details, handler_unavailable, "expected_event_types=[]"]
negative_constraints:
  - Do not create a second connection registry, provider namespace, auth broker, capability owner, persistence identity, peer handler, or EventRecord family.
  - Do not activate from request acceptance, stale cache, missing auth/profile proof, a destructive test, or static schema/catalog/wiring evidence.
  - Do not expose auth codes, tokens, credentials, protected browser content, raw provider errors, or unrelated provider/Backup data.
  - Do not claim native dispatch, handler execution, persistence, provider effects, protected-auth completion, capability verification, GUI execution, or runtime readiness.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Multi-Account.md, Plans/Forge_Integrations.md, Plans/Backup_Restore_System.md]
owner_boundary_notes:
  - The former Repository_Automation.md hint named no existing owner document.
```

The ConnectionDraft state machine (added 2026-11-29). The closed state set is `ConnectionDraftRecord.draft_state`, inactive, authentication_pending, verification_pending, activation_ready, activated and cancelled, and the rules above with the record's own field requirements in `Plans/shared_integration_runtime.schema.json` state these transitions, and no other apart from the open question below:

| From | To | Trigger | What the schema requires in that state |
| --- | --- | --- | --- |
| no record (creation) | inactive, or authentication_pending | `cmd.integration.connection.add` persists the non-active draft, before protected authentication begins or with the opaque continuation it returns; `first_time_backup_connection_draft_persists_auth_continuation` in `Plans/shared_integration_runtime_fixtures.json` is the second case, at `connection_generation` 1 | the typed non-secret configuration and `capability_requirement_ref`; `profile_ref` and `credential_ref` carried as supplied or null, exactly as the addendum above allows them to be nullable; `capability_snapshot_ref`, `verification_evidence_ref` and `active_connection_ref` nullable, as `ConnectionDraftRecord` keeps them in both states (null in the first-time fixture, not required null); `auth_continuation_ref` non-null when the state is authentication_pending, which is the schema's only requirement on it before activated |
| inactive | authentication_pending | protected authentication begins for that draft | a non-null `auth_continuation_ref`; no code, token, credential byte or raw provider error enters the record |
| inactive | verification_pending | `cmd.integration.connection.test` on a draft of kind `provider_service` whose key is saved or that needs none (SIR-077): there is no sign-in to wait for | `auth_continuation_ref` null; `profile_ref` and `credential_ref` null for a service without a key |
| authentication_pending | verification_pending | authentication settles for that draft | nothing further: `verification_pending` adds no field requirement of its own, so `auth_continuation_ref` may stay set and `profile_ref`, `credential_ref`, `capability_snapshot_ref` and `verification_evidence_ref` stay nullable |
| verification_pending | activation_ready | the bounded non-destructive verification evidence is recorded | non-null `profile_ref`, `capability_snapshot_ref` and `verification_evidence_ref`, which the schema requires from activation_ready onward; only for a `provider_service` without a key `profile_ref` stays null (SIR-077, after SP-3208); no write probe |
| activation_ready | activated | `cmd.integration.connection.activate` commits under the expected generation with the current profile, capability requirement, verification, permission and lease proof | non-null `active_connection_ref`, `auth_continuation_ref` null, one registry generation advance |
| inactive, authentication_pending, verification_pending, activation_ready | cancelled | cancellation, or restart reconciliation of an uncommitted draft; never a restart for the kinds `provider_service` and `other_registered`, which wait for the person (SIR-077) | nothing beyond the schema's own field requirements; uncommitted draft attachments removed after safe cleanup, user-owned profiles and provider data preserved |

Activated hands over to the persisted connection record.

Open question for this owner, stated nowhere above: which surface carries the draft from authentication_pending through verification_pending to activation_ready (the protected-auth continuation's own settlement, `cmd.integration.connection.update`, or `cmd.integration.connection.test`), whether a failed verification returns it to authentication_pending, whether a cancelled draft reopens, and whether an inactive draft that already carries a supplied `profile_ref` and `credential_ref` may move straight to `verification_pending` on current owner proof without starting protected authentication again, which the Forge `already_connected` path of `Plans/Forge_Integrations.md#FGI-011` proposes by selecting and verifying the current account rather than a second sign-in. This repair states no transition for those pairs, and capability verification and the activation gates stay as written.
