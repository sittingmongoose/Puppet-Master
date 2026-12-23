# Shard 019: Screen buttons addendum (2026-12-22)

Source: `Plans/Skills_System.md`

Source lines: L3003-L3078

Source SHA256: `df538f0a0f34d14237bf0c37d0bce48485cacfe6d09c5358df1a74db3580bc27`

---

## Screen buttons addendum (2026-12-22)

### SS-060 - Add A Skill

```yaml
plan_unit_id: SS-060
unit_type: command_contract
status: accepted
owner_doc: Plans/Skills_System.md
canonical_text: >-
  Add skill on Settings, Skills adds one or more skills. The person writes one in the form, or takes it from a
  folder, a single SKILL.md, a zip or tar.gz file, or an entry of the catalog. It uses cmd.skill.add.
  The first request has no review_ref. The Skills owner reads and checks the source under SS-035, keeps it
  aside, adds nothing, and returns needs_review with a review_ref and, for each skill, its name, its
  description, its source, its tools and what is wrong with it.
  The UICommandResponse of that request is no_op, and its owner_result_ref names the review: result needs_review,
  review_ref, and skills[] with name, description, source_ref, tools[] and problems[]. An empty problems[] means that
  nothing is wrong. The answer to the second request is succeeded with result added and added_skill_names[].
  The person reads that list, picks the skills, says where they are available and whether they are on, and
  presses Add skill. The second request carries review_ref and the picked skill names. Only then are the
  skills written.
  The switch for on or off starts as extensions.skills.auto-enable-new says. Adding a skill never starts it,
  trusts it or signs anything in.
  A skill with a name that is taken needs one answer: Replace, Keep both or Cancel. The same content again
  changes nothing and says: You already have this skill.
  A source that changed after the review is refused and is read again. A refused archive names the reason and
  leaves nothing behind.
  Offline greys out the catalog only. The form, a folder and a file still work. No writable place for skills
  greys Add skill out with that reason.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SS-028, SS-035, SS-039]
unblocks: []
acceptance_criteria:
  - "A folder with two skills: the list shows both, the person picks one, and one is written. Wrong: both are written after the first request."
  - "A folder with one good skill and one without a description: the review has two entries in skills[], one with an empty problems[] and one that names the missing description, and the good one can be added. Wrong: one text for the whole folder, or the answer says succeeded before anything was added."
  - "The person closes the review: no skill was added. Wrong: a skill stands in the list as off."
  - "The file is changed between review and Add: the request is refused and the new content is shown. Wrong: the changed content is written under the old review."
  - "A skill docs-writer exists and another docs-writer comes: the three answers are asked. Wrong: the old one is replaced without a question."
  - "extensions.skills.auto-enable-new is off and the person leaves the switch alone: the new skill arrives off. Wrong: it is on because the person had just reviewed it."
  - "A skill written in the form without a word on when to use it is refused, and the text stays. Wrong: a skill that no chat ever uses."
  - "An archive with a path that leads outside is refused, and the skill folder is as before. Wrong: the harmless half of the archive is written."
  - "Offline: From the catalog is greyed out with the reason and From a folder works. Wrong: the whole button is greyed out."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: unreviewed_skill_is_added
reasoning_tier: high
context_scope: skill_add
implementation_surfaces:
  - Plans/Skills_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 6"
  - "Concepts/PMConcept7.html, pm51-skills-add (concept page)"
preserved_exact_tokens:
  - "SS-060"
  - "cmd.skill.add"
  - "review_ref"
  - "needs_review"
  - "Replace"
  - "Keep both"
  - "Cancel"
  - "extensions.skills.auto-enable-new"
negative_constraints:
  - "Do not write a skill before the review."
owner_hints:
  - Plans/Skills_System.md
```

ContractRef: ContractName:Plans/Skills_System.md#SS-028, ContractName:Plans/Skills_System.md#SS-035, ContractName:Plans/Skills_System.md#SS-039, ContractName:Plans/UI_Command_Catalog.md#UCC-252
