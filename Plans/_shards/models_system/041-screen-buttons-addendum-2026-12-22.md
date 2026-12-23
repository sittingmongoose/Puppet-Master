# Shard 041: Screen buttons addendum (2026-12-22)

Source: `Plans/Models_System.md`

Source lines: L10884-L10962

Source SHA256: `8177e9f5a99eef162e8bfbace968cb21ea0e03e85752976faa2f25ae8fed2a3f`

---

## Screen buttons addendum (2026-12-22)

### MS-221 - Add An AI Service Of Your Own

```yaml
plan_unit_id: MS-221
unit_type: integration_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Add a service on Settings, Providers & Accounts adds an AI service that Puppet Master does not list. The
  form asks for a name, for its kind, which is one of the adapter families of this document such as
  OpenAI-compatible, for its address and for its key.
  Continue sends cmd.integration.connection.add with connection_kind provider_service. It saves an inactive
  draft with the name, the kind and the address. The key goes to cmd.credential_source.add and only its
  reference reaches the draft.
  Check service sends cmd.integration.connection.test, which asks the service for its list of models. With a
  good answer cmd.integration.connection.activate turns the service on, and it then stands in the list like
  the others.
  Its models show what the service said about them. An ability it did not state is shown as unknown.
  A draft that is not finished stays in the list as Not set up, with Continue and Remove. It is never offered
  for a chat.
  An address that is not https is refused unless it is on this computer or the local network. An address and
  account that already exist are refused, and the answer names the service.
  Offline, the draft is saved and Check service says that the service was not reached. The key is kept as a
  reference and is not asked for again.
  Without permission to change services the button is greyed out with that reason.
  Not yet: the draft record does not take the kind provider_service (SIR-077). SP-3208 is the step that changes
  it. Until it is done, Add a service is greyed out with handler_unavailable and says: Not available yet. No form
  opens, and no draft and no key is saved.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SIR-035, SIR-077, SSYS-015]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Add a service is greyed out and says Not available yet, and no draft and no key exist. A service that Puppet Master lists is set up as before. Wrong: the form opens and what was typed is lost, or a draft with the kind forge is saved."
  - "After SP-3208 is done: a service with a good address and key goes draft, check, on. Its models are in the picker after the check. Wrong: they are there before it."
  - "The service names a model without a word on pictures: the picker says unknown. Wrong: it says that the model reads pictures."
  - "The key is wrong: the service stays Not set up and says that the key was refused. Wrong: the service was not reached."
  - "http://models.example.test is refused with the reason, and http://localhost:11434 is accepted. Wrong: both are accepted, or both are refused."
  - "Offline: the draft is there after a restart and the key is not asked for again. Wrong: the typed form is gone."
  - "The same address and account again: refused, with the name of the service that has them. Wrong: two services with one key."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: service_used_before_it_is_checked
reasoning_tier: high
context_scope: own_ai_service
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 10"
  - "Concepts/PMConcept7.html, pm51-providers-add (concept page)"
preserved_exact_tokens:
  - "MS-221"
  - "cmd.integration.connection.add"
  - "connection_kind"
  - "provider_service"
  - "cmd.credential_source.add"
  - "cmd.integration.connection.test"
  - "cmd.integration.connection.activate"
  - "handler_unavailable"
  - "SP-3208"
negative_constraints:
  - "Do not revive cmd.provider.connection.add."
  - "Do not keep a key in the draft."
owner_hints:
  - Plans/Models_System.md
  - Plans/Shared_Integration_Runtime.md
  - Plans/Multi-Account.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-077, ContractName:Plans/Shared_Integration_Runtime.md#SIR-035, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-252
