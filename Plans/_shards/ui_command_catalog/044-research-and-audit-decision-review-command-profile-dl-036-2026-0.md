# Shard 044: Research and Audit Decision Review Command Profile — DL-036 (2026-09-09)

Source: `Plans/UI_Command_Catalog.md`

Source lines: L16540-L16738

Source SHA256: `5f60d49edde990664bf94463c5e738f33c9c7dd56fafc7a67b909c15c86b3434`

---

## Research and Audit Decision Review Command Profile — DL-036 (2026-09-09)

DL-036 reuses the six lifecycle IDs already owned by Assistant Chat section 7.4. They are documented here as `candidate_not_registered` until actual command and native-handler admission: their presence in questionnaire prose does not prove dispatcher implementation. Exact explained exclusions in `Plans/Wiring_Matrix.production.exclusions.json` represent that current inventory state and must be removed atomically with real command/handler admission and production wiring. An unavailable candidate reports `command_not_registered`; a registered command whose handler is unavailable reports `handler_unavailable`. No production row or native handler is fabricated by this planning compile.

All six are direct `domain_action` commands with `normalization.kind = none`, `normalizes_to_contract = CV-328` plus the existing questionnaire lifecycle contract, and `alias_of_command_id = null`. Shared `UICommand` and `UICommandResponse`, permissions, currentness and idempotency remain authoritative. The profile introduces no parallel approve/deny command family.

Amended 2026-12-19 (DL-2624): each decision is now a typed decision card owned by `Plans/Planning_Wizard.md#PWIZ-133`. Cards sit in the decision cards panel tab of the Planning Wizard workspace, never in the chat transcript. The panel shows an overview of every waiting card and one detailed card at a time, which the owner picks; there is no fixed answer order. The detailed card is answered through `cmd.questionnaire.draft_update` and `cmd.questionnaire.submit` below, which carry its chosen option or the owner's text. The panel adds only the two commands in the table after these paragraphs: opening the panel at a card, and Accept all suggested answers.

| Existing command ID | Label | Owner operation | Preconditions |
|---|---|---|---|
| `cmd.questionnaire.draft_update` | Edit decision response draft | Update only the detailed card's draft choice: one of its options, None of these, something else with the owner's text, or Ask a question with the owner's question; preserve unsubmitted draft state. | Current thread/questionnaire/packet/item revision and owning user flow; the card is the panel's detailed card. |
| `cmd.questionnaire.submit` | Send decision response | Explicitly submit one validated user response for the detailed card through the decision-review profile. It carries the chosen option's id, or the owner's exact text for None of these, something else, or the owner's question for Ask a question. | Exactly one choice: one of the card's options, None of these, something else with nonblank text the card has read back, or Ask a question with a nonblank question; authenticated host user provenance; the detailed card, still waiting, at the version it shows. |
| `cmd.questionnaire.dismiss` | Pause decision review | Preserve the current draft and pause the conversational branch without deciding or submitting. | Current questionnaire identity; no successful disposition implied. |
| `cmd.questionnaire.resume` | Resume decision review | Restore the same pending item, draft, inquiry or completed outcome from durable state. For typed decision cards it restores the decision cards panel with its waiting cards, drafts and open questions, and answers nothing. Outside this profile, under the ordinary Assistant Chat section 7.4 questionnaire lifecycle, BrainStorm "Answer now" on the `run_dock` line and on the `brainstorm_card` is also a producer of this ID (UCC-169); it renders disabled with `command_not_registered` while the family is `candidate_not_registered`. | Matching persisted thread/packet/item identity and current owner projection. |
| `cmd.questionnaire.expire` | Expire questionnaire round | Apply the existing questionnaire timeout to the round without changing the decision disposition. | Existing lifecycle deadline and authorized lifecycle owner; not a fifth card response. |
| `cmd.questionnaire.mark_unavailable` | Mark questionnaire unavailable | Record existing headless/HITL-unavailable lifecycle state without inventing a user answer. | Authorized lifecycle owner and explicit unavailable condition; not a fifth card response. |

`cmd.nav.open_subject` remains the sole existing document/artifact navigation command for opening the complete packet through its canonical `OpenSubject`/route contract. Its existing production-intent row is reused; this compile does not claim runtime handler availability. Opening, inspecting, copying a link to, or closing the artifact creates no questionnaire answer or decision disposition. The full packet stays openable before, during and after single-item presentation. Access failure remains explicit and cannot become an empty successful review.

