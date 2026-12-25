# Shard 023: Product Onboarding and Guided Tour owner addendum (reconciled 2026-09-10)

Source: `Plans/Planning_Wizard.md`

Source lines: L1840-L2640

Source SHA256: `131c82d0bab75c67d2e72b4469a2fddcdffc8aaa4f07c1091006b8d3a23efaec`

---

## Product Onboarding and Guided Tour owner addendum (reconciled 2026-09-10)

This addendum supersedes PWIZ-017's four-screen/provider-first choreography and the 2026-08-31 seven-stage Onboarding and five-chapter Guided Tour proposal. PWIZ-021 through PWIZ-023 retain their PlanUnit identities and source refs while carrying the current design below. Product Onboarding is a distinct pre-application state machine owned here; Installation/Deployment, Server Claim/Bootstrap, Discovery/Pairing/Remote Access, provider installation/authentication, Project registration/content movement, Source Control, updates, backup/restore, and Doctor retain their own engines. Planning Wizard receives the final setup handoff but is not the Onboarding state store. `Plans/product_onboarding_contracts.schema.json`, `Plans/guided_tour_contracts.schema.json`, and their fixtures are downstream machine-contract consumers: Onboarding's predecessor seven/nine-stage and no-current-`simple_path` values and both predecessor tour controllers are migration inputs, not current authority. For Guided Tour, the September 3 correction below and PWIZ-023 own Chat-first/Planning-final, default restoration or explicit Keep, and safe-step resume. The tour schema materializes these static obligations through its closed Project-v3/application-v1 terminal-result union; historical Project results retain their exact shape, and the application result returns to No project chat on its captured Server/thread. Predecessor v2 values cannot override current obligations, and schema validity does not prove a durable adapter or native recovery.

### Product-design law — September 3 draft-first correction

Product Onboarding is a short, calm interruption of the live application, not a full-page substitute application or a provider-first gate. It uses one bounded modal over a theme-aware input-blocking scrim, clear outer margins, one dialog accessibility surface, focus containment, and exact Close/Escape return. Branches replace its interior; they do not create nested dialogs or duplicate owner Settings managers. The look choice's Adjust NieR button follows the same rule: it opens the Settings-owned NieR Mode editor itself as a panel inside the modal, and NieR choices made there stay a preview until the look is committed (`Plans/FinalGUISpec.md#F3-598`). The look the window starts in follows the start request's `source_surface` (DL-153): `first_run`, the window opening by itself because no Project exists yet, uses the Settings-resolved look from the first frame, with Basic Dark only as bundled fallback or pre-claim ephemeral state; `settings_rerun`, Run Onboarding Again, starts in the look on screen, NieR Mode included, preselected; neither changes a stored value (`Plans/FinalGUISpec.md#F3-520`). DL-257/Q22: the five-family look choice, its Adjust control, the header’s Look menu and the editor panel emit `ui.onboarding.choose_look`, a preview that dispatches no `cmd.theme.*` and no Settings transaction; the look is written only through the single Settings owner at its explicitly resolved admissible level; any Project own choice is applied at Project commit, and a Later/app choice never fabricates Project storage. Each scene has one dominant action and concise adult-language copy. DL-259 H2/FF-20: PWIZ-024’s New, Existing and Restore groups remain visible, with Existing’s local/online/device subchoices joined beneath that selected card; other secondary choices use progressive disclosure. Introduce Git, Jujutsu, service names, NAS, SSH, account details, and topology only when the selected path makes them useful. Advanced detail is optional and consumes the exact owner surface with return context.

The semantic dependency graph is owned once by `Plans/product_onboarding_contracts.schema.json#/$defs/main_stage_order`. Its eleven ordered stages are:

1. `welcome` — explain the outcome; offer Get Started and visible Skip.
2. `simple_path` — choose ordinary guided setup or connection to an existing Puppet Master; choosing changes only local state.
3. `first_project` — show New, Existing and Restore; Existing opens its joined local/online/device choices. Preserve the four semantic source intents and record source/name/destination intent without creating a Project or folder (DL-259 H2/FF-20).
4. `source_control_setup` — local Safe History and an optional online copy are independent. Show only relevant source choices and, when necessary for the chosen source, the bounded just-in-time source-account flow below.
5. `server_storage_client` — independently resolve where work runs, where files live, and the current Client; validate selected locations without moving or creating content.
6. `remote_access_setup` — record the relevant private access plan or an explicit skip; do not claim a route already exists.
7. `review_setup_plan` — show the chosen source-to-destination/work-computer route, name, settings-copy summary, source-account state, privacy consequences, skips, and unresolved checks. Edit returns to the affected draft choice and retains later choices that remain valid. The final context-specific Create Project, Add Project, or Restore Project action confirms the exact current draft; it is the one Project commit boundary.
8. `automatic_preparation` — observe the selected existing owner command and its required child results after the commit click. The Project becomes usable only from its actual listed/persisted owner result and receipts; acceptance alone is not completion.
9. `provider_setup` — with that actual committed Project in context, offer Choose what powers Puppet Master. Reuse detected usable accounts and copied routes first; Project-bound AI provider work follows Project commit; the explicit N15 Later route uses application scope on the named Computer.
10. `free_models_setup` — offer the explicit optional Set Up Free Models continuation after the paid-provider prompt, including after Skip. It stays inside Onboarding and delegates to the existing underlying provider/account/model owners.
11. `ready` — present the truthful handoff, Enter Puppet Master, and optional Guided Tour. It does not certify skipped/failed work or start Goals, Plans, agents, provider requests, or builds. With a committed Project, Enter Puppet Master without the Tour and successful Tour completion open Planning Wizard. Without one, both land in a No project chat on the named Computer. This explicitly supersedes the September 3 packet's normal-finish Assistant Chat default. Planning Wizard itself requires a real Project and, for Plan-scoped child work, the actual Named Plan binding. A no-project finish never opens a fake practice Project or starts Wizard/PRD/Orchestrator work.

These are dependency stages, not a requirement to render eleven equally complex screens. Hide irrelevant controls, not prerequisites; progress describes the actual applicable journey. `connect_existing_stage_order` retains the exact six-stage welcome/simple_path/remote_access_setup/review_setup_plan/automatic_preparation/ready shortcut. It does not fabricate a first Project or silently execute omitted setup. An explicit `project_disposition=deferred` on the guided path uses `deferred_project_stage_order`, leaves `project_id` and commit proof absent, and admits provider_setup and optional free_models_setup on the named Computer under application scope. The closed application_provider/application_free_models phases carry app_auth_binding_ref to the actual Multi-Account AppFirstTimeAuthBindingV1; the existing account owner, current reviewed draft, named Server/Host/Environment, initiating active Client and exact return must join before dispatch. Historical postcommit_provider/postcommit_free_models request and result branches keep their Project binding. Skipping AI requires no sign-in and cannot claim readiness. Do not turn later/Skip into a fake Project identity or a provider-readiness claim.

### Reversible draft, Settings-owned copy, and precommit source access

The durable session stores one closed setup_draft choice snapshot, not merely an unresolved pointer or a raw plan body. Its canonical bytes, draft identity and revision match the queued/reviewed plan binding; continuation/return projections keep references rather than duplicate the choices. The durable draft has its own `project_draft_ref` and revision, separate from any `project_id`, and remains `planned_only=true`, `applied=false`, and `project_created=false`. Before commit it may cache selections, read current Project metadata, browse folders/source listings, validate names/paths/permissions/free space/reachability/compatibility, resolve Server/storage/sync choices, and render Settings-owner transfer previews. Bounded owner reads and selected-source authentication are explicit exceptions to the predecessor blanket no-owner-work-before-Review rule. They do not permit destination creation/population, history initialization, repository creation, clone/import, Settings apply, Project sync/backup binding, or broad provider/agent work.

Start like another Project? appears only while creating a new Project and at least one eligible existing source Project is available; opening an already registered Project, connect-existing and Project Later do not offer or apply a copy. Your usual settings is the default, and eligible Projects are ordered by recent use and compatibility. A selected source renders a short Settings-owned preview; Advanced: choose what to copy optionally opens the same canonical category selector. Onboarding never owns a second group list or copy engine. `SSYS-007` and `SSYS-036` own exact eligible IDs, source and draft revisions, proposed values, provenance, exclusions, explicit-choice precedence, validation, expiry, destination rebind, rollback and readback. New explicit Project choices win over copied defaults. Accounts/routes copy only where that contract permits; credentials stay with their owner. An account unavailable on the selected Host retains the intended route and a truthful later setup action, never an invented replacement. Files, history, Goals, Plans, and later source changes remain independent.

`ui.onboarding.open_owner_flow` before commit requires a current `onboarding_precommit_authorization`, an exact owner request/hash, selected source, draft/revision, permission/capability/consent refs, Server/Host/Environment, initiating active Client, return focus, expiry, and continuation generation. `owner_phase=read_only_preflight` permits only the admitted read-only owner request. `owner_phase=selected_source_auth` permits only authentication or verified official-page navigation necessary for that selected source. It does not open the full provider manager or ask about unrelated AI accounts. The owner must validate actual request semantics and authenticate the referenced fences; a structurally valid authorization value is not authority.

Source sign-in and official signup-page navigation reuse `cmd.auth_profile.sign_in` and `cmd.auth_profile.open_official_page`. The Auth owner supplies the narrowly bounded first-time source variant in `MACS-005` when no account/profile exists and the route requires no external CLI. It allocates real account/profile identity only after verification. Do not fabricate an installation, account, or Project to satisfy an older request schema. `cmd.integration.connection.add` and shared `cmd.authentication.start` currently require a real Project context and are not precommit shortcuts. Project-scoped connection activation/binding remains in the approved owner chain after identity reservation. Protected authentication remains human-only, ephemeral, non-recordable/non-inspectable, secret-owner controlled, and bound to the initiating active Client.

### Optional Azure team-project external handoff

