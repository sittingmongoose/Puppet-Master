# Scout Competitive Analysis

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Canonical sole owner of Scout, Puppet Master's competitive-analysis step: the Scout stage names, their order and what each stage may read; the rule that a source is a product; verbatim claims and their routing to plan sections; the Scout card contract (question, options with cited verbatim claims and source products, recommendation, deciding quotes, full evidence, plan sections touched); the judge's own deciding quotes on the phone view; the conflict check between recommendations; card identity inside a Scout deck; the must-ask labels, the must-ask cap and the hard-card guard; the rule that silence is never an answer; the per-plan Scout decision record and its fields; Scout's two model tiers and their rules; and what Scout measures and records per plan and what stops it. It does not own the external research capability, its finding classes, decision packets or research budget accounting (`Plans/External_Research.md`), the typed decision card, its panel, its answers and Accept all suggested answers (`Plans/Planning_Wizard.md#PWIZ-133`), the decision artifact or the questionnaire reuse (`Plans/assistant-chat-design.md`), the recorded decision and its disposition (`Plans/Decision_Log.md`), deterministic defaults and the "no human in the loop" rule (`Plans/Decision_Policy.md`), the question registry (`Plans/Planning_Ledger_System.md`), where planning runs (`Plans/Planning_Wizard.md`), how WorkNodes are created (`Plans/Plan_To_Node_Compilation.md`), model and provider resolution (`Plans/Models_System.md`), usage capture (`Plans/usage-feature.md`), physical storage (`Plans/storage-plan.md`), settings storage (`Plans/Settings_System.md`) or visual presentation (`Plans/FinalGUISpec.md`).

## 0. Scope

### Scope and product model

Puppet Master builds plans. For a plan it is building, Scout finds products that solve the same problems the plan solves, studies how those products behave, and brings the owner of the plan a small set of real decisions: for each one, keep what the plan already says, or borrow a product's behaviour. Scout is a competitive-analysis step, not an authority. It never changes a plan, never answers a decision for the owner and never treats an unanswered decision as accepted.

A source is a product, not a page. Open-source products come first, because little can be told about a closed-source product from the outside. Scout captures the product's pages (documentation, release notes and changelogs, issues and pull requests), extracts short verbatim claims from them, and routes each claim to the plan sections it bears on. A smart-tier model then writes one card per real decision, citing claims by id. No later stage changes those marks for the phone view. The phone view shows the judge's own deciding quotes; the desk view shows every cited claim. A check looks for cards whose recommendations conflict. The owner sees the cards and answers them.

Scout's guiding lesson from its experiments is that facts die whenever a model rewrites them. So claims stay verbatim from capture to card: a model selects claims by id, and code copies their text.

Scout owns:

- the stage names, their order, and what each stage is allowed to read;
- the rule that a source is a product, open source first, and the depth setting's meaning as products per feature;
- verbatim claims: what a claim is, and the rule that no model rewrites a claim's text;
- routing claims to the plan's sections;
- the Scout card contract: the question, the options with their cited verbatim claims and source products, the recommendation, the deciding quotes shown on the phone view, the full evidence on the desk view, and the plan sections the card touches;
- the judge's own deciding quotes on the phone view, with no model re-pick and no code pick;
- the conflict check between card recommendations;
- card identity inside a deck: the finding identity, the question fingerprint, and duplicate suppression inside one deck;
- the must-ask labels, the must-ask cap and the hard-card guard;
- the rule that silence is never an answer for Scout's cards, and which of them are recorded as not asked (the card's answer shape and Accept all suggested answers belong to Typed decision cards, `Plans/Planning_Wizard.md#PWIZ-133`);
- the per-plan Scout decision record and its fields, including how a card the cap did not select is recorded;
- Scout's two model tiers, the rule that production never reads an answer key, the rule that judges exist only in tests, the rule that no Scout component lowers a tier's configured effort on its own, and the rule that no reading cap may starve coverage;
- what Scout measures and records per plan, and what stops a Scout run;
- the list of Scout's tunable parameters, which Scout's experiments fill in later.

It does not own:

- the external research capability, its finding classes (including product choices only the user can make), decision packets, and research budget accounting (`Plans/External_Research.md`);
- the typed decision card, its panel, how its four response types are given, Accept all suggested answers, and not asked against pending (`Plans/Planning_Wizard.md#PWIZ-133`, under `DL-2624`);
- the decision artifact and the questionnaire reuse (`Plans/assistant-chat-design.md`);
- the recorded decision, its disposition and re-ask suppression (`Plans/Decision_Log.md`, `DL-036` and `DL-2624`);
- deterministic defaults and the "no human in the loop" rule (`Plans/Decision_Policy.md` sections 4 and 6);
- the question registry and its counters (`Plans/Planning_Ledger_System.md`);
- where Scout sits in a planning run, topics, amendments and Approve And Build (`Plans/Planning_Wizard.md`);
- how WorkNodes are created and what a WorkNode carries (`Plans/Plan_To_Node_Compilation.md`);
- model selection, effort resolution and provider routing (`Plans/Models_System.md`);
- usage capture, attribution and quota semantics (`Plans/usage-feature.md`);
- persistence of captured pages, passages, judgments and records (`Plans/storage-plan.md`);
- settings values and their surfaces, including the depth setting and the tier settings (`Plans/Settings_System.md`);
- the visual presentation of the phone view and the desk view (`Plans/FinalGUISpec.md`);
- the subject-matter owners a card touches; a card is delivered to them, never applied by this owner.

### Requirements for a valid Scout run

A Scout run works on one plan. It reads that plan's converted form, its PlanUnits and their unit sentence ids, because routing and the decision record name them (SCA-006, SCA-019). Every hard card of a plan or plan part is asked, and its soft cards have their own allowance of up to 10 (SCA-015).

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Planning_Wizard.md

## 1. Ownership And Consumers

### Owner map

| Responsibility | Owner |
|---|---|
| Scout stages and admitted inputs, source rule, verbatim claims, routing, card contract, phone-view deciding quotes, conflict check, card identity, must-ask labels, cap and guard, silence rule, per-plan decision record, tiers and rules, Scout run measurement and stop conditions | `Plans/Scout_Competitive_Analysis.md` (this doc) |
| External research capability, finding classes, decision packets, research budget accounting | `Plans/External_Research.md` |
| Decision artifact and questionnaire reuse | `Plans/assistant-chat-design.md` |
| The recorded decision, its disposition and its re-ask suppression | `Plans/Decision_Log.md` (`DL-036`, `DL-2624`) |
| Deterministic defaults, the "no human in the loop" rule, ambiguity against missing user intent | `Plans/Decision_Policy.md` |
| Question registry and its single-registry guarantee | `Plans/Planning_Ledger_System.md` |
| Where Scout sits in a planning run; dispositions into topics, amendments and Approve And Build | `Plans/Planning_Wizard.md` |
| WorkNode creation and how it reads decision record rows, not_asked context records included (PNC-041) | `Plans/Plan_To_Node_Compilation.md` |
| Tier-to-model resolution, effort, provider routing | `Plans/Models_System.md` |
| The typed decision card: options with what you get and what it costs, the suggested answer, the evidence block, its panel, its four response types, Accept all suggested answers, silence, and not asked against pending (Typed decision cards, PWIZ-133, under DL-2624) | `Plans/Planning_Wizard.md` |
| Usage capture and attribution for Scout's model calls | `Plans/usage-feature.md` |
| Persistence of captured pages, passages, judgments and records | `Plans/storage-plan.md` |
| Depth setting and tier setting values and their surfaces | `Plans/Settings_System.md` |
| Visual presentation of the phone view and the desk view | `Plans/FinalGUISpec.md` |
| Typed envelopes and shared contract conventions | `Plans/Contracts_V0.md` |

### Consumers