Requests use the CV-328 `ResearchDecisionReviewRequest` profile around the existing `QuestionnaireEnvelope`, retaining exact thread, packet/revision, decision item/revision and questionnaire/round identities. A successful explicit user submission produces the host-derived `ResearchDecisionUserResponse` projection with `decision_response = approve | deny | deny_with_changes | ask_question`; it does not overwrite the locked questionnaire `response_kind` or `QuestionAnswer.source` enums. On a typed decision card the host derives `decision_response` from the choice: an option that changes the plan is `approve`, the option that keeps the plan as it is is `deny`, None of these, something else is `deny_with_changes` and Ask a question is `ask_question`. The response carries the chosen option id (`approve`, `deny`) or the exact text (`deny_with_changes`), the card version answered and route `card` in CV-328's typed card fields; the record keeps what PWIZ-133 lists. Only authenticated host user action may produce that decision response; an agent/tool caller or client-asserted respondent field is insufficient. No option is preselected as a submitted answer, the suggested answer included.

The visible choices on a typed decision card are its options, None of these, something else and Ask a question; they map onto exactly Approve, Deny, Deny with changes or Ask a question, as PWIZ-133 says. Deny with changes requires the user's exact nonblank change text, which the card reads back before it is sent; Ask a question requires the user's exact nonblank question. Their conditional text controls belong to the same logical card and introduce no fifth response. Invalid or incomplete submission has no disposition effect. Draft edits never submit. Dismissal, navigation, closing the panel, switching cards, timeout, unavailable state, a reload, a resume and dispatch acceptance never approve, deny or consume the item.

Submission of an Ask a question round may complete that questionnaire round, but the decision remains pending. The owning top-level agent routes the inquiry to research or answers it through the existing authorized flow, records the answer on the same item and re-presents that card with the answer; it does not present another card in its place or mint a replacement decision from the answer. Delivery retries and replay of an already committed response cannot duplicate an inquiry, disposition or planning amendment. Late responses with stale packet/item revision have no new effect; a retry of the same accepted request returns its existing result. Resume reads durable disposition/inquiry state before presenting anything, and terminally answered items are never re-asked under a new packet revision.

Decision persistence acknowledgement from SP-258 precedes a card's answered status or downstream planning projection. Approve authorizes feature planning only; Deny excludes the proposal; Deny with changes preserves the exact amendment under PWIZ-027 without silently approving the changed proposal. PWIZ-010 Approve And Build remains a separate authority path. No decision response invokes execution. Lifecycle maintenance commands remain owner-internal and cannot appear as extra decision choices.

The decision cards panel needs two commands that no existing ID covers. Both are owned by `Plans/Planning_Wizard.md#PWIZ-133` and are `candidate_not_registered`, with exact explained exclusions in `Plans/Wiring_Matrix.production.exclusions.json` until native admission removes each one atomically with its handler and production wiring. Their controls render disabled with `command_not_registered`; a registered command whose handler is unavailable reports `handler_unavailable`. Their sole future targets are `handlers::planning_wizard::decision_cards_open` and `handlers::planning_wizard::decision_cards_accept_all_suggested`. `expected_event_types` is empty pending Event Authority (DL-093). Shared `UICommand` and `UICommandResponse`, permissions, currentness and idempotency remain authoritative.

| command_id | Label | Description | Preconditions | command_kind | normalization.kind | normalizes_to_contract | alias_of_command_id |
|---|---|---|---|---|---|---|---|
| `cmd.planning_wizard.decision_cards.open` | Open decision cards | Open or reveal the decision cards panel tab in the Planning Wizard workspace. With a card named, show that card as the one detailed card. It changes no draft and answers nothing. | Current planning run; a named card is one the overview lists; an explicit host user action, or an agent switching the panel to a card to point at it. | `navigation_wrapper` | `wrapper` | Object `route_target` for the run's decision cards panel and the named card, consuming `PWIZ-133` | null |
| `cmd.planning_wizard.decision_cards.accept_all_suggested` | Accept all suggested answers | Answer each card in the overview listing it names, at the version listed, with that card's suggested answer where PWIZ-133 makes the card eligible, through the same answer path as `cmd.questionnaire.submit`, with route `accept_all`. Every other card is left as it is. | Explicit authenticated host user action on the panel's Accept all suggested answers control; current planning run; the listing exactly as the overview showed it, each card with its listed version; one `accept_all_id` per action. | `domain_action` | `none` | `CV-328` `ResearchDecisionAcceptAllRequest` and `ResearchDecisionAcceptAllResult`, consuming `PWIZ-133` | null |

Opening the panel and picking a card from the overview both dispatch `cmd.planning_wizard.decision_cards.open`. The overview is not an answerable card. An agent may dispatch the same command to switch the panel to a card and point at it; it never answers, drafts or submits for the owner. A named card the overview no longer lists returns `stale_projection` and leaves the panel as it was.

