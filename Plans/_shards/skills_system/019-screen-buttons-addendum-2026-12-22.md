# Shard 019: Screen buttons addendum (2026-12-22)

Source: `Plans/Skills_System.md`

Source lines: L3006-L3153

Source SHA256: `e3f9cab65eb0b67a3911fa18947d2c8168db13125a2362130fb524ed5da53fdb`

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
  folder, a single SKILL.md, a zip or tar.gz file, an entry of the catalog, or a GitHub address (SS-061). It uses
  cmd.skill.add.
  The form writes one SKILL.md. Its Name and When to use it become name and description, and What to do becomes the text
  below them. It needs, the tools without which it cannot work, becomes required_tool_refs. It may becomes asks_for, the most
  that this skill may ask for (section 2.2). The review shows both, for a skill from elsewhere too. asks_for grants nothing: a
  call beyond it is refused, and one within it is still answered by Permissions.
  The first request has no review_ref. The Skills owner reads and checks the source under SS-035, keeps it
  aside, adds nothing, and returns needs_review with a review_ref and, for each skill, its name, its
  description, its source, its tools and what is wrong with it.
  The UICommandResponse of that request is no_op, and its owner_result_ref names the review: result needs_review,
  review_ref, and skills[] with name, description, source_ref, tools[] and problems[]. An empty problems[] means that
  nothing is wrong. The answer to the second request is succeeded with result added and added_skill_names[].
  The person reads that list, picks the skills, says where they are available and whether they are on, and
  presses Add skill. The second request carries review_ref and the picked skill names. Only then are the
  skills written.
  The switch for on or off starts as extensions.skills.auto-enable-new says. With Replace, a request that leaves enabled
  out keeps the switch of the skill that is replaced (SS-062). Adding a skill never starts it,
  trusts it or signs anything in.
  A skill with a name that is taken needs one answer: Replace, Keep both or Cancel. The same content again
  changes nothing and says: You already have this skill.
  A source that changed after the review is refused and is read again. For a GitHub address the source is the one
  commit that was reviewed, which cannot change. A refused archive names the reason and
  leaves nothing behind.
  Offline greys out the catalog and GitHub only. The form, a folder and a file still work. No writable place for skills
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
  - "A skill is written with It may: Only read project files. Its SKILL.md says asks_for: read_project_files, and a call of it that writes a file is refused, also in YOLO. Wrong: the choice is shown in the form and stands nowhere afterwards."
  - "A skill written in the form without a word on when to use it is refused, and the text stays. Wrong: a skill that no chat ever uses."
  - "An archive with a path that leads outside is refused, and the skill folder is as before. Wrong: the harmless half of the archive is written."
  - "Offline: From the catalog and From GitHub are greyed out with the reason and From a folder works. Wrong: the whole button is greyed out."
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
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 16 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a GitHub address is one of the places a skill can come from.'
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
unit_type: command_contract
status: accepted
owner_doc: Plans/Skills_System.md
canonical_text: >-
  Add skill has the choice From GitHub. The person pastes the address of a repository on GitHub, or of a folder,
  branch or tag in it. It uses cmd.skill.add with source_kind github_address
  and the address as source_ref.
  The first request finds out which commit the address means, reads that one commit, keeps it aside and adds
  nothing. The review is the one of SS-060, with the same checks and the same limits as an archive (section 6.2). It
  also shows the repository and the commit. Nobody checked such a skill before, and the review says so.
  The second request adds exactly the commit that was reviewed, from the copy kept aside. When the repository has
  moved on in between, nothing newer comes in. Nothing in the repository is run during the review or while adding.
  The skill then says Installed from GitHub, with the address and the commit. It does not update itself: a newer
  commit is added by the same way, with a new review, and meets the question Replace, Keep both or Cancel.
  An address that is not on GitHub is refused with that reason. So is one that cannot be read, because it does not
  exist or the person has no access to it, and one without a SKILL.md. Offline greys out From GitHub with that reason.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SS-028, SS-035, SS-060]
unblocks: []
acceptance_criteria:
  - "github.com/someone/release-notes is pasted: the review shows the skill release-notes, its tools and the commit, and after Add skill exactly that commit is there. Wrong: the skill stands in the list before the review was confirmed."
  - "The repository gets a new commit between review and Add skill: the reviewed commit is added. Wrong: the newer one is added unseen."
  - "A repository with two skills shows both, the person picks one, and one is written. Wrong: the whole repository is copied into the skill folder."
  - "An address of another service is refused with the reason, and From a folder still works. Wrong: it is cloned because it looks like a repository."
  - "Offline: From GitHub and From the catalog are greyed out with the reason, and From a folder works. Wrong: an empty review."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: unreviewed_remote_skill_is_added
reasoning_tier: high
context_scope: skill_add_github
implementation_surfaces:
  - Plans/Skills_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 16 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a skill can be added from a GitHub address, with the same review as every skill.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 6"
  - "Concepts/PMConcept7.html, pm51-skills-source github (concept page)"
preserved_exact_tokens:
  - "SS-061"
  - "From GitHub"
  - "github_address"
  - "cmd.skill.add"
  - "Installed from GitHub"
negative_constraints:
  - "Do not add a commit that the person has not reviewed."
  - "Do not run anything from the repository before the skill is added and used."
owner_hints:
  - Plans/Skills_System.md
```

ContractRef: ContractName:Plans/Skills_System.md#SS-028, ContractName:Plans/Skills_System.md#SS-035, ContractName:Plans/Skills_System.md#SS-060, ContractName:Plans/UI_Command_Catalog.md#UCC-252