Consumers that read Scout state through this owner's contracts: `Plans/Planning_Wizard.md` (the typed decision cards panel that presents Scout's cards, PWIZ-133, and the placement of a Scout run in a planning run), `Plans/assistant-chat-design.md` (the decision artifact), `Plans/Decision_Log.md` (dispositions of Scout cards), `Plans/Plan_To_Node_Compilation.md` (the per-plan decision record's answered and not-asked rows), `Plans/usage-feature.md` (Scout's model calls within overall usage), `Plans/storage-plan.md` (Scout's pages, passages and judgments), `Plans/FinalGUISpec.md` (phone and desk views), and each subject-matter owner a card touches, which receives the answered card and keeps its own gate.

ContractRef: ContractName:Plans/External_Research.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Models_System.md, ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md

## 2. Canonical PlanUnits

### SCA-001 - Scout Ownership And Authority

```yaml
plan_unit_id: SCA-001
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Plans/Scout_Competitive_Analysis.md is the sole semantic owner of Scout, Puppet Master's competitive-analysis step: its stages and what each may read, the rule that a source is a product, verbatim claims and their routing, the Scout card contract, including the keep ours, borrow and adapt stances in SCA-008, the judge's own deciding quotes on the phone view, the conflict check, card identity inside a deck, the must-ask labels, cap and guard, the rule that silence is never an answer, the per-plan Scout decision record, Scout's tiers and rules, and what Scout measures and what stops it. Scout is a step, never an authority: it cannot change a plan, approve anything, answer a card for the owner or treat an unanswered card as accepted. The external research capability is owned by External_Research, the typed decision card, its panel and its answers by Planning_Wizard (PWIZ-133), the decision artifact by assistant-chat-design, the recorded decision by Decision_Log, WorkNode creation by Plan_To_Node_Compilation, tier resolution by Models_System, usage capture by usage-feature, persistence by storage-plan, and every subject-matter obligation by the owner a card touches."
gui_related: false
gui_classification_reason: Ownership and authority boundaries are specification; the user-visible Scout surfaces are specified in their UI owners.
split_recommended: false
depends_on: []
unblocks: [SCA-002, SCA-021]
acceptance_criteria:
  - The doc defines Scout's stages, card contract, must-ask rules, decision record, tiers and run measurement without restating any existing owner's contract.
  - Every Scout consumer contract points here for Scout semantics and to its own owner for mechanics.
  - No parallel decision surface, disposition recorder, usage ledger, settings store, model router or storage engine is created by this owner.
  - No Scout output is admissible as approval, verification, completion or authorization anywhere in the product.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: owner_drift
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/External_Research.md
  - Plans/Planning_Wizard.md
  - Plans/assistant-chat-design.md
  - Plans/Decision_Log.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
preserved_exact_tokens: ["Scout", "competitive-analysis step", "keep ours", "borrow"]
negative_constraints:
  - Do not create a second decision surface, disposition record, usage ledger or model router in this owner.
  - Do not let a Scout card change a plan, approve, verify, complete or schedule anything.
  - Do not restate the decision-card response set, the recorded-decision contract or any settings row here.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/External_Research.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Decision_Log.md

### SCA-002 - Stage Names And Their Order

```yaml
plan_unit_id: SCA-002
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A Scout run executes its stages in this order: questions (the plan's main features, their search terms and their research questions), discovery (the products to read for each feature), capture (fetching each product's pages), extraction (verbatim claims from captured pages), routing (attaching each claim to the plan sections it bears on), judging (one card per real decision, with the judge's own deciding quotes), conflicts (cards whose recommendations conflict), render (the phone view and the desk view), label (a must-ask label on every card), cap (which cards are asked), answer (the owner answers the asked cards) and record (the per-plan decision record). Capture, the code part of routing, render, cap and record are code stages; questions, discovery, extraction, judging, conflicts and label are model stages. A stage that is not reached is reported as not reached, never as an empty result."
gui_related: false
gui_classification_reason: Stage order is process specification; stage progress display belongs to the UI owners.
split_recommended: false
depends_on: [SCA-001]
unblocks: [SCA-003, SCA-004, SCA-024]
acceptance_criteria:
  - The twelve stages run in the stated order, and each stage records its inputs and its outputs.
  - Capture, render, cap and record make no model call.
  - A stage that is not reached is reported as not reached, and its absence is never presented as a finding that no product does something.
  - No stage outside this list writes card text, changes a card's deciding quotes or decides which cards are asked.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: process_drift
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v5-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/codepick2-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py
preserved_exact_tokens: ["questions", "discovery", "capture", "extraction", "routing", "judging", "conflicts", "render", "label", "cap", "answer", "record"]
negative_constraints:
  - Do not add a stage in which a model rewrites claims into summaries.
  - Do not let a later stage change a card's deciding quotes or decide which cards are asked.
  - Do not report an unreached stage as an empty or negative result.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Contracts_V0.md

### SCA-003 - What Each Stage May Read

```yaml
plan_unit_id: SCA-003
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Each Scout stage reads only its admitted inputs. Questions reads the converted plan's units. Discovery reads the features, their search terms and their questions. Capture reads the product list and fetches the products' pages. Extraction reads captured pages. Routing reads the claims and the converted plan's sections and unit sentences. Judging reads the routed claims for its sections together with those sections' plan sentences, and marks each option's deciding quotes from the claims it cites. Conflicts reads the judged deck as card titles, asks, recommended option labels, gets and costs, recommendation reasons and the other option labels. Render reads card text only, including the judge's own marks. Label reads the rendered cards and, for the decision_log category only, the Decision Log sections that name the plan. Cap reads the labels, the deck order and what was recorded for the deck before questions: each cited unit's section, the primary owning unit of a card that spans sections and each card the deck's preparation recorded as already settled, with its binding source. Record reads the cards, their labels, the cap's result and the owner's answers. No production stage reads an answer key, a test key, a judge's verdict or a test score."
gui_related: false
gui_classification_reason: Input admission is process specification with no user-visible surface of its own.
split_recommended: false
depends_on: [SCA-002]
unblocks: [SCA-005, SCA-006, SCA-007, SCA-011, SCA-014, SCA-022]
acceptance_criteria:
  - Every stage's inputs are recorded, and no stage reads an input outside its admitted list.
  - Render reads no answer key, no test key and no judge verdict.
  - Label reads Decision Log sections only to decide the decision_log category, and only the sections that name the plan.
  - Conflicts reads the judged deck.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: scout_input_leakage
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v5-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["answer key", "judge's own marks", "card text only"]
negative_constraints:
  - Do not admit an answer key, test key, judge verdict or test score into any production stage.
  - Do not let render read anything but card text.
  - Do not let label read Decision Log sections for any category other than decision_log.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md

### SCA-004 - A Source Is A Product

```yaml
plan_unit_id: SCA-004
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A source is a product, not a page. Open source first means discovery starts with open-source products. It skips dead repositories and prefers active, popular ones. For each product, capture reads its documentation, release notes and changelogs, issues and pull requests. How many products Scout reads per feature is the depth setting, which the user sets: Skim, Read or Study, about 5, 10 and 15 products per feature. Every captured page records its product, its URL and the time of the snapshot, and every fact carries its date or version."
gui_related: false
gui_classification_reason: Source selection is process specification; the depth setting's control belongs to Settings_System and FinalGUI.
split_recommended: false
depends_on: [SCA-002]
unblocks: [SCA-005, SCA-023]
acceptance_criteria:
  - Discovery returns products, each with the pages capture will read, and open-source products are ranked before closed-source ones.
  - Dead repositories are skipped, and active, popular products are preferred.
  - The depth setting is Skim, Read or Study, about 5, 10 and 15 products per feature, and its value is a settings value owned by Settings_System.
  - Every captured page carries its product, URL and snapshot time, and every claim carries its date or version.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: source_selection_drift
reasoning_tier: medium
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Settings_System.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
preserved_exact_tokens: ["A source is a product, not a page", "Open source first", "Skim", "Read", "Study"]
negative_constraints:
  - Do not count a page as a source.
  - Do not read dozens of sources for one feature; the depth setting is the bound.
  - Do not keep a claim without its product, URL, snapshot time and date or version.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Settings_System.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Settings_System.md

### SCA-005 - Verbatim Claims

```yaml
plan_unit_id: SCA-005
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Extraction turns captured pages into claims: short verbatim passages of a page, each with a claim id, its page, its heading path, its product, its URL, its snapshot time and an extraction kind. Facts die whenever a model rewrites them, so a claim's text is the page's text, never a model's paraphrase. From extraction to the rendered card, no model rewrites a claim: a model stage selects claims by id, and code copies their text. Every quote a card shows appears verbatim, whitespace normalized, in the claim it cites."
gui_related: false
gui_classification_reason: Claim shape and the no-rewrite rule are data and process specification; the quote's on-screen form belongs to the UI owners.
split_recommended: false
depends_on: [SCA-003, SCA-004]
unblocks: [SCA-006, SCA-008]
acceptance_criteria:
  - Every claim carries every field the canonical text lists.
  - Every quote on a card is found verbatim, whitespace normalized, in the claim it cites, and a quote that is not found fails the card's check.
  - Model stages refer to claims by id, and card quote text is copied by code from the claim.
  - No stage between extraction and render writes a summary of claims.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: fact_loss_by_rewrite
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
preserved_exact_tokens: ["verbatim", "claim id", "heading path", "Facts die whenever a model rewrites them"]
negative_constraints:
  - Do not let a model rewrite, summarize or paraphrase a claim's text anywhere between extraction and render.
  - Do not show a quote that is not verbatim in the claim it cites.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

### SCA-006 - Routing Claims To Plan Sections

```yaml
plan_unit_id: SCA-006
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Routing attaches claims to the plan sections they bear on, their homes. Code maps claims to sections first, and a model places the claims the code mapping missed. A claim may have more than one home. Routing reports how many claims it placed and which it could not place. Routing reads the converted plan's sections and unit sentences, so a home names a PlanUnit and, where the converted plan has them, its unit sentence ids."
gui_related: false
gui_classification_reason: Routing is a process contract with no user-visible surface of its own.
split_recommended: false
depends_on: [SCA-003, SCA-005]
unblocks: [SCA-007, SCA-019]
acceptance_criteria:
  - Routing reports the claims it placed and the claims it could not place.
  - Code mapping runs before the model places leftover claims.
  - A home names a PlanUnit of the converted plan, and its unit sentence ids where they exist.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: claim_routing_loss
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/cost2/RESULTS.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["homes", "unit sentence ids"]
negative_constraints:
  - Do not leave unplaced claims unreported.
  - Do not route to a section that is not in the converted plan.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Plan_Document_System.md

### SCA-007 - One Card Per Real Decision

```yaml
plan_unit_id: SCA-007
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Judging runs on the smart tier and writes one card per real decision: a place where the plan could keep what it says or borrow a product's behaviour. A card cites the claims behind each of its options by id. A plan section where judging finds no real decision gets no card, and the deck counts those sections by reason, among them keep ours and no outside evidence. The recommendation's reason states only what the recommended option's own cited claims establish; when the recommendation names a product its own option does not cite, the run's journal records it as rec_uncited_product. Each behaviour is credited to whoever the claim says performs it: what a guide says a developer's own application does with a product is that application's behaviour, not the product's."
gui_related: false
gui_classification_reason: Which decisions get a card is process specification; the card's presentation is specified in SCA-010 and the UI owners.
split_recommended: false
depends_on: [SCA-003, SCA-006, SCA-021]
unblocks: [SCA-008, SCA-009, SCA-012, SCA-013]
acceptance_criteria:
  - Judging runs on the smart tier.
  - Every card cites claims by id for each option, and every cited id exists in the run's claims.
  - Sections without a card are counted in the deck header by reason, at least keep ours and no outside evidence.
  - A recommendation that names a product its own option does not cite is journaled for that card.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: decision_quality_drift
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Models_System.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
preserved_exact_tokens: ["one card per real decision", "keep ours", "no outside evidence", "rec_uncited_product"]
negative_constraints:
  - Do not write a card for a section with no outside evidence.
  - Do not let a recommendation rest on a claim its own option does not cite without journaling it.
  - Do not credit an application's behaviour to the product a guide describes.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Models_System.md#MS-044

### SCA-008 - Card Contract: Question, Options And Evidence

```yaml
plan_unit_id: SCA-008
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A Scout card holds: a title; the plan sections it touches (one or more PlanUnit ids, each with an optional position suffix); the feature it belongs to; the ask, which puts the context in front of the decision and says why it came up; the question, the one sentence the owner answers; at least two options; the recommendation; and the Analyst's call. Each option holds an id, a label, a stance (Keep ours, Borrow or Adapt), what the plan gets (Gets), what it costs (Costs), and its cited claims, each cited claim with its verbatim text, heading path, source product, URL and snapshot time. One option keeps the plan as it is. A card may also hold its doubt, the unknowns its evidence does not establish, and the count of routed claims no option cites, by product."
gui_related: true
gui_classification_reason: The card is user-visible content produced by this owner, even though the decision surface and its responses are owned elsewhere.
split_recommended: false
depends_on: [SCA-005, SCA-007]
unblocks: [SCA-009, SCA-010, SCA-011, SCA-013, SCA-014, SCA-018]
acceptance_criteria:
  - Every card, option and cited claim carries every field the canonical text requires.
  - A card with fewer than two options is never asked.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: card_contract_drift
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/assistant-chat-design.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/PHONE-VIEWS-2026-11-29.html
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
preserved_exact_tokens: ["ask", "question", "Keep ours", "Borrow", "Adapt", "Gets", "Costs", "Analyst's call"]
negative_constraints:
  - Do not ask a card with fewer than two options.
  - Do not show a cited claim without its source product and URL.
  - Do not restate or replace the decision card's response set; it is owned by Typed decision cards (Plans/Planning_Wizard.md#PWIZ-133).
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/External_Research.md

### SCA-009 - Card Contract: The Recommendation

```yaml
plan_unit_id: SCA-009
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A card's recommendation names exactly one of the card's options and holds the option's letter and label, why it is recommended, a confidence, and What would change the call. Why it is recommended rests on the recommended option's own cited claims (SCA-007). The recommendation is advice to the owner, never an answer: it is recorded as the recommended option in the decision record, and whether the owner followed it is recorded beside the answer."
gui_related: true
gui_classification_reason: The recommendation is shown to the owner on the card.
split_recommended: false
depends_on: [SCA-007, SCA-008]
unblocks: [SCA-017, SCA-019]
acceptance_criteria:
  - Every recommendation names exactly one option of its card and carries every field the canonical text lists.
  - recommended_option and followed_recommendation are written to the decision record for every card.
  - No surface treats a recommendation as the owner's answer.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: recommendation_as_answer
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["What would change the call", "recommended_option", "followed_recommendation"]
negative_constraints:
  - Do not record a recommendation as an answer.
  - Do not name an option that is not on the card.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md

### SCA-010 - Phone View, Desk View And Deck Folds

```yaml
plan_unit_id: SCA-010
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Every card renders two ways from the same card text. The phone view shows the title, the ask, each option with its stance, gets and costs, each option's deciding quotes as the judge marked them (SCA-011), the recommendation and, when SCA-012 flags it, the conflict under both recommendations. The desk view shows the full evidence: every quote each option cites, with heading path, product, URL and snapshot time, the other products' approaches for the card, and the count of routed claims no option cites, by product. A quote that the phone view does not show is folded behind a tap: in folding, no quote is dropped or reworded. On the desk face, the other products' approaches sit behind one tap per card, named for the tap, and open to every product, statement and source; a heading path prints once per run of quotes from one page, with its last two levels shown, and opening a run shows the full path. No face fold removes a quote from the phone view, and no fold removes a deciding quote from the view. A card whose phone view is still over the ceiling after folding is counted, never truncated."
gui_related: true
gui_classification_reason: The phone and desk views are user-visible card presentations; their visual design is owned by FinalGUISpec.
split_recommended: false
depends_on: [SCA-008, SCA-011]
unblocks: [SCA-018]
acceptance_criteria:
  - Phone and desk views render from the same card text, and the desk view holds every quote the card cites.
  - No quote is dropped or reworded by either view; quotes the phone view does not show are folded behind a tap.
  - The other products' approaches open from one tap per card to every product, statement and source; a heading path prints once per run and opens to its full path.
  - No face fold removes a deciding quote from the phone view.
  - A card still over the phone-view ceiling after folding is counted and shown whole, never truncated.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: evidence_hidden_or_lost
reasoning_tier: medium
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/FinalGUISpec.md
  - Plans/Planning_Wizard.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/PHONE-VIEWS-2026-11-29.html
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v5-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
preserved_exact_tokens: ["phone view", "desk view", "deciding quotes", "behind a tap", "no quote is dropped", "one tap per card"]
negative_constraints:
  - Do not drop, truncate or reword a quote to fit the phone view.
  - Do not fold a deciding quote off the phone view or off the desk face.
  - Do not specify colours, layout or visual styling here; FinalGUISpec owns them.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/FinalGUISpec.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/assistant-chat-design.md

### SCA-011 - Phone-View Quotes Are The Judge's Own

```yaml
plan_unit_id: SCA-011
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "The phone view shows only the judge's own deciding quotes, marked when the judge wrote the card: no model re-pick runs and no code picker runs. no later stage adds a claim the card does not cite, swaps a marked quote for an unmarked one, or removes a marked quote from the phone view. Judging marks deciding quotes only from the claims each option cites, and the marks are part of the card. The phone-view word ceiling and any per-card fold limit stay tunable parameters owned by Scout's experiments (SCA-025); folding never discards a marked quote. The desk view always holds every cited claim."
gui_related: false
gui_classification_reason: The judge's own marks are a card contract; their visible result is the phone view in SCA-010.
split_recommended: false
depends_on: [SCA-003, SCA-008]
unblocks: [SCA-010, SCA-012]
acceptance_criteria:
  - The phone view shows only quotes the judge marked as deciding when it wrote the card; no later stage adds, swaps or removes a deciding quote.
  - Every deciding quote is a claim its option cites, and judging reads no answer key.
  - The phone-view word ceiling and the fold limit are named tunable parameters and are not fixed by this owner.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: deciding_quotes_changed_after_judging
reasoning_tier: medium
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/codepick2-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/r4page/verdicts.json
preserved_exact_tokens: ["judge's own deciding quotes", "no model re-pick", "no code picker"]
negative_constraints:
  - Do not run a model re-pick of phone-view quotes.
  - Do not run a code picker over phone-view quotes.
  - Do not fix the ceiling in this owner before Scout's experiments settle it.
  - Do not show a deciding quote the option does not cite.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

### SCA-012 - Conflicting Recommendations

```yaml
plan_unit_id: SCA-012
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "The conflicts stage checks every pair of cards in a deck for recommendations that conflict. It reads the judged deck, and each card enters as its title, ask, recommended option label, gets and costs, recommendation reason and other option labels. Every pair is covered even when the deck has to be split; a pair found twice is recorded once. Each flagged conflict is rendered directly under both recommendations, and the deck header lists the conflicting pairs with their card headings. A conflict is shown to the owner, never resolved by Scout."
gui_related: true
gui_classification_reason: Flagged conflicts appear on the cards and in the deck header.
split_recommended: false
depends_on: [SCA-007, SCA-011]
unblocks: []
acceptance_criteria:
  - Every pair of cards in the deck is checked, and a repeated pair is recorded once.
  - Each flagged conflict appears under both recommendations and in the deck header's list of pairs.
  - Scout does not change either recommendation because of a conflict.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: conflicting_advice_hidden
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
preserved_exact_tokens: ["conflicts", "directly under both recommendations"]
negative_constraints:
  - Do not leave a pair of cards unchecked because the deck is large.
  - Do not resolve a conflict on the owner's behalf.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

### SCA-013 - Card Identity And Duplicates Inside A Deck

```yaml
plan_unit_id: SCA-013
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A card's identity is a pair computed from the card alone: its finding identity, the base PlanUnit ids of its sections with any position suffix dropped, sorted, deduplicated and joined by '+'; and its question fingerprint, a SHA-256 over the whitespace-collapsed question and the ordered option labels, kept to a fixed number of hex digits, with the basis stored beside it. The basis names its normalization, and that name is exactly collapse-whitespace-v1: every run of whitespace becomes one space and both ends are trimmed. A normalization that works in another way gets another name. Option order is part of the fingerprint, so the same options in another order are another question. The card number and the render position are never the identity. A card whose identity repeats an earlier card in the same deck is not presented. Until a duplicate fix passes its line (Section 7), a deck may still hold two cards that ask the same choice under different identities; no stage merges them, drops one or rewrites one to hide the overlap, and the test blind check (SCA-022, Section 5) counts those pairs. After a fix passes that line, cards in one deck that are exact repeats of one choice, with the same authority, scope, consequences and options, may share one visible question only when it shows every affected row and its effect, and a hard one still takes one deliberate individual answer from the owner, never an automatic one; cards that are not certainly the same choice stay separate cards, and no grouping by likeness joins cards (synthesis D877, pm-mail 1219234150-e7b4). A card with no plan section has no identity and is not asked. How an identity that already carries a disposition is kept from being asked again is owned by Decision_Log and assistant-chat-design."
gui_related: false
gui_classification_reason: Card identity is a data contract with no user-visible surface of its own.
split_recommended: false
depends_on: [SCA-007, SCA-008]
unblocks: [SCA-018, SCA-019]
acceptance_criteria:
  - The finding identity and fingerprint are derived from the card alone, and the fingerprint's basis and normalization are stored beside it.
  - "Every stored basis names collapse-whitespace-v1. The same question with a line break in place of a space has the same fingerprint. Wrong: a reader looks for collapse-whitespace, takes the stored name for another normalization and asks an answered card again."
  - Two cards in one deck with the same identity result in the second not being presented.
  - Until a duplicate fix passes its line (Section 7), two cards that ask the same choice under different identities are both kept as written; no merge, drop or rewrite hides them, and the count is a test measure only.
  - After a duplicate fix passes its line, exact repeats of one choice in one deck share one visible question only when it shows every affected row and its effect, a hard one still takes one deliberate individual answer from the owner, and cards that are not certainly the same choice stay separate.
  - No component keys a card on its card number or render position.
  - A card without a plan section is rejected before it is asked.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: card_identity_drift
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Decision_Log.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py
preserved_exact_tokens: ["finding identity", "question fingerprint", "collapse-whitespace-v1"]
negative_constraints:
  - Do not key a card on its card number or render position.
  - Do not present the same identity twice in one deck.
  - Do not merge, drop or rewrite a card to hide a same-choice pair; the pair stays visible and the test blind check counts it.
  - Do not join cards by likeness, and do not answer a shared hard question automatically or for a row it does not show.
  - Do not restate the re-ask suppression rule; Decision_Log and assistant-chat-design own it.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Decision_Log.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/assistant-chat-design.md

### SCA-014 - Must-Ask Labels

```yaml
plan_unit_id: SCA-014
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "The label stage gives every card exactly one label from seven: data_safety, security, cannot_undo, user_visible, cost, decision_log or none. data_safety, security and cannot_undo are hard categories; user_visible, cost and decision_log are soft categories; none means not must-ask. data_safety: at least one option on the card could lose, corrupt or silently drop the user's data or work that another option on the card keeps safe. security: at least one option on the card lets someone see or do something that another option prevents, sends data off the machine that another option keeps local, keeps or uses secrets, keys or logins less safely than another option, or loosens a security or privacy default that another option keeps. cannot_undo: at least one option on the card fixes something later versions must keep reading or honouring (a stored file or database format, an identifier scheme, a protocol, a public name or command) that another option leaves open or fixes differently, so changing it later needs a migration or breaks users. A hard category applies only when the options on the card differ in that risk; a card about saving data or about access whose options are equally safe does not get it. user_visible: the choice changes what the user sees or must do, or a limit the user meets. cost: the choice changes money, quota, tokens or other metered usage the user pays for. decision_log: the recommended option contradicts a decision in the Decision Log sections that name the plan. none: an internal or technical choice with none of these effects. A card's label is the first category in that rank order that applies. The label sorts cards by risk between their options; it does not say alone which cards are hard. A card that puts a risky choice under Plans/Planning_Wizard.md#PWIZ-012, such as one about money or personal data, is hard whatever its label (Plans/Planning_Wizard.md#PWIZ-133)."
gui_related: false
gui_classification_reason: Labels are classification semantics; how a label is shown belongs to the UI owners.
split_recommended: false
depends_on: [SCA-003, SCA-008]
unblocks: [SCA-015]
acceptance_criteria:
  - Every card carries exactly one of the seven labels, and the label names the category.
  - A hard label is given only when the card's options differ in that risk.
  - "Two payment services keep the data equally safe, and one costs more. The card has the label cost and is hard, because it is about money (PWIZ-012), so it is asked whatever the soft allowance. Wrong: it is left out as the eleventh soft card. A card on whether a run uses the larger model within the same subscription has the label cost and stays soft."
  - The label is the first applicable category in the rank order data_safety, security, cannot_undo, user_visible, cost, decision_log.
  - The label stage's tier and its output form are tunable parameters (SCA-025).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: must_ask_misclassification
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["data_safety", "security", "cannot_undo", "user_visible", "cost", "decision_log", "none"]
negative_constraints:
  - Do not give a card more than one label or no label.
  - Do not rank a soft category above a hard one.
  - Do not give a hard label for a card's topic alone.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md

### SCA-015 - The Must-Ask Cap And The Hard-Card Guard

```yaml
plan_unit_id: SCA-015
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "The cap stage decides in code which cards the owner is asked. Every hard card is asked, except one the deck's preparation records before questions as already settled, as below; hard cards have no limit. Soft cards have their own allowance, apart from the hard cards and from the one question counter Scout shares with Grill Me (QMAX): a plan or plan part is asked up to 10 soft cards, chosen by rank and then by deck order, so neither hard cards nor that shared counter take a soft card's place. A plan part is a planning section, recorded for every cited unit before the deck's first card is asked. A section's stable boundary is the owner document: a cited unit is placed by its stable plan unit id, which points to its owner document in the plan index, and a compiler's grouping of units never places it. A card whose cited units fall in more than one section shows every section it touches and counts once, against the section of the one primary owning unit explicitly recorded for it before questions, for an ordinary plan by the Planning Wizard's deck preparation (Plans/Planning_Wizard.md#PWIZ-133); it is never charged by the order its units are listed in, never reallocated automatically, and never dropped or moved to another section to get around a cap. A recorded charge stays: recompiling the plan, moving or splitting a unit, or a card citing several units never resets a section's allowance. A soft card that cannot be placed, because a cited unit has no recorded section or the card spans sections without a recorded primary owning unit, is recorded as not asked with its placement reason, which is shown with its not asked label (Plans/Planning_Wizard.md#PWIZ-133); it takes no soft slot, is never held pending, since pending is only for asked cards, and is never answered automatically. Scout's asked cards are counted on QMAX as an additive extension with Grill Me's charge-point rules, and QMAX keeps its other rules. Hard cards are never dropped by the cap, and the hard-card guard holds when the shared counter runs out; the shared counter running out never drops a soft card within its allowance either. Every other card, including every soft card past the allowance and every card labelled none, is recorded as not asked. Guard: when a foundation plan or plan part holds more than 6 hard cards, the count is reported before the owner is asked anything from that plan or part, and the count never holds a hard card back; for an ordinary plan the owner is shown the count before the hard cards. In Puppet Master's own plan conversion, a section other than an owner document may come only from a section map explicitly approved and fixed before that deck, never from a compiler group name, part id or line number; the program coordinator records the primary owning unit of a card that spans sections and receives the guard's count. Under Jared's clarification of 2026-12-19 (Plans/Decision_Log.md#DL-2624), one preparation rule runs before questions for every deck, by the Planning Wizard's deck preparation for an ordinary plan (Plans/Planning_Wizard.md#PWIZ-133) and by the program coordinator in Puppet Master's own plan conversion (synthesis D877, pm-mail 1219234150-e7b4). It records as already settled a card whose choice the owner has already answered, or a decision or rule already binding on the plan settles explicitly and completely, only with the same authority, scope, consequences and options. A risky choice (Plans/Planning_Wizard.md#PWIZ-012) is settled only by the user's own answer to that same choice, never by an approved PRD or plan. A decision that is ambiguous, expired, superseded or in conflict with another settles nothing, and the card is asked as usual. A settled card is recorded as not asked with its visible reason and its exact current binding source, cited as it stands and carried into the card's record; it takes no soft slot, keeps its context and the rows and units it affects, and gets no disposition and no acceptance credit. Nothing is hidden, assented to silently, accepted automatically, demoted from hard to soft or merged with a distinct unresolved decision; neither the soft allowance nor Accept all suggested answers ever conceals a hard card, and every new risky choice (PWIZ-012) is asked as its own hard card. No technical choice becomes a Scout card: the planning run settles technical choices under Plans/Planning_Wizard.md#PWIZ-115, whose own card policy sends a risky one (PWIZ-012) to the owner as a plain decision."
gui_related: false
gui_classification_reason: The cap is a code selection rule; the cards it selects are presented in the typed decision cards panel (PWIZ-133).
split_recommended: false
depends_on: [SCA-014, DL-2624]
unblocks: [SCA-016, SCA-017, SCA-018, SCA-024]
acceptance_criteria:
  - Every hard card is asked, except one the deck's preparation records before questions as already settled; no hard card is dropped by the cap or by the shared counter running out.
  - A plan or plan part is asked up to 10 soft cards, however many hard cards it holds and however much of the shared counter is left.
  - A plan part is the planning section recorded for each cited unit before the deck's first card is asked, bounded by the owner document that the unit's stable plan unit id points to in the plan index; a compiler grouping, part id or line number never places a unit.
  - A card counts once: against its cited unit's section, or, when its cited units span several sections, against the section of the one primary owning unit explicitly recorded for it before questions, by the Planning Wizard's deck preparation for an ordinary plan, while it shows every section it touches. No card is charged by list order, reallocated automatically, dropped or moved between sections to get around a cap.
  - Recompiling the plan, moving or splitting a unit, or a card citing several units never resets a section's allowance.
  - A soft card that cannot be placed is recorded as not asked with its placement reason shown; it takes no soft slot, is never held pending and is never answered automatically.
  - In Puppet Master's own plan conversion, a section other than an owner document comes only from a section map explicitly approved and fixed before that deck, and the program coordinator records the primary owning unit of a card that spans sections.
  - One preparation rule runs before questions for every deck, by the Planning Wizard's deck preparation for an ordinary plan and by the program coordinator in Puppet Master's own plan conversion: it records as settled only a card whose choice the owner has already answered, or a decision or rule already binding on the plan settles explicitly and completely, with the same authority, scope, consequences and options, and an ambiguous, expired, superseded or conflicting decision settles nothing. A risky choice (PWIZ-012) is settled only by the user's own answer to that same choice, never by an approved PRD or plan.
  - "The approved PRD names a payment service that takes 3 percent: its card is asked. The user wrote 'use PayPal': that card is settled, with these words as its source. Wrong: the first card is dropped, because the PRD was approved."
  - A settled card is recorded as not asked with its visible reason and its exact current binding source carried into its record, takes no soft slot, keeps the rows and units it affects and gets no disposition and no acceptance credit; no card is hidden, assented to silently, accepted automatically, demoted from hard to soft or merged with a distinct unresolved decision.
  - Soft cards are added by rank, then deck order, until the soft allowance is reached; the shared counter running out does not stop them.
  - Every card not selected, including each soft card past the allowance, is recorded as not_asked.
  - A foundation plan or plan part with more than 6 hard cards is reported with the count before any of its cards is asked: to the program coordinator in Puppet Master's own plan conversion, and to the owner, before the hard cards, for an ordinary plan.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_overload_or_hard_card_loss
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
  - Plans/Decision_Log.md#DL-2624
preserved_exact_tokens: ["Hard cards are never dropped by the cap", "up to 10 soft cards", "not asked", "program coordinator"]
negative_constraints:
  - Do not drop a hard card to meet the cap or because the shared counter has run out.
  - Do not let hard cards take places from the soft allowance.
  - Do not let the shared counter running out drop a soft card within its allowance.
  - Do not ask the owner anything from a plan or part whose hard-card count exceeds 6 before that count has been reported.
  - Do not place a unit or charge a card by a compiler group name, part id, line number or list order.
  - Do not hold an unplaced soft card pending, answer it automatically or charge it to a section.
  - Do not use a model to decide which cards are asked.
  - Do not hide, assent to silently, accept automatically, demote from hard to soft or merge with a distinct unresolved decision a card recorded as settled, and do not let an ambiguous, expired, superseded or conflicting decision settle a card.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

### SCA-016 - No Digest

```yaml
plan_unit_id: SCA-016
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Scout has no digest. A card the cap does not select is recorded as not asked; it is never folded into a digest, a summary list or any batch that is applied unless the owner objects. Every borrowing of a product's behaviour is a product choice (borrowings = product choices). Apply the rule 'product choices never in a digest' even to cards outside the cap."
gui_related: false
gui_classification_reason: The absence of a digest is a process rule with no surface of its own.
split_recommended: false
depends_on: [SCA-015]
unblocks: [SCA-017]
acceptance_criteria:
  - No Scout output is a digest of cards applied unless the owner objects.
  - A card not selected by the cap is recorded as not_asked and is not applied.
  - No borrowing appears in any digest.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: product_choice_applied_without_owner
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/External_Research.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["no digest", "product choices never in a digest", "borrowings = product choices"]
negative_constraints:
  - Do not build a digest of unasked cards.
  - Do not apply any card the owner was not asked.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/External_Research.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/External_Research.md

### SCA-017 - Silence Is Never An Answer

```yaml
plan_unit_id: SCA-017
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "For Scout, silence is never an answer: an unanswered Scout card is never treated as accepted. Dismissal, a timeout, an end of input, a reload or the end of a session settles nothing. A card is answered only by an explicit owner action: card by card, on the card itself, or through the one explicit Accept all suggested answers action of Typed decision cards (Plans/Planning_Wizard.md#PWIZ-133), which applies each eligible card's own suggested answer and records each card's own disposition. This owner defines no batch accept of its own; which cards Accept all suggested answers may answer, including whether a hard card (SCA-015) is one of them, and how its rows are recorded are PWIZ-133's rule, stated there once. A card the cap did not select is recorded as not_asked and reaches WorkNode creation only as SCA-020 says; it is never applied as a change."
gui_related: true
gui_classification_reason: The owner's explicit answer is a user-visible action, and the panel that offers it is owned by Typed decision cards (PWIZ-133).
split_recommended: false
depends_on: [SCA-009, SCA-015, SCA-016, PWIZ-133]
unblocks: [SCA-019, SCA-020]
acceptance_criteria:
  - No card reaches answered without an explicit owner action, card by card on the card or through PWIZ-133's explicit Accept all suggested answers.
  - Dismissal, timeout, end of input, reload and session end leave every card unanswered.
  - This owner defines no batch accept and infers none from silence.
  - Which cards an accept-all action may answer, hard cards (SCA-015) included, is taken from PWIZ-133 and not restated here.
  - Every card the cap did not select is recorded as not_asked. Every card the cap did not select and that has no settled_by is carried as a context record on the WorkNodes its sections touch, never as a change; one with settled_by reaches no WorkNode as a card (SCA-020).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: silence_treated_as_consent
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Planning_Wizard.md
  - Plans/Plan_To_Node_Compilation.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["silence is never an answer", "card by card", "not_asked"]
negative_constraints:
  - Do not treat an unanswered, dismissed or timed-out card as accepted.
  - Do not define a batch accept in this owner, and do not infer one from silence.
  - Do not state here which cards an accept-all action may answer; PWIZ-133 owns that rule.
  - Do not apply a not_asked card as a change.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md

### SCA-018 - Answers Arrive Through The Typed Decision Cards Panel

```yaml
plan_unit_id: SCA-018
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Scout hands the cards the cap selected to the typed decision cards panel of Typed decision cards (Plans/Planning_Wizard.md#PWIZ-133) and does not present them through any decision surface of its own. Scout supplies each card's content (SCA-008, SCA-009), its phone and desk views (SCA-010), its must-ask label (SCA-014) and its identity (SCA-013). The panel, the one detailed card at a time, the four response types, Accept all suggested answers, not asked against pending and the disposition lifecycle are owned by PWIZ-133, Plans/Decision_Log.md#DL-2624 and Decision_Log, and the decision artifact and the questionnaire reuse by assistant-chat-design; they are referenced here, never restated. When an answer arrives, Scout records it in the per-plan decision record (SCA-019)."
gui_related: true
gui_classification_reason: The handoff feeds user-visible cards to the typed decision cards panel.
split_recommended: false
depends_on: [SCA-008, SCA-010, SCA-013, SCA-015, DL-036, DL-2624, PWIZ-133]
unblocks: [SCA-019]
acceptance_criteria:
  - Every asked card reaches the owner through the typed decision cards panel (PWIZ-133).
  - No response label, presentation rule, accept-all rule or disposition lifecycle is defined in this owner.
  - Every answer the panel returns is written to the per-plan decision record.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: decision_surface_duplication
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Planning_Wizard.md
  - Plans/Decision_Log.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["decision surface"]
negative_constraints:
  - Do not build a Scout-only answer surface.
  - Do not restate or vary the response set or the presentation rule.
  - Do not let an agent answer a card on the owner's behalf.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Decision_Log.md

### SCA-019 - The Per-Plan Decision Record

```yaml
plan_unit_id: SCA-019
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Scout's per-plan decision record is a pm export of the SP-258 dispositions, never a second store: pm export writes it on request (SP-339) as one JSONL file per plan at <converted plan dir>/<plan>.decisions.jsonl, with one row per card. Each row holds: decision_id, the record id; source, scout:<deck>/<card n>; plan_unit_ids and spans, from the card's sections plus the converted plan's unit sentence ids; answer_text; answered_by; answered_at; supersedes_text; recommended_option; followed_recommendation; evidence_claim_ids; finding_ref and fingerprint, the card's identity from SCA-013; scout_version; asked, true when the cap selected the card and it was presented; disposition, the card's SP-258 disposition, absent when asked is false; not_asked_reason, the reason SCA-015 records for a card that could not be placed or was already settled; and settled_by, the exact binding source of an already settled card. Both are absent on every other row. A row is written for every card, asked or not."
gui_related: false
gui_classification_reason: The decision record is a data contract with no user-visible surface of its own.
split_recommended: false
depends_on: [SCA-006, SCA-009, SCA-013, SCA-017, SCA-018]
unblocks: [SCA-020]
acceptance_criteria:
  - For every plan Scout ran on, pm export writes one decision record at <converted plan dir>/<plan>.decisions.jsonl on request.
  - Every card of the plan's deck has exactly one row, whether it was asked or not.
  - Every row carries every field listed in the canonical text, except the ones the text calls absent for it.
  - "A card recorded as already settled has a row with asked false, its reason and settled_by. A card past the soft allowance has a row with asked false and neither of the two."
  - source has the form scout:<deck>/<card n>, and plan_unit_ids and spans resolve to the converted plan's units and unit sentence ids.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: decision_record_loss
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Decision_Log.md
  - Plans/storage-plan.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py
preserved_exact_tokens: ["<converted plan dir>/<plan>.decisions.jsonl", "decision_id", "scout:<deck>/<card n>", "plan_unit_ids", "spans", "answer_text", "answered_by", "answered_at", "supersedes_text", "recommended_option", "followed_recommendation", "evidence_claim_ids", "finding_ref", "fingerprint", "scout_version", "asked", "disposition", "not_asked_reason", "settled_by"]
negative_constraints:
  - Do not omit a row for a card that was not asked.
  - Do not write more than one decision record file per plan.
  - Do not keep the decision record as a second store or as a live always-on file beside the SP-258 dispositions (SP-339).
  - Do not publish these dispositions as events unless the event authority has first admitted that event family.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Decision_Log.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/storage-plan.md

### SCA-020 - Asked, Disposition And What WorkNode Creation Reads

```yaml
plan_unit_id: SCA-020
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "A decision record row records whether the card was asked and, if it was, its disposition. A card the cap did not select is recorded as not_asked: asked is false, and the row carries no disposition, no answer_text and no answered_by; the card is never re-asked or dispatched, and SP-258's closed disposition set is not widened for it. When asked is true, disposition is the card's SP-258 disposition: pending until the owner answers, then approved, denied or denied_with_changes, set only by an explicit owner action; how Accept all suggested answers is recorded belongs to Typed decision cards (PWIZ-133). A not_asked card is kept apart from an asked card whose disposition is still pending. A not_asked row leaves the plan text it cites standing as the owner's stated intent only where that text states it explicitly and completely; its suggestion supplies no default, creates no answer and clears no blocker, and intent the text leaves genuinely missing stays a required clarification whether or not the card was asked, as Plans/Planning_Wizard.md#PWIZ-133 states. WorkNode creation reads as changes only rows the owner answered by an explicit action, and carries not_asked rows as context records on the WorkNodes their plan_unit_ids touch. A row with settled_by is the one exception: its question is closed already, so WorkNode creation carries the words that settle it to those WorkNodes, as the decision they are, and not the card. How WorkNodes are created and how a context record is carried on one is owned by Plans/Plan_To_Node_Compilation.md#PNC-041."
gui_related: false
gui_classification_reason: Status semantics are a data contract; their display belongs to the UI owners.
split_recommended: false
depends_on: [SCA-017, SCA-019, PWIZ-133, PNC-041]
unblocks: []
acceptance_criteria:
  - Every row has asked; every row with asked true has a disposition from SP-258's set (pending, approved, denied, denied_with_changes), and no row with asked false has one.
  - No not_asked row is merged with an asked card whose disposition is still pending.
  - A not_asked row carries no answer_text and no answered_by, and its card is never re-asked or dispatched.
  - Only rows the owner answered by an explicit action are offered to WorkNode creation as changes; not_asked rows without settled_by are offered as context records on the WorkNodes their plan_unit_ids touch (PNC-041), never as open findings, defaults or answers.
  - A row with settled_by reaches no WorkNode as a card; the words that settle it reach every WorkNode its plan_unit_ids touch (PNC-041).
  - A not_asked row never supplies a default, creates an answer or clears a blocker, and genuinely missing intent in the text a card cites stays a required clarification whether or not the card was asked (PWIZ-133).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unanswered_card_applied_as_change
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Plan_To_Node_Compilation.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["not_asked", "asked", "disposition", "pending", "context records"]
negative_constraints:
  - Do not offer a not_asked row to WorkNode creation as a change.
  - Do not add not_asked or any other value to SP-258's closed disposition set.
  - Do not define WorkNode creation here; Plan_To_Node_Compilation owns it.
  - Do not let a not_asked row supply a default, create an answer or clear a blocker.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-041, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Decision_Policy.md#DP-032

### SCA-021 - Two Tiers, Model-Agnostic, Configured Effort Kept

```yaml
plan_unit_id: SCA-021
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Scout uses two model tiers, named as tiers and never as models: a cheap tier for search, cataloguing and extraction, and a smart tier for judging implementations. Tiers are settings, and the user brings their own models; which model and route a tier resolves to is owned by Models_System. Scout is model-agnostic: no budget, batch, reading limit or call count is sized from one model's token counts or timing. Speed comes from structure, less for a model to write or decide, more done by code and less duplicated work, never from a faster or smarter model, from parallel workers or from lower effort. No Scout component lowers a tier's configured effort on its own; each tier resolves to a registered variant through Models_System like any other caller, and any clamp Models_System applies is recorded and shown in the card's evidence."
gui_related: false
gui_classification_reason: Tier rules are runtime policy; tier settings and their controls belong to Settings_System, Models_System and FinalGUI.
split_recommended: false
depends_on: [SCA-001]
unblocks: [SCA-007, SCA-022, SCA-023, SCA-024]
acceptance_criteria:
  - Every Scout model stage names the tier it runs on, cheap or smart, and never names a model.
  - Judging runs on the smart tier; search, cataloguing and extraction run on the cheap tier.
  - No Scout budget, batch size, reading limit or call count is derived from one model's token counts or timing.
  - No Scout component lowers a tier's configured effort on its own.
  - Any effort clamp Models_System applies to a Scout call is recorded and shown in the card's evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: model_coupling_or_effort_drop
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Models_System.md
  - Plans/Settings_System.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
preserved_exact_tokens: ["cheap tier", "smart tier", "model-agnostic", "Tiers are settings", "configured effort"]
negative_constraints:
  - Do not name a model in a Scout contract, budget or limit.
  - Do not lower a tier's configured effort on its own to save time or budget.
  - Do not count a faster model or more parallel workers as a Scout optimization.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/Models_System.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Models_System.md#MS-044, ContractName:Plans/Models_System.md#MS-115, ContractName:Plans/Settings_System.md

### SCA-022 - Judges Exist Only In Tests

```yaml
plan_unit_id: SCA-022
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "Judges exist only in tests and experiments. Production has no judges: a judge here is anything that grades Scout's output. The Judging stage (SCA-007), whose card-writing model SCA-001 and SCA-011 call the judge, grades nothing. Graders, answer keys, key facts and their scores exist only in Scout's tests and experiments, where they measure how many plan-changing facts reach the cards. No production stage reads an answer key, a test key, a grader's verdict or a test score, and no production output depends on one. A plan-changing fact, for testing, is one a planner who did not know it would make a different or worse decision about a plan unit."
gui_related: false
gui_classification_reason: The test boundary is process specification with no user-visible surface.
split_recommended: false
depends_on: [SCA-003, SCA-021]
unblocks: [SCA-024]
acceptance_criteria:
  - No production Scout stage runs a grader or reads an answer key, test key, grader verdict or test score.
  - Test measures (plan-changing facts kept, homes reached) are produced only by test harnesses.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_key_leakage
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/Automated_Testing_System.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["Judges exist only in tests", "Production has no judges", "plan-changing"]
negative_constraints:
  - Do not run a judge or grader in production.
  - Do not let a production stage read an answer key.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Automated_Testing_System.md

### SCA-023 - No Reading Caps That Starve Coverage

```yaml
plan_unit_id: SCA-023
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "No Scout cap may starve coverage, reading caps included (No reading caps that starve coverage). The depth setting (SCA-004) is the only bound on how much Scout reads for a feature. Any other cap in Scout exists only to stop a waste loop (Caps only stop waste loops), such as unbounded repairs or retries, and a cap that stops a run is named in the run's stop reason (SCA-024). A structural cap that limits how many products, pages, claims, homes or cards Scout considers for a reason other than the depth setting is a defect. Render folds (SCA-010) and the phone-view ceiling are not caps on coverage: they fold what is shown behind a tap, count a card still over the ceiling, and never drop or truncate a quote."
gui_related: false
gui_classification_reason: Coverage rules are process specification with no surface of their own.
split_recommended: false
depends_on: [SCA-004, SCA-021]
unblocks: [SCA-024]
acceptance_criteria:
  - The depth setting is the only bound on products read per feature.
  - Every other cap is a waste-loop stop, and a fired cap is named in the run's stop reason.
  - The must-ask cap (SCA-015) bounds which cards are asked, never which claims are read or which cards are written.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: coverage_starvation
reasoning_tier: high
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md
preserved_exact_tokens: ["No reading caps that starve coverage", "Caps only stop waste loops"]
negative_constraints:
  - Do not cap reading, routing or card writing for any reason but the depth setting.
  - Do not let a fired cap go unrecorded.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

### SCA-024 - What Scout Measures And What Stops It

```yaml
plan_unit_id: SCA-024
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "For every plan, Scout records per stage: the tier, the number of model calls, the generated tokens with reasoning included, the serial seconds, the repairs, and the stage's terminal state; and for the run, the same totals, the number of products, pages, claims and cards, the number of cards asked and not asked, and the reason the run stopped. Time is reported as serial work hours. One worker's serial hours are the measure; at most two lanes may run side by side, a cheap lane that catalogues and extracts and a smart lane that judges, each one serial worker, and each lane's serial hours are reported. A run stops when every stage has completed; when a stage fails in transport or exhausts its bounded repairs, in which case the run is sealed with the reason recorded and the deck rendered from the last stage that completed; when quota runs out, in which case the run pauses until the reset and resumes or is sealed as paused, never as done; or when a waste-loop cap fires (SCA-023). The answer stage does not start for a foundation plan or plan part whose hard cards exceed 6 until the count has been reported as SCA-015 says. Usage capture for Scout's calls is owned by usage-feature: every Scout model call gets one UsageRecord under UF-090's Scout competitive analysis purpose, with the Scout run as the run and the plan it reads in its lineage, even when no chat thread is involved."
gui_related: false
gui_classification_reason: Measurement and stop conditions are process specification; their display belongs to the usage and research reporting surfaces.
split_recommended: false
depends_on: [SCA-002, SCA-015, SCA-021, SCA-022, SCA-023]
unblocks: [SCA-025]
acceptance_criteria:
  - Every stage records tier, calls, generated tokens including reasoning, serial seconds, repairs and terminal state.
  - Every run records totals, counts of products, pages, claims and cards, cards asked and not asked, and its stop reason.
  - Time is reported as serial work hours, per lane when two lanes run, and no lane runs more than one worker.
  - A failed stage seals the run with its reason recorded and renders the deck from the last completed stage.
  - A quota stop pauses or seals the run as paused with its reason recorded; a paused run is never reported as done.
  - A saving in serial time claimed for a change is read on generated tokens against the same deck's base receipt; a time fall with tokens flat or up is credited to the server, not to the change.
  - Usage records for Scout's calls come from usage-feature, one UsageRecord per model call under UF-090's Scout competitive analysis purpose with the Scout run as the run and the plan it reads in its lineage, and no Scout usage ledger exists.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unmeasured_run_cost
reasoning_tier: medium
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
  - Plans/usage-feature.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/cost2/RESULTS.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/r4page/verdicts.json
preserved_exact_tokens: ["serial work hours", "generated tokens", "two lanes", "One worker"]
negative_constraints:
  - Do not report parallel wall time as a speed gain.
  - Do not end a run without a recorded stop reason.
  - Do not create a Scout usage ledger; usage-feature owns usage capture.
owner_hints: [Plans/Scout_Competitive_Analysis.md, Plans/usage-feature.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/usage-feature.md#UF-090

### SCA-025 - Tunable Parameters Owned By Scout's Experiments

```yaml
plan_unit_id: SCA-025
unit_type: requirement
status: draft
owner_doc: Plans/Scout_Competitive_Analysis.md
canonical_text: "The following are tunable parameters owned by Scout's experiments and filled in later; this owner names them and fixes none of their values: the prompt text of every model stage; how many features, search terms and questions the questions stage produces, and how many questions each depth setting uses; the extraction kinds; how claims are packed into judging calls; the tier of routing, conflicts and label; the phone-view word ceiling and any per-card fold limit; the number of deciding quotes an option keeps; the label stage's batch size and output form; the repair limit per call; and the waste-loop caps. A value enters this owner only when Scout's experiments settle it with a measured result, cited in Section 8. Settled and no longer tunable: the phone view shows the judge's own deciding quotes, with no model re-pick and no code picker (SCA-011, card SC12); the full-run document list skips the six logs and indexes and merges three tiny pairs (card SC10, Section 8); the render folds in SCA-010 fold the other products' approaches and heading paths behind taps. Still open as tunables: how claims are packed into judging calls, and whether routing runs on the cheap lane for a plan, each until a live run passes its pre-set line on a fair test (Section 7)."
gui_related: false
gui_classification_reason: Tunable parameters are process specification with no user-visible surface.
split_recommended: false
depends_on: [SCA-024]
unblocks: []
acceptance_criteria:
  - Every parameter still open is named in this owner and none has a fixed value here; a settled choice is stated as a rule, not as a tunable.
  - A value added later cites the measured result that settled it.
  - No tunable value is sized from one model's token counts or timing (SCA-021).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: premature_tuning_lock
reasoning_tier: medium
context_scope: scout_competitive_analysis
implementation_surfaces:
  - Plans/Scout_Competitive_Analysis.md
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/codepick2-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v5-HANDOFF.md
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py
  - /mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/cost2/RESULTS.md
preserved_exact_tokens: ["tunable parameters", "filled in later"]
negative_constraints:
  - Do not put prompt text in this owner.
  - Do not fix a tunable value without a cited measured result.
  - Do not size a batch, a call count or a lane split from one model's tokens or timing.
owner_hints: [Plans/Scout_Competitive_Analysis.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md

## 3. Contracts, Schemas, Events, Or Data Shapes

No strict schema or fixture pack is registered for this owner yet. This section fixes field meaning; the schema, its fixtures and their validator registration are a separate companion task.

### Claim

A claim (SCA-005) holds: claim id; verbatim text; page; heading path; product; URL; snapshot time; date or version; extraction kind. Its text is copied by code from the captured page and never rewritten.

### Card

A card (SCA-008, SCA-009) holds: title; sections (PlanUnit ids with an optional position suffix); feature; ask; question; options[] (at least two), each with id, letter, label, stance (`keep ours`, `borrow` or `adapt`), gets, costs, cited claim ids and deciding claim ids, the judge's own marks at judging (SCA-011); recommendation, with option letter and label, why, confidence and what would change the call; analyst's call; optional doubt; optional unknowns; the count of routed claims no option cites, by product. A rendered card adds its phone view and desk view (SCA-010) and any conflict flags (SCA-012).

### Card identity

The pair (finding identity, question fingerprint) of SCA-013, with the fingerprint's basis (normalized question, normalized option labels in order, the normalization's name `collapse-whitespace-v1`) stored beside it.

### Deck header

A deck header holds: the run it came from; the number of cards; the number of plan sections without a card, by reason (at least keep ours and no outside evidence); the number of quotes shown on phone views and folded behind taps; and the conflicting pairs with their card headings.

### Must-ask label

A label row holds the card identity, one label from `data_safety`, `security`, `cannot_undo`, `user_visible`, `cost`, `decision_log` or `none`, and the cap stage's result for the card: asked or not asked, with the placement reason when the cap could not place it, or, for a card the deck's preparation recorded as already settled, its visible reason and exact binding source (SCA-015).

### Decision record row

One JSONL row per card in `<converted plan dir>/<plan>.decisions.jsonl` (SCA-019, SCA-020):

| Field | Meaning |
|---|---|
| `decision_id` | The record id. |
| `source` | `scout:<deck>/<card n>`. |
| `plan_unit_ids` | From the card's sections. |
| `spans` | The converted plan's unit sentence ids for those units. |
| `answer_text` | The owner's answer; absent on a `not_asked` row. |
| `answered_by` | Who answered; absent on a `not_asked` row. |
| `answered_at` | When the answer was recorded. |
| `supersedes_text` | The plan text the answer replaces. |
| `recommended_option` | The card's recommended option. |
| `followed_recommendation` | Whether the answer chose the recommended option. |
| `evidence_claim_ids` | The claim ids the card cites. |
| `finding_ref` | The card's finding identity (SCA-013). |
| `fingerprint` | The card's question fingerprint (SCA-013). |
| `scout_version` | The Scout version that produced the card. |
| `asked` | True when the cap selected the card and it was presented; false for a `not_asked` card. |
| `disposition` | The card's SP-258 disposition: `pending`, `approved`, `denied` or `denied_with_changes`; absent when `asked` is false. How Accept all suggested answers is recorded belongs to Typed decision cards (PWIZ-133). |
| `not_asked_reason` | The reason SCA-015 records for a card that could not be placed or was already settled, from its label row; absent on every other row. |
| `settled_by` | The exact binding source of an already settled card, from its label row; absent on every other row. |

### Run measurement

Per stage: tier, calls, generated tokens including reasoning, serial seconds, repairs, terminal state. Per run: the same totals, lane hours when two lanes run, counts of products, pages, claims and cards, cards asked and not asked, and the stop reason (SCA-024).

### Event candidates (disposition: not registered)

No Scout event family is registered. Event names and payloads are deferred to explicitly authorized runtime work and to the event owner in `Plans/Contracts_V0.md`.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Contracts_V0.md

## 4. Integration Surfaces

| Surface | Integration | Owner of surface |
|---|---|---|
| Typed decision cards | The asked cards, presented in the typed decision cards panel with its four response types and Accept all suggested answers (PWIZ-133) | `Plans/Planning_Wizard.md` |
| Assistant Chat | The decision artifact and the questionnaire reuse | `Plans/assistant-chat-design.md` |
| Decision Log | Dispositions of Scout cards and their re-ask suppression | `Plans/Decision_Log.md` |
| External Research | The research capability Scout's cards and budget sit within; finding classes; budget admission | `Plans/External_Research.md` |
| Planning Wizard | Where a Scout run sits in a planning run; answered cards into topics, amendments and Approve And Build | `Plans/Planning_Wizard.md` |
| Planning Ledger | The question registry an asked card is counted in | `Plans/Planning_Ledger_System.md` |
| Plan To Node Compilation | WorkNode creation reading rows answered by an explicit owner action as changes and not-asked rows without settled_by as context records (PNC-041) | `Plans/Plan_To_Node_Compilation.md` |
| Models and providers | Resolving the cheap and smart tiers to models and routes; effort | `Plans/Models_System.md` |
| Usage | Capture and attribution of Scout's model calls | `Plans/usage-feature.md` |
| Settings | The depth setting and the tier settings | `Plans/Settings_System.md` |
| Storage | Captured pages, passages, judgments and the decision record | `Plans/storage-plan.md` |
| FinalGUI | Visual presentation of the phone view and the desk view | `Plans/FinalGUISpec.md` |
| Decision Policy | Deterministic defaults and the "no human in the loop" rule | `Plans/Decision_Policy.md` |

Subject-matter owners are recipients, not integration points: an answered card is delivered to the owners its sections name, and each keeps its own gate, acceptance criteria and validation surfaces. This owner never edits another owner's canon.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/External_Research.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Models_System.md, ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md

## 5. Validation And Acceptance

Static validation for this owner is PlanUnit indexing only (`python3 scripts/pm-plan-index.py validate`) until a schema and fixture pack is added as a companion task. No validator in this owner checks runtime behaviour.

Runtime proof remains NOT_RUN: no Scout run, card presentation, cap selection, decision record export or WorkNode reading is executed by this owner's validation. Scout's tests measure quality with graders and answer keys that production never reads (SCA-022): how many plan-changing facts reach the phone view, how many reach their audited homes, how many decisions the deck covers, and, for the phone view, how many shown reasons rest only on the shown quotes (a blind reader answerability check) together with the share of shown quotes that bear on the card's choice. A claimed saving in serial time is read on generated tokens against the same deck's base receipt. Those measures belong to Scout's experiments and are cited in Section 8 as source lineage, never as product promises.

The order of Scout's tests is fixed by its owner: tune, then check quality, then run plans from outside Puppet Master, then a model and effort sweep, then a full run over Puppet Master's plans. Tuning is not finished when this document is written.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Automated_Testing_System.md

## 6. Plan-To-Node Readiness

This owner is specification-only: `node_compile_hint` on every unit sets `create_worknodes: false` and `create_nodeseeds: false`. No WorkNodes, NodeSeeds, candidates, executable build queues or activation receipts are created. How WorkNode creation reads the per-plan decision record is readiness metadata here and is owned by `Plans/Plan_To_Node_Compilation.md`. PNC-019 and other runtime readiness blockers are neither unlocked nor claimed.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Plan_To_Node_Compilation.md

## 7. Deferred, Retired, Compatibility, And Non-Goals

Non-goals: Scout is not a decision authority, not a judge in production, not a digest, not a second decision surface, not a disposition store, not a usage ledger, not a model router and not a settings store. It does not rank models: every time and quality figure it records belongs to one run and the tiers that produced it. It does not answer a card, resolve a conflict or apply an unasked card. It does not use parallel workers or lower effort to go faster.

Retired: model-written summaries of claims ("briefs") are retired as a stage, because facts died there. The model re-pick of phone-view quotes and every code picker over phone-view quotes are retired: the phone view shows the judge's own deciding quotes only (SCA-011, card SC12). Folding the other options' quotes stays retired for the desk face: it lost 29 to 46 plan-changing facts in tests (Section 8).

Deferred to explicitly authorized future work:

- the competitor and feature catalog, built once per project and grown feature by feature as features come up in the planning wizard or the PRD builder, with later looks small and cheap against a warm cache;
- the scanner that works in passes that zoom in, from products to their features to issues, pull requests, changelogs and user feedback;
- the two lenses, current state with recent releases and historical lessons from big issues and past mistakes;
- background runs that alert the user when new features appear across their competitors;
- validation of the feature census that splits plans into features and capabilities;
- the guard threshold for website and user-facing plans, which the cap decision does not yet state;
- confirmation of the decision record's location with the owner of plan conversion, and the exporter that writes it, to be built when the pilot plan is named;
- a strict schema, fixtures and validator registration for Section 3;
- Scout event families and payloads;
- every tunable parameter still open in SCA-025: how claims are packed into judging calls, and whether routing runs on the cheap lane for a plan.
- a live duplicate arm: no same-choice fix has run live on a deck; each candidate must first pass an independent check under the existing evidence standard, inside the request's remaining review rounds with no round added (synthesis D877, pm-mail 1219234150-e7b4, after Jared removed the required Sol review on 2026-12-19), then run live, then pass a blind same-choice count at the bar of at most 2 pairs a deck with no fact lost. Until then SCA-013 keeps both cards as written and the blind count is reported only.
- a fair test of sharing extraction across plans: the one-bed census that fired its kill line read one storage plan's pages, so it does not show the idea fails on each plan's own pages; a fair test needs outside-plan sourcing first, then a run on each plan's own pages.
- the thin-card fold and repeated deciding quotes as pointers on the desk face: with the thin-card fold the stack cut 23% of face words and lost 1 face fact over 13 decks (0 on the phone); adding the pointers cut 30% and lost 3 facts (3 on the phone, 19 audited homes). Either returns only if a re-measure shows no fact lost, or a blind reader check shows answers hold with the fold in place and no audited home lost.
- the moonshots NM and WM: NM moved about half a deck's cards to a ledger and showed 4 to 11 fewer plan-changing facts a deck on the phone (86 fewer over 13 decks); WM rewrote decks as 764 plan-sentence edits for 894 cards. Neither is adopted; AM and FM must first pass an independent check under the existing evidence standard, inside the request's remaining review rounds with no round added (synthesis D893, pm-mail 1220000831-e085, after Jared removed the required Sol review on 2026-12-19), before any live run. A moonshot returns only through a live run that shows no fact lost on the phone.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Plan_Document_System.md

## 8. Source Lineage And Governance

Source lineage for this owner is the Scout experiment campaign of October to December 2026 and its briefs, each cited by path and SHA-256 as read on 2026-12-04:

| Source | SHA-256 |
|---|---|
| `/mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/BRIEF.md` | `0ad440829354a4e2e759e8bbd484a86da3539d7cbbfaa36912fe37010b183c10` |
| `/mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/PHONE-VIEWS-2026-11-29.html` | `8799c315eada274326c5044691195438fe206829d55072385e0dceafdeee3540` |
| `/mnt/Cursor/share/puppet-master/2026-11-24-scout-new-approaches/DECK-v2-run1.md` | `a26895c9600d49149853af8c695a6e6e417a90e7e4e344c9c75374c87d7faa2f` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/BRIEF.md` | `e7ddd8e492070f6a149f18cfd5dc8e1998b8c2e5989e071c2fefbb077d1611fa` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/STATE-SCOUT.md` (appended to after this reading; hash is the 2026-12-04 snapshot, not a frozen file) | `05eb8c5913cef5a133f146bca7bc69bdfbffdee50e7c7c7075fa91a14ea47280` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/answerloop/deck.py` | `de361fc3acb547af9719028cfd18559ebbec6bab2d17ea6278fc60ecdfd072b8` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/mustask/__init__.py` | `dfdfe9d0f0dcd5b2966d923a9b48e983ab63d37e5e26280224a91641e0d3baa6` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/cost2/RESULTS.md` | `6990e20ffd208528180c70ce6b13f6607a25b16067541a4fc98115aabff034fb` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/r4page/verdicts.json` | `7e4eabcdf8e67302a6ecd03cc5651b15627a3eb513482603e65dd98d6d0cd622` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v5-HANDOFF.md` | `f93bb5582138b273ac483cc5e8730def8bd678580eb3491273beb46aae9a6ae8` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/v6-HANDOFF.md` | `ef7003affa86e13a77247bb0a41c023880237aad323e643f552d409e9fdd03bf` |
| `/mnt/Cursor/PM-Experiments/bsd-pilot-20261025/scout-v3/t10/codepick2-HANDOFF.md` | `afdb352d60e0ab5ee162ca6b6e6c6b72dbb8fdb4b57705bea251d458c36ac125` |

These paths are experiment records outside this repository, kept there per the repository's evidence rules.

### Lead rulings for review (2026-12-04)

Two leads ruled on the 18 ownership overlaps this draft raised (pm-build-coord, pm-mail 1204005735-6834; opus-typed-decisions, pm-mail 1204005858-a381). Reviewers check the draft against these rulings. An objection to A goes to Jared through opus-typed-decisions. No thread owns a Plans document, so Scout makes its cross-document edits itself in the combined landing, and the named leads confirm them (pm7-build, pm-mail 1204012100-3aec).

- **A. External_Research.** Scout is a sibling owner. ERS-001 gains one scope line in the combined landing: research topics stay with External_Research, and product-borrowing decisions are Scout's. Scout cites External_Research for sourcing, provenance and budget accounting, and states its own stages, inputs (it may read Decision Log sections), finding classes, concurrency and review where they differ. Confirmed: this is opus-typed-decisions' ruling, and pm7-build names opus-typed-decisions for External_Research.
- **B. The card (Jared answered A on 2026-12-07).** The card shape is Typed decision cards (Plans/Planning_Wizard.md#PWIZ-133), a section of Plans/Planning_Wizard.md that lands with this document, under Plans/Decision_Log.md#DL-2624. DL-2624 records Jared's answer A to card CARDS-1 on 2026-12-07 and changes the 2026-09-09 rule of DL-036; ACD-467 (Plans/assistant-chat-design.md) and PWIZ-027 follow it in the same landing. Its points: two or more options with what you get and what it costs, an evidence block, a suggested answer, one explicit Accept all suggested answers action that never applies on silence, and not_asked kept apart from a presented card that is still pending. SCA-008 (options with gets and costs), SCA-010 (the desk view's evidence), SCA-017 and SCA-020 (accept-all, and not_asked against pending) rely on it, and this document defines no batch accept of its own. Before Jared's card, both leads framed accept-all as one explicit click with two guards: it never applies on silence, and it never covers a hard card (data_safety, security, cannot_undo) (pm-build-coord, pm-mail 1204012405-2d20). The card Jared answered showed only the first guard. Jared answered that second guard on card ACCEPT-ALL-1 with A, through synthesis on 2026-12-19 (Plans/Decision_Log.md#DL-2624): Accept all suggested answers never answers a hard card, every hard card is shown and is answered card by card (SCA-017), and PWIZ-133 states that rule once.
- **C. Storage.** The per-plan decisions.jsonl is a pm export of the SP-258 dispositions, never a second store; SCA-019 now says so. Per SP-339 the export is written on request, never kept as a live file. Confirmed by pm-ea-lead (pm-mail 1204022335-85af) and pm-closure-lead (1204022314-e609), with two points from pm-ea-lead. The export written on request is not an EventRecord, so it needs no change to the event authority's census, registry or edition; a producer that ever publishes these dispositions as events must first be admitted through the event authority. SP-258's disposition set is closed (pending, approved, denied, denied_with_changes), so a card the cap left unasked is recorded with asked false and no disposition (SCA-019, SCA-020, Section 3), and that set stays as it is. pm-ea-lead checks the landing's final head for event-authority pins. worknode-lead confirmed the flow (note D) and stages its own correction to the WorkNode format's record fields, asked plus the SP-258 disposition in place of a status field, separately; this document's fields do not change (pm-mail 1219210700-d00d).
- **D. Flow.** Answered cards enter the plan through the Planning Wizard amendment path (PWIZ-027, PWIZ-010), and not_asked cards without settled_by travel in the ApprovedPlanPack as context records, which WorkNode creation reads under Plans/Plan_To_Node_Compilation.md#PNC-041 as context on each WorkNode their plan_unit_ids touch, never as a change, a re-ask or a dispatch. PWIZ-027, PWIZ-010, PNC-041 and the QMAX row are edited in opus-typed-decisions' combined landing, not by wizard-practices. Confirmed by worknode-lead from the WorkNode side (pm-mail 1219210700-d00d), which also raised the two points this landing settles: Plan_To_Node_Compilation had no rule for these rows, now PNC-041, and an open finding in the pack could fail PWIZ-012's zero-unresolved check, so not_asked rows are context records rather than findings (synthesis D796, pm-mail 1219210810-1de9).
- **E. Question ceilings (settled).** Following the Grill Me precedent in QMAX, Scout's must-ask cards are an additive extension on the one shared question counter, with Grill Me's charge-point rules. The first limits (at most 6 per foundation plan part, about 15 for website and user-facing plans, as Jared confirmed) were replaced on 2026-12-05: Jared chose to be asked every hard card (pm-build-coord, pm-mail 1205195922-a2ce) and gave soft cards their own allowance of up to 10 per plan part (pm-mail 1205205529-e44d). On 2026-12-19 he clarified that rule through synthesis (D858; his words are in Plans/Decision_Log.md#DL-2624): duplicates, existing rules and routine engineering choices are resolved first, leaving only genuinely new data-loss, security and irreversible decisions for individual confirmation. SCA-015 applies it to every deck through one preparation rule, ordinary plans included (synthesis D877, pm-mail 1219234150-e7b4); no technical choice becomes a Scout card already (PWIZ-115). The hard-card guard holds when the counter runs out, so Grill Me's exhaustion rule never drops a hard Scout card (pm-build-coord, pm-mail 1204012405-2d20, which drops its two-budgets default). SCA-015 now says so. QMAX gains one row, QMAX-021 (Plans/Assistant_Plan_Runtime.md), in this combined landing; wizard-practices does not edit it. Since 2026-12-05 the shared counter no longer limits Scout's soft cards either: Jared asked for separate slots, so the 10 soft slots are not eaten by the shared counter, and QMAX keeps its other rules (pm-build-coord, pm-mail 1205213103-f98f). That supersedes the earlier rulings that soft cards get the smaller of the cap and what is left of the counter (pm-build-coord, pm-mail 1204015947-f47a; opus-typed-decisions, pm-mail 1204021421-ce14). A soft card a section cannot fit for any other reason stays listed as not asked, with its reason, and in Puppet Master's own plan conversion is reported to the program coordinator. QMAX-001 to QMAX-016 already run one shared counter across participants; Puppet Master's own plan conversion has no Grill Me, so Scout keeps the whole cap there; unasked soft cards travel in the ApprovedPlanPack as context records (Plans/Plan_To_Node_Compilation.md#PNC-041) and are never dropped.
- **F. Tiers.** Scout follows Models_System like every other caller: cheap and smart map to registered variants, and any clamp is recorded and shown in the card's evidence. "Never lower effort" is the rule for how the project's own threads run, not a product rule. Applied to SCA-021 (pm-build-coord accepted, pm-mail 1204012405-2d20): no Scout component lowers a tier's configured effort on its own, and "Never lower effort" is gone from its title and preserved tokens. Confirmed by thinspec-fix, Models_System's owner until about Dec 12 (pm-mail 1204152909-c44b, corrected by 1204152916-62e6): Models_System gets no edit, because MS-002 makes it the single source whose anchors consumers cite, so a list of its callers there would be the only one of its kind. SCA-021 instead cites the anchors it relies on, Plans/Models_System.md#MS-044 (variants) and #MS-115 (requested and effective effort; a clamped effort never becomes a silent support claim), and keeps its sentence that any clamp is recorded and shown. The tier settings themselves belong to Settings_System. SCA-007, which runs judging on the smart tier, cites #MS-044 the same way.
- **G. Decision_Policy.** A Scout card weighs a change to plan text against keeping it, and its keep option is that text. A card that is not asked leaves the text standing as the owner's stated intent, not as a default, where the text states that intent explicitly and completely; that is not section 6.2 missing user intent. Where the text a card cites leaves the owner's intent genuinely missing, the gap is a required clarification under Plans/Decision_Policy.md#DP-032 and section 6.2, captured in needs_user_clarification, and under section 6.3 it blocks Approve And Build and Start Run until it is resolved (PWIZ-038), whether or not the card was asked. A not_asked suggestion never supplies a default, creates an answer or clears a blocker (synthesis D796, pm-mail 1219210810-1de9, settling worknode-lead's point in pm-mail 1219210700-d00d). Plans/Planning_Wizard.md#PWIZ-133 states the rule once, and SCA-020 applies it. This replaces the candidate's earlier note that Scout cards are section 6.2 missing user intent.
- **Must-ask label definitions.** pm-build-coord (pm-mail 1204022235-c1e3) rules that a hard category applies only when the card's options differ in that risk, as in PWIZ-115; SCA-014 now says so. A plan part, for the cap, is a planning section recorded before questions: the program coordinator confirmed that Jared gave each section its own allowance and that the question he answered said per section, and reading a part as a group of the program build map, as an earlier draft did (pm-build-coord, pm-mail 1219210725-b816; synthesis D795, D796 and D802; pm-mail 1219210613-ddad, 1219210810-1de9 and 1219212135-298b), was a lead's interpretation (synthesis D837, pm-mail 1219220749-d9f9). Jared's own cards SCOUT-CAP-2 and SCOUT-SOFT both speak of sections, and neither mentions compiler groups (synthesis D847, pm-mail 1219223700-90f5). Build groups change when the plans are recompiled and cannot anchor an ordinary user's soft question counts (WorkNode creation's lead, synthesis D827, pm-mail 1219215815-d804), so the owner document is a section's stable boundary: Scout's measured decks are one per owner document, and a stable plan unit id points to its owner document in the plan index whatever the compiler's grouping (synthesis D829, pm-mail 1219220220-593a). The owner document stays the default everywhere; in Puppet Master's own plan conversion an exception needs a section map explicitly approved and fixed before that deck, and none is approved (D837, D847); this replaces the interim in which every soft card waited for an approved build map snapshot (D814 item 8, pm-mail 1219214308-c57c). The build maps measured so far stay measurements only: the Dec 4 map with 445 groups, on which Scout's Dec 4 and 5 counts were made, so Scout's measured ids L0-11/1, L0-11/2 and L24-35/1 are groups of that map; map v1 of Dec 6 from the Plans index at snapshot 6709f667, with 450 groups and 7,934 product units (/mnt/Cursor/PM-Experiments/build-coord/map/out/table.json, SHA-256 c66703ceeac5135c74e57db58878d2ca1fe0fe31feada981adf0161e00fc5802, and parts.json beside it, SHA-256 f234cbb85f03df1bb7cb0d0e6b8edf96a3f99c0fa3479da693150a4f3aa26a23; pm-build-coord, pm-mail 1219210352-95fd); and a measurement at Plans db803922ad with 454 groups and 7,978 product units (pm-build-coord, pm-mail 1219211243-5508). A count is never carried from one of them to another, or from a group to a section. A card whose cited units fall in more than one section shows every section it touches and counts once, against the primary owning unit recorded for it before questions, by the Planning Wizard's deck preparation for an ordinary plan (D847), and how often cards cross sections is measured before that rule changes (D814 item 6, kept by D829 and D837). A soft card that cannot be placed is not asked, with its placement reason visible, and is never pending, which is only for asked cards (synthesis D831, pm-mail 1219220329-d81e). For an ordinary plan the guard's count goes to the owner (D831, D847), and the program coordinator and any section map stay conversion machinery outside that rule (D831). Synthesis's mechanical checks at /mnt/Cursor/share/puppet-master/2026-12-19-scout-typed-cards/checks794 (group796.py and test_group796.py) test the earlier build-map binding.
- **H. Usage.** usage-feature gains a Scout purpose in UF-090's attribution list in the combined landing. Confirmed by thinspec-fix, usage-feature's owner until about Dec 12 (pm-mail 1204152909-c44b), with one change: UF-090's purpose list adds "Scout competitive analysis", whose lineage is the Scout run and the plan it reads (the Goal, Plan, thread, run and agent lineage, with the Scout run as the run), so its search, extraction, routing and judging calls each get one UsageRecord even when no chat thread is involved. UF-090's existing criterion, that every listed purpose preserves exact parent and operational lineage, then covers Scout with no new criterion. thinspec-fix's K4 criteria batches touch none of these units, so the two landings do not conflict. SCA-024 cites Plans/usage-feature.md#UF-090 and says the same.
- **PWIZ-115 (wizard-practices, pm-mail 1204010616-c3aa; on main).** Technical choices (how to build, which library, pattern or test) never go on the user's cards: the planning run settles them by evidence, research, a trial or a safe default, so a Scout card never asks one. A risky choice (PWIZ-012) still goes to the user as a plain decision, even with a technical side. SCA-015 and SCA-017 fit as drafted, and SCA-015 cites Plans/Planning_Wizard.md#PWIZ-115.

### Measured basis (source lineage only, not product promises)

- **Time follows generated tokens.** On the model Scout was tuned on, time follows generated tokens with reasoning included, with almost no fixed per-call cost, so speed comes from fewer decisions and fewer passes rather than shorter prompts (share `BRIEF.md`, "What drives time").
- **The base projection.** One plan bed costs 5.23 serial hours over 37.5 calls and 893,209 generated tokens: extraction 1.23 hours, routing 1.52, judging 2.26 and the model re-pick 0.22. Over 96 plans that is 502.0 serial hours (`cost2/RESULTS.md`, section 1).
- **The two-lane split.** Extraction and routing on a second lane price at 263.7 hours for 96 plans, with the cheap lane at 2.75 hours a bed against the smart lane's 2.48 (`cost2/RESULTS.md`, short version).
- **The full-run scope.** The full run skips six logs and indexes and merges three tiny pairs, so it reads 87 documents and drops to about 455 hours; the test set lost none of its facts or decisions (`r4page/verdicts.json`, "4 full-run time").
- **The target.** The target for all Puppet Master planning work, conversion plus Scout, is 72 to 96 hours on one thread (share `BRIEF.md`); Scout's share at the Read setting is about 30 minutes per plan (`scout-v3/BRIEF.md`).
- **The cap.** The must-ask cap of 6 per foundation plan or part and about 15 for website and user-facing plans, the guard, the absence of a digest and the decision record format were agreed on 2026-12-03 (`STATE-SCOUT.md`, entries "CARD CAP", "CAP CONFIRMED" and "WORKNODE-LEAD"), and on 2026-12-05 the cap became every hard card plus up to 10 soft cards per plan part (note E); every card of the v5 decks was a borrowing, so a digest would have been empty by construction.
- **The phone quotes.** On 9 decks with a model re-pick, a code ranker folded at 601 words showed 252 plan-changing facts and 208 homes against the re-pick's 222 and 186, for 13% more words (`r4page/verdicts.json`, "1 phone swing"). On the 3 fresh v6 decks it again beat the re-pick, weakest deck 27 facts and 21 homes against 25 and 18 (`STATE-SCOUT-20261210.md`, 2026-12-04T18:24Z). A blind check on one fresh deck then split: answers held (22 correct, 0 wrong of 33) but the share of shown quotes bearing on the choice fell to 0.70 against the judge's 0.85, so no code picker passed every pre-set line (`STATE-SCOUT-20261210.md`, 2026-12-04T23:19Z). Jared chose the judge's own quotes only (card SC12, 2026-12-05).

- **The live phone arms.** A model re-assembler gained 3 facts at the same length on one deck but spent 121,773 scoring tokens against the re-pick's 97,613, over its kill line (`STATE-SCOUT-20261210.md`, 2026-12-04T19:41Z). A prompt arm that widened the recommended option's quotes lost 8 facts over 3 decks, worst deck 22 under its floor of 23 (`STATE-SCOUT-20261210.md`, 2026-12-04T18:24Z). A settle-prompt arm missed its own line: 141 settle rows against 180, 2 defaults of 3, 69 rejected facts against 35 (`STATE-SCOUT-20261210.md`, 2026-12-04T19:41Z).
- **Long decks.** Over 13 decks (749,048 face words, 304 face facts), folding the other products' approaches behind one tap with one heading path per run cut 17% with nothing lost; adding the thin-card fold cut 23% and lost 1 face fact; adding repeated quotes as pointers cut 30% and lost 3 (3 phone facts, 19 audited homes). Every fold of the other options' quotes lost 29 to 46 facts, and one pointer fold lost 191 (`r4page/verdicts.json`, "3 long decks"; `STATE-SCOUT-20261210.md`, 2026-12-03T06:10Z).
- **Duplicates.** No live duplicate arm has run. Offline, one community-packing arm failed its own line (4 of 11 known pairs together against a line of 5). Fourteen runs (76 calls) wait for a Sol recheck and live time; three arms are cleared and queued, five wait for a Sol recheck (`r4page/verdicts.json`, "2 duplicates"). Earlier blind checks found 11 true same-choice pairs among 74 suspected pairs on Sol decks and 5 among 37 on chain6 decks (`STATE-SCOUT-20261210.md`, 2026-12-03T23:25Z).
- **Packed judging.** On one 48-page deck, packing judging into 5 calls instead of 10 kept 29 of 33 core facts against the base's 31 (the line allows a loss of 2) at 63% of the time and 36% fewer tokens, but the phone fell to 17 facts and 11 homes against 20 and 19, and stayed below the base under the same code picks (`r4page/verdicts.json`, "4 full-run time"; `STATE-SCOUT-20261210.md`, 2026-12-04T00:19Z). No second run has earned a settle.
- **Cheap-lane routing.** Judging on a saved cheap-lane routing kept 33 of 33 facts and 20 of 20 decisions on one deck, with 5 calls and 3,830 serial seconds against 7 calls and 5,714 to 7,606 seconds; the two-lane price fell from 384 to 238 hours over 96 plans (`STATE-SCOUT-20261210.md`, 2026-12-04T19:28Z). One deck only; the routing itself reached 49 of 82 homes against 66 to 72.
- **Killed time arms.** Heading-path routing lost destinations on 1,315 claims at 1.10 times the route time (`STATE-SCOUT-20261210.md`, 2026-12-04T21:11Z). Disposition-first judging lost 18 facts (`STATE-SCOUT-20261210.md`, 2026-12-04T15:39Z) and its pointer form lost 9 with 1.76 times the tokens (`STATE-SCOUT-20261210.md`, 2026-12-04T22:08Z). One routing arm missed its home line at 65 of 82 against 66 to 68 (`STATE-SCOUT-20261210.md`, 2026-12-03T12:40Z). Dropping one judging call kept all 33 facts but generated 3% more tokens; its 14% time fall matches a server that took 17% less time a token, so it saves nothing itself (`r4page/verdicts.json`, "4 full-run time").
- **Re-pick failures.** The model re-pick failed in 2 of 7 runs (one transport failure, one memory dip): 5 interrupted attempts in about 30 seconds, then the deck kept the judged phone view. Every hardening option passed the same injected faults; the measured gains were a repair of 4,120 characters instead of 270,510, longer waits before giving up, a resumable pick, a fixed swallowed memory guard, and a pause on quota until its reset (`r4page/verdicts.json`, "5 re-pick failures"). With the judge's own quotes the stage is gone; the quota pause and the bounded-repair stop still guard every model stage (SCA-024).
- **Tool-batch install.** Jared chose install now and finish the rest next batch (card SC13, 2026-12-05); the batch installed in live the same evening with 97 of 97 rerun commands equal (`STATE-SCOUT-20261210.md`, 2026-12-05T20:24Z).

Planning lineage: this document was drafted in the share folder for the Scout thread and enters Plans/ together with Typed decision cards (Plans/Planning_Wizard.md#PWIZ-133) and Plans/Decision_Log.md#DL-2624; no v2 ledger is registered for it yet. Governance seal (Spec Lock, evidence bundles, plan graph, readiness artifacts) is a separate phase done only by an agent assigned to a reseal, after canonical inputs stabilize.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md