`cmd.planning_wizard.decision_cards.accept_all_suggested` is one explicit panel action, separate from every card, and not a response type. It applies to exactly the waiting cards the overview listed when the owner chose it, each at the version listed. Each card it answers gets its own record through the same answer path as an answer on the card: Approve, or Deny when the suggested option keeps the plan as it is, with that option, route `accept_all` and the time. It answers only listed cards that are still waiting at their listed version, have a suggested answer and are eligible as PWIZ-133 defines. Every other listed card is left as it is, and a card the listing does not name is never touched. It approves no category, count or pattern; each record names its own card and option, and the result names each listed card as answered or left as it is, with the reason CV-328 gives. Only authenticated host user action may dispatch it; an agent/tool caller or a client-asserted respondent is refused with `permission_denied` and answers nothing. It is disabled with `blocked_state_required` while no listed card is eligible with a suggested answer. Dismissal, closing the panel, switching cards, a timeout, an end of input, a reload, a resume or the end of a session never dispatches it.

### UCC-161 — Research Decision Review

```yaml
plan_unit_id: UCC-161
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  The DL-036 review profile reuses the six existing questionnaire lifecycle IDs and artifact OpenSubject
  navigation, with exact user-response semantics, current identity and truthful registration status. Four explicit
  responses feed durable planning dispositions without creating execution authority. Under DL-2624 the detailed
  typed decision card (PWIZ-133) is answered through the same draft and submit IDs, which carry its chosen option
  or the owner's exact text, and the decision cards panel adds two candidates:
  cmd.planning_wizard.decision_cards.open opens the panel at a card, and
  cmd.planning_wizard.decision_cards.accept_all_suggested answers the eligible cards of the overview listing it
  names with their suggested answers through the same answer path.
gui_related: true
gui_classification_reason: User-visible decision commands, the decision cards panel and truthful availability.
depends_on:
- ACD-459
- CV-328
- SP-258
- PWIZ-027
- UCC-158
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- All six listed lifecycle IDs and the two decision cards panel commands have complete label, purpose, precondition,
  command_kind, normalization and owner metadata; no separate approve/deny action family or fifth card response
  exists, and Accept all suggested answers is not a response type.
- All eight currently unregistered IDs, the six lifecycle IDs and the two panel commands, have exact explained
  candidate exclusions; remove each atomically with actual command/handler admission and production wiring.
  Existing artifact navigation receives no exclusion or duplicate row.
- The CV-328 wrapper and host-derived response preserve questionnaire enums, packet/item/round revisions and user-source
  authority, with the typed card's option id or exact text, card version and route. Agent-originated or stale
  submissions have no decision effect.
- Exactly one response is explicitly submitted for the detailed card, as one of its options, None of these,
  something else with nonblank text read back first, or Ask a question with a nonblank question. Required text is
  validated, no selection default or suggested answer submits by itself, and invalid or incomplete responses leave
  disposition unchanged.
- Ask a question keeps the decision pending, records its exact inquiry/answer and re-presents the same item; replay
  cannot duplicate inquiry, advance the item or reopen an answered disposition.
- Dismissal, draft editing, expiry, unavailability, artifact navigation, opening the panel, switching cards, an
  agent's switch, a reload and a resume never submit or decide; resume restores durable pending or terminal state.
- Accept all suggested answers is dispatched only by an explicit host user action, applies to exactly the cards and
  versions of the overview listing it names, answers only cards PWIZ-133 makes eligible through the same answer path
  as submit with route accept_all, and leaves every other card as it is.
- Only durable disposition acknowledgement shows a card as answered or projects an amendment. Approve remains
  planning-only and PWIZ-010 retains execution approval.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-plans-verify.py run-gates
- Future native decision-review fixtures for response, identity, replay, persistence and dismissal.
risk_class: decision_authority_or_disposition_loss
reasoning_tier: high
context_scope: research_audit_decision_review
implementation_surfaces:
- Plans/UI_Command_Catalog.md
- Plans/Commands_System.md
- Plans/Contracts_V0.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0005
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/Decision_Log.md#DL-2624
- Plans/Planning_Wizard.md#PWIZ-133
preserved_exact_tokens:
- cmd.planning_wizard.decision_cards.open
- cmd.planning_wizard.decision_cards.accept_all_suggested
- Accept all suggested answers
negative_constraints:
- No auto-submit, auto-approval or auto-denial on dismissal, expiry or navigation.
- No agent-originated answer or client-declared user identity as decision authority.
- No fifth response, new approve/deny command family or rewrite of general questionnaire enums.
- No duplicate inquiry, disposition or amendment on replay; no re-asking an answered item.
- No answer, draft or submission from opening the panel, switching cards or an agent's switch.
- No Accept all suggested answers outside the cards and versions of the overview listing it names.
- No execution approval, runtime implementation, WorkNodes, NodeSeeds or fabricated production wiring.
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/FinalGUISpec.md#F3-550, ContractName:Plans/UI_Command_Catalog.md#UCC-161, ContractName:Plans/UI_Wiring_Rules.md#UIW-022, ContractName:Plans/Wiring_Matrix.md#WM-053, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133


### UCC-164 - Consume The Central Command Response Contract

```yaml
plan_unit_id: UCC-164
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: "Catalogued commands consume CV-333 rather than copying response minima. Domain result, command normalization, availability, permissions, receipt and event ownership remain with their existing command owner."
gui_related: true
gui_classification_reason: This governs visible command feedback and control wiring.
depends_on: [CV-333, UCC-158]
unblocks: []
acceptance_criteria:
  - "New dispatch output uses the central v2 response; owner operations bind the actual typed owner result and Full Thread command outcome."
  - "Canonical command and command-instance identities survive alias normalization and replay; no peer command or wrapper-specific response family is added."
  - "Local-only route/open actions and pre-dispatch refusals use their non-operation response branch; shared durable commands cannot masquerade as local projections."
  - "Accepted dispatch, UI dismissal and unknown effects do not display successful completion; missing native handlers remain visibly unavailable."
  - "Every production row inherits the one central response binding while typed per-owner results and their adapter proof remain independently required."
