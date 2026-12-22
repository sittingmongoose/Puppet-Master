# Shard 019: Screen buttons addendum (2026-12-22)

Source: `Plans/Skills_System.md`

Source lines: L3003-L3128

Source SHA256: `bcc42e0d050ea68dc5a2dd57f36458d1939dbcb14d3e17d2b868896a406b5970`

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

### SS-061 - Add A Skill From A GitHub Address

```yaml
plan_unit_id: SS-061
unit_type: requirement
status: draft
owner_doc: Plans/Skills_System.md
canonical_text: >-
  source: concept page, Add a skill, From GitHub. open for Jared: confirm.
  The concept page lets the person paste a GitHub address and add the skill that is there. Section 9 keeps an
  address of a repository out of version 1. Both cannot hold, so the answer is his. This unit stays out of
  build work until he answers.
  Recommendation: yes, with the same review as every other source. cmd.skill.add then takes one more
  source_kind, github_address. It reads one commit, shows that commit in the review, and adds exactly that
  commit after Add skill.
  The other answer takes From GitHub off the page. Skills from GitHub then come through the catalog only.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SS-028, SS-060]
unblocks: []
acceptance_criteria:
  - "The unit has status draft and cmd.skill.add has no github_address. Wrong: the address is cloned because the page shows the choice."
  - "With a yes, the repository moves on between review and Add skill: the reviewed commit is added. Wrong: the newer one is added unseen."
  - "With a yes, offline: From GitHub is greyed out with that reason. Wrong: an empty review."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: unreviewed_remote_skill_is_added
reasoning_tier: standard
context_scope: skill_add_github
implementation_surfaces:
  - Plans/Skills_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 6"
  - "Concepts/PMConcept7.html, pm51-skills-source github (concept page)"
preserved_exact_tokens:
  - "SS-061"
  - "From GitHub"
  - "github_address"
  - "open for Jared: confirm"
negative_constraints:
  - "Do not build this before Jared's answer."
owner_hints:
  - Plans/Skills_System.md
```

ContractRef: ContractName:Plans/Skills_System.md#SS-028, ContractName:Plans/Skills_System.md#SS-060
