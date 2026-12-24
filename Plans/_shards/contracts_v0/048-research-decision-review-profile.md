# Shard 048: Research decision review profile

Source: `Plans/Contracts_V0.md`

Source lines: L27031-L27305

Source SHA256: `e9ba8c00ea980896184fc07b32ce1b7bad269c1fe60997f93ad59dabc9a96038`

---

## Research decision review profile

DL-036 uses a typed wrapper around the existing `QuestionnaireEnvelope`, `QuestionItem` and `QuestionAnswer` from Assistant Chat §7.4. Under DL-2624 each packet item is a typed decision card; Plans/Planning_Wizard.md#PWIZ-133 owns the card, its panel, how it is answered and Accept all suggested answers, and this profile carries them. Profile 2.0.0 replaces 1.0.0, whose items had string options, card-level gets and costs and a free-text recommendation; a 1.0.0 request is not admitted. The types below are the logical owner contract, not new commands, runtime code, a registered schema family or a new questionnaire mode. `decision_response` is deliberately distinct from the existing `response_kind = selection | freeform | mixed`; a user decision's provenance is distinct from `QuestionAnswer.source = option | other | freeform`.

```typescript
type ResearchDecisionResponse = "approve" | "deny" | "deny_with_changes" | "ask_question";
type ResearchDecisionDisposition = "pending" | "approved" | "denied" | "denied_with_changes";
type ResearchDecisionAnswerRoute = "card" | "accept_all";

type ResearchDecisionOption = {
  option_id: string;
  label: string;
  what_you_get: string;
  what_it_costs: string;
  keeps_plan: boolean;
};

type ResearchDecisionEvidence = {
  text: string;
  source_ref: string;
};

type ResearchDecisionItem = {
  decision_item_id: string;
  item_revision: string;
  plain_name: string;
  question_sentence: string;
  why_it_came_up: string;
  options: ResearchDecisionOption[];
  suggested_option_id: string | null;
  suggestion_reason?: string;
  evidence: ResearchDecisionEvidence[];
  hard: boolean;
  must_ask_label?: string;
  asked: boolean;
  source_refs: string[];
  amends_decision_item_id?: string; // explicit separate planning amendment only
};

type ResearchDecisionPacket = {
  packet_id: string;
  packet_revision: string;
  thread_id: string;
  artifact_ref: string;
  items: ResearchDecisionItem[]; // complete, ordered manifest with unique item IDs
};

type ResearchDecisionReviewRequest = {
  profile: "research_decision_review";
  profile_version: "2.0.0";
  packet_id: string;
  packet_revision: string;
  decision_item_id: string;
  item_revision: string;
  questionnaire: QuestionnaireEnvelope;
  choice_question_id: string;
  detail_question_id?: string;
};

type ResearchDecisionUserResponse = {
  response_id: string;
  route: ResearchDecisionAnswerRoute;
  questionnaire_id?: string;
  questionnaire_result_ref?: string;
  accept_all_id?: string;
  packet_id: string;
  decision_item_id: string;
  expected_packet_revision: string;
  expected_item_revision: string;
  decision_response: ResearchDecisionResponse;
  option_id?: string;
  change_text?: string;
  question_text?: string;
  respondent: "user"; // verified by trusted invocation provenance, never client assertion
  answered_at: string;
};

type ResearchDecisionClarification = {
  response_id: string; // the persisted ask_question submission, also the correlation key
  decision_item_id: string;
  item_revision: string;
  question_text: string;
  answer_ref?: string;
  answer_status: "pending" | "answered" | "unavailable";
};

type ResearchDecisionAcceptAllRequest = {
  accept_all_id: string;
  listed_cards: Array<{
    packet_id: string;
    packet_revision: string;
    decision_item_id: string;
    item_revision: string;
  }>;
  respondent: "user";
  requested_at: string;
};

type ResearchDecisionAcceptAllResult = {
  accept_all_id: string;
  answered: Array<{ packet_id: string; decision_item_id: string; response_id: string }>;
  left: Array<{
    packet_id: string;
    decision_item_id: string;
    reason: "stale_projection" | "not_asked" | "no_suggestion" | "not_eligible";
  }>;
};

type ResearchDecisionDispositionRecord = {
  decision_item_id: string;
  item_revision: string;
  disposition: ResearchDecisionDisposition;
  option_id?: string;
  change_text?: string;
  route?: ResearchDecisionAnswerRoute;
  answered_at?: string;
  terminal_response_ref?: string;
  clarification_refs: string[];
};
```

