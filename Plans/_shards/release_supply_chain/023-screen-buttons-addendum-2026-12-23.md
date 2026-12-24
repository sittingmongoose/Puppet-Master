# Shard 023: Screen buttons addendum (2026-12-23)

Source: `Plans/Release_Supply_Chain.md`

Source lines: L1559-L1614

Source SHA256: `bfa2678ccca107f65662d9b7c3f9a9599391cdc93dea351117e11faf49bd14e1`

---

## Screen buttons addendum (2026-12-23)

### RSC-041 - Versions With Known Problems Are Always Skipped

```yaml
plan_unit_id: RSC-041
unit_type: requirement
status: accepted
owner_doc: Plans/Release_Supply_Chain.md
canonical_text: >-
  A version with a known problem is never offered, downloaded or installed. That holds for Puppet Master itself, for
  the provider CLIs (RSC-010) and for the WSL images that Puppet Master manages (RSC-020). There is no switch for it
  and no button that installs such a version anyway.
  Settings, Updates says it in one sentence: Versions with known problems are always skipped. When a version was
  skipped, the page names it with its reason, for example: 0.8.2 was skipped: it can lose open tabs. The reason is
  the known problem that the update check returns for that version (RSC-014), in plain words. The offered version is the
  newest version without a known problem.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RSC-010, RSC-014, RSC-020]
unblocks: []
acceptance_criteria:
  - "0.8.2 can lose open tabs and 0.8.3 repairs it: Updates offers 0.8.3 and says that 0.8.2 was skipped and why. Wrong: 0.8.2 is offered with a warning, or it is missing without a word."
  - "Only 0.8.2 is newer than the installed version: no update is offered, and the page says that 0.8.2 was skipped and why. Wrong: it says only that everything is up to date."
  - "0.8.2 has no known problem and 0.8.3 can lose open tabs: Updates offers 0.8.2 and says that 0.8.3 was skipped and why. Wrong: no update is offered because the newest one is bad."
  - "0.8.2 and 0.8.3 are both without a known problem: Updates offers 0.8.3. Wrong: 0.8.2 is offered first."
  - "The settings have no row for skipping such versions. Wrong: a switch that can be turned off, or a button that installs 0.8.2 anyway."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: known_bad_version_is_installed
reasoning_tier: standard
context_scope: known_problem_versions
implementation_surfaces:
  - Plans/Release_Supply_Chain.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 15 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: versions with a known problem are always skipped, and the page names the version and the reason.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 16"
  - "Concepts/PMConcept7.html, pm51-updates-skipbad (concept page)"
preserved_exact_tokens:
  - "RSC-041"
  - "Versions with known problems are always skipped."
  - "known-bad"
negative_constraints:
  - "Do not weaken the known-bad check for a person or a setting."
owner_hints:
  - Plans/Release_Supply_Chain.md
```

ContractRef: ContractName:Plans/Release_Supply_Chain.md#RSC-010, ContractName:Plans/Release_Supply_Chain.md#RSC-014, ContractName:Plans/Release_Supply_Chain.md#RSC-020
