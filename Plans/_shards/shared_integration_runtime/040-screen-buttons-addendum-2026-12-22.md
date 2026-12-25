# Shard 040: Screen buttons addendum (2026-12-22)

Source: `Plans/Shared_Integration_Runtime.md`

Source lines: L3618-L3684

Source SHA256: `a6d2aa7d5bc4051d2eb6f09abf6926fba07577bc95f80df90d503e33bc1c681f`

---

## Screen buttons addendum (2026-12-22)

### SIR-077 - Connection Drafts For AI Services And Registries

```yaml
plan_unit_id: SIR-077
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  cmd.integration.connection.add accepts connection_kind provider_service and other_registered for a first
  set-up, as its request schema already does. provider_service is an AI service that is reached at an address the person
  enters: one of the person's own, or the listed Local model server (MS-221).
  other_registered is a container registry (CRAU-141).
  The draft that is saved carries the same kind as the request. The kind never changes afterwards.
  ConnectionDraftRecord in Plans/shared_integration_runtime.schema.json still lists only forge, automation and
  backup. Its connection_kind must take the same values as IntegrationConnectionCommandRequest.
  Both kinds belong to the whole app and are set up without an open project too. So project_id may be null for them in
  the draft, in IntegrationConnectionCommandRequest and in IntegrationConnectionCommandResult. A service without a key has
  no profile. So for provider_service profile_ref may be null in the draft, also when it is activation_ready or activated,
  and in the mutation of cmd.integration.connection.activate. For every other kind both stay required. The result carries the
  connection_kind of its request, so that a reader can tell. That file's
  hash stands in other contracts, so the change has a step of its own, SP-3208.
  A restart ends no draft of these two kinds (SIR-035).
  Until SP-3208 is done cmd.integration.connection.add with one of these kinds answers handler_unavailable before anything is
  saved, and so does every request that has no project or no profile. A connection that is there already is tested, changed
  and removed as before, a registry among them.
gui_related: false
gui_classification_reason: Fixes a data rule that a visible button relies on.
split_recommended: false
depends_on: [SIR-035]
unblocks: []
acceptance_criteria:
  - "After SP-3208 is done, a request with provider_service saves a draft with provider_service. Wrong: the draft says forge to pass the old list."
  - "Before SP-3208 is done, a registry that is there already is tested and gets a new address as before. Wrong: handler_unavailable for every request with its kind."
  - "Before SP-3208 is done, the same request answers handler_unavailable and no draft exists, and a request with forge saves its draft as before. Wrong: a draft without a kind, or a refused forge."
  - "The kinds of the draft and of the request are compared and are the same list. Wrong: the request takes a kind that the draft refuses."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: request_and_draft_disagree_on_kinds
reasoning_tier: standard
context_scope: connection_draft_kinds
implementation_surfaces:
  - Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 10 and 23"
preserved_exact_tokens:
  - "SIR-077"
  - "connection_kind"
  - "provider_service"
  - "other_registered"
  - "ConnectionDraftRecord"
  - "handler_unavailable"
  - "SP-3208"
negative_constraints:
  - "Do not map a kind to another one to pass validation."
owner_hints:
  - Plans/Shared_Integration_Runtime.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-035, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/storage-plan.md#SP-3208
