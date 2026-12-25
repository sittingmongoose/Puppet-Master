# Shard 020: Screen buttons addendum (2026-12-24)

Source: `Plans/Skills_System.md`

Source lines: L3155-L3247

Source SHA256: `e3f9cab65eb0b67a3911fa18947d2c8168db13125a2362130fb524ed5da53fdb`

---

## Screen buttons addendum (2026-12-24)

### SS-062 - Switch, Allow, Edit, Update And Remove A Skill

```yaml
plan_unit_id: SS-062
unit_type: command_contract
status: accepted
owner_doc: Plans/Skills_System.md
canonical_text: >-
  The details of a skill have a switch and four buttons that change something. Two skills can have the same name, one
  for every project and one in a project. So every request here names the skill by skill_id and by its home, everywhere or
  project, with the project_id for the latter.
  The switch, and the one in the list, sends cmd.skill.set_enabled with enabled true or false. That is the skill's own
  state, for every project its home reaches. When the page is set to This project, the switch of a skill from everywhere
  writes the project's difference instead: the same command with only_in_project_id. That is extensions.skills.skill-on-off
  of the project, and the skill's own record keeps it in project_switches (SSYS-061); no settings transaction writes it.
  enabled null takes the project's difference away, and the skill is there again as everywhere. A skill that is
  off stays installed and no chat uses it. Work that already runs with it goes on to its end.
  Allow, at a permission the skill waits for, sends cmd.permissions.review_request with a PermissionsReviewV3 request: the
  approval_scope_key of that skill and the digest and revision of what it asks for, as SS-035 says. It opens Permissions
  at that request and decides nothing. The person answers there and nowhere else.
  Edit its instructions sends cmd.skills.open_source_for_edit. It opens the SKILL.md of that skill in
  the editor. After each save the skill is checked again, and one with a fault shows Has problems and is not used until
  the fault is gone. A skill that comes with Puppet Master or from the catalog offers Read its instructions instead. That is
  the local action ui.skills.read_instructions, the action of the row extensions.skills.preview: it shows the SKILL.md as text
  that cannot be changed, and runs and changes nothing.
  Update is there when the source of the skill has a newer version. It sends cmd.skill.add for the same source with
  collision_answer replace, in the two steps of SS-060: first the review, which also names each permission the new
  version asks for and the old one did not, then the yes. The request carries expected_content_sha256, the content that the
  person saw, and leaves enabled out: with replace an enabled that is left out keeps the switch as it is, off included. The
  choice When it may run stays too. A new permission is not granted by the update. It waits for Allow.
  Remove skill sends cmd.skill.remove. The question before it names the skill and each Persona that uses it, and the request
  carries those in seen_persona_ids. When another Persona uses it since, nothing happens and the new question is shown. After the
  yes the folder of the skill goes, together with its switch and its granted permissions. The Personas stay, and each
  one shows that a skill is missing. A skill that comes with Puppet Master has no Remove, only the switch.
  A skill whose files changed since the window was opened is neither updated nor removed: the answer is stale_projection
  and the window shows the new state first.
  Check requirements is a check and follows N2-244.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SS-035, SS-060, SS-061]
unblocks: []
acceptance_criteria:
  - "Doc Writer 1.4 has an update to 1.5 that wants to use the internet: the review names that, and after the yes 1.5 is there, still switched on, and waits for Allow. Wrong: 1.5 may use the internet because 1.4 was trusted."
  - "Doc Writer 1.4 is switched off and is updated: 1.5 is switched off. Wrong: the update turned it on."
  - "PR Reviewer exists everywhere and in recipe-api: Remove on the one of the project leaves the other. Wrong: the one for every project is gone."
  - "Doc Writer is switched off for every project and on for one: only that project uses it. Wrong: the project's switch turns it on everywhere."
  - "A bundled skill is opened with Read its instructions: the text is shown and cannot be changed. Wrong: the editor opens its file."
  - "Its files change while the review is open: the yes writes nothing and the review comes anew. Wrong: the person's own change is overwritten."
  - "Allow is pressed: Permissions opens at the request, and nothing is allowed before the person answers there. Wrong: the press itself allows it."
  - "A Persona uses PR Reviewer and it is removed: the question named the Persona, and the Persona is still there and shows the missing skill. Wrong: the Persona is deleted, or nobody was told."
  - "A second Persona gets the skill while the question is open: nothing is removed and the question names both. Wrong: the old yes counts."
  - "An edit leaves the skill without a description: it shows Has problems and no chat uses it. Wrong: the old text goes on being used."
  - "A bundled skill has no Remove and no Edit. Wrong: it is deleted and comes back with the next update."
  - "The same Remove arrives twice with one idempotency_key: the second gets the first answer. Wrong: an error, or another skill of that name is removed."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: skill_changed_without_a_review
reasoning_tier: standard
context_scope: skill_details_actions
implementation_surfaces:
  - Plans/Skills_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 18"
preserved_exact_tokens:
  - "SS-062"
  - "cmd.skill.set_enabled"
  - "extensions.skills.skill-on-off"
  - "cmd.skill.remove"
  - "cmd.skill.add"
  - "cmd.skills.open_source_for_edit"
  - "cmd.permissions.review_request"
  - "collision_answer"
  - "expected_content_sha256"
  - "seen_persona_ids"
  - "approval_scope_key"
  - "PermissionsReviewV3"
negative_constraints:
  - "Do not add a second command for an update."
  - "Do not grant a permission with an update."
owner_hints:
  - Plans/Skills_System.md
```

ContractRef: ContractName:Plans/Skills_System.md#SS-035, ContractName:Plans/Skills_System.md#SS-060, ContractName:Plans/Skills_System.md#SS-061, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/UI_Command_Catalog.md#UCC-253
