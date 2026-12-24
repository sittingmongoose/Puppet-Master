# Shard 028: Bounded Seal Acceptance Addendum - 2026-09-17

Source: `Plans/Planning_Wizard.md`

Source lines: L3511-L3653

Source SHA256: `cf988cdd86df2790a4ddc6468f24f2029c650dd6f28c9f6239a5d062b4acb4a4`

---

## Bounded Seal Acceptance Addendum - 2026-09-17

This addendum records when a sealed plan is accepted, under `Plans/Decision_Log.md#DL-066`. It
amends the audit and repair loops that `PWIZ-006` and `PWIZ-011` own; it changes no validator,
creates no WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files or
production build tasks, and it seals nothing by itself.

A seal is accepted when four things have happened, in order, and not before. The deterministic
checks pass. One scoped review runs, reading the rows the work under review touched together with
the canon needed to judge them, rather than the whole document. One bounded repair round addresses
that review's blocking findings -- the findings carrying `repair_required: true` and
`finding_level: blocker` -- and the repaired plan is sealed again. A re-review limited to the
affected rows, meaning the rows the repair changed and the rows it was supposed to change, finds no
blocking finding.

The repair round is one round. It works from the findings the review that preceded it produced; a
finding raised later belongs to a later review rather than to this one. The affected-rows re-review
exists to catch a repair that did not repair, or that broke something beside what it fixed. It is
not a fresh reading of the plan and it is not an opportunity to open a new subject.

Reviews do not converge, which is why the bound exists. On one arm of the Jev pilot's two-arm trial
a second fresh reviewer raised new should-fix items after the first reviewer's findings had already
been repaired; the repairs were real and so were the new items. The first reviewed seal on the new
harness found four defects, one introduced by the work under review and three already present before
it. A loop that ends when a reviewer stops finding things ends when the reviewers run out, not when
the plan is right.

Findings still standing at acceptance are recorded as open questions on the plan, each carrying its
severity and the citations the reviewer gave it. An open question does not block acceptance. It
stays visible, anyone may pick it up, and a later review that reads the same material and calls it
blocking makes it blocking from that point, which sends the plan round again. Nothing is closed by
being ignored, and no remaining finding is left off the plan.

`PASS_WITH_WARNINGS` remains terminal on the same footing it already had: the findings that make a
cycle `PASS_WITH_WARNINGS` rather than `PASS` are exactly the ones that become recorded open
questions. What this addendum changes is that acceptance no longer waits for a cycle that returns
`PASS`.

### PWIZ-028 - Bounded Acceptance Of A Sealed Plan