For the selected Azure source, Advanced offers Create a team project on Azure DevOps separately from creating a repository inside an existing team project. `ADO-008` owns this human-only external administration handoff. Reuse `ui.onboarding.open_owner_flow` with `cmd.auth_profile.open_official_page`, the selected-source authorization and an exact owner-verified organization/collection route. Opening or returning from the page proves no creation, authentication, permission, or readiness. PM neither fills the provider form nor issues a team-project create API request. The user explicitly refreshes the project list on return; only a fresh provider resource with the exact host/account/container, project GUID and supported Git kind can become the draft selection. The draft revision/currentness fences reject stale or cross-instance returns. Unsupported routes retain an explicit unavailable reason and the local Project/skip-online path. No Project identity is fabricated to satisfy the precommit route.

### One reviewed owner commit, then simple provider setup

Before enabling the final commit, revalidate stale source, path, account, Server, permission, capacity and compatibility checks and the Settings draft preview. Explain the exact changed choice instead of clearing unrelated draft work. The visible commit routes through Project System §3.1's existing exact command mapping, not `cmd.project.create`, a new Onboarding command, or a second generic wrapper. The Project-owned `onboarding_setup_binding` binds the reviewed plan/hash, draft identity/revision, explicit commit consent, preflight and optional Settings preview. Git clone, Jujutsu clone, SSH source and restore keep their distinct child owners and terminal receipt chains.

After the click, Project System may reserve the real never-reused identity needed by child owners. It lists the Project only after all required content/history/configuration/Settings work and readback have settled under the same commit, or rolls back/reports recovery failure without a half-ready row. Progress names the actual current phase; no percentage exists without an owner denominator. Idempotent replay returns the original owner result rather than creating another Project. The Project-owned `project_setup_commit_binding` is a read model over actual `ProjectActionResult` and terminal receipts, not a new physical receipt family or an Onboarding-written success flag.

If a remote repository was created and a later step fails, `automatic_preparation` keeps observing the same owner operation and presents the retained recovery truth under the PJCT-007 generic composition: a notice naming the repository with Continue Setup, Open Repository, and Delete Repository. The user-facing name is repository; packet wording for the notice is source lineage only, not frozen copy. These are projections of the Project recovery result, not new local actions: Continue Setup is enabled only with the explicit Project-owned recovery/resume transition and owner-resolved typed join to the original operation, reviewed draft, verified create result, and settled/remaining effects, contracted in the Project action family as `cmd.project.resume_creation` with a `creation_recovery_resume_binding`; the owner compares actual retained fields server-side and client booleans never grant authority. Exact replay only re-observes the original result and never resumes, and a resume carries a fresh attempt identity bound to the original recovery, with exactly one active attempt per recovery. Owner resume eligibility stays distinct from effective dispatch availability: a verified created remote alone never makes Continue Setup available, and it stays visible but unavailable until current draft, permission, recovery claim, central registration, wiring, and handler availability all hold, or while another attempt holds the claim; Open Repository is enabled only on the verified binding and dispatches `cmd.forge.repository.open_in_browser`; Delete Repository is separate explicit destructive intent consumed from the Forge FGI-021 `cmd.forge.repository.delete` admission with its exact currentness and target-bound confirmation — never automatic, never part of Continue Setup, never Project-local, never while the remote effect is unknown, never on provider-scope reuse. While the remote effect is unknown only reconciliation runs: no repeat create, no delete, no inferred identity. The exact GitHub case consumes PJCT-008/GI-042. PJCT-010 supplies the separate create/fork chains and receipt joins for the other admitted originals; new_local never claims a remote effect. No silent re-create and no silent delete occur. Back still cannot uncreate anything; Close/resume re-observes the same owner operation/dedupe identity; provider setup still waits for the actual commit binding.

`provider_setup` uses that exact binding and actual Project ID on a Project-committed journey; N15 Later instead carries explicit application scope, null Project and the selected Server/Computer/Host/Environment. Show verified usable accounts automatically as Ready, prioritizing copied routes, then a small set of relevant choices with See all providers/search. Start with one account; Add another account is secondary. Keep distinct subscription/API billing pools visible in ordinary language, but never ask the user to choose SDK, ACP, bridge, headless mode, protocol, or telemetry adapter. Multiple internal adapters sharing one credential remain one visible account.

Detection is bounded/cached and prioritized by the selected Execution Host, copied routes, and likely installed products. Compatible installation plus usable credentials is verified and connected automatically; missing/expired credentials expose Sign In or Enter API Key. Only a selected canonical route requiring an external vendor CLI/host binary exposes explicit Install. It uses the vendor's official method, exact selected Host/Environment, provenance and compatibility verification before authentication; no silent first install or bundled CLI is inferred. Shipped SDK/bridge/runtime dependencies and API-only paths expose no provider-CLI Install control. The current provider/account catalog remains authoritative, not a second hard-coded Onboarding list. Ordinary actions Connect, Use This Installation, Use This Provider and Open Installer are absent.

Ready is derived from actual current owner account/route/entitlement/permission/capability and availability facts, not credential presence, cached installation, a timer, or UI selection. Usage may be exact, estimated, or unavailable; PM-observed usage does not become exact provider allowance. Multi-account setup never globally signs another account out. Remote install/auth still targets the selected Host and returns safely through the authorized Client. Free Models consumes `MS-118` through `MS-122`, preserves paid-first defaults and explicit saved top-10 ordering, and never creates its own credentials, silently reorders the list, or revives `cmd.onboarding.free_models.*`.

### Typed actions, persistence, and owner routing

The exact fourteen local IDs are `ui.onboarding.start`, `ui.onboarding.next`, `ui.onboarding.back`, `ui.onboarding.close`, `ui.onboarding.skip`, `ui.onboarding.defer`, `ui.onboarding.open_details`, `ui.onboarding.more_ways`, `ui.onboarding.choose_simple_path`, `ui.onboarding.open_owner_flow`, `ui.onboarding.run_automatic_preparation`, `ui.onboarding.choose_first_project`, `ui.onboarding.finish`, and `ui.onboarding.choose_look`, which DL-153 added and DL-257/Q22 now applies to the five-family look choice, its Adjust control, the header’s Look menu and the NieR editor panel (intents `choose_look`, `toggle_look_menu` and `toggle_look_editor`; `preview_nier` is retired by Q22, with a closed `look_choice`). The session stores the selected family/mode and retained Adjust values in its existing optional closed `look_choice`; there is no independent `nier_mode` field or pending separate NieR field (Q22). New choices and phase fields use these same typed requests/results; no peer `cmd.onboarding.*`, help, provider, free-model, draft-commit, or Project wrapper command is introduced. A local choice/disclosure is not owner dispatch. Each explicit owner action has one exact existing command/owner route and its current permission/idempotency/return binding.

The v2 session, continuation, request/result, projection and migration contracts own phase persistence. They preserve path, applicable stage/history, draft identity/revision, queued/reviewed plan/hash, active owner phase, actual commit binding, provider/free-model progress and owner-result refs, continuation generation and exact focus. `pm.product_onboarding.action_result.v2` remains `applied|disabled|rejected` with closed local effects. Every local result has `owner_mutation_claimed=false` and no production receipt; actual effects and receipts belong to the owner result referenced by the continuation. Disabled/rejected actions dispatch nothing. Same-frame acknowledgement is not owner completion.

Before commit, Back edits the reversible draft. During a pending owner commit, cancellation/recovery is owner-controlled. After commit, Back never returns to an uncommitted draft or uncreates the Project; Free Models may return to provider setup, while later Project edits use the existing Project/Settings owner. Close/Escape persists a resumable non-completed session and returns focus. Skipping an optional provider phase is distinct from skipping the whole session. The visible escape copy is Skip, Close, and Skip Tour; retained `ui.onboarding.defer`/Do this later compatibility preserves the exact continuation without an extra mandatory visible action. Resume restores the draft before commit, or the unfinished provider phase with the same actual Project after commit. Reopening, rerunning, closing a branch, Client loss and navigation never replay or cancel completed owner work by implication.

Inline SVG `?` controls reuse `ui.onboarding.open_details`: stage disclosure uses `toggle_stage_details` with null scope/selection, and choice help uses `toggle_choice_explanation`, exact current stage, stable help-topic ref and expanded state. Both are ephemeral, same-stage, owner-route-free, keyboard reachable and accessibility linked; they persist no session and expose no protected content.

`pm.product_onboarding.automatic_preparation_owner_projection.v2` observes the approved Project/setup owner chain, not broad provider setup. It fences the exact reviewed revision/hash and next projection generation; stale/out-of-order work cannot replace a current projection or advance. Close/resume/reload re-observes the same owner operation/dedupe identity. Browser-concept fixtures are not production owner work, readiness, native execution, or receipts.

Durable state contains the closed bounded setup_draft user-choice snapshot, stable identities and owner refs, never raw keys/tokens/codes, authentication URLs, profile roots, transcripts, protected browser content or copied secrets. SP-252 consumes the existing onboarding_state family under its v3 session key with a deterministically bundled v2 owner value; this changes no physical-family/retention denominator and proves no native store or migration. Standalone authorization/preview/commit-binding values do not register physical families. Migration retains four-screen, five-stage, seven-stage and now nine-stage inputs only as lineage. Uncommitted drafts return to a fresh unconfirmed review; already committed rows resume provider setup only after their exact actual Project commit/owner refs are revalidated and recorded per-row in the disposition manifest. The migration's global null-review defaults describe unresolved drafts and do not fabricate approval for committed rows. Exact source/disposition/stage/path/committed-resume counts and the sole Storage migration receipt are mandatory; `owner_work_replayed=false`.

### Motion, responsiveness, Slint portability, and accessibility