validation_surfaces: [Plans/ui_command_response_fixtures.json, tests/test_pm_ui_command_response.py, python3 scripts/pm-plans-verify.py validate-ui-command-response, python3 scripts/pm-plan-index.py validate]
risk_class: command_response_identity_or_false_completion
reasoning_tier: high
context_scope: central_command_response_bridge
implementation_surfaces: [Plans/UI_Command_Catalog.md, Plans/Commands_System.md, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: static_command_response_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [USER-PACKET-GAP-CLOSURE-20260910, Plans/Shared_Integration_Runtime.md#SIR-015]
negative_constraints:
  - No native dispatcher, owner authentication, effect execution, new command, event or physical storage-family admission is proved by static fixtures.
  - No second command outcome owner, fabricated operation scope, automatic retry of unknown effects, or governance/readiness lift.
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/ui_command_response.schema.json, ContractName:Plans/Shared_Integration_Runtime.md#SIR-015

### Existing Testing and Recording Contract Consumption — 2026-09-11

The four existing `cmd.testing.session.open`, `cmd.testing.session.watch`,
`cmd.testing.session.background`, `cmd.testing.session.redaction.inspect` IDs and
run-scoped `cmd.testing.export_bundle` consume ATS-048's
`TestingSessionCommandRequest/Result/Error/Availability` definitions in
`Plans/testing_session_command_contracts.schema.json`. The two existing recording
Play/Watch IDs consume RAP-056's `ArtifactRecordingCommandRequest/Result/Error/Availability`
definitions in `Plans/artifact_recording_command_contracts.schema.json`.
The owners define semantics; this catalog does not copy their field lists or mint
parallel commands. The seven commands retain eleven existing production-intent
placements and their sole planned handlers. They do not belong to TCME's closed
ten-ID capture schema or widen the shared-runtime command enum.

Typed requests and results are mandatory at these placements; the former generic
"typed contract or route/open disposition" fallback does not apply. Existing
selectors project the typed owner availability/error, including `handler_unavailable`.
Recording row scope remains record-only versus live-subject. Existing session event
obligations consume the ATS-049 / DL-039 emit-only, `quarantined_not_admitted`
disposition in `Plans/testing_session_event_admission.json`; payload validity does
not authorize EventRecord append, replay, identity consumption or checkpoint advance. Export
and recording controls retain receipt-only domain-event dispositions. No new native
handler, visual design, command, storage family, runtime proof or readiness is claimed.

ContractRef: ContractName:Plans/Automated_Testing_System.md#ATS-048, ContractName:Plans/Automated_Testing_System.md#ATS-049, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-056, ContractName:Plans/Commands_System.md, ContractName:Plans/Wiring_Matrix.md

The existing `cmd.project.new_github_repo` and its sole planned
`handlers::github::project_new_repo` consume GI-042 / PJCT-008 through the actual
Project action request/result family. No second field-list DTO, generic create
command or Project Composition command is introduced. The two send-only obligations
are separate owner transitions, not unconditional dispatch success; both remain
`quarantined_not_admitted` under DL-039, without EventRecord append/replay authority.
The central
response preserves the application-scoped creation operation while its typed
terminal result identifies the actual committed Project. Native availability
remains `handler_unavailable` until owner gates/dispatch/receipts/readback exist.

ContractRef: ContractName:Plans/Decision_Log.md#DL-039, ContractName:Plans/GitHub_Integration.md#GI-042, ContractName:Plans/Project_System.md#PJCT-008, ContractName:Plans/Project_System.md#PJCT-007