Identity and presentation guards:
- `decision_item_id` is the stable identity of the proposal, independent of display order, questionnaire round and packet republication. Persisted terminal disposition follows it; changing a packet ID/revision, label or position cannot reopen it. A genuinely changed proposal has explicit `amends_decision_item_id` and separate Planning Wizard amendment treatment; it cannot overwrite the prior response or arise silently from answer text.
- The packet artifact must resolve to the same complete ordered item/revision manifest before the first request is admitted, and existing chat artifact delivery must precede any of the packet's cards appearing in the decision cards panel. Manifest order is display order, not an answer order. Every request binds the packet's thread, the card's exact item/revision and questionnaire identity, and is issued only for an asked, pending card that the panel shows as detailed (PWIZ-133); the overview is not an answerable card. A card shows as answered only after its terminal response is durably committed.
- The choice QuestionItem's object-array options are the card's options, each with `id` set to its `option_id` and `label` to its label, plus `none_of_these` labelled exactly None of these, something else and `ask_question` labelled exactly Ask a question; `response_kind = selection`, `required = true`, `multi_select = false`, `allow_freeform = false`, and no selected/default answer, the suggested option included. A card option maps to `approve` when its `keeps_plan` is false and to `deny` when it is true; `none_of_these` maps to `deny_with_changes`; `ask_question` maps to `ask_question`. No card `option_id` is `none_of_these` or `ask_question`.
- For none_of_these or ask_question, a conditional companion QuestionItem within the same logical card uses `response_kind = freeform`, `required = true`, `allow_freeform = true`. Its nonblank user text normalizes to `change_text` or `question_text` respectively. The none_of_these text is read back for the owner to confirm before the explicit submit (PWIZ-133), and `change_text` is exactly the confirmed text. The unused field is absent; approve/deny carry neither and carry `option_id` instead. `detail_question_id` is required exactly for these text-bearing choices. This is a required payload field, not an Other/fifth disposition or another independent decision.
- Existing `cmd.questionnaire.draft_update`, `.submit`, `.dismiss`, `.resume`, `.expire` and `.mark_unavailable` remain the lifecycle routes. The request wrapper is bound through the existing question source/context reference; its questionnaire uses the existing mode = questionnaire, with one choice QuestionItem plus only the currently required conditional text companion. Its thread_id matches the packet thread, and its question IDs belong to the exact current review round. Do not add a new mode or shadow command/result system. Catalog/Wiring still own registration/admission; naming a reused ID is not proof of a native handler or production row.

Typed card guards:
- `options` holds two or more options with unique `option_id`s, each with a label, what you get and what it costs, and exactly one option has `keeps_plan = true`.
- `suggested_option_id` is null or names one of the item's options, and `suggestion_reason` is a nonblank reason exactly when it is set. A missing suggestion is never invented. A suggestion is shown, never preselected, and never applied without an explicit owner action.
- Each evidence item has its text and a `source_ref` naming its source.
- `hard` follows Plans/Scout_Competitive_Analysis.md#SCA-014: true when the options differ in data safety, security or whether the choice can be undone, or when the card puts a risky choice under Plans/Planning_Wizard.md#PWIZ-012, and false otherwise. When the producer has an SCA-014 label, `must_ask_label` carries it, and `hard` is true when that label is `data_safety`, `security` or `cannot_undo`; under any other label it is true only for such a risky choice.
- `asked` is the producing owner's choice (PWIZ-133). An item with `asked = false` gets no review request and no disposition record, and Accept all suggested answers never answers it. Not asked is never written as a disposition.
- `item_revision` is the card version. Any change to what the card shows gives it a new `item_revision`.
- A packet is admitted only when every item meets these rules.

