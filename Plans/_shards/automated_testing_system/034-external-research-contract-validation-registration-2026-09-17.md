# Shard 034: External Research Contract Validation Registration (2026-09-17)

Source: `Plans/Automated_Testing_System.md`

Source lines: L5092-L5188

Source SHA256: `a1d16054ecc4311d547b9111c13a92c1475e7dafe9aab05cd4b42e48f1ad067d`

---

## External Research Contract Validation Registration (2026-09-17)

### ATS-054 - External Research Static Contract Family Registration

```yaml
plan_unit_id: ATS-054
unit_type: validation_criterion
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Plans/external_research_contracts.schema.json and Plans/external_research_contract_fixtures.json
  retain the External Research static contract family for Plans/External_Research.md: six closed
  record shapes (research job record, classified finding record, decision packet, decision card,
  whose historical 1.0.0 edition stays readable beside 2.0.0, budget receipt and run manifest), 12 positive fixtures proving schema shape and the encoded
  invariants, and 30 negative fixtures each mutating one named positive so that it fails for
  exactly one named constraint, with one further positive and one further negative added under
  question q-005 for the declared other-arm input class, and five further positives and fifteen
  further negatives added under DL-2624 for the typed decision card of
  Plans/Planning_Wizard.md#PWIZ-133, one positive among them keeping a historical 1.0.0 card
  readable, so the pair ships 18 positives and 46 negatives on the same rule. The negatives prove that a decision record cannot be admitted as a research input, that
  the frozen plans snapshot cannot enter before reconciliation, that a
  designed stop cannot be claimed after a time cut, that an adapter label is not an admissible
  source for the limit that bound a job, that a correction cannot be routed to a user decision and
  a capability cannot land under the repair authorization, that a credit cannot exist without a
  cited passage or a named job, that a candidate cannot declare itself inside the union or omit
  its rejection check, that a packet cannot be presented all at once or use colored border bars,
  that the four DL-036 response types on a typed decision card cannot be extended or reordered,
  that an answered card cannot omit its recorded time, that an averaged allowance cannot precede
  two reconciled jobs, that an
  unreconciled job cannot drop its unresolved charge, that captured usage cannot be presented as a
  billed amount, and that a run manifest cannot declare a runtime version, hash a tree with live
  telemetry, record a freeze after the jobs it governed, or publish a malformed freeze timestamp.
  For the typed decision card they also prove that a card cannot offer fewer than two options or
  have zero or two options that keep the plan; that its suggested answer is one of its options,
  is single and never comes without its reason; that its evidence cannot be empty or name no
  source; that an option answer maps to approve for an option that changes the plan and to deny
  for the option that keeps it, with one option chosen; that None of these, something else records
  deny_with_changes only with the owner's exact text; that an accept_all answer must choose the
  card's own suggested option, so a card with no suggestion cannot be answered through it; that no
  route other than an action on the card or Accept all suggested answers records an answer, so
  silence answers nothing; that a card that was not asked carries no disposition, so not asked
  stays apart from pending; and that a new card cannot record an Ask as its disposition, while a
  historical 1.0.0 card that did stays readable. Ask a question re-presenting the card with its answer, Accept all
  suggested answers answering only the eligible cards the overview listed, each at its listed
  version, and silence answering nothing at run time are PWIZ-133 behaviours this static family
  cannot execute, and they stay NOT_RUN. Whether Accept all suggested answers may answer a hard
  card is PWIZ-133's rule, which the schema does not encode: its check is parameterised by that
  rule, with one case expecting a hard card left as it is and one expecting it answered with its
  suggested option, and neither outcome is asserted here.
  The pair is registered in the closed CONTRACT_PAIRS manifest of scripts/pm-new-contracts-verify.py,
  which owns and reports that manifest's authored cardinality, and runs as the named subcheck
  validate-new-contracts in pm-plans-verify.py run-gates and audit-governance. Retaining or
  validating a fixture never means executing it: this is static schema and fixture evidence only,
  and native handler, provider, recovery, security, visual and performance proof remains NOT_RUN.
gui_related: true
gui_classification_reason: The retained records include the decision packet and typed decision card content that appears in the Planning Wizard's decision cards panel and the Assistant Chat artifact, which is a GUI obligation even though the card is owned by PWIZ-133 and the artifact by assistant-chat-design.
split_recommended: false
depends_on: [ATS-046, DL-2624, PWIZ-133]
unblocks: []
acceptance_criteria:
  - Every positive fixture validates against its named definition; every negative fixture is rejected.
  - Each negative fixture names the single constraint it must fail and the product rule behind it.
  - The authored CONTRACT_PAIRS cardinality matches EXPECTED_CONTRACT_PAIR_COUNT with the pair present exactly once.
  - No fixture success object is reported as handler, runtime, provider or readiness evidence.
  - The typed decision card positives cover a pending card, an option answer, a keep-the-plan answer, a deny_with_changes answer with the owner's exact text, an accept_all answer and a card that was not asked, a historical 1.0.0 card that recorded an Ask stays readable while a new card that records one is rejected, and each typed card negative fails for exactly one named constraint.
  - Ask a question re-presenting the card, Accept all suggested answers answering only eligible listed cards at their listed version, and silence answering nothing at run time are reported NOT_RUN, never as passed by this static family.
  - The hard-card case of Accept all suggested answers is checked as parameterised by PWIZ-133's rule, covering both outcomes and asserting neither.
validation_surfaces:
  - Plans/external_research_contracts.schema.json
  - Plans/external_research_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-plans-verify.py validate-new-contracts
  - python3 scripts/pm-plans-verify.py run-gates
  - Future typed decision card runtime acceptance under PWIZ-133 for Ask a question, Accept all suggested answers at the listed version, silence and hard cards; NOT_RUN
risk_class: static_fixture_or_false_execution_claim
reasoning_tier: high
context_scope: external_research_static_contracts
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/external_research_contracts.schema.json, Plans/external_research_contract_fixtures.json, scripts/pm-new-contracts-verify.py]
node_compile_hint: {mode: static_contract_fixture_gate_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/External_Research.md:ERS-001
  - Plans/Planning_Wizard.md:PWIZ-133
  - Plans/Decision_Log.md:DL-2624
  - reports/jujutsu-research-2026-09-11/continuation4/adjudication/README.md
  - reports/jujutsu-research-2026-09-11/continuation3/gate/cost-policy.json
preserved_exact_tokens: ["validate-new-contracts", "CONTRACT_PAIRS", "NOT_RUN", "30 negative fixtures", "static schema and fixture evidence only"]
negative_constraints:
  - Do not infer runtime, provider, recovery, security, visual or performance results from fixture validation.
  - Do not add schemas or fixture pairs to the gate through an ambient glob.
  - Do not convert static validation into execution evidence or a readiness unlock.
  - Do not restore a literal CONTRACT_PAIRS cardinality to this gate registration; that denominator belongs to scripts/pm-new-contracts-verify.py.
  - Do not change any behaviour of the contracts verifier beyond registering this pair.
  - Do not assert in a fixture or a check whether Accept all suggested answers may answer a hard card; that is PWIZ-133's rule.
owner_hints: [Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/External_Research.md
