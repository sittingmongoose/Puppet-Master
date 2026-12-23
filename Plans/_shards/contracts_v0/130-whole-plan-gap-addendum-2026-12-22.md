# Shard 130: Whole-plan gap addendum - 2026-12-22

Source: `Plans/Contracts_V0.md`

Source lines: L59092-L59199

Source SHA256: `9c1e96b4c0eafa71455d72f187f6099caf67ed7e8bdbc7a5df342776e1765e5c`

---

## Whole-plan gap addendum - 2026-12-22

### CV-3202 - Where A Save Goes

```yaml
plan_unit_id: CV-3202
unit_type: contract
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: >-
  Every Save that lets a person name the place resolves that text in one way, in the backend. C-007 calls the text
  a route_target string. It is the place where something is written, and it is not the route_target of CV-163, which
  opens a view.
  The answer is one of three: resolved with the exact destination, needs_choice, or refused with a code. One text has one
  answer, whether somebody is watching or not. Nothing is written before the answer is resolved and the usual write
  permission holds.
  file://... is the local file system of the computer the thread works on. It needs file permission there. The codes
  are permission_denied and path_not_found.
  github://owner/repo/path is a file in a GitHub repository. It needs a signed-in account and access to the branch.
  The codes are auth_required, permission_denied and path_not_found. The text names no branch, so the answer is
  needs_choice, and it holds the proposed_destination: owner, repository, the default branch of that repository, and
  path. Jared decided on 2026-12-22 that it is the default branch, shown before it saves. The person confirms the
  proposed place or picks another branch, and the answer to that is resolved with exactly the place they saw. In a
  repository without a default branch the proposed_destination has no branch, and the person has to pick one. Output
  that nobody is watching has nobody who confirms, so its needs_choice goes to the fallback route below.
  workspace://project/concern is the internal workspace of an existing Project. It is always allowed and creates
  the place inside that Project when it is absent. It never creates a Project (PJCT-007): an unknown Project is
  refused with path_not_found.
  share://sharepoint-url and notion://... are outside services. They work only while that integration is there and
  connected. Otherwise the code is integration_unavailable.
  A text without a scheme, such as ~/output, is ambiguous. Then the default route of the active Persona is used in
  place of the whole text, which is its optional default_save_route (P-010), and what is saved keeps its own file
  name. When the Persona has none, the answer is needs_choice.
  A default route is a place and never a file. It has one of the schemes above and names a folder, or a place in a
  workspace. The backend adds the file name to it once and resolves the result like a text that a person typed. A
  default route without a scheme, one that names a file, and one that leaves open whether it means a folder or a
  file all give needs_choice.
  A text with any other scheme is refused with invalid_route.
  When a person saves by hand, a refused destination is never replaced by another one: they see the reason and
  choose again. Output that nobody is watching, such as a result of a run, follows F-039 and GRRC-028 instead when
  its answer is needs_choice or refused: it goes to the fallback route, such as workspace://project/concern, and the
  failed route and the fallback are logged in the concern record, which holds a reference to each of the two.
gui_related: true
gui_classification_reason: Save buttons show the resolved destination, the question or the reason.
split_recommended: false
depends_on: [C-007, P-010, CV-163, F-039, GRRC-028, PJCT-007]
unblocks: []
acceptance_criteria:
  - "file:///home/a/note.md with permission: resolved to that file. Without permission: refused with permission_denied, and nothing is written. Wrong: it lands in the workspace instead."
  - "github://o/r/docs/a.md while signed in, and the default branch of o/r is main: needs_choice with o, r, main and docs/a.md as the proposed place, and nothing is written. The person confirms: resolved, and the file is on main. They pick docs-next there instead: resolved, it is on docs-next and main is unchanged. Signed out: auth_required. Wrong: resolved at once, so that a branch is written to that nobody saw."
  - "The repository o/r is empty and has no default branch: needs_choice with o, r and docs/a.md and no proposed branch. Wrong: a branch called main is made up."
  - "A run saves its report to github://o/r/docs/a.md and nobody is watching: the answer is the same needs_choice with the same proposed place as when a person saves there. Nothing is written to o/r, and the report is in the fallback route. Wrong: the answer depends on who is watching, or it is written to a default branch nobody saw."
  - "workspace://shop/checkout with the Project shop and no such place in it: the place is created. Without a Project shop: path_not_found. Wrong: a new Project shop."
  - "notion://page without a connected integration, saved by hand: refused with integration_unavailable. Wrong: saved somewhere else without a word."
  - "A run saves its report to notion://page while that integration is gone and nobody is watching: the report is in the fallback route, and the concern record holds a reference to the failed route and one to the fallback. Wrong: the report is lost, or nothing says where it went."
  - "The person types ~/output while saving report.md, and the Persona's default route is workspace://shop/reports: report.md is saved there. Wrong: the home folder, or a file called output."
  - "The same text with a Persona without a default route: needs_choice. Wrong: a guessed folder."
  - "The default route is file:///docs/a.md and the person saves report.md with ~/output: needs_choice, and a.md is untouched. Wrong: the report is written over a.md."
  - "The default route is file:///docs/, a folder: report.md is saved as file:///docs/report.md. Wrong: the name is missing or stands there twice."
  - "The default route is reports, without a scheme: needs_choice. Wrong: a guessed folder, or the default route is looked up again."
  - "ftp://host/a: refused with invalid_route. Wrong: treated as ambiguous."
  - "Desktop and web give the same answer for the same text. Wrong: each has its own rules."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: save_lands_in_the_wrong_place
reasoning_tier: high
context_scope: save_destination_cascade
implementation_surfaces:
  - Plans/Contracts_V0.md
  - Plans/Personas.md
node_compile_hint:
  mode: save_destination_cascade
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared, 2026-12-22, choice 25: A, the default branch, shown before it saves"
  - "Plans/Crosswalk.md#C-007, section Route target navigation rules"
  - Plans/FileManager.md#F-039
  - Plans/GUI_Rebuild_Requirements_Checklist.md#GRRC-028
preserved_exact_tokens:
  - "CV-3202"
  - "file://..."
  - "github://owner/repo/path"
  - "default branch"
  - "workspace://project/concern"
  - "share://sharepoint-url"
  - "notion://..."
  - "default_save_route"
  - "needs_choice"
  - "proposed_destination"
  - "integration_unavailable"
  - "auth_required"
  - "permission_denied"
  - "path_not_found"
  - "invalid_route"
negative_constraints:
  - "Do not decide a destination in Crosswalk or in a surface."
  - "Do not write anywhere the answer does not name."
  - "Do not write to a branch before the person has seen its name."
  - "Do not hide route failures."
owner_hints:
  - Plans/Contracts_V0.md
  - Plans/Personas.md
  - Plans/Crosswalk.md
```

ContractRef: ContractName:Plans/Crosswalk.md#C-007, ContractName:Plans/Personas.md#P-010, ContractName:Plans/Contracts_V0.md#CV-163, ContractName:Plans/FileManager.md#F-039, ContractName:Plans/GUI_Rebuild_Requirements_Checklist.md#GRRC-028, ContractName:Plans/Project_System.md#PJCT-007