The motion storyboard is restrained and cinematic: the interruptible opening hero assembles the Puppet Master identity into the workspace and settles once in approximately `1.2-1.5 seconds`; step transitions use `420-560 ms`; element choreography uses a `60-80 ms` stagger; microinteractions use `120-220 ms`; and the success moment settles in approximately `700 ms`. These durations describe visual completion only: every action acknowledges in the same frame, input is enabled immediately, and navigation never waits for animation. Use bounded opacity, translation, scale, clipping/masking, and vector layers with continuity of position and visual focus between stages. All transitions are interruptible, reversible, resize-safe, theme-switch-safe, and finish immediately at the correct semantic state on navigation, suspension, or interruption. The outgoing visual layer is always inert, stripped of duplicate IDs, and excluded from the focus census while it animates. Friendly, Basic, and Glass use distinct material-appropriate cinematic easing; Retro uses dedicated deliberate stepped opacity/translation keyframes, hard cuts, and compact pixel/terminal-style reveals without scale choreography. While NieR Mode is painted over Basic, its onboarding preview included, a NieR direction replaces Basic's: stepped ink motion with no glow, the NieR ink marionettes and the NieR touches of its installed parts, and its hero moments follow `Plans/FinalGUISpec.md#F3-598`, which does not hold input for them. With NieR Mode off, the wake, the act card and the curtain call take the painted family's own style, Basic's drafting sheet, Friendly's paper theatre, Glass's light lab or Retro's arcade, the same in its Light and Dark variants (`Plans/FinalGUISpec.md#F3-600`, DL-153); all five styles share one trigger, end state, snap to that end state and sound path (`Plans/DRY_Rules.md#DR-056`), and none holds input. Decorative work stops when hidden/off-screen. Reduced Motion uses an immediate state change or a very short opacity settle while preserving hierarchy; low-resource mode removes ambient/prewarm work without removing choices or receipts. These essentials must be portable to Slint 1.17.1 properties, models, timelines, transforms, opacity, vector shapes, and clipping; DOM measurement, browser physics, Canvas/WebGL, heavy SVG filters, or blur-dependent storytelling cannot be required.

Every stage has a programmatic heading, path-correct progress derived from the applicable eleven-stage dependency graph, explicit deferred-project path, or six-stage connect-existing shortcut, concise description, one primary action, keyboard-reachable secondary action, persistent Back/Close/Escape semantics, visible focus, non-color state, and an announcement for async phase changes. Focus never moves because a background projection refreshes. Long/localized copy wraps without clipping; narrow layouts stack visually distinct choices while preserving primary-before-secondary order. A screen reader receives stage, decision, review-confirmation boundary, current owner work, wait reason, errors, and return outcome without decorative narration. Inline SVG help controls have stable accessible names and descriptions and never rely on hover alone.

### Guided Tour real-application contract — September 3 newbie-first correction

Guided Tour teaches through successful actions in this exact chapter order: Assistant Chat/Teacher -> workspace -> Planning Wizard. This accepted September 3 correction supersedes the September 1 Usage-first/Chat-final film and its no-resume/keep-Chat terminal rules; it does not revive the older five-chapter controller. It runs in the real application, never a tooltip carousel or parallel demo. The top controls contain `ELI5`, `Pause`, and always-available `Skip Tour`. A brief comfort introduction explains ELI5 and the Settings-owned Reduced Motion preference without becoming a separate chapter or requiring a Settings detour. ELI5 changes explanation detail; Guided Tour MUST NOT invent a separate Reduced Motion toggle.

The current chapter IDs are `chat_teacher`, `workspace`, and `planning_wizard`; stable step IDs belong to those chapters, with an optional non-action introduction. Assistant Chat opens first through its existing shell control. The learner selects Teacher, sends the supplied question `What happens before Puppet Master changes my files?` through the real composer, sees the local answer stream in that same conversation, and then sees that same answer in simple words through Explain this reply simply (`cmd.chat.eli5.explain_reply`), which adds one extra, simpler reply after the example answer and leaves the original reply unchanged; the callout then points to the quick dot by the message box, which makes later replies simple, because switching ELI5 never rewrites or regenerates a reply (DL-126, ACD-484). The thread is labeled `Guided example`. The simpler reply uses clearer adult language, shorter structure, and less assumed knowledge; forced analogies or baby talk are not required. The real Chat owner owns the messages and reply; the Tour controller stores refs, not chat content. Normal Chat send and ELI5 retain their domain owners; a local tour fixture must never fall through to a provider-backed send or claim a production receipt.

Amended 2026-10-09 (DL-180): the move-or-dock-chat step retires; the workspace chapter teaches panels (PWIZ-035).

Amended 2026-10-10 (DL-186): the widget action is now adding the Usage widget Upcoming resets to the Home dashboard and then moving or resizing it there; the old Home widgets and their Approval queue practice are gone (PWIZ-035).

Workspace practice explains page navigation and panels, then follows PWIZ-035: open from the plus menu, open a file from the rail, split by drag, and add Upcoming resets. Chat stays a fixed column (F3-637). Amended 2026-10-17: the Chat move or dock step is retired. Manual practice and `Show Me` use the same mounted owner handler and success predicate. Every important action first brings its target into view, explains one outcome, offers Try it and visible Show Me, and acknowledges the observed result. Show Me adds interruptible pre-cue, visible travel, destination reaction, and settle around that handler; timers, narration, screenshot substitution, a second mutation implementation, and generic Next never satisfy an action checkpoint.

Planning Wizard is about half of meaningful actions and meaningful dwell time. Amended 2026-10-17 (DL-230, Jared): the bar is that Planning is about half of the tour's actions and time (it read: at least half); the accepted 20-step tour, Planning at 44 percent of actions and 49 percent of dwell, meets it. Jared will redo the tour completely once chat is rolled in and the Planning Wizard is redesigned, so no other tour work is planned until then. It opens through its visible route; the local book-club practice goal becomes three outcomes (next meeting, current book, how to join). The learner answers who may update the meeting and book, can read why shared sign-in/editing depends on that answer, reviews outcomes/decisions/assumptions/unresolved choices, and edits one answer. Only the affected shared-access consequence changes; unaffected outcomes retain their identity and position. `I’m not sure yet` remains unresolved, never an implicit denial of shared access or a completed decision. The current real Wizard names and modes apply; example controls are scoped fixtures, not a replacement planning engine. Finish removes the practice surface and starts no live work, landing on the real Planning Wizard with the committed Project selected when one exists, otherwise in No project chat on the named Computer (DL-287). Tour completion does not grant approval or create a second approval fence.

The exact current typed tour actions are `ui.guided_tour.start`, `ui.guided_tour.next`, `ui.guided_tour.show_me`, `ui.guided_tour.back`, `ui.guided_tour.pause`, `ui.guided_tour.resume`, `ui.guided_tour.skip`, `ui.guided_tour.focus_route`, `ui.guided_tour.toggle_eli5`, `ui.guided_tour.finish`, and `ui.guided_tour.replay`. `focus_route` changes only the mounted application's visible page/focus; `show_me` orchestrates the current action rather than becoming its domain command. `next`/`back` move through valid story state but cannot satisfy required practice. `finish` carries the layout disposition, defaulting to `restore`; `keep` requires an explicit user selection, never an inferred default. This parameter does not revive separate `ui.guided_tour.restore_layout` or `ui.guided_tour.keep_layout` actions. Those predecessor tokens and `ui.guided_tour.toggle_reduced_motion` remain retired. Assistant Chat reuses `cmd.persona.select`, `cmd.chat.send`, `cmd.chat.eli5.set` (the quick dot), and `cmd.chat.eli5.explain_reply` (DL-126); concept-local `ui.assistant_chat.select_persona`, `ui.assistant_chat.send`, and `ui.assistant_chat.toggle_eli5` must not become competing production commands. The Tour bar's Look menu and sound control are shared chrome, not tour actions: their changes compose `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply`, and Adjust NieR opens the NieR Mode editor through `ui.settings.nier_editor.open` (`Plans/Settings_System.md#SSYS-043`, DL-153).

At start, Guided Tour captures stable owner refs for the pre-tour layout and Chat state (thread/selection, exact placeholder, draft, and focus), keeping docked and undocked views on shared state. Skip cancels tour choreography, restores the captured layout/Chat state, and returns focus to the initiating control or restored page heading without leaving a partial draft. Finish restores temporary state by default, or retains the demonstrated layout only after explicit Keep selection, then lands on Planning Wizard if a real Project exists, otherwise in the No project chat on the selected Computer. While any restore runs, the application's own notices about it (a widget removed, a persona applied from the next turn) stay quiet in every look, and the Tour's own closing note says what was put back (`Plans/FinalGUISpec.md#F3-521`, DL-153). Restoration failure is recoverable and cannot be reported as completed. Close/reload can resume the last safe step using a bounded checkpoint of session/Project/step identities, completed predicates, layout-owner snapshot ref, effective explanation mode, and revision; it stores no raw conversation, credential, or transient animation geometry. Resume revalidates owner state and returns to the earliest unsatisfied prerequisite without replaying domain work. Pause stops decorative work/subscriptions; Replay starts a fresh session. The layout owner keeps the restoration basis behind the checkpoint's snapshot ref (layout, dashboard placement, page, thread, persona, and explanation mode, never composer text), so a reload can still resume, and Skip or Finish after a reload still restores; the composer is then left as it is. A checkpoint that cannot be revalidated (another Project, a missing thread, an unresolvable snapshot ref) first restores whatever of its basis is still resolvable, never adopting the temporary arrangement as the new starting point, then starts a fresh session and says so, naming the layout when it could not be put back, rather than stopping at a recovery panel; only a restoration failure stays recoverable, through Retry restore or start over. Run Onboarding Again starts a fresh Onboarding run and resets the Guided Tour completely: a running tour ends through its normal restoration, and its checkpoint, snapshot ref, resume affordance, and any restoration-pending notice are discarded; a restoration that still fails is reported with where to reset the layout, never as restored. Settings exposes Run Onboarding Again, Resume Guided Tour (available only while a checkpoint can resume, showing its step), and Replay Guided Tour (labelled Start the Guided Tour over) as three separate entries, separately from Doctor.

Every scene heading receives programmatic focus when that scene settles. Each callout measures its actual target after layout, clamps the callout and pointer to the usable viewport, and remeasures after page change, resize, scaling, localization, panel movement, or target geometry change. A missing or unreachable target pauses with a plain recovery action instead of pointing at empty space or auto-completing. Callouts do not steal focus from the heading or the learner's required control. Protected authentication content is excluded.

Tour motion preserves cause/effect through bounded interruptible pre-cue, travel, arrival, and settle. User action, resize, reversal, Skip, route return, or effective preference change lands in the correct semantic state. Reduced Motion retains sequence, focus, announcements, and action parity through restrained state transitions without long travel. Hidden/collapsed surfaces stop decorative work and duplicate subscriptions. All ten themes, and the selected NieR family (rendered with Basic CSS), receive intentional materials, focus, contrast, and motion. Background interaction is blocked only where it would invalidate the current action. Low-resource or squeezed layouts retain every choice and recover honestly from an unreachable target.