Submission and state guards:
- Derive a `route = card` `ResearchDecisionUserResponse` from the existing explicit submitted questionnaire result, named by `questionnaire_result_ref`, and trusted user invocation source. It carries `questionnaire_id` and `questionnaire_result_ref` and no `accept_all_id`. Verify packet/item/revision, that the card is asked and still pending, question IDs, exactly one allowed choice and conditional text before accepting it. `respondent = user` supplied by a client/agent is not authentication. The choice answer has exactly one allowed option ID with source = option; the conditional detail, when required, has exactly one nonblank user string with source = freeform. No extra answer, Other source, unused detail field or implicit suggestion/default is admitted. The normalized wrapper and referenced QuestionAnswer values must agree; no parallel independently editable answer authority exists.
- A repeated `response_id` with the same accepted payload returns the same result without another disposition or clarification dispatch; conflicting reuse, a card version or packet revision that is no longer current, or a card that is no longer pending is rejected without effect. Server/storage currentness fences serialize concurrent submissions, from a card or from Accept all suggested answers, so two terminal responses cannot win for one pending card.
- Approve maps to `approved`, Deny to `denied`, Deny with changes to `denied_with_changes`; each stores the user response and terminal disposition together. A terminal record keeps the card version in `item_revision`, `option_id` for approved or denied, `change_text` for denied_with_changes, and the `route`, `answered_at` and `terminal_response_ref` of that response; a pending record carries none of these. Nothing advances by itself: there is no fixed answer order, and which card is detailed follows PWIZ-133. Deny with changes remains a denial of the current proposal with requested changes for separate planning treatment, never automatic approval.
- Ask a question maps to no disposition transition: persist the question exchange and leave `pending`. The questionnaire interaction may reach its ordinary submitted status, but that does not submit/answer the decision. Correlate research/agent answers using response/item/revision identity and re-present the same pending card, using a new questionnaire round if needed. An answer marks only the clarification as answered; absent/failed answers remain pending/unavailable clarification, not denial.
- Dismissed/paused/timed_out/unavailable questionnaire outcomes never map to a decision disposition or fabricate a user response; neither does switching cards or closing the panel. Expiration cannot erase the persisted pending decision or its prior clarifications; explicit resume may create a fresh questionnaire round for the same unresolved item. Agents may supply clarification answers but cannot select any user decision response.
- Disposition values are not additions to `QuestionnaireEnvelope.flow_state` or generic question output status. The general questionnaire can still batch items, accept its existing layouts and use freeform outside this profile. Approve is planning authority only and never satisfies PWIZ-010.

Accept all suggested answers guards:
- Accept all suggested answers (PWIZ-133) is one explicit owner action, not a response type and not a questionnaire round. Its `ResearchDecisionAcceptAllRequest` lists exactly the waiting cards the overview listed when the owner chose it, each with the packet and item revisions listed. The host verifies its trusted user invocation source as for a card response.
- Each listed card is checked on its own. It is answered only when it is asked, still pending, at exactly its listed `packet_revision` and `item_revision`, has a suggested option and is eligible as PWIZ-133 defines. The host then records a `route = accept_all` `ResearchDecisionUserResponse` with the action's `accept_all_id`, the suggested `option_id`, `approve`, or `deny` when that option keeps the plan, the listed revisions and the action's time, through the same validation, currentness fences and SP-258 commit as a card answer. It carries no questionnaire ref, change text or question text.
- Every other listed card is left as it is and named in `left`: `stale_projection` when its card version or packet revision is no longer current or it is no longer pending, `not_asked`, `no_suggestion`, or `not_eligible`. A card the listing does not name is never touched. Each record names its own card and option; the action approves no category, count or pattern.
- A repeated `accept_all_id` with the same listing returns the same result without recording again; reuse with a different listing is rejected without effect. Catalog/Wiring own the action's command registration and admission; naming it here registers nothing.

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-014, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/Wiring_Matrix.md

### CV-328 - Research Decision Questionnaire Profile And Disposition Envelope

