# Shard 028: Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

Source: `Plans/Models_System.md`

Source lines: L7982-L8176

Source SHA256: `01760ea18c273d30c5f5131b2155fd435df0e5f2c0fc5cc657a8f0a8215ece3d`

---

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### MS-110 - Condensed Plans-To-Code Model Settings

```yaml
plan_unit_id: MS-110
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Models_System owns seven main user-facing model settings for plans-to-code automation: Default Model,
  Overseer Model, Worker Model, Low-Effort Worker Model, GUI / Frontend Worker Model, High-Effort Worker
  Model, and Auditor Model. Default Model covers assistant chat, normal Planning Wizard conversation,
  ordinary research/browser lookup, and fallback behavior. "Plan Wizard conversation" survives only as
  legacy source wording. Overseer Model covers Planning Wizard ledger-to-Plans conversion, PRD Builder
  structured conversion, Plans-to-WorkNode-request compilation,
  seam/split/merge decisions, execution supervision, graph patch recommendations, and blocked-state
  reasoning. Worker Model handles normal WorkNode implementation; GUI / Frontend Worker Model handles
  GUI/frontend/UX/layout/visual WorkNodes; High-Effort Worker Model handles difficult, broad, repo-wide,
  high-risk, or high-reasoning WorkNodes; Auditor Model owns the Auditor audit-to-repair loop,
  verification, certification, quality gates, and evidence review. The loop repeats audit, bounded
  repair, and re-audit, also recorded by the legacy source token audit/repair/audit, until completion is
  certified, a critical block or authority boundary stops the loop, or the review limit below is reached.
  No Executor Model setting is exposed because Executor is deterministic scheduler/runtime machinery and Overseer
  handles execution-level reasoning around it. High-Effort Worker Model covers repo-wide reasoning
  explicitly, and Executor deterministic runtime behavior stays outside user-facing model settings. Low-
  Effort Worker Model is Easy, routine jobs: small, low-risk, non-design implementation only. A blank
  value inherits Worker Model with its effort and never performs checking. The PRD Builder, Planning
  Wizard, building and Scout start from the common defaults and permit run overrides; their screens are
  redesigned separately.

  Under Checking finished work (Auditor Model), the user can open the advanced Review roles list,
  collapsed by default.
  Only the five review roles named in PWIZ-129 and one stand-in for each have overrides here. These
  choices belong to that job and expose no internal subrole settings. Each override starts blank and
  shows the effective model and depth inherited from Checking finished work. When that job is blank,
  MS-109 resolves it through Everyday model. Clearing an override restores inheritance. Apply the
  stand-in and independence rules of PWIZ-129 to the resolved models.

  On a user's build, the reads of this loop count toward a limit of three review rounds in all for each
  piece of work the user asked for, across every fix, successor version, rebuild and new name. Every
  substantive read of that work counts: the review of each of its units, each Auditor audit and re-audit,
  and for a big feature the reads of Plans/Planning_Wizard.md#PWIZ-129. Reads share a round only when they
  are declared together as one panel before any of them reports, each on work that does not change while
  the panel reads it. The loop stops sooner when the work is certified or blocked or a stricter rule
  applies, and no rule, stand-in or shortage of models adds a round. After the third round, bounded repair
  by the builders, deterministic regression checks and test reruns may continue, but they never certify
  the work, close a finding or give a verdict. Work whose rounds are spent with a finding that matters
  still open keeps its findings, evidence, status, unresolved blockers and required approvals and is
  reported blocked under PWIZ-128. It is never certified because its rounds ran out. Only the user's own
  decision to accept it with findings open ends that hold. The requirements-quality steps of the Auditor
  loop over the project pack keep the bounds Plans/Decision_Policy.md gives them.

  Routing a repair from failure evidence that has already been captured, by classifying it and assigning
  the next repair step, is not a review read and uses no round. That routing alone never certifies the
  work, overturns or closes a finding, or approves a repair. Any new assessment of the work or fresh
  opinion on its merits is a review read whatever it is called, including a high-end adjudication under
  Plans/Executor_Protocol.md#EP-102. It uses a remaining round and does not run once the rounds are spent.
  Hands-off root-cause repair, normal escalation and deterministic checks go on as EP-102 sets them.
gui_related: true
gui_classification_reason: This unit defines user-facing Settings labels and GUI/frontend model routing labels.
depends_on: [MS-109]
unblocks: [F3-396, EP-100, OP-023, GRS-028]
acceptance_criteria:
  - Everyday model and the six job rows remain the seven main model settings for this flow.
  - Plan Compiler, Planning Wizard ledger-to-Plans, and PRD Builder structured conversion map to Overseer Model.
  - Old fixed validation-pass model settings are replaced by Auditor Model and an Auditor audit-to-repair loop where this compile touches the concept.
  - Legacy `validation_pass_report` artifact family names and old Pass 1 / Pass 2 / Pass 3 names remain Project Output/Chain Wizard lineage or compatibility aliases only; they are not user-facing validation-pass model selectors or active process stages.
  - Executor remains deterministic runtime/scheduler machinery and does not gain an Executor Model setting.
  - Expanding Review roles under Checking finished work adds no job row. Distinct choices for each PWIZ-129 role and stand-in survive reload. Blank and cleared overrides show and follow the effective Checking finished work model and depth, including MS-109 inheritance from Everyday model.
  - "On a user's build, the units' reviews and the Auditor's audits and re-audits of one requested piece of work stop at three review rounds in all, counted across fixes, versions and rebuilds, and sooner when the work is certified, blocked or under a stricter rule."
  - "After the third round only bounded repair and deterministic checks run. Work with a finding that matters still open is reported blocked under PWIZ-128 with its findings, evidence and missing sign-off, and running out of rounds never certifies it."
  - "Classifying captured failure evidence and assigning the next repair step uses no round and cannot certify the work, overturn or close a finding, or approve a repair. A new assessment of the work, however it is titled, high-end adjudication included, uses a remaining round and does not run after the third."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - future Settings model-role review
risk_class: model_role_drift
reasoning_tier: high
context_scope: plans_to_code_model_settings
implementation_surfaces: [Plans/Models_System.md, Plans/FinalGUISpec.md, Plans/Executor_Protocol.md, Plans/Goal_Runtime_System.md]
node_compile_hint: {mode: model_settings_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0018
  - pldg-20260617-001-plans-to-code-handoff:atom-0019
  - pldg-20260617-001-plans-to-code-handoff:atom-0020
  - pldg-20260617-001-plans-to-code-handoff:atom-0021
  - pldg-20260617-001-plans-to-code-handoff:atom-0022
  - pldg-20260617-001-plans-to-code-handoff:atom-0023
  - pldg-20260617-001-plans-to-code-handoff:dec-0006
  - pldg-20260617-001-plans-to-code-handoff:dec-0007
  - pldg-20260617-001-plans-to-code-handoff:dec-0008
  - pldg-20260617-001-plans-to-code-handoff:corr-0001
  - pldg-20260617-001-plans-to-code-handoff:corr-0002
  - pldg-20260617-001-plans-to-code-handoff:corr-0003
  - Plans/Decision_Log.md#DL-2616
  - "pm-mail 1219233508-e0e9 (codex-worknode-synthesis, 2026-12-19, D874): the ordinary Auditor loop on a user's build follows the three-round limit"
  - "pm-mail 1219235253-d413 (codex-worknode-synthesis, 2026-12-19, D886): routing captured failure evidence uses no round; any new assessment, high-end adjudication included, uses a remaining round; transcribes Jared on 2026-12-16: \"It's 3 review rounds period.\" and \"We need to make a change to the way reviews work in T3 and all our projects.\""
preserved_exact_tokens:
  - "Default Model"
  - "Overseer Model"
  - "Worker Model"
  - "GUI / Frontend Worker Model"
  - "High-Effort Worker Model"
  - "Auditor Model"
  - "assistant chat"
  - "Plan Wizard conversation"
  - "research/browser lookup"
  - "ledger-to-Plans"
  - "PRD Builder"
  - "Plans-to-WorkNode"
  - "execution supervision"
  - "graph patch recommendations"
  - "repo-wide reasoning"
  - "Auditor audit-to-repair loop"
  - "audit/repair/audit"
  - "critical block"
  - "No Executor Model"
  - "Executor deterministic"
negative_constraints:
  - Do not expose a long list of internal subrole settings.
  - Do not create a separate user-facing Plan Compiler Model unless later added as advanced override.
  - Do not expose legacy Pass 1 / Pass 2 / Pass 3 Plan Wizard model settings or active stages; those names may survive only as legacy compatibility aliases.
  - Do not call the deterministic scheduler a model-backed Executor agent.
  - Do not certify work, close a finding or give a verdict because its review rounds ran out.
  - Do not run a fourth review round on a user's build or reset the count for a fix, a new version or a rebuild.
  - Do not let routing of failure evidence reassess the work, or run a high-end adjudication after the rounds are spent.
stale_retired_dispositions:
  - "Plan Wizard conversation is retained only as a legacy source token from the plans-to-code handoff cycle; current model-setting prose uses Planning Wizard."
owner_hints:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
```