Onboarding acceptance now requires the v2 eleven-stage dependency graph, unchanged six-stage connect shortcut, explicit Project-deferred path, Settings-owner draft preview/rebind/rollback, fenced first-time and existing-source authentication, one idempotent owner commit, postcommit provider/Free Models continuation, no-secret resume and predecessor migration, and exact fourteen-action request/result/return coverage. Static schemas and the named phase/draft-transfer tests establish value consistency only; six-width/ten-theme rendering, native owner dispatch, durability, restart, security, focus/accessibility, motion and full journeys remain unproved. This reconciles the separate September 3 Onboarding owner obligations without claiming that the unchanged concept or native application implements them.

Tour acceptance requires the current Chat -> workspace -> Planning sequence, every manual and Show Me path with shared owner predicates, measured zero provider requests and usage increments, same-answer ELI5 as one extra, simpler reply with the original reply unchanged (DL-126), planning action/dwell shares of at least one half, a real answer edit with visible specific consequence, restore/default versus explicit Keep, safe checkpoint recovery, missing-target and restoration-failure negatives, keyboard/focus/geometry checks, all ten themes, constrained widths, and Reduced Motion. The historical v2 schemas/fixtures and their ten-action/Usage-first/Chat-final/no-resume assertions are superseded migration inputs. The current v3 schema and Final GUI consumer enforce the replacement static obligations and reject those predecessors; passing them cannot establish native/runtime, durable recovery, or visual acceptance. Checkpoint references and revalidation records require real owner implementations before they can be used as runtime evidence.

The recovery projection's `selected_route` records owner-route intent only. Project recovery-side eligibility never supplies effective Forge dispatch availability: Open Repository and Delete Repository remain disabled until the exact Forge currentness, permission, capability, central registration/wiring and handler gates resolve; missing owner proof stays unavailable. Opening an owner details/handoff view does not execute the operation.

### PWIZ-021 - Product Onboarding draft-first state machine and connect-existing shortcut

