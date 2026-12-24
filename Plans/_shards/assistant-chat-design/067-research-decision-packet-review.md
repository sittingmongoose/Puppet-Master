# Shard 067: Research decision packet review

Source: `Plans/assistant-chat-design.md`

Source lines: L26298-L26403

Source SHA256: `bfe0cf9a9c455a72ed3da8dcb738eea0c78d46c0ff153ff5ccfcdefde10e1cdc`

---

## Research decision packet review

DL-036 applies this profile to research and audit decision packets, and DL-2624 makes each packet item a typed decision card. This owner keeps the packet artifact, its chat delivery and its OpenSubject route, and the questionnaire reuse below. The typed card itself, the decision cards panel, how the four response types are given on a card, Accept all suggested answers, silence and not asked belong to Plans/Planning_Wizard.md#PWIZ-133. When a card comes from Scout, what it says, which cards are asked and why one is not belong to Plans/Scout_Competitive_Analysis.md (SCA-001, SCA-015). Deliver one complete artifact containing every item to the user in chat before any card of the packet appears in the decision cards panel. The artifact must resolve to the same packet revision and item manifest as the review; partial handoff or an unresolved artifact cannot be presented as a complete packet. Throughout review, its existing OpenSubject route (`cmd.nav.open_subject`) keeps the full artifact openable, independently of the detailed card. Opening it is read-only and neither submits nor answers a decision.

The decision cards panel shows one detailed card at a time, as PWIZ-133 defines; only that card is answerable, and it may contain the choice and its conditional text field. PWIZ-133 defines the card's fields. Technical source IDs, owner codes and hashes belong in the artifact's technical companion and never replace the card's plain-language text. Status/disposition use text labels only, with no colored border bars/stripes and no emoji glyphs. The artifact lists every card of the packet; a card that was not asked appears with the text label not asked, as context only, with any reason recorded for not asking it, kept apart from pending cards.

Use the existing §7.4 PM-managed drafts and questionnaire commands through the `research_decision_review` profile owned by CV-328. The four DL-036 response types stay **Approve**, **Deny**, **Deny with changes** and **Ask a question**. On a typed decision card the owner gives them as PWIZ-133 defines: choosing an option that changes the plan is Approve; choosing the one option that keeps the plan as it is is Deny; choosing **None of these, something else** and writing what they want instead is Deny with changes, and that text is read back for the owner to confirm; choosing **Ask a question** and writing the question is Ask a question. The card's suggested answer is shown but never preselected, so there is no default. Deny with changes requires the owner's nonblank text, and Ask a question requires the owner's nonblank question. One choice is selected, and explicit user submit is required. Conditional freeform is payload for those two choices, not a fifth response type or permission for an agent to answer. The generic questionnaire remains free to show multiple questions and use its other supported layouts outside this profile.

A valid Approve, Deny or Deny with changes records respectively `approved`, `denied` or `denied_with_changes`, with the chosen option or the owner's exact text, as SP-258 stores it. There is no fixed answer order: which card is detailed follows PWIZ-133. Deny with changes is not approval of a modified proposal: retain the stated change for the Planning Wizard amendment handoff. Asking a question submits only that questionnaire interaction; the decision remains `pending`. Route the question through the parent orchestrator to research/the agent, correlate its answer to the same item and question, and re-present that same pending card with the answer. A new questionnaire round may carry the same decision item; answer text cannot silently rewrite the proposal, change its identity or answer on the user's behalf. If an answer is unavailable or the user dismisses while waiting, preserve the pending card and question; no fabricated resolution occurs.

Dismissal, navigation, timeout or headless/unavailable questionnaire outcomes preserve their existing lifecycle meaning and do not approve, deny, submit or decide a research item; neither does closing the panel, switching cards or any other non-answer PWIZ-133 lists. Drafts survive normal pause/resume. Resume restores each pending card's identity and prior clarification context; terminal dispositions are never asked again after reload, reordering or packet republication. Show answered items read-only in the artifact. A genuinely changed proposal requires explicit lineage and separate planning-amendment treatment, never resetting or relabeling the answered item as pending.