```yaml
plan_unit_id: CV-328
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: >-
  A research_decision_review wrapper (profile 2.0.0) binds complete packet and stable item/revision identity to the
  existing questionnaire and host-verified user submission. Each item is a typed decision card
  (Plans/Planning_Wizard.md#PWIZ-133, DL-2624) with two or more structured options, each with what you get, what it
  costs and keeps_plan, true on exactly one; a nullable suggested option with its reason; evidence items with their
  sources; hard; and asked. item_revision is the card version. A chosen option maps to approve, or to deny when it
  keeps the plan; None of these, something else maps to deny_with_changes with the owner's exact text; Ask a
  question submits only an interaction and leaves the card pending. These four response types map to separate
  persistent dispositions, and each response and disposition record keeps the option ID or exact text, the route
  card or accept_all, and the card version. A card that was not asked gets no review request and no disposition
  record. Accept all suggested answers checks each card it listed at its listed version and records, through the
  same path, an answer only for each eligible card with a suggested answer, as PWIZ-133 defines; it leaves every
  other card as it is. It is one operation per accept_all_id, its eligible cards fixed when the owner chose it and
  each answer durably acknowledged on its own: a retry after an interrupted write records only the unacknowledged
  cards that are still eligible and never writes an acknowledged answer again, and a completed operation returns its
  recorded result (PWIZ-133, with its interrupted-write example). Each refusal returns the shared UICommandResponse error
  (Plans/ui_command_response.schema.json#/$defs/UICommandError) with no disposition or clarification dispatch. The
  codes are permission_denied for a response or Accept all action not from the trusted host user (agent or tool
  impersonation, or a client-asserted respondent); invalid_args, with offending_field set, for a question ID outside
  the current round, anything but exactly one allowed choice, missing or unused conditional text or option ID, an
  Other or extra answer, a wrapper that disagrees with its referenced QuestionAnswer values, or a reused response_id
  or accept_all_id with a different payload; stale_projection for an answer against a card version or packet
  revision that is no longer current, or a card that is no longer pending, including the losing one of two
  concurrent terminal responses; and blocked_state_required when the complete packet artifact or its chat delivery
  is not yet in place.
gui_related: false
gui_classification_reason: Typed identity, validation, submission authority and disposition semantics are nonvisual
  contracts.
split_recommended: false
depends_on:
- DL-036
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- Typed ResearchDecisionPacket, Item, Option, Evidence, ReviewRequest, UserResponse, Clarification, AcceptAllRequest,
  AcceptAllResult and DispositionRecord preserve exact packet/item/revision/questionnaire identity and full artifact
  association without changing general questionnaire enums; profile_version is 2.0.0 and a 1.0.0 request is not
  admitted.
- Each admitted item has two or more options with unique IDs, each with what you get and what it costs, and exactly
  one with keeps_plan true; a suggested_option_id that is null or names one of its options, with a nonblank reason
  exactly when set; evidence items that name their sources; and hard set as SCA-014's hard categories and PWIZ-012 define.
- Exactly one of the four response types is submitted by the user per card answer. A card option gives approve, or
  deny when it keeps the plan, with its option_id; none_of_these gives deny_with_changes and requires change_text,
  the exact text the owner confirmed; ask_question requires question_text; no other field combination is accepted.
  Conditional companion text uses canonical QuestionItem/QuestionAnswer rather than a fifth choice, and the suggested
  option is never preselected.
- Validate complete artifact handoff, the card's asked and pending state and current packet and item revisions,
  answer-source provenance and agreement with the canonical submitted questionnaire result before any effect. Agent
  impersonation, wrong question IDs, stale revisions, contradictory payload and conflicting replay fail without
  disposition.
- Idempotent replay returns one result; concurrent terminal responses, from a card or from Accept all suggested
  answers, cannot both win. Terminal approved/denied/denied_with_changes state persists across republication/reorder
  and is never reset by a new questionnaire ID.
- Every terminal response and disposition record keeps the card version, the option ID (approve, deny) or exact text
  (deny_with_changes), the route card or accept_all and the time. A card with asked false gets no review request and
  no disposition record, and not asked is never written as a disposition.
- Ask persists a correlated clarification, keeps the card pending, and re-presents the same card with its answer.
  Duplicate Ask does not dispatch twice; unavailable/late/wrong-item answers do not decide or alter the proposal.
- Accept all suggested answers checks each card it listed at its listed packet and item revisions. It records approve
  or deny with the suggested option and route accept_all only for each card that is asked, still pending, unchanged,
  has a suggested answer and is eligible as PWIZ-133 defines; it names every other listed card in its result, touches
  no unlisted card and, once complete, replays to the same result. A retry of the same accept_all_id after an
  interrupted write records only the cards not yet acknowledged that are still eligible, never records an
  acknowledged card again or a suggestion against a card version that is no longer current, and a reused
  accept_all_id with a different payload is refused as invalid_args; PWIZ-133's interrupted-write example holds here
  unchanged.
- Dismissal, timeout, pause, unavailable UI, switching cards, closing the panel and answer text alone cannot dispose
  or submit a decision. Existing questionnaire status and research disposition are separate, and general
  batch/multi-select/freeform behavior outside this profile is unchanged.
validation_surfaces:
- PlanUnit YAML parse and identifier uniqueness
- python3 scripts/pm-plan-index.py validate
- Future DL-036 and DL-2624 positive, negative, replay and resume acceptance; no runtime result implied
risk_class: research_decision_review_authority_or_resume_drift
reasoning_tier: high
context_scope: research_decision_review
implementation_surfaces:
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/storage-plan.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/UI_Wiring_Rules.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: research_decision_review_planning_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/Decision_Log.md#DL-2624
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0002
source_atom_ids:
- atom-0002
negative_constraints:
- No agent may answer for the user; no default (the suggested option included), Other/fifth response type or
  disposition, or automatic decision from question lifecycle.
- Do not reopen an answered item by changing labels, packet order/revision or questionnaire identity.
- Do not write not asked as a disposition, and do not let Accept all suggested answers answer a card it did not list
  at its listed version.
- No implementation, WorkNodes, NodeSeeds, executable queues, runtime acceptance or governance seal is created by
  this planning compile.
- Research decision approval authorizes planning only; Approve And Build remains the separate PWIZ-010 execution
  gate.
owner_hints:
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/storage-plan.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/UI_Wiring_Rules.md
- Plans/Wiring_Matrix.md
```