```yaml
plan_unit_id: PWIZ-028
unit_type: constraint
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Acceptance of a plan seal is bounded. A seal is accepted when the deterministic checks pass, one
  scoped review has run, one bounded repair round has addressed that review's blocking findings with
  a further seal, and a re-review limited to the affected rows finds no blocking finding. A scoped
  review reads the rows the work under review touched together with the canon needed to judge them,
  not the whole document. A bounded repair round is one round, working from the findings the
  preceding review produced; a finding raised later belongs to a later review. The affected-rows
  re-review covers the rows the repair changed and the rows it was supposed to change, and exists to
  catch a repair that did not repair or that broke something beside what it fixed; it is neither a
  fresh reading of the plan nor an opening for a new subject. Blocking findings are the findings
  carrying repair_required true and finding_level blocker. Findings that remain after the
  affected-rows re-review are recorded as open questions on the plan, each with its severity and its
  citations, and do not block acceptance unless a later review raises one of them to blocking, which
  sends the plan round again. Acceptance never requires a review that returns no findings, never
  proceeds on a review whose blocking findings were not repaired and re-reviewed, and never omits a
  remaining finding from the plan.

  A small plan goes this way once. A plan starts this way when its input lists at most ten requirements: the
  numbered Functional Requirements of the Approved PRD Pack, FR-001 and so on (Plans/PRD_Builder.md#PRDB-004), or
  the requirement_refs of a normalized requirements pack or of an Assistant Chat seed (PWIZ-001). Every other plan
  starts on the ordinary path and stays there, also one whose list is empty, because then nobody counted.

  One planning agent writes all topics of a small plan in one conversation and converts them itself. The
  deterministic checks run over the whole plan, one Auditor that wrote none of it reads it, one repair round
  answers its blocking findings, and one re-review covers the affected rows. That pass is the topic audit of
  PWIZ-006, the integration of PWIZ-007 and the final audit of PWIZ-011 in one. A contract whose PWIZ-111 referee has
  to be written as code is read by a second Auditor in the same review, before the one repair. On the ordinary path
  two readers see it as well. This second Auditor belongs to the review; the referee check itself needs none, as
  PWIZ-111 says. The user gets the same questions and gives the same approvals.

  A small plan stays on this way to its end, whatever its number of PlanUnits. It leaves only when an accepted change
  brings its eleventh requirement, or when the re-review still finds a blocking finding, and goes on along the
  ordinary path with everything written so far. A program counts the requirements.
gui_related: false
gui_classification_reason: Seal acceptance and review bounding are planning governance timing, not visual presentation.
split_recommended: false
depends_on: [PWIZ-006, PWIZ-007, PWIZ-011]
unblocks: []
acceptance_criteria:
  - A seal is accepted only after the deterministic checks pass, one scoped review has run, one bounded repair round has addressed that review's blocking findings with a further seal, and an affected-rows re-review finds no blocking finding.
  - The scoped review reads the rows the work under review touched plus the canon needed to judge them, and no reviewer is required to read the whole document to produce it.
  - The repair round is one round, and a finding raised after it is carried to a later review rather than folded into it.
  - The affected-rows re-review covers the rows the repair changed and the rows it was supposed to change, and raises no new subject.
  - Every finding remaining after the affected-rows re-review appears on the plan as an open question carrying its severity and its citations.
  - A recorded open question does not block acceptance, and a later review may raise it to blocking, which returns the plan to the loop.
  - "An Approved PRD Pack lists ten Functional Requirements: its plan starts the short way. With eleven it takes the ordinary path from its first topic on. Wrong: one planning agent begins the plan of a large product, and somebody counts later."
  - "A small plan is written by one planning agent, read once by an Auditor that wrote none of it, repaired once and re-reviewed once. With eleven requirements each topic has its fresh agent and the final audit its specialists. Wrong: the final audit of a small plan is refused, because no specialists ran."
  - "Ten requirements become fourteen PlanUnits, with a setup unit and two driver units: the plan stays on the short way. The user adds an eleventh requirement while it is written: it goes on along the ordinary path, and nothing written is lost. Wrong: the eleventh PlanUnit ends the short way."
  - "Two visitors can book the last free place at the same moment, so the referee of that contract is code: two Auditors read it in the one review, and the plan stays on the short way. A contact form whose referee is two tables has one Auditor. Wrong: the booking has one Auditor as well."
  - "An Assistant Chat seed lists three requirements: its plan starts the short way. A seed with an empty list takes the ordinary path. Wrong: the empty list counts as zero, and so as at most ten."
  - "The re-review of a small plan still finds a blocking finding: the plan goes on along the ordinary path. After a clean re-review it is accepted. Wrong: the plan stands still, or gets a second repair on the short way."
  - "A small plan asks before the same risky choices as a big one and waits for the same Approve And Build. Wrong: a question is left out because the plan is short."
  - No acceptance waits for a review that returns no findings, and no acceptance proceeds on a review whose blocking findings were not repaired and re-reviewed.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - "python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/<audit_id> --require-closure-matrix"
  - Manual review of the seal record, the scoped review, the repair round and the affected-rows re-review against this unit.
risk_class: unbounded_review_loop_or_suppressed_finding
reasoning_tier: high
context_scope: repo_governance
implementation_surfaces:
  - Plans/Planning_Wizard.md
  - Plans/bootstrap/Bootstrap_Planning_Workflow.md
  - Plans/Decision_Log.md
node_compile_hint:
  mode: seal_acceptance_bound
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-066
  - Plans/Planning_Wizard.md#PWIZ-006
  - Plans/Planning_Wizard.md#PWIZ-011
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card plan-rules (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--plan-rules.json), rule 3: a small plan takes a short road, written by one planner, checked by one reader and repaired once.'
  - 'First reading of change C, 2026-12-24, rulings of the program lead (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-c/read-1/RULINGS-1.md): the number of requirements alone decides, from start to end'
preserved_exact_tokens:
  - deterministic checks
  - scoped review
  - bounded repair round
  - affected rows
  - open questions
  - blocking finding
  - repair_required
  - finding_level
negative_constraints:
  - Do not accept a seal on a review whose blocking findings were not repaired and re-reviewed.
  - Do not withhold a recorded open question from the plan.
  - Do not require a review that returns no findings before a seal may be accepted.
  - Do not widen the affected-rows re-review into a fresh review of the whole plan.
  - Do not fold a finding raised after the repair round into that round instead of carrying it to a later review.
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/bootstrap/Bootstrap_Planning_Workflow.md
  - Plans/Decision_Log.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Wizard.md#PWIZ-001, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/PRD_Builder.md#PRDB-004
