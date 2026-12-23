# Shard 023: Screen buttons addendum (2026-12-22)

Source: `Plans/Release_Supply_Chain.md`

Source lines: L1556-L1608

Source SHA256: `0ac676617a0b5f70c33e16f2abd6b289138933b83e73e6a7b76a41df4347b46d`

---

## Screen buttons addendum (2026-12-22)

### RSC-041 - No Switch For Versions With Known Problems

```yaml
plan_unit_id: RSC-041
unit_type: requirement
status: draft
owner_doc: Plans/Release_Supply_Chain.md
canonical_text: >-
  source: concept page, pm51-updates-skipbad. open for Jared: confirm.
  The concept page shows a switch Skip versions with known problems on Settings, Updates. The plan always
  keeps such versions back (RSC-010, RSC-020), so a switch that can be turned off contradicts it.
  Recommendation: the page has no switch and shows the sentence: Versions with known problems are always
  skipped. When one is skipped, it names the version and the reason.
  The other answer keeps the switch and lets a person install a version with a known problem. It would need a
  change of RSC-010 and RSC-020 first.
  This unit stays out of build work until he answers. RSC-010 and RSC-020 hold meanwhile.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RSC-010, RSC-020]
unblocks: []
acceptance_criteria:
  - "The unit has status draft and no settings row for the switch exists. Wrong: a row is added to the settings list because the page shows a switch."
  - "Before the answer a version with a known problem is still not offered. Wrong: it is offered with a warning."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: known_bad_version_is_installed
reasoning_tier: standard
context_scope: known_problem_switch
implementation_surfaces:
  - Plans/Release_Supply_Chain.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 16"
  - "Concepts/PMConcept7.html, pm51-updates-skipbad (concept page)"
preserved_exact_tokens:
  - "RSC-041"
  - "Skip versions with known problems"
  - "open for Jared: confirm"
negative_constraints:
  - "Do not weaken the quarantine to make the switch true."
owner_hints:
  - Plans/Release_Supply_Chain.md
```

ContractRef: ContractName:Plans/Release_Supply_Chain.md#RSC-010, ContractName:Plans/Release_Supply_Chain.md#RSC-020