```yaml
plan_unit_id: PWIZ-021
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Product Onboarding owns the reversible draft-first eleven-stage semantic dependency graph and the unchanged
  six-stage connect-existing shortcut. FO-22, 2026-11-02: After an earlier answer is replaced or given up, Back visits
  only steps that remain valid for the current choices and preserves still-valid answers; going forward cannot silently
  reinstate the abandoned branch, its source or its authorization. Back from a fresh Review after a permitted discarded
  attempt returns to the still-valid step before that attempt, never to an empty Creating screen or an implicit retry.
  Existing Project/Forge recovery prerequisites and known-remote-effect fences still decide whether an attempt may be
  discarded; Back neither undoes nor repeats settled owner work. Before the context-specific reviewed commit, only bounded read-only preflight
  and individually consented selected-source authentication may run. Project System commits the selected existing owner
  command and required child receipts once, including Settings-owned exact-ID copy/rebind and readback, before broad
  provider setup. The actual committed Project then enters provider_setup, optional free_models_setup and truthful Ready.
  Explicit Project deferral offers provider_setup and optional free_models_setup on the named Computer under application scope without inventing a Project. UI choreography remains fourteen
  typed local actions (ui.onboarding.choose_look added by DL-153), never an Onboarding backend or command family. Each
  ui.onboarding.choose_look request replaces only the fields it sets in the session''s optional look_choice; absent or
  null fields mean nothing chosen yet. A resumed setup repaints that stored look choice, NieR Mode included, and null
  fields fall back to F3-520''s start rule; this session choice performs no Settings write before commit. The 2026-10-14
  presentation updates consume FinalGUISpec F3-655 (Planning Wizard theme matching) and F3-656 (onboarding art and the
  chosen look through Create Project), with no new local action or commit authority. Amended 2026-10-17 (DL-228): the
  onboarding concept''s owner table marks eight command ids as not canonical; none is catalogued, and onboarding ships
  none of them. Each routes as follows until its owner admits an id: restoring a backup (cmd.restore.apply in the concept)
  dispatches the Backup owner''s existing cmd.restore.server_full or cmd.restore.project_as_new by the chosen scope,
  after cmd.restore.preview; installing a tool product (cmd.tool_product.install) is the Installer owner''s cmd.installation.install;
  detecting installed provider tools (cmd.integration.connection.detect) is cmd.tool.discover; probing a device (cmd.ssh_connection.device.probe)
  and checking a network share (cmd.storage.share.mount_check) are the selected source''s cmd.project.source_location.test;
  installing an SSH key (cmd.ssh_connection.key.install) is the Server owner''s cmd.server.ssh.public_key.install (SRV-018),
  and making a new one is cmd.server.ssh.key.create (SRV-019); enabling a free-model route is the Models owner''s
  cmd.free_models.route.enable (MS-222); and discovering an SSH key (cmd.ssh_connection.keys.discover) is the Server
  owner''s cmd.server.ssh.keys.discover (SRV-020). Amended 2026-10-29
  (O1–O12; PM7): Onboarding presentation is F3-663’s one Pip with family worlds, bounded shared physics/solved strings
  with implementation technique open (O2 A, Jared 2026-10-30) and optional live voice/music; its former no-physics/no-loop
  presentation prohibition is superseded. Preserve every stage graph, commit/recovery boundary and the fourteen ui.onboarding
  actions. Bubble is decorative aria-hidden; option question note is the single shared option-help note (DL-260). O12
  B (Jared 2026-10-30): Creating Continue/Ready require both completed owner phases and the last block landing; Reduced
  Motion settles instantly, and no landing claims owner work completed. O6, Jared 2026-10-30: look-tile hover is silent
  and changes no theme; click or keyboard activation changes the look through the existing typed local action and persistence
  boundary. O1–O12/O7, DL-260 source-boundary clarification: stage, family worlds, scene/voice, tips and error reactions
  consume the one Pip, sound and option-note owners. Choice explanations use the existing typed local action; post-commit
  owner interactions require the actual committed Project. O10/O12, PM7 Step4 final-source alignment, 2026-10-30 (integration
  e9b15abc64): Ready’s existing ui.onboarding.finish tour intent visibly lifts the shared Pip and its connected line
  before the unchanged Tour opens. One current handoff guard rejects a second press and settles exactly once, without
  an extra owner action (DL-260). Reduced Motion finishes the handoff instantly. Creating remains gated by current owner
  completion and the last block landing; touchdown audio is F3-599’s shared cue and is never completion evidence. QA
  round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it. A
  Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS password
  or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a cloud service.
  Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust and reach/authenticate
  the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot bypass storage authentication.
  Show Unlock the backup only for a still-locked backup without an accepted unlock; name its selected place. Select a
  copy, coverage and preview only afterwards. Repointing invalidates the former unlock and snapshot selection. Owner
  recovery prerequisites, approval, protected secret handling and actual restore/Project commit boundaries remain mandatory;
  only a verified Backup owner result proves unlock or restore. QA2 follow-up N1, integration 6609384fd0; DL-258: A reached
  backup place is bound to the selected service or device, not a reusable signed-in/ready boolean. Choosing another source,
  service, device, Kit or folder invalidates its old reach proof, protected access fields, unlock, copy selection and
  completed bucket check. A late sign-in/check result stays bound to the service/device it authenticated and cannot advance
  a different current choice. DL-259, Jared 2026-10-31: D1 A: the online-service step creates or selects a code repository;
  onboarding does not publish a website, GitHub Pages, GitLab Pages or another site. Local-only Project choices remain
  valid. D2 A: explicit always-on Server setup on this computer, manual private HTTPS, a self-hosted Remote Link gateway,
  rarer SSH key types, China-region AI variants and local AI servers live in Settings, with a clear context-correct pointer
  from onboarding. The ordinary This computer choice remains the easy local-work default. The wizard says AI accounts
  available in this setup, not every AI. Existing Settings routes and owners retain the advanced capabilities. D4: confirm
  provider admission and executable conformance immediately before building Puppet Master. The wizard lists its provider
  choices without unconfirmed/not-verified badges, warnings or caveats. This scheduling decision does not change per-account
  authentication, entitlement, health or quota truth: Ready is the shared account owner’s current usable result, not
  merely signed in. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution
  host. Official tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by
  Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection and Usage share stable
  account/profile/host/environment references, never provider-name booleans or copied secrets. Protected returns are
  bound to the exact operation, initiating Client/session/generation and execution host. Changing account, host or route
  invalidates stale validation; another account of the same provider has a distinct identity. Audit FF-01..12: Review
  binds the exact provider/instance/account and repository or creation target. GitHub Internal requires an eligible enterprise
  organization capability; personal repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace
  and instance visibility policy. Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with
  visibility compatibility; Data Center resolves an actual project key, including a supported personal Project. Azure
  Services binds organization and team Project; Server binds collection URI and team Project; selecting an existing repository
  carries its owner-resolved Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated
  Internal value; Forgejo and Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner
  changes invalidate incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation
  precede availability. The selected actual auth method and least-privilege scopes must match the saved instance profile.
  Review shows privacy, target/instance, branch and material creation consequences, with expandable exact details and
  owner-routed Edit links. DL-259, Jared 2026-10-31, D4/D6: cursor_sdk is the separate Cursor SDK direct-provider entry,
  with API key as its default auth surface. A user key bills that user’s plan and a service-account key its owning team;
  these remain distinct account/billing identities. cursor_cli keeps browser login as its default and an advanced optional
  CLI-key path; it does not rename or absorb the SDK entry. alibaba_token_plan is a separate direct-provider entry for
  Alibaba Token Plan, a monthly-credit subscription with its own key and Singapore route identity, distinct from Alibaba
  Coding Plan and DashScope pay-as-you-go. MiniMax M Plan is the current label, with MiniMax Coding Plan retained as
  a former-name/search alias; OpenCode Console replaces the Zen display name and is a pay-as-you-go gateway. A label
  change never changes a saved provider/account ID. DL-259 P18/D5: any currently usable free route contributes to the
  same AI readiness summary as a usable paid route. A free-only setup can be Ready; catalog presence or sign-in alone
  still cannot prove usability. DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows.
  Enter/finish binds the shell, Settings and status views to the stable Client, Server, Execution Host, route and Project
  identities supplied by current owner results and registries, with their actual readiness/deferred state. Display names
  never become IDs, and the reviewed setup plan is intent rather than effective state. Onboarding creates no second account/server/Project
  registry or durable handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections,
  followed by their normal updates. No concept-global object, event or store key is a product contract. DL-259 P10 /
  QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning to AI setup,
  and present that category’s providers first. This is reversible local navigation/draft state, not a persisted preference,
  account connection, provider readiness result or owner mutation. DL-259 late integration, 2026-10-31: pressing the
  AI phase’s Skip for now immediately acknowledges the skipped choice and brings its concise skipped-state/consequence
  message into view at the start of that step, rather than leaving the feedback below a long provider list. It does not
  wait for detection, sign-in or key checks. Optional Free Models remains available and continuation reflects the explicit
  phase skip. No account becomes Ready from skipping; current paid/free account usability still comes from its owner.
  This phase skip remains distinct from whole-session Skip. Reduced Motion reveals the feedback in its settled position.
  DL-259 FO-4, 2026-10-31: onboarding provider rows and connected-account summaries show the category and concise product/account
  identity without billing explanations, prices, limits or extra-usage pitches. Retain useful category names and exact
  account/product distinctions; this presentation rule does not alter the provider owner’s charging model, auth surface,
  account identity or credential custody. DL-259 FO-9 final, 2026-10-31: Creating’s checklist and block stack share the
  accepted owner’s phase/effect projection. When GitHub creation only partly settles, show only verified completed phases
  as checked or landed blocks; the phase proven to have failed may show failure and unexecuted/unproven phases remain
  pending. Unexecuted or unproven phases stay pending through an incomplete or unclear result until a later accepted
  owner result from Continue Setup or Check again proves those effects settled. The checklist, stage block count and
  stage progress use that same result; a settled phase keeps its block and an unproven phase has no completed block.
  Refresh alone neither completes a phase nor repeats a settled remote create. Transport completion and animation never
  prove the later registration, settings or connection steps. The recovery banner/actions, Continue availability and
  Ready use that same current owner result; O12’s last-block landing condition is additional to owner completion, never
  a replacement for it. DL-271 FO-11, 2026-10-31: where an OpenCode server requires its own HTTP Basic credentials, the
  Password field asks for that server’s password, not an AI provider’s API key or the person’s Puppet Master sign-in.
  Its hint states that distinction and identifies credential custody in the OS keychain on the selected execution host,
  through the existing credential owner. Optional server auth stays optional when the server needs none. Protected entry,
  secret-free readback and exact host/account binding remain; an API-key-only hint is used only on an actual API-key
  field.


  DL-272 RV-1/RV-17 and Free Models, 2026-11-01: Project-bound provider setup remains post-Project-commit; N15 Later uses explicit application/Computer scope. Existing Ready accounts
  stay usable while another account/key is added; Cancel removes only that addition. MA-045/046 own protected fallback
  pages, credential-specific labels and execution-host custody. MS-121 owns waiting/cancellable Free Models sign-in and
  the exact route Turn off action; MS-122 keeps Almost ready when no paid or free route is usable. No new ordinary setting
  or credentials inside the wrapper.


  DL-272 RV-3: in connect-existing only, an explicit native-Client Tailscale/Headscale Sign in may precede the Server
  list through the existing auth owner. This narrow human-authorized exception does not admit provider setup, Project
  writes, endpoint mutation or PM trust before their existing commit/Review boundaries.


  DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.


  DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.
  PWIZ-037 consumes the same Project-owned setup draft from New Project and conversion-to-new. Your usual settings means the resolved ladder, while a selected Project supplies its own changes, selected owner things and chosen account IDs through SSYS-036/062 and MA-074. Project deferral carries no commit proof and offers AI setup before No project landing. The first-run look uses Settings resolved first-paint authority, retaining Basic Dark only for the bundled fallback or pre-claim ephemeral case; existing explicit values are never overwritten.'
gui_related: true
gui_classification_reason: Defines the complete visible first-run flow, branching, copy density, actions, and state presentation.
depends_on:
- SIR-003
- PSB-001
- SRV-001
- SRV-004
- RAS-001
- BRS-001
- PJCT-001
- SCS-011
- SSYS-007
- SSYS-036
- PJCT-007
- PJCT-008
- MACS-005
- MS-122
- SP-231
unblocks: []
acceptance_criteria:
- The eleven exact ordered stage IDs consume product_onboarding_contracts.schema.json main_stage_order; Final GUI uses
  the same definitions. These are dependencies, not eleven forced equally complex screens.
- After a verified remote create with later local failure, automatic_preparation observes the retained Project recovery
  result under the PJCT-007 generic composition — the exact GitHub case via PJCT-008, other provider routes open — and
  presents Continue Setup, Open Repository, and Delete Repository as owner-route projections; no new local action mutates,
  and no silent re-create or silent delete occurs.
- Continue Setup is enabled only with the explicit Project-owned recovery/resume transition and owner-resolved typed
  join, contracted as cmd.project.resume_creation with a creation_recovery_resume_binding with client booleans never
  granting authority, and is otherwise visible but unavailable until current draft, permission, recovery claim, central
  registration, wiring, and handler availability all hold for the resume command, or while another attempt holds the
  one-active-resume claim; owner resume eligibility stays distinct from effective dispatch availability and a verified
  created remote alone never forces available=true; replaying the original idempotency key never resumes; Open Repository
  uses the verified binding through the real Forge open-in-browser command; Delete Repository is separate explicit destructive
  intent consumed from the Forge FGI-021 delete admission with its exact currentness and target-bound confirmation, never
  automatic, never Project-local, and unavailable while the remote effect is unknown.
- Connect-existing retains the exact six-stage shortcut, omits hidden Project/provider work, and claims Ready only from
  its reviewed usable owner route.
- The guided deferred-project path has no Project identity or commit binding; actual application-scope AI/account results may establish readiness on the named Computer, and unverified state remains pending.
- Before commit, selections, Project metadata/folder/source browsing, bounded read-only checks, and Settings draft previews
  leave no Project, destination files, history, repository, clone, sync or Settings mutation.
- Selected-source authentication is just-in-time, separately permission/consent/currentness/Client fenced, owner verified,
  and unrelated to broad AI-provider setup.
- Review shows source, destination, work computer, name, copy summary, privacy, skips and stale checks; Edit retains
  later still-valid choices.
- Create Project, Add Project or Restore Project commits the exact reviewed draft/hash through Project System 3.1, never
  cmd.project.create or cmd.source_control.repository.init.
- Project registration is listed/persisted only after required child-owner results and Settings readback; acknowledgement,
  provisional identity, partial work and cancelled/failed work are not completion.
- Idempotent replay returns the same committed Project and owner results; Project-bound provider_setup requires the exact real Project; N15 Later uses the explicit application binding.
- Detected usable accounts and copied routes appear first and become Ready after current owner verification without Connect/Use
  This Installation/Use This Provider/Open Installer.
- Only selected external vendor CLI paths offer explicit official-source Install on the selected Host; API/SDK/shipped
  dependency paths never invent a provider-CLI Install.
- Free Models is optional inside Onboarding after the paid-provider prompt, including after Skip; underlying account
  records and saved explicit model order remain canonical.
- Every local action preserves exact revision/generation/return context and never claims a production receipt or native
  owner success.
- Back is reversible before commit and cannot uncreate a committed Project; Close/resume preserves draft or unfinished
  provider phase, and optional skip differs from whole-session Skip.
- 'FO-22: After an earlier answer is replaced or given up, Back visits only steps that remain valid for the current choices
  and preserves still-valid answers; going forward cannot silently reinstate the abandoned branch, its source or its authorization.
  The rule still holds after repeated visits that left the earlier answer unchanged before its eventual replacement.'
- 'FO-22: Back from a fresh Review after a permitted discarded attempt returns to the still-valid step before that attempt,
  never to an empty Creating screen or an implicit retry. Existing Project/Forge recovery and remote-effect fences remain authoritative.'
- Help/disclosures are bounded ephemeral typed local actions; source and provider owner commands remain separately typed
  and permission bound.
- Ready starts no Goals, Plans, agents, builds or provider requests; optional Guided Tour follows PWIZ-023.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it.
  A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS
  password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a
  cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust
  and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot
  bypass storage authentication. Show Unlock the backup only for a still-locked backup without an accepted unlock; name
  its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and
  snapshot selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit
  boundaries remain mandatory; only a verified Backup owner result proves unlock or restore.'
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device,
  not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its old
  reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check result
  stays bound to the service/device it authenticated and cannot advance a different current choice.'
- 'DL-259, Jared 2026-10-31: D1 A: the online-service step creates or selects a code repository; onboarding does not
  publish a website, GitHub Pages, GitLab Pages or another site. Local-only Project choices remain valid. D2 A: explicit
  always-on Server setup on this computer, manual private HTTPS, a self-hosted Remote Link gateway, rarer SSH key types,
  China-region AI variants and local AI servers live in Settings, with a clear context-correct pointer from onboarding.
  The ordinary This computer choice remains the easy local-work default. The wizard says AI accounts available in this
  setup, not every AI. Existing Settings routes and owners retain the advanced capabilities. D4: confirm provider admission
  and executable conformance immediately before building Puppet Master. The wizard lists its provider choices without
  unconfirmed/not-verified badges, warnings or caveats. This scheduling decision does not change per-account authentication,
  entitlement, health or quota truth: Ready is the shared account owner’s current usable result, not merely signed in.
  D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution host. Official
  tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by Puppet Master’s
  secure credential store on that host. Onboarding, Settings, model selection and Usage share stable account/profile/host/environment
  references, never provider-name booleans or copied secrets. Protected returns are bound to the exact operation, initiating
  Client/session/generation and execution host. Changing account, host or route invalidates stale validation; another
  account of the same provider has a distinct identity. Audit FF-01..12: Review binds the exact provider/instance/account
  and repository or creation target. GitHub Internal requires an eligible enterprise organization capability; personal
  repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace and instance visibility policy.
  Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with visibility compatibility; Data
  Center resolves an actual project key, including a supported personal Project. Azure Services binds organization and
  team Project; Server binds collection URI and team Project; selecting an existing repository carries its owner-resolved
  Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated Internal value; Forgejo and
  Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner changes invalidate
  incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation precede availability.
  The selected actual auth method and least-privilege scopes must match the saved instance profile. Review shows privacy,
  target/instance, branch and material creation consequences, with expandable exact details and owner-routed Edit links.'
- 'DL-259, Jared 2026-10-31, D4/D6: cursor_sdk is the separate Cursor SDK direct-provider entry, with API key as its
  default auth surface. A user key bills that user’s plan and a service-account key its owning team; these remain distinct
  account/billing identities. cursor_cli keeps browser login as its default and an advanced optional CLI-key path; it
  does not rename or absorb the SDK entry. alibaba_token_plan is a separate direct-provider entry for Alibaba Token Plan,
  a monthly-credit subscription with its own key and Singapore route identity, distinct from Alibaba Coding Plan and
  DashScope pay-as-you-go. MiniMax M Plan is the current label, with MiniMax Coding Plan retained as a former-name/search
  alias; OpenCode Console replaces the Zen display name and is a pay-as-you-go gateway. A label change never changes
  a saved provider/account ID.'
- 'DL-259 P18/D5: any currently usable free route contributes to the same AI readiness summary as a usable paid route.
  A free-only setup can be Ready; catalog presence or sign-in alone still cannot prove usability.'
- 'DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds the shell,
  Settings and status views to the stable Client, Server, Execution Host, route and Project identities supplied by current
  owner results and registries, with their actual readiness/deferred state. Display names never become IDs, and the reviewed
  setup plan is intent rather than effective state. Onboarding creates no second account/server/Project registry or durable
  handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections, followed by
  their normal updates. No concept-global object, event or store key is a product contract.'
- 'DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning
  to AI setup, and present that category’s providers first. This is reversible local navigation/draft state, not a persisted
  preference, account connection, provider readiness result or owner mutation.'
- 'DL-259 late integration, 2026-10-31: pressing the AI phase’s Skip for now immediately acknowledges the skipped choice
  and brings its concise skipped-state/consequence message into view at the start of that step, rather than leaving the
  feedback below a long provider list. It does not wait for detection, sign-in or key checks. Optional Free Models remains
  available and continuation reflects the explicit phase skip. No account becomes Ready from skipping; current paid/free
  account usability still comes from its owner. This phase skip remains distinct from whole-session Skip. Reduced Motion
  reveals the feedback in its settled position.'
- 'DL-259 FO-4, 2026-10-31: onboarding provider rows and connected-account summaries show the category and concise product/account
  identity without billing explanations, prices, limits or extra-usage pitches. Retain useful category names and exact
  account/product distinctions; this presentation rule does not alter the provider owner’s charging model, auth surface,
  account identity or credential custody. DL-259 FO-9 final, 2026-10-31: Creating’s checklist and block stack share the
  accepted owner’s phase/effect projection. When GitHub creation only partly settles, show only verified completed phases
  as checked or landed blocks; the phase proven to have failed may show failure and unexecuted/unproven phases remain
  pending. Unexecuted or unproven phases stay pending through an incomplete or unclear result until a later accepted
  owner result from Continue Setup or Check again proves those effects settled. The checklist, stage block count and
  stage progress use that same result; a settled phase keeps its block and an unproven phase has no completed block.
  Refresh alone neither completes a phase nor repeats a settled remote create. Transport completion and animation never
  prove the later registration, settings or connection steps. The recovery banner/actions, Continue availability and
  Ready use that same current owner result; O12’s last-block landing condition is additional to owner completion, never
  a replacement for it.'
- 'DL-271 FO-11, 2026-10-31: where an OpenCode server requires its own HTTP Basic credentials, the Password field asks
  for that server’s password, not an AI provider’s API key or the person’s Puppet Master sign-in. Its hint states that
  distinction and identifies credential custody in the OS keychain on the selected execution host, through the existing
  credential owner. Optional server auth stays optional when the server needs none. Protected entry, secret-free readback
  and exact host/account binding remain; an API-key-only hint is used only on an actual API-key field.'
- 'DL-272 RV-1/RV-17 and Free Models, 2026-11-01: Project-bound provider setup remains post-Project-commit; N15 Later uses explicit application/Computer scope. Existing Ready accounts
  stay usable while another account/key is added; Cancel removes only that addition. MA-045/046 own protected fallback
  pages, credential-specific labels and execution-host custody. MS-121 owns waiting/cancellable Free Models sign-in and
  the exact route Turn off action; MS-122 keeps Almost ready when no paid or free route is usable. No new ordinary setting
  or credentials inside the wrapper.'
- 'DL-272 RV-3: in connect-existing only, an explicit native-Client Tailscale/Headscale Sign in may precede the Server
  list through the existing auth owner. This narrow human-authorized exception does not admit provider setup, Project
  writes, endpoint mutation or PM trust before their existing commit/Review boundaries.'
- 'DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.'
- 'DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.'
- The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- tests/test_pm_onboarding_phases.py
- tests/test_pm_settings_draft_transfer.py
- future native owner-routing, restart, accessibility and visual/motion receipts; not_run
risk_class: onboarding_parallel_owner_or_overloaded_first_run
reasoning_tier: high
context_scope: product_onboarding_owner_and_flow
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/product_onboarding_contracts.schema.json
node_compile_hint:
  mode: product_onboarding_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_report:register-settings-onboarding.md#1E
- source_report:register-fullthread.md#R-063
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/01_CANONICAL_NEWBIE_FLOW.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/02_PROJECT_DRAFT_COPY_AND_COMMIT.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/03_SIMPLE_PROVIDER_SETUP_AFTER_PROJECT.md
- source_packet:PM_Onboarding_Doctor_Newbie_First_Complete_Handoff_2026-09-03/01_COMBINED_HANDOFF.md:103-124
- source_packet:PM_Onboarding_Doctor_Newbie_First_Complete_Handoff_2026-09-03/10_ACCEPTANCE_FAILURE_AND_USABILITY_MATRIX.md:81-83
- source_report:reports/concept-packet-integration-20260926/project-recovery-owner.md
- source_report:reports/packet-integration-completion-20260926/project-recovery.md
- /mnt/Cursor/share/puppet-master/2026-10-13-wizard-orch-theme/NOTES.md, SHA-256 ca7f206e6b92440d26972e4eb4113348722fb45245ba8429dad46633b56b49b8
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build-decisions/README.md — Jared's answers (2026-10-30)
- 'DL-260 implementation lineage only: O55.pipStage/pipWorlds/pipScenes/pipVoice, O55.tips, O55.pipOops, pm7ob-explainer,
  handOff(), O55.finish and handingOff are source spellings, not product APIs. /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/COVERAGE-AUDIT-astra.md
  D1.'
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/onb/REPORT.md — GLM Name/Kept in amendment at 7aafb35322;
  product behavior only.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/fields/REPORT.md — GLM online-service validation and
  same-kind sweep; source implementation serviceChoice and address map are lineage only.
- Concepts/onboarding/opus-5.5/src/js/73-screens-ai.js at cf0ae92b9a; 638b68f169 makes phase-skip feedback immediately
  visible. Source DOM keys, callback helpers and demonstration controls are not product APIs.
- PM7 final-onb FO-4/FO-9; source 73-screens-ai/copy and b75da99bef shownPhases; WIP helper names are source lineage
  only.
- 'PM7 FO-9 final 503368802df57c9d35660d0a89dea15df01afc53 (completes b75da99bef), merged GUI d5a370fc98: 72-screens-review.js
  shownPhases and 55-scenes.js creating props/vars are source lineage, not native API names. Lead 1031175210-c5f1;
  fields report FO-9 final.'
- 'PM7 final batch, lead 1031214952-2d19 (2026-10-31), integration 2819a3def0: FO-11 2a3661f021; FO-12/Unlock 4c6305553d;
  weak-key/waiting view dfbaacbad7. Provider/onboarding/server reports are source lineage only; no concept host,
  seeded situation, artificial delay or helper API is a product requirement. Lead 1031215509-a74e confirms unconditional
  weak-key refusal.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- 'Jared 2026-11-01 via PM7 lead: hosted Forgejo is not offered; Forgejo repository-restricted tokens — we can leave
  it for now. Fields8762cda61a658081878344ddff95f9916c1aa0f0 is source lineage only.'
- DL-273, Jared 2026-11-01 via lead1101190655-f8ab; removal of agent-proposed hosted offerings, Cursor AI unchanged.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
- Continue Setup
- Open Repository
- Delete Repository
negative_constraints:
- Do not create a Project, destination, history, repository, clone/import, Settings apply, sync/backup binding or Project-bound broad provider work before the reviewed Project commit. N15 Later uses a separate explicit application setup commit with null Project and creates none of those Project effects.
- Do not treat selected-source auth consent as broad provider, repository or Project authority.
- Do not fabricate Project/account/profile/installation identities or copy secrets.
- Do not add an Onboarding engine, command family, wrapper command, second Settings copy catalog or Free Models credential
  model.
- Do not restore provider-first/four/five/seven/nine-stage predecessors as current producers.
- Do not synthesize readiness or progress from time, cache or UI state.
- Do not turn the modal into a full-page route or nested-modal manager.
- Do not claim native/runtime, recovery, security, visual or motion proof from static fixtures.
stale_retired_dispositions:
- 'Amended 2026-10-11 (Jared 2026-10-10 reseal item 2, DL-153): Resumed Product Onboarding repaints its stored look choice,
  including NieR Mode.'
```
### PWIZ-022 - Product Onboarding motion, accessibility, and migration

