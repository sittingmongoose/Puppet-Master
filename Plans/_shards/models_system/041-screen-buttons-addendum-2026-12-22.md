# Shard 041: Screen buttons addendum (2026-12-22)

Source: `Plans/Models_System.md`

Source lines: L10897-L10993

Source SHA256: `25cab78cb65e583869b5da3583480ac9c0192c6f083e081133d1d9b8e509f920`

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
  Local model server is in the list already. It needs an address and no key, so Enter address goes the same way, with
  the kind provider_service, and Save address saves the draft. The form asks which program answers there, Ollama, LM Studio
  or another OpenAI-compatible one, and that choice is the adapter family. It suggests the address the program usually
  has, and Check service says so when another program answers.
  With a key the draft is saved first. Then cmd.credential_source.add takes the key, and
  cmd.integration.connection.update brings its reference and the profile_ref of its account into the draft. Continue on a
  draft opens the form with what is saved and goes on at the first step that is missing. Remove asks once and sends
  cmd.integration.connection.remove. It takes the draft away, and the key when nothing else uses it.
  Edit address on a saved service sends
  cmd.integration.connection.update with expected_connection_generation, the state that the person saw. The rule for
  https and the local network counts for the new address too, before anything is sent to it. The new address is
  tried first and is written only when the chosen program answers there. Until then, and when it does not answer, the
  service goes on with the old one, and the form keeps what was typed. Every other listed service is set up with its key or its
  sign-in and needs no such draft.
  An AI service belongs to the whole app. It is added in the same way when no project is open, with project_id null. A
  service without a key is turned on without a profile_ref.
  Not yet: the draft record does not take the kind provider_service, and neither it nor the request nor the result takes a
  missing project or a missing profile (SIR-077).
  SP-3208 is the step that changes
  it. Until it is done, Add a service and Enter address are greyed out with handler_unavailable and say: Not available yet. No form
  opens, and no draft and no key is saved.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SIR-035, SIR-077, SSYS-015]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Add a service, and Enter address at Local model server, are greyed out and say Not available yet, and no draft and no key exist. A listed service with a key or a sign-in is set up as before. Wrong: the form opens and what was typed is lost, or a draft with the kind forge is saved."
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