The typed request, user-submission projection and disposition identity are owned by CV-328; SP-258 persists them independently of questionnaire lifecycle state. Existing command currentness, user-source checks and publication-after-persistence apply, and an Accept all suggested answers action records each answer it gives through the same CV-328 checks and SP-258 commit. No inline visual, `sendPrompt`, assistant suggestion, timeout or client-provided claim of being the user substitutes for the explicit user response. A card's suggested answer takes effect only when the owner chooses it on the card or takes the explicit Accept all suggested answers action (PWIZ-133). Approval authorizes planning only; Planning Wizard consumes dispositions under its own flow and PWIZ-010 remains the separate Approve And Build gate.

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-001, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.md

### ACD-459 - Research Decision Artifact And Sequential Questionnaire Profile

```yaml
plan_unit_id: ACD-459
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  Research/audit review hands off the complete packet artifact in chat before any of its cards appears, keeps it
  openable throughout, and reuses questionnaire drafts/lifecycle for the one detailed typed decision card being
  answered. The card, the decision cards panel, how its answers are given and Accept all suggested answers belong to
  Plans/Planning_Wizard.md#PWIZ-133 (DL-2624). The four DL-036 response types stay. An option that changes the plan
  is Approve, the one option that keeps the plan is Deny, None of these, something else with the owner's confirmed
  text is Deny with changes, and Ask a question returns its answer to the same pending card without deciding it.
gui_related: true
gui_classification_reason: Artifact handoff, the questionnaire reuse behind each card's answer and text status
  presentation are visible behavior owned here.
split_recommended: false
depends_on:
- DL-036
- CV-328
- SP-258
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- The full artifact contains every declared item at the reviewed revision and is delivered before any card; it stays
  openable using the existing artifact OpenSubject route throughout review. Opening it has no decision side effect.
- Only the one detailed card is answerable, though its response may require a conditional text field. Its fields
  and the panel follow PWIZ-133; technical source IDs, owner codes and hashes stay in the artifact's technical
  companion.
- Every choice on a card maps to exactly one of Approve, Deny, Deny with changes and Ask a question, as PWIZ-133
  defines. The latter two require nonblank user-authored change/question text respectively, and change text is read
  back for the owner to confirm; no default (the suggested answer included), fifth response type, multi-selection,
  missing conditional text or agent-authored submission is accepted.
- Ask routes through the parent orchestrator, retains pending disposition and same item identity, and returns the
  correlated answer with that same card. A submitted questionnaire round is not an answered decision; repeated Ask
  rounds cannot answer the card or implicitly revise it.
- Dismissal, timeout, headless/unavailable state, navigation, closing the panel and switching cards never submit or
  dispose. Resume retains drafts, pending identity and clarification context; approved/denied/denied_with_changes
  items remain read-only and are never re-asked after reorder/republication.
- Acceptance covers artifact-before-card ordering, full-artifact access during a card/clarification, each of the
  four response types given on a typed card, a suggested answer shown but not preselected, missing required text,
  Ask-answer-resume, dismissal while awaiting an answer, duplicate submit, stale card version or packet revision,
  agent/visual answer attempts, and restart after terminal disposition but before it is published.
- Text-only statuses have no colored border bars/stripes or emoji. The general questionnaire batch contract remains
  unchanged, and planning approval cannot dispatch build work.
validation_surfaces:
- PlanUnit YAML parse and identifier uniqueness
- python3 scripts/pm-plan-index.py validate
- Future DL-036 and DL-2624 positive, negative, replay and resume acceptance; no runtime result implied
risk_class: research_decision_review_authority_or_resume_drift
reasoning_tier: high
context_scope: research_decision_review
implementation_surfaces:
- Plans/assistant-chat-design.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: research_decision_review_planning_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/Decision_Log.md#DL-2624
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0001
source_atom_ids:
- atom-0001
negative_constraints:
- No auto-approval, auto-denial or auto-submit; no agent answer on behalf of the user.
- A suggested answer is shown, never preselected, and never answers for the owner.
- Never interpret Deny with changes as approve-with-changes or clarification as decision completion.
- No implementation, WorkNodes, NodeSeeds, executable queues, runtime acceptance or governance seal is created by
  this planning compile.
- Research decision approval authorizes planning only; Approve And Build remains the separate PWIZ-010 execution
  gate.
owner_hints:
- Plans/assistant-chat-design.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
```