```yaml
plan_unit_id: PWIZ-022
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Product Onboarding uses one bounded modal window over the visibly preserved live application, bounded
  interruptible Slint-portable motion, deterministic Reduced Motion and low-resource equivalents, exact path-correct
  progress and keyboard/focus/Back/Close/Escape semantics, no-secret revisioned persistence, and receipt-backed migration
  from legacy provider-first, five-stage, seven-stage and predecessor nine-stage records without fabricating review or
  replaying owner mutations; already committed rows resume only after real Project-owner revalidation; it never becomes
  a full-page route or nested-modal owner branch. A first_run window uses the Settings-resolved first-frame look, with Basic Dark only as bundled fallback or pre-claim ephemeral state; settings_rerun keeps the resolved look on screen. Both preselect that value without a second appearance writer; its wake, act card and
  curtain call take five styles, NieR''s whenever the NieR family is selected and otherwise the painted family''s own
  (F3-600), sharing one trigger, end state, snap and sound path and never holding input. FinalGUISpec F3-656 owns connected
  onboarding art and F3-652 the shared Glass material; F3-654 supplies the settled contrast interpretation. These consume
  the same semantic stages and Reduced Motion boundary. Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family
  supersedes independent-override wording; SSYS-043 owns migration and retained Adjust controls. QA round 2, Jared 2026-10-30;
  DL-258; GUI 7d586bad18: Q7/H2/H8: a selected choice’s follow-up belongs immediately in a tray joined to that card,
  before sibling alternatives. One shared joined-choice component owns the join, indentation and line from the parent
  mark across all twelve affected screens (DL-258; source mechanics stay lineage under DL-260). The parent opens into
  the tray in every look, with matching edges, no gap or overlapping lower corner/ring; narrow layouts put the parent
  question note first inside the tray. Arrow keys stay in their own choice list, and the option, its radio and question
  control never overlap. Apply to backup places/Kit, existing-work origins, work computer checks, sign-up links, Settings
  copy, remote route and proxy-configuration choices (certificate choices removed by CERT-1 / srv C1), online service
  kind/address, device notes and connection routes. Naming and Review display the same selected mounted/network source,
  rather than an empty local-location field. Q3/Q8/Q9: question controls answer pointer hover and keyboard focus in the
  current look. Remove duplicate explanation-only disclosures (What is a Server?, the Connect proxy explanation, and
  What does Puppet Master read? on Choose a key); put their information in the shared option tips. Keep functional sections:
  More about keeping versions contains FileSafe, Which proxy contains the Caddy/NGINX/Traefik selector; identity fingerprints
  and Creating/restore receipts are data and remain. H3: SMB sign-in uses the operating system’s shared-folder keychain;
  Puppet Master stores no password. The SSH add-key password remains a separate one-use protected flow; never reuse its
  never-saved hint for SMB. Q4/Q10: there is one progress string. Chapter beads sit on and follow that string’s sag,
  with chapter names below Pip’s feet; Pip replaces the current bead and the current bead occupies no extra width. A
  highlight surrounds the name without covering Pip. The speech tail is cut from the bubble’s own fill/border as one
  silhouette, never a separate visible diamond; NieR keeps its no-tail treatment. H5: the onboarding owner holds one
  original inert-state basis for the entire open lifetime. Replacing an already-open screen acquires only newly encountered
  background nodes; it never re-snapshots nodes already held by that modal as originally inert. Every close/finish/skip
  path removes only the modal’s own holds, preserves pre-existing inert nodes and restores focus/input. Q1/Q2: onboarding
  sound defaults on under general.interaction.sound-effects, through the existing one player and trusted-gesture gate.
  Until the Settings owner supplies the applicable sound preference, retain the factory-on or current effective choice
  rather than muting on every refresh. An explicit readable Project value wins when it binds; a genuinely refused bound
  write remains refused. An unavailable Settings projection never fabricates a saved value or authorizes a write. DL-259,
  Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode through
  the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars reflect
  the same effective state. Every opened onboarding question tip and prose help section has useful Plain English and
  technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming no
  coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy is
  limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D8 A: onboarding has one FileSafe
  switch, default on, covering command blocklist, write scope, security filter and pre-write safe points together. Individual
  controls remain in Settings. The switch expresses a requested owner configuration, never approval to bypass a required
  guard, an absent allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence.
  Mandatory policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently
  turns a guard off. DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account
  yet when returning to AI setup, and present that category’s providers first. This is reversible local navigation/draft
  state, not a persisted preference, account connection, provider readiness result or owner mutation. DL-259 FO-6, 2026-10-31:
  a protected field keeps its typed value through redraws of the same screen and field identity, including typing in
  another field, opening help and changing Plain English/Expert. A blank rendering template alone must not erase it.
  The action clears the field when it consumes the input; leaving/recreating the screen, changing its service/method/target
  or explicit cancel/reset clears it too. Keep that input only in the protected entry control until consumption, never
  in ordinary draft/session persistence, receipts or logs. A filled/masked flag is not a credential or validation proof;
  submission reads the current protected value and rechecks its existing owner requirements.


  DL-272 T03-LOCAL-WORK, 2026-11-01: The This computer tip says where Puppet Master performs the work and keeps local
  Project/history/runs. AI providers, the online copy and backup destinations remain separate choices; it must not promise
  that all data and services stay on this computer.


  DL-272 T05-GITHUB-REACH, 2026-11-01: The GitHub access tip distinguishes the chosen Project on which Puppet Master
  operates from the actual grant or token reach. It must not turn a broad approved grant into a false one-Project access
  promise. Only tips/help have Plain English and technical versions.


  DL-272 FO-16, 2026-11-01: Choosing another option in the same choice ends the previous option’s refusal
  feedback and lets Pip use the new option’s own line, without a cheer. The rejected option remains
  unavailable for its original reason; choosing something else neither repairs nor authorizes it. The current
  selection still receives its own validation and refusal, if any.


  DL-272 FO-19, 2026-11-01: Long values wrap within their detail pane without clipping or a horizontal reading
  scroll. A fingerprint can break after its algorithm label so the hash stays whole on its own line. Display
  wrapping preserves the exact value compared, confirmed or copied. Initial and changed-fingerprint screens
  use the same rule in every look; identity comparison and explicit trust confirmation remain required.
  The applicable stage graph for the explicit Later route includes scoped AI and optional Free Models setup followed by a No project landing. Planning Wizard, PRD Builder and Orchestrator remain Project-required; Goal, Crew, Plan/Deep Plan and scheduled messages/tasks are available in application scope through their owners. No tour step or local action fabricates a Project, commit receipt or native completion.'
gui_related: true
gui_classification_reason: Defines user-visible motion, responsive layout, focus, copy, error, resume, and migration
  behavior.
depends_on:
- PWIZ-021
unblocks: []
acceptance_criteria:
- The setup flow remains one bounded modal with explicit outer margin, modal chrome, an input-blocking scrim that also
  inerts late-mounted body siblings, exactly one dialog accessibility surface named by the active stage or branch, an
  inert/ID-clean outgoing visual layer, focus containment, and exact initiating-control return (or verified active-application-tab
  return for automatic first-run open) across desktop, narrow, and short windows.
- 'Progress and accessibility announcements use the exact active path denominator: the current eleven-stage semantic
  graph, its explicit Project-deferred variant, and six-stage connect-existing shortcut.'
- Close dismisses without completion, Skip records an explicit skipped session, Defer persists the exact resumable continuation
  before dismissal, and Details remains an ephemeral same-stage disclosure with no owner command.
- The modal adds no route-history or breadcrumb chrome; typed Back remains local to its bounded stage/branch presentation.
- The approximately `1.2-1.5 second` hero, `420-560 ms` step transitions, `60-80 ms` choreography stagger, `120-220 ms`
  microinteractions, approximately `700 ms` success settle, same-frame acknowledgement, interruption, reversal, resize,
  theme-switch, Retro stepped treatment, and reduced-motion settle are deterministic; the modal entrance keeps its layout
  bounds fixed and uses opacity/clipping so cross-family theme changes cannot push it outside the required outer margin.
- Focus and screen-reader output follow semantic stage state and never background refresh order; the modal releases inertness
  before Guided Tour starts, and a failed Tour start restores the transferred application focus target without claiming
  a successful handoff.
- Legacy migration preserves decisions, warnings, and valid owner receipts, maps unresolved work into the nine-/six-stage
  draft, requires an unconfirmed Review Setup Plan, and never reruns owner work.
- The one-time domain migration receipt references the canonical storage migration receipt and reports exact accepted,
  stale, dropped, quarantined, per-stage, and per-path counts without storing secret bytes.
- A first_run window paints the Settings-resolved look from frame one, with Basic Dark only for fallback or pre-claim ephemeral state; settings_rerun keeps that resolved look. Preview dispatches no cmd.theme.* and persists only through the single Settings owner at the explicit admissible level.
- With NieR Mode painted the hero moments are NieR's; otherwise each family plays its own wake, act card and curtain
  call in both its variants; Reduced Motion and low resource show each moment's end state, and a key or a press snaps
  a running moment to it (F3-600, DL-153).
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Backup is located/reached before required protected unlock;
  follow-ups are joined to their parent; explanation-only duplicates are removed while functional sections remain; one
  inert-state basis survives replacement; unreadable Project state does not repeatedly mute the preview.'
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D8 A: onboarding has one FileSafe
  switch, default on, covering command blocklist, write scope, security filter and pre-write safe points together. Individual
  controls remain in Settings. The switch expresses a requested owner configuration, never approval to bypass a required
  guard, an absent allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence.
  Mandatory policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently
  turns a guard off.'
- 'DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning
  to AI setup, and present that category’s providers first. This is reversible local navigation/draft state, not a persisted
  preference, account connection, provider readiness result or owner mutation.'
- 'DL-259 FO-6, 2026-10-31: a protected field keeps its typed value through redraws of the same screen and field identity,
  including typing in another field, opening help and changing Plain English/Expert. A blank rendering template alone
  must not erase it. The action clears the field when it consumes the input; leaving/recreating the screen, changing
  its service/method/target or explicit cancel/reset clears it too. Keep that input only in the protected entry control
  until consumption, never in ordinary draft/session persistence, receipts or logs. A filled/masked flag is not a credential
  or validation proof; submission reads the current protected value and rechecks its existing owner requirements.'
- 'DL-272 T03-LOCAL-WORK, 2026-11-01: The This computer tip says where Puppet Master performs the work and keeps local
  Project/history/runs. AI providers, the online copy and backup destinations remain separate choices; it must not promise
  that all data and services stay on this computer.'
- 'DL-272 T05-GITHUB-REACH, 2026-11-01: The GitHub access tip distinguishes the chosen Project on which Puppet Master
  operates from the actual grant or token reach. It must not turn a broad approved grant into a false one-Project access
  promise. Only tips/help have Plain English and technical versions.'
- 'DL-272 FO-16, 2026-11-01: Choosing another option in the same choice ends the previous option’s refusal feedback
  and lets Pip use the new option’s own line, without a cheer. The rejected option remains unavailable for its original
  reason; choosing something else neither repairs nor authorizes it. The current selection still receives its own
  validation and refusal, if any.'
- 'DL-272 FO-19, 2026-11-01: Long values wrap within their detail pane without clipping or a horizontal reading
  scroll. A fingerprint can break after its algorithm label so the hash stays whole on its own line. Display wrapping
  preserves the exact value compared, confirmed or copied. Initial and changed-fingerprint screens use the same
  rule in every look; identity comparison and explicit trust confirmation remain required.'
validation_surfaces:
- future native six-width visual fixtures
- Reduced Motion traces
- keyboard and screen-reader fixtures
- legacy migration fixtures
- tests/test_pm_onboarding_phases.py
risk_class: onboarding_motion_or_resume_state_loss
reasoning_tier: high
context_scope: onboarding_presentation_and_persistence
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/product_onboarding_contracts.schema.json
node_compile_hint:
  mode: onboarding_presentation_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_report:wave3-lane2.md#S0098
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- 'DL-260 source lineage only: C.cards with its under slot and o55-under/o55-card-parent classes implement the shared
  joined-choice tray; these source APIs/classes are not native product contracts.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- PM7 final delta FO-16/FO-18/FO-19; lead mail 1101140232-5344, 2026-11-01; integration 0cf2bf59e4d9048d65f56842c7b8bc75eda9be78.
  Actual 60-ui-core.js, 61-components.js, 74-screens-ready.js and 10-window.css under Concepts/onboarding/opus-5.5/src
  are source lineage only.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
negative_constraints:
- Do not block input on animation.
- Do not require browser-only effects.
- Do not overwrite saved Project or application layout.
- Do not migrate an unresolved draft directly into confirmed Review or Automatic Preparation; do not replay completed
  Project work when a verified committed row resumes provider setup.
```