### MS-111 - Plans-To-Code Model Resolution Receipt

```yaml
plan_unit_id: MS-111
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Every dispatched WorkNode and every plans-to-code role resolution records a model resolution receipt
  with requested_lane, requested_model_profile, effective_model_profile, fallback_used, fallback_reason,
  and capability_checks. WorkNode requests carry work_type, gui_related, frontend_related, effort class,
  reasoning tier, context size, validation cost, risk class, authority risk, user-visible risk, and
  capability lane metadata so native routing can choose Worker Model, Low-Effort Worker Model, GUI /
  Frontend Worker Model, High-Effort Worker Model, Auditor Model, or Overseer Model without exposing
  Codex-only external GUI-agent CLI bridge settings in built Puppet Master. The receipt is the native
  provider/model routing proof for built Puppet Master and preserves effort_class and capability_lane in
  the canonical routing body. Route to low_effort_worker/low_effort_worker_model only when tags describe
  small, low-risk, non-GUI implementation; review/validation and difficult work cannot use that shortcut.
  Record named inheritance and requested/effective effort.
gui_related: false
gui_classification_reason: This unit defines backend model-resolution receipts and routing metadata; visible labels are consumed by FinalGUISpec.
depends_on: [MS-110]
unblocks: [EP-100, PNC-013, RAP-029, CV-289]
acceptance_criteria:
  - WorkNode dispatch and plans-to-code roles emit requested/effective model profile, fallback, and capability check evidence.
  - GUI/frontend and high-effort routing use native model lanes in built Puppet Master.
  - Codex bootstrap external GUI-agent CLI request artifacts remain bootstrap-only and are not exposed as built product Settings.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: model_resolution_opacity
reasoning_tier: high
context_scope: worknode_model_resolution
implementation_surfaces: [Plans/Models_System.md, Plans/plans_to_code_handoff.schema.json, Plans/Executor_Protocol.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: model_resolution_receipt_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0012
  - pldg-20260617-001-plans-to-code-handoff:atom-0017
  - pldg-20260617-001-plans-to-code-handoff:atom-0024
  - pldg-20260617-001-plans-to-code-handoff:dec-0009
  - pldg-20260617-001-plans-to-code-handoff:dec-0010
  - pldg-20260617-001-plans-to-code-handoff:corr-0004
preserved_exact_tokens:
  - "GUI / Frontend Worker Model"
  - "native provider/model routing"
  - "requested_model_profile"
  - "effective_model_profile"
  - "fallback_used"
  - "capability_checks"
  - "capability_lane"
negative_constraints:
  - No Antigravity/Claude Code/Cursor/OpenCode CLI bridge setting in built Puppet Master.
owner_hints:
  - Plans/Models_System.md
  - Plans/Executor_Protocol.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Executor_Protocol.md