### PWIZ-023 - Guided Tour newbie-first real-application practice

```yaml
plan_unit_id: PWIZ-023
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Guided Tour is an optional Onboarding handoff in exact Assistant Chat/Teacher, workspace, Planning Wizard
  order. The learner sends the supplied local question, reads Teacher''s same-conversation answer, and sees it in simple
  words through Explain this reply simply, which adds one extra, simpler reply and leaves the original unchanged (DL-126);
  the callout then points to the quick dot by the message box, which makes later replies simple, and names the ELI5 popup
  behind the wand''s ELI5 row, where the chat''s choice is set (DL-126, ACD-484, F3-581); practises the workspace panels
  of PWIZ-035 and performs a real widget action; then describes the book-club goal, answers a meaningful question, reviews
  the plan, edits an answer, and sees the specific consequence before the approval boundary. Planning is about half of
  meaningful actions and dwell time. Amended 2026-10-17 (DL-230, Jared): the bar is that Planning is about half of the
  tour''s actions and time (it read: at least half); the accepted 20-step tour, Planning at 44 percent of actions and
  49 percent of dwell, meets it. Jared will redo the tour completely once chat is rolled in and the Planning Wizard is
  redesigned, so no other tour work is planned until then. Try it and Show Me share each mounted owner''s handler and
  success predicate. Tour state never grants approval or starts work. ELI5, Pause, Skip, Back, safe-step resume, Settings-owned
  Reduced Motion, measured callouts, and focused headings remain usable. Run Onboarding Again resets the tour completely,
  and Settings offers Resume Guided Tour and Replay Guided Tour as separate entries. Skip restores captured state; Finish
  restores temporary layout by default or keeps it only on explicit selection, then lands on the real Planning Wizard
  with the committed Project selected when one exists, otherwise in No project chat on the named Computer (DL-287). While any restore runs, the application''s own notices about it stay quiet in
  every look and the Tour''s closing note says what was put back (F3-521, DL-153). Both predecessor controllers remain
  source lineage only. Guided example/Teacher presentation is F3-656''s; resume prompts and page notes consume F3-447''s
  under-bell staging. The F3-447 reading interval or interaction elsewhere tucks the prompt into F3-453''s shared inbox;
  this is placement, not a tour timeout, Skip, completion or approval. Continue forwards the original prompt''s own typed
  action: this tour''s ui.guided_tour.resume with the existing pm.guided_tour.action_request.v3 session, checkpoint and
  currentness validation. The separate setup prompt retains PWIZ-021/UCC-106''s ui.onboarding.start and pm.product_onboarding.action_request.v2
  resume context. Removal of either owner prompt removes its own bell entry. No new tour action or approval is added.
  DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired.'
gui_related: true
gui_classification_reason: Defines the three-chapter practice flow, real-application interactions, motion, controls, callouts, focus, and exit state.
depends_on: [PWIZ-021, ACD-431, ACD-484, SP-251]
unblocks: []
acceptance_criteria:
- The exact chapter order is `chat_teacher`, `workspace`, `planning_wizard`; neither the five-chapter controller nor
  Usage-first/Chat-final v2 is current.
- The top controls place `ELI5` beside `Pause` and `Skip Tour`, and the short opening explains ELI5 and Reduced Motion
  together.
- Reduced Motion uses the effective preference; adjustment routes to Settings and there is no Guided Tour-specific motion
  toggle.
- Chat opens first; the supplied question is sent through the real composer, the deterministic answer streams in the
  same labeled conversation, and Explain this reply simply (`cmd.chat.eli5.explain_reply`) adds one extra, simpler reply
  with the same facts while the original reply stays unchanged (DL-126).
- After that step the callout points to the quick dot (`cmd.chat.eli5.set`, later replies only) and names the ELI5 popup
  behind the wand's ELI5 row; neither rewrites the example answer (DL-126).
- Manual and Show Me practice share the same existing owner action and success predicate for the workspace panel steps
  (PWIZ-035) and a real widget action; choreography never invents success.
- Planning Wizard receives about half of meaningful actions and dwell time (amended 2026-10-17, DL-230; the accepted
  20-step tour meets it; the tour contracts' floor is 40 percent), including goal, outcomes, meaningful answer, why,
  review, answer edit, and the specific shared-access consequence with unaffected outcomes held still.
- Unknown editor access remains unresolved; the tour uses the real Wizard names/modes and ends before approval with no
  work started.
- The deterministic novice reply never silently falls back to a provider, model, token, or AI plan.
- Every scene heading receives programmatic focus, and every callout measures, clamps, and remeasures its actual target
  across resize, scale, localization, movement, and route changes.
- Skip is always available and restores layout, Chat state, and focus; Finish defaults to restoration, accepts Keep only
  by explicit selection, and lands on the real Planning Wizard with a committed Project selected when one exists,
  otherwise in No project chat on the named Computer, without starting work or inventing a practice Project (DL-287).
- While a restore runs, the application's own notices about it (a widget removed, a persona applied from the next turn)
  stay quiet in every look, and the Tour's closing note says what was put back (F3-521, DL-153).
- Close/reload resumes the last safe checkpoint after owner-state revalidation without replaying work; checkpoints carry
  stable refs and never raw chat content, secrets, or transient animation geometry.
- Resume returns to the earliest unsatisfied prerequisite; a checkpoint that cannot be revalidated restores whatever
  of its basis is still resolvable and starts a fresh session with a plain notice instead of a dead-end recovery panel,
  and only a restoration failure offers Retry restore or start over.
- Run Onboarding Again discards the tour checkpoint, snapshot ref, resume affordance, and any restoration-pending notice;
  Settings offers Resume Guided Tour only while a checkpoint can resume, beside Replay Guided Tour and Run Onboarding
  Again.
- Reduced Motion, low-resource, missing-target, squeezed-layout, interruption, process-exit, and replay states are covered.
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired.'
validation_surfaces: [Plans/guided_tour_contracts.schema.json, Plans/guided_tour_contract_fixtures.json, real-application action observation, callout geometry, focus, Skip-restore, and completion-layout fixtures]
risk_class: tour_fake_shell_or_layout_loss
reasoning_tier: high
context_scope: guided_tour_newbie_first_real_application
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/guided_tour_contracts.schema.json]
node_compile_hint: {mode: guided_tour_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_report:register-settings-onboarding.md#O-07
- source_report:wave3-lane2.md#S0095
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/04_GUIDED_TOUR_REBUILD.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/05_DEMO_SCRIPT_AND_COPY_STANDARD.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/06_IMPLEMENTATION_ACCEPTANCE_AND_IMPACTS.md
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-notifications/NOTES.md, SHA-256 f09d2b8856652950762b6580b8ebab43022bdf053272738f52720de25922a895
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/opus-5.5--src--js--19-notify.js, SHA-256
  80f415f7e4ef676748322cdf8ce40ea25b4a0adfa5897d4002e83f2ae327f667 (source lineage; not native certification)
negative_constraints: [Do not restore either predecessor controller., Do not restore ui.guided_tour.restore_layout or ui.guided_tour.keep_layout as separate current actions., Do not build a tooltip carousel or parallel demo., Do not use provider credentials or tokens., Do not fabricate action success., "Do not rewrite, regenerate or replace the example answer for ELI5; the simpler version is one extra reply (DL-126).", Do not add a Guided Tour-specific Reduced Motion toggle., Do not let callouts escape the viewport or point at stale geometry., Do not keep a demonstrated layout without explicit selection., Do not leave a partial composer draft after Skip., Do not expose protected authentication content., Do not promote local page/focus presentation into a domain command or handler., Do not treat fixture completion as runtime certification or approval to begin work.]
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-180): the move-or-dock-chat step retires; the workspace chapter teaches panels (PWIZ-035)."

preserved_exact_tokens:
- ui.guided_tour.resume
```
