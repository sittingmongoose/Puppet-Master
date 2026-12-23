# Plans Index (authoritative map)

- 2026-11-23: DL-2601 rejects @pierre/words and sibling JavaScript/WebAssembly (JS/Wasm) packages as shipped product dependencies (dev-only CI differential comparator permitted with zero shipped bytes and no CC BY-SA 4.0 spec corpora) and folds all nine P1-P2 Markdown rendering, streaming, security, math, preview, replay, and testing lesson areas into canonical owners: one standalone shared Rust Markdown crate linked by both the interface-model crate and the daemon (DR-093, ACD-641) on pulldown-cmark, syntect, ammonia, Mermaid validation, resvg/usvg/tiny-skia, and a pre-build selected Rust TeX-to-SVG crate with one bundled math font (RTIM-029); anti-spoof parser provenance over a typed Rust IR tree (ACD-641, RTIM-027, RTIM-033); one explicit positive Rust ammonia element/attribute/anchor/parser-only-class allowlist, unified non-mutating URL dispatch, closed image trust classes with F-035 artifact authorization and decode-bomb caps, explicit SVG geometry+presentation allowlist blocking external url(...) values, disabled desktop usvg filesystem/external ImageHrefResolver, and Rust TeX-to-SVG math with data-pm-math-tex copy-back (ACD-294, ACD-643, F3-380); parser-confirmed closed-block sealing with pending+chunk fast-path guard, non-exhaustive whole-document fallback and cache rebinding, strict ACD-470 identical settled frame (no incomplete-inline repair; open Mermaid fences stay raw source across terminal states), closed-fence UI_Command_Catalog/UCC-074/ACD-638 gating (`code_block_fence_closed` for cmd.chat.insert_code_block and cmd.chat.apply_code_block; cmd.chat.copy_code_block open-fence available), active F3-425 theme-token incremental syntect highlighting with live-checkpoint and byte/depth caps, app-global bounded desktop/web caches separate from ACD-243, and 2-endpoint selection pinning within ACD-236 (ACD-238, ACD-239, ACD-240, ACD-243, ACD-470, ACD-638, ACD-642, UCC-074, F3-304); expanded rich-text/agent-syntax fidelity fixtures (F3-414); Leptos pre-Wasm boot failure notice (`<noscript>`, strict CSP lacking `'wasm-unsafe-eval'`, verified unavailable-Wasm assertion, `--jitless` slow-path) and lazy-loaded shared-crate error isolation distinct from closed Mermaid syntax errors (F3-583, ATS-023); chunked large-Markdown previews within F-028 caps (admitted-buffer reference extraction), automatic inert preview option for F-070 preview_untrusted and FileManager §11.5 snapshots, and literal-first path-vs-line:column disambiguation (F-162); single-decode read-ahead catch-up replay resuming from last durable contiguous applied cursor or verified snapshot on overflow and rollback-deduped replay metrics while keeping SP-338 zero-replay open (SIR-005); and UTF-8 scalar-boundary prefix-equivalence, render-count, forged-provenance, scaling/numeric-RSS, pinned-corpus, and separated ATS-024 run-validity vs ATS-086 regression calibration oracles against unchanged 150 ms p95 / 50 ms p99 gates (ATS-024, ATS-086). No new command, event family, Settings row, native execution proof, or governance reseal.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-2601, ContractName:Plans/DRY_Rules.md#DR-093, ContractName:Plans/UI_Command_Catalog.md#UCC-074, ContractName:Plans/assistant-chat-design.md#ACD-641, ContractName:Plans/assistant-chat-design.md#ACD-642, ContractName:Plans/assistant-chat-design.md#ACD-643, ContractName:Plans/FinalGUISpec.md#F3-583, ContractName:Plans/FileManager.md#F-162, ContractName:Plans/Automated_Testing_System.md#ATS-086

- 2026-11-02: FO-22 makes onboarding Back follow the steps still valid for the current answers, preserves still-valid choices, and excludes abandoned branches. Back from a fresh Review after a permitted discarded attempt returns before that attempt; retired-service resume opens service choice and its first Back leaves that chooser. Existing typed actions and Project/Forge recovery, admission and authorization fences remain; no new setting, command or payload.
  ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-021, ContractName:Plans/Planning_Wizard.md#PWIZ-024, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/UI_Command_Catalog.md#UCC-106, ContractName:Plans/UI_Wiring_Rules.md#UIW-015, ContractName:Plans/Wiring_Matrix.md#WM-041

- 2026-11-02: FO-20 clarifies the shared Glass material for unpinned rail panels, title-bar search and Settings guided setup windows. Floating content obscures page text, docked panes keep sheet material, and each setup uses its family tokens with F3-654 text contrast. Existing overlay, command and preference owners apply.
  ContractRef: ContractName:Plans/FinalGUISpec.md#F3-652, ContractName:Plans/FinalGUISpec.md#F3-654, ContractName:Plans/Settings_System.md#SSYS-042, ContractName:Plans/DRY_Rules.md#DR-067

- 2026-11-01: DL-273 activation consumes current Forge admission for every selection source, including saved or uncommitted controls and incoming actions. Retired service choices cannot start sign-in, discovery, setup or other owner work; an unpicked main draft grants no exception. Existing commands, wiring, Settings keys and return paths remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-273, ContractName:Plans/Planning_Wizard.md#PWIZ-024, ContractName:Plans/UI_Wiring_Rules.md#UIW-015

- 2026-11-01: DL-273 removal follow-through keeps admitted Source Control, Git/Jujutsu clone and shared connection consumers; current testing/evidence obligations use admitted routes plus retirement refusals. Stored retired selections invalidate their authority and Review through PWIZ-024. Shared remote-name, browser-origin, provenance, currentness and publication safeguards remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-273, ContractName:Plans/Automated_Testing_System.md#ATS-020, ContractName:Plans/Planning_Wizard.md#PWIZ-024

- 2026-11-01: DL-273 records Jared’s answers, including Gitea self-managed only and retirement of Cursor Origin source control (Cursor AI unchanged): hosted Forgejo is not offered; Forgejo and Gitea are servers the person runs. Hosting terms must permit AI-written Projects. Published and embedded profile variants follow FGI-011; existing commands, settings and owner verification remain. Repository-restricted Forgejo token support is deliberately left for now with the current account-based flow unchanged.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-273, ContractName:Plans/Forge_Integrations.md#FGI-011, ContractName:Plans/Planning_Wizard.md#PWIZ-024

- 2026-11-01: DL-272 final FO-16/FO-18/FO-19 delta: another choice ends the old refusal without a cheer; no usable AI or Free Models keeps Almost ready calm in every look; long detail values wrap with a fingerprint hash whole on its own line when needed. Existing validation, identity confirmation and O12 gates remain. DL-273 subsequently closes hosted Forgejo by removal and records restricted-token support as deliberately left for now.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-272, ContractName:Plans/Planning_Wizard.md#PWIZ-022, ContractName:Plans/Models_System.md#MS-122, ContractName:Plans/FinalGUISpec.md#F3-663, ContractName:Plans/DRY_Rules.md#DR-080

- 2026-11-01: DL-272 aligns the footage review with real product owners: truthful identity, auth/addition/retry/expiry, source-control names/privacy/access, proxy/restore status and fixed readable wizard feedback. CS-108/UCC-213 and WM-099/UIW-047 add exact-route Free Models Turn off, preserving credentials, other routes and in-flight work. D7, certificate custody, product-only canon and deferred Remote Link protocol remain; restricted Forgejo tokens remain an owner question.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-272, ContractName:Plans/Models_System.md#MS-121, ContractName:Plans/Remote_Access_System.md#RAS-014

- 2026-10-31: DL-271 distinguishes OpenCode server-password custody, keeps Protect access guidance count-neutral and recovery-phrase wording format-neutral, refuses weak SSH keys before prior authorization, and separates initial request waiting from answered pairing. Long tokens wrap inside the bounded question note while vertical scrolling remains. Existing credential, Backup, key-list and trust owners remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-271, ContractName:Plans/Provider_OpenCode.md#PO-009, ContractName:Plans/Planning_Wizard.md#PWIZ-025, ContractName:Plans/Settings_System.md#SSYS-042, ContractName:Plans/Server_System.md#SRV-004

- 2026-10-31: DL-259 FO-10 final makes Connect’s disabled Continue explain the chosen route’s visible address requirement before a hidden Server-list choice. The found-list prompt appears only with that list; Pip shares the reason, screen copy stays single across explanation modes, and existing validation/action/permission gates remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Planning_Wizard.md#PWIZ-025, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/UI_Wiring_Rules.md#UIW-015, ContractName:Plans/DRY_Rules.md#DR-020

- 2026-10-31: DL-259 FO-9 final aligns Creating’s checklist, completed blocks and stage progress with the accepted owner’s settled effects. Incomplete/unclear GitHub results keep the rest pending until an accepted Continue Setup or Check again result; existing Project resume identity, publication and O12 landing gates remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Planning_Wizard.md#PWIZ-021, ContractName:Plans/FinalGUISpec.md#F3-663, ContractName:Plans/Project_System.md#PJCT-007, ContractName:Plans/UI_Command_Catalog.md#UCC-165, ContractName:Plans/DRY_Rules.md#DR-080

- 2026-10-31: DL-259 FX-1 final keeps PDF export receipts truthful: a failed print/export closes its unusable temporary window, reports that no PDF was made, and never treats opening print as file-creation proof. Exact Plan revision and existing artifact command/receipt ownership remain.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Assistant_Plan_Runtime.md#APR-003, ContractName:Plans/FinalGUISpec.md#F3-635, ContractName:Plans/DRY_Rules.md#DR-020

- 2026-10-31: DL-259 final product delta preserves provider identity-only rows, selected-card help visibility, same-screen protected input, answered pairing, full Copy acknowledgment and verified partial Creating phases. FS-1 supersedes cast dimming with accent-only emphasis; FS-2 preserves readable paper/chapter labels and intentional names-only compact plates.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Planning_Wizard.md#PWIZ-022, ContractName:Plans/Server_System.md#SRV-004, ContractName:Plans/FinalGUISpec.md#F3-182, ContractName:Plans/FinalGUISpec.md#F3-595

- 2026-10-31: DL-259 late integration cf0ae92b9a preserves truthful unnamed destination previews, service/variant-scoped address drafts, immediate AI phase-skip feedback and one current choice/validation result across view, Continue availability and activation. GLM’s re-check closes all 13 earlier coverage findings at 17e87e52e0. Existing commands, Settings counts and owner admission/commit remain unchanged.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Planning_Wizard.md#PWIZ-024, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/DRY_Rules.md#DR-020

- 2026-10-31: DL-259 coverage-audit amendment resolves grouped First Project choices, shared D7 Server/native-Client boundaries, Auto Theme-word synchronization, exact key-acquisition/category return, equal five-family look choices and bounded note/prop geometry; DL-257 acceptance now consistently requires five families/ten variants. DL-260 moves concept API spellings into source lineage while retaining shared product owners. Server C1 offers configuration-file/export or existing-proxy checks only, with proxy_tls null; C2–C4 retain the accepted protected claim and pre-build decisions.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Decision_Log.md#DL-260, ContractName:Plans/Settings_System.md#SSYS-010, ContractName:Plans/FinalGUISpec.md#F3-663, ContractName:Plans/Shared_Integration_Runtime.md#SIR-032

- 2026-10-31: DL-259 applies Jared’s CERT-1, CLOUD-1, DESKTOP-RESTORE-1 and REMOTE-CODE-1 answers. PM generates proxy configuration while the person handles certificates; no certificate gate or validity assurance. Cloud initial claim uses a protected one-time console-code handoff; native desktop local claim uses protected direct handoff without a typed code. Existing claim tuple/permission/generation fences and separate bootstrap/full restore remain. Remote Link code protocol joins D4’s pre-build verification list, with no grammar pinned.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Remote_Access_System.md#RAS-005, ContractName:Plans/Server_System.md#SRV-007, ContractName:Plans/Planning_Wizard.md#PWIZ-025

- 2026-10-31: DL-259 consumer alignment removes the stale Tour Off/narration-only wording from F3-521 and the catalog preamble. The bar uses global general.interaction.mode, default ELI5, labelled Plain English / Expert; DR-074 makes the one setting/writer explicit. Existing bindings, Settings pair and typed presentation contracts already carry that ruling.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/FinalGUISpec.md#F3-521, ContractName:Plans/UI_Command_Catalog.md#UCC-175, ContractName:Plans/DRY_Rules.md#DR-074

- 2026-10-31: DL-260 applies Jared’s Q3 B product-only canon rule to inherited material. Retired lab contracts retain historical IDs only; real Guided Tour, shared chat, Usage Live/Pause and Settings ownership remain. Product companions remove prototype-only admission and acceptance obligations. Historical decision entries remain unchanged.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-260, ContractName:Plans/Planning_Wizard.md#PWIZ-023, ContractName:Plans/DRY_Rules.md#DR-075

- 2026-10-31: DL-259 server final-report delta: safe private claim/recovery prerequisites, owner-validated Remote Link codes, effective app context from existing owners, and optional remote setup after Creating with Later always finishing. The subsequent DL-259 owner-answer amendment below resolves the certificate/private-channel/first-local-claim choices and schedules Remote Link code-protocol verification before building; no new owner command is added.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Planning_Wizard.md#PWIZ-025, ContractName:Plans/Server_System.md#SRV-013

- 2026-10-31: **DL-259 — product-only onboarding rulings.** D1–D8 set repository-only online creation, Settings-only advanced routes, Caddy/NGINX/Traefik generation, provider verification before the PM build, retired/ineligible free-route removal, execution-host credential custody, native-app built-in Tailscale and one fail-closed FileSafe switch. Wizard/Tour share Plain English/Expert; Q1 adds Pip’s room voice and Q2 confirms toasts below the open inbox as Jared’s ruling. The existing mainline non-product passages are handled separately under Q3.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-259, ContractName:Plans/Remote_Access_System.md#RAS-015, ContractName:Plans/Planning_Wizard.md#PWIZ-022

- 2026-10-30: **Q11 B, Jared — live Work rows move.** DL-253, DL-237, F3-658/662/664 and DR-077/078 replace blanket row stillness. Working/checking/retrying agents use the one Think loader; running process marks use their shared rhythm. Waiting/blocked/finished/stopped/scheduled rows stay still; offscreen, drag, hidden-tab and Reduced Motion gates hold. The panel, rail and Home share the policy. Lead clarification: all ten looks, NieR’s own Diamond/fallback loader for working agents, never animated NieR Pip. No command, event, setting or new clock.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-253, ContractName:Plans/FinalGUISpec.md#F3-664, ContractName:Plans/DRY_Rules.md#DR-077

- 2026-10-30: **Q22, Jared — NieR becomes the fifth theme family.** DL-257 supersedes the independent override: Basic, Friendly, Glass, Retro, NieR; ten Light/Dark variants. Settings removes general.visual.nier-mode (migration-only), retains NieR parts/background as Adjust, and counts 1010 inventory rows. Selectors and onboarding share family nier through the existing appearance owner; three checkbox bindings become non_dispatch tombstones, preview_nier/nier_mode retire, and transition direction follows Q22. Focused static proof does not certify native behavior or reseal governance.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-257, ContractName:Plans/Settings_System.md#SSYS-043, ContractName:Plans/FinalGUISpec.md#F3-425, ContractName:Plans/DRY_Rules.md#DR-056

- 2026-09-28 (historical; superseded by Q22, Jared 2026-10-30, DL-257): the original three-row NieR override was admitted at 916 rows. Current canon selects NieR as the fifth family and retains its 29-part/background Adjust editor; the old boolean is migration-only. The accepted local fonts, original ink scenes, motion limits and single sound owner remain.
- 2026-09-28: User-approved inventory wave: `Plans/settings_inventory.json` admits thirteen Git and SSH rows the Settings guided set-ups write (913 rows; `Plans/FinalGUISpec.md#F3-441` amendment, `Plans/Settings_System.md` section 10): the Git name and email, how Git signs in and its key per code service, commit signing and its key, big-file storage with its size and types, the default ignore list, protected branches, the SSH key list and each server's sign-in. The Settings concept also adopts DL-107 and DL-108 (chat sounds on, Queue as the busy-send default) from the inventory.
- 2026-09-28 (historical Goals templates/recovery/checks presentation superseded by DL-478, 2026-11-12): Settings review round 3 recorded in `Plans/Settings_System.md` (presentation section, subsection 10, `SSYS-042`): Settings sets defaults and runs guided set-ups and does no live work, so Goals in Settings is defaults, templates, recovery and checks with Goals started in the assistant chat or the Planning Wizard, and one chat's actions live in that chat's menu; every listed set-up (language servers, formatters, test, debug and permission profiles, servers, SSH computers and keys, ways in from away, moving a workspace, settings transfer, code services, Git) runs in the onboarding wizard's form; a permission profile carries its four answers and its own rules, which form the profile layer above the project's rules (`Plans/Permissions_System.md#PRECEDENCE-LAYERS`); one shared SSH key list; the Git and SSH rows stay concept-stage proposals until admitted.
- 2026-09-27: Packet-sweep repairs reconcile Named Plan consumer scope and child-parent joins, optional Azure team-project human-only official administration (`ADO-008`), non-Tour Ready navigation to Planning Wizard, typed command/preview/verification mappings, WSL and execution assurance, and durable internal application-update scheduling. Current owner documents and companion fixtures remain authoritative; the selected concept demonstrates their GUI behavior. Static fixtures and concept checks do not admit native handlers, storage writers or production events. See `reports/packet-repairs-20260927/README.md` for the bounded repair and verification record.



> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


## Change Summary

- 2026-12-19: Registered `Plans/Scout_Competitive_Analysis.md` as the canonical New Plan Authoring Profile owner of Scout, Puppet Master's competitive-analysis step (`SCA-001`..`SCA-025`): its stages and what each may read, the rule that a source is a product, verbatim claims and their routing, the Scout card contract, the phone and desk views, card identity, the must-ask labels, cap and guard, silence, the per-plan decision record, its tiers and what it measures. In the same draft, `Plans/Decision_Log.md#DL-2624` records Jared's 2026-12-07 answer A to card CARDS-1, and `Plans/Planning_Wizard.md#PWIZ-133` owns typed decision cards: options with what you get and what it costs, a suggested answer, evidence, hard or soft, their own panel with one detailed card at a time, DL-036's four response types, one explicit Accept all suggested answers action, and not asked kept apart from pending. The owners that stated DL-036's card rule take the change, `QMAX-021` adds Scout's asked cards to the question counter as an additive extension, and `Plans/Plan_To_Node_Compilation.md#PNC-041` makes a card that was not asked and is not recorded as already settled a context record on the WorkNodes it touches, never a change or an unresolved item. Accept all suggested answers never answers a hard card (Jared's answer A to card ACCEPT-ALL-1, `Plans/Decision_Log.md#DL-2624`).
  ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-041

- 2026-10-31: DL-270 records Jared's answers to the storage review's 13 decision cards: the recommended option on each. The event log compresses sealed segments, with the format ready for more; an ordinary batch takes one disk sync and key moments a full flush; large payloads are stored once by fingerprint; chats open from ready-made pages under a CI speed gate, with load-older paging mandatory; the always-on JSON copies give way to dump, inspect, tail and export commands; redb gets value limits, two files, quick repair and scheduled compaction; a Parquet archive with DuckDB on demand answers questions over history, detailed usage records follow the existing retention setting (90 days by default) and daily usage totals are kept; backups copy in the background; the SQLite ban is written as Jared's four requirements and gated on every OS; remote streams use zstd; screenshots become lossless WebP; and data sits where desktop indexers don't look. Amended 2026-10-31 (DL-270): the commands part is `Plans/Commands_System.md` CS-107 and `Plans/UI_Command_Catalog.md` UCC-212: reclaim reuses `cmd.storage.compaction.request` (one action for the whole storage instance, results shown per group) and chat load-older is the new `cmd.chat.load_older`; `pm db dump`, `pm inspect`, `pm tail` and `pm export` are command-line reads with no command id (SP-339). Storage health, the record inspector (F3-666), the last verified backup (BRS-031) and chat load-older (ACD-242, F3-667) go to FinalGUISpec; bindings go to Wiring_Matrix.production.json.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-270, ContractName:Plans/storage-plan.md#SP-335, ContractName:Plans/storage-plan.md#SP-345, ContractName:Plans/assistant-chat-design.md#ACD-242, ContractName:Plans/usage-feature.md#UF-108, ContractName:Plans/Backup_Restore_System.md#BRS-031, ContractName:Plans/Remote_Access_System.md#RAS-016

- 2026-10-30: F3-1 final GUI 5abe285507 aligns F3-5 entry/exit click-through on every page (Usage included, first mount and late completion guarded) and F3-6 inbox push measured after owner open/reopen from resting/destination layout height, updated for content/resize and cleared on close. Prose precedes companions; no command, binding, setting or native evidence is added. Focused verification only; the lead’s landing check supplies the next full gates/dry.
  ContractRef: ContractName:Plans/FinalGUISpec.md#F3-447, ContractName:Plans/FinalGUISpec.md#F3-461, ContractName:Plans/Commands_System.md#CS-102, ContractName:Plans/UI_Wiring_Rules.md#UIW-045, ContractName:Plans/Wiring_Matrix.md#WM-097

- 2026-10-30: F3-1 final GUI 70b30f482f fixes the exact first-card anchor: match the theme menu’s resting top (the theme selector control’s resting bottom plus the shared 6 px menu gap), not title-bar bottom + 6 px; negative drop is permitted. The shared inbox owner’s measured open-inbox stage offset and the entering-card click guard remain. Prose and static fixtures distinguish selector geometry, absent-selector fallback and inbox state before the final gates/dry pass.
  ContractRef: ContractName:Plans/FinalGUISpec.md#F3-447, ContractName:Plans/FinalGUISpec.md#F3-460, ContractName:Plans/Decision_Log.md#DL-228, ContractName:Plans/UI_Wiring_Rules.md#UIW-045, ContractName:Plans/Wiring_Matrix.md#WM-097

- 2026-10-30: Jared's G2 follow-up approves widen-first Activity Detail, then docking/squeezing at the column limit while at least 360 px of messages remain, and full-height cover below that. His F3-1 follow-up replaces Jared #19's control-clearance rule: every page stages notices tight under the title bar at the bell with the theme-menu gap, permitting covered controls/chat head; entering cards take no clicks and Reduced Motion settles instantly. The explicit open-inbox exception retains the shared owner’s measured stage offset below the bell-anchored inbox (bf5115d9d9), recorded separately from Jared’s quoted answer. DL-254 and DL-228 amend existing owners, bindings and static presentation fixtures; no new command, setting or native certification. The final gates/dry pass follows the lead's new GUI head.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-254, ContractName:Plans/Decision_Log.md#DL-228, ContractName:Plans/FinalGUISpec.md#F3-447, ContractName:Plans/FinalGUISpec.md#F3-535, ContractName:Plans/assistant-chat-design.md#ACD-506

- 2026-10-30: PM7 final-review N1/N2 corrections keep reused Browser/Terminal/Scheduling Touch contracts with their actual owners and scope Teacher versus Work thread availability/return by consumer. Final GUI f99ad183d2 aligns shared drag/idle motion admission with ACD-475 and gives shared Stop/Quit checkboxes distinct states. G2 squeeze and F3-1 toast placement are superseded by Jared’s later 2026-10-30 follow-ups recorded above. No third review, new command, native-proof promotion or reseal.
  ContractRef: ContractName:Plans/Commands_System.md#CS-106, ContractName:Plans/Wiring_Matrix.md#WM-097, ContractName:Plans/UI_Command_Catalog.md#UCC-135, ContractName:Plans/assistant-chat-design.md#ACD-475, ContractName:Plans/FinalGUISpec.md#F3-665

- 2026-10-30: PM7 companion review fix1 (D7/D8/D13, G4/D10, S1/S2/S6, A5/PC2) separates local owner selection from thread/page opening, closes Copy/port/schedule-cancel/Rerun dispositions, adds reverse control and preset parity guards, closes local payload branches, and names the chat Working dots face. Exact Project/System visibility tokens and the title lane’s final 1.95 s Working export manifest are reconciled; no GUI edit or native-proof promotion.
  ContractRef: ContractName:Plans/Commands_System.md#CS-105, ContractName:Plans/Commands_System.md#CS-106, ContractName:Plans/Wiring_Matrix.md#WM-097, ContractName:Plans/FinalGUISpec.md#F3-660

- 2026-10-30: Historical source lineage only, not a product API or implementation contract: PM7 Step4 closes source-name alignment at final GUI e9b15abc64: D7 rail/Home Agents share PM7_WORK_UI.list, D2/D7 composer dock producers reuse Processes navigation or local Subagents selection, G4 Resources adds Time and 2 s visible-only sampling, O6/O10/O12 preserve silent hover and drawn Ready handoff, and SND1 uses the shared sound_render/sound_catalog/sound_board Pip tooling. L8 B adds shrinking-height settle and editor overflow consumers to the one sprout owner. G9/C5 records the activity lane’s actual context-ring border-tiling/clear-disc cause and isolated ring layer in ACD-506/DL-254. Native certification and governance reseal remain separate.
  ContractRef: ContractName:Plans/DRY_Rules.md#DR-078, ContractName:Plans/DRY_Rules.md#DR-079, ContractName:Plans/assistant-chat-design.md#ACD-476, ContractName:Plans/FinalGUISpec.md#F3-599, ContractName:Plans/FinalGUISpec.md#F3-663, ContractName:Plans/FinalGUISpec.md#F3-664, ContractName:Plans/Wiring_Matrix.md#WM-097



- 2026-10-30: Historical source lineage only, not a product API or implementation contract: PM7 Step4 review fixes at integration 4c49e10567 align L8 B's shared sprout origin/shown/instant/fade inputs and PM6_SPROUT.morph, plus A4 A's Friendly notification Pip tile and adjacent kind mark. The loader M2 source census confirms the reported obsolete spinner selectors were removed; no remaining exception is added to DR-077.
  ContractRef: ContractName:Plans/DRY_Rules.md#DR-079, ContractName:Plans/FinalGUISpec.md#F3-460, ContractName:Plans/FinalGUISpec.md#F3-660

- 2026-10-30: PM7 Step4 reconciles full GUI integration bbb72b6153 with the stable Plans contracts: B5 dirty Home buffers / Unsaved changes, the read-only System status popover and owner-Settings routes, shared Pip/loader/project/work/editor ownership and release asset names. F3-662 records all-tier Swing ×1 / Think ×1.15 / Hop ×0.78 and accepted 14 px busy-button / 16 px thinking sizes (L-1/L-2). DR-079/F3-461 require the live inbox, File Manager menus and rail resizing to use the one sprout owner, with no inbox exemption. Source-name alignment does not certify native runtime, audio, rendering or governance.
  ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-097, ContractName:Plans/FinalGUISpec.md#F3-662, ContractName:Plans/FinalGUISpec.md#F3-664, ContractName:Plans/DRY_Rules.md#DR-079



- 2026-10-30: Jared answered every PM7 decision card. All unmodified recommendations are his confirmed decisions. DL-235–239 and DL-254–256 apply X3 B (NieR eyes through every static/live band at every size), A2 B (always-on tray; minimize-to-tray controls Close only), L8 B / DR-079 (one sprout owner for all menus), O2 A (approved-concept fidelity, implementation technique open), O6 (silent look hover changes no theme; click selects), O12 B (Creating Continue/Ready wait for the last block; Reduced Motion instant), G1 B (view-local Pin survives thread switches with new-thread data; unpinned closes), and SND1 B (tools’ measured sound numbers for landing; Jared listens later in the product). G1 restores ui.activity_detail.pin / chat.activity.pin without a persisted setting or runtime write. Step4 GUI-name alignment remains separate; no governance reseal or native certification is supplied.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-235, ContractName:Plans/Decision_Log.md#DL-238, ContractName:Plans/Decision_Log.md#DL-254, ContractName:Plans/Decision_Log.md#DL-256, ContractName:Plans/DRY_Rules.md#DR-079

- 2026-10-29: PM7 build W1–W9 adopts Pip brand/agent kit, project box A, full onboarding/Pip parts, universal loader, thread Processes and platform Agents/Processes/Resources with quit, plus the full-size Activity Detail/wider chat/Glass repairs. DL-235–DL-256 retain decision IDs X1–X3, A1–A5, B1–B7, L1–L8, O1–O12, S1–S9, PC1–PC5, G1–G10, D1–D14 and RM1; X1/L1/S9/O11/G4 are explicit Jared rulings. F3-660–F3-665, DR-076–DR-078, SSYS-056/057 and SIR-054 own the changes. The two PM7 admissions historically brought the count to 1011; Q22 later retires one row, making the current count 1010; status keys remain 22. Tour redesign, Home work-panel tab and new panel shortcuts/OS badge rollout remain deferred. Jared’s 2026-10-30 L8 B ruling brings duplicate sprout cleanup into this build. No governance reseal or native certification is supplied.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-235, ContractName:Plans/FinalGUISpec.md#F3-660, ContractName:Plans/FinalGUISpec.md#F3-664, ContractName:Plans/Shared_Integration_Runtime.md#SIR-054


- 2026-10-23: DL-233 records Jared's answers on two of the 5.6 Pro port's open items. The scripted stand-in chat is removed, with its obsolete choice and Home options row; the hosted 5.6 Pro chat is the Home column's only chat surface. Pinned History follows the panel redesign: 240 px, or 200 px only in a capped column under 540 px, and the column grows by the width History is drawn at, a width the person dragged included, so the messages keep theirs; while the narrow ladder takes that width back History shows as its flyout and the pin is kept. DL-232, F3-637, F3-659, ACD-504 and SSYS-055 are amended in place. Concept checks supply no native or governance certification.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-233, ContractName:Plans/FinalGUISpec.md#F3-637, ContractName:Plans/FinalGUISpec.md#F3-659, ContractName:Plans/assistant-chat-design.md#ACD-504, ContractName:Plans/Settings_System.md#SSYS-055

- 2026-10-23: DL-234 records Jared's answer to the 5.6 Pro port's open items: the lead's rulings stand, the Thought Stream admission among them, and the chat shows the model's reasoning live. ACD-221 owns the presentation: a thinking block of its own before the reply, Auto folding it to one line when the answer starts, Expanded keeping it open. ACD-470, ACD-504, SSYS-055, CS-104 and DL-232 no longer describe the display as pending. Native runtime acceptance remains separate.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-234, ContractName:Plans/assistant-chat-design.md#ACD-221, ContractName:Plans/assistant-chat-design.md#ACD-470, ContractName:Plans/Settings_System.md#SSYS-055, ContractName:Plans/Commands_System.md#CS-104

- 2026-10-23: DL-234 is amended with Jared's answers to the thinking lane's four questions: "Folds.", "Default 8, adjustable in settings.", "Keep" and "Leave it". The agent turn's fold before its work, NieR's thinking ink and the recorded run stay as built. Auto's live thinking window shows eight lines by default, and `general.interaction.thought-stream-lines` (Lines shown while thinking: 4, 6, 8, 12 or 16, under Show thinking; 1,009 inventory rows) adjusts it from Settings, New chat defaults and the composer's Thought Stream menu; Expanded stays uncapped. ACD-221, SSYS-055, UCC-208 and `Plans/settings_inventory.json` are amended in place. Concept checks supply no native or governance certification.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-234, ContractName:Plans/assistant-chat-design.md#ACD-221, ContractName:Plans/Settings_System.md#SSYS-055, ContractName:Plans/UI_Command_Catalog.md#UCC-208

- 2026-10-22: DL-232 binds the 5.6 Pro chat port to the existing Home column and universal panels. F3-659 and ACD-504 own the hosted replacement and its carry-over layout repairs; DR-075 keeps shared host and preference ownership single. SSYS-055 maps existing chat preferences and restores the admitted History default row without turning layout pins into Settings. UCC-208, CS-104, UIW-044 and WM-096 reuse the existing command and wiring identities. PWIZ-036 preserves the accepted tour until its already-decided later redo. Concept integration supplies no native or governance certification.
  Final reconciliation at integrated concept `59ca2d4382` records the built surface table, thread-bound captures, thread-bound context actions, attachment tabs and bounded More Info, and the one Studio's Chat section. Pending at this snapshot: capture composer attachment/list/insertion destination handling (isolated delivery is fixed), shared editor visibility after panels hide (the separate run-card wrapper passes), final looks/carry-over and hover verification, films, preview-only Thought Stream, session-only All chats ELI5, and full container/single-overlay-root acceptance. Thought Stream admission remains the lead's ruling for Jared's ratification.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-232, ContractName:Plans/FinalGUISpec.md#F3-659, ContractName:Plans/assistant-chat-design.md#ACD-504, ContractName:Plans/DRY_Rules.md#DR-075, ContractName:Plans/Settings_System.md#SSYS-055, ContractName:Plans/UI_Command_Catalog.md#UCC-208, ContractName:Plans/Wiring_Matrix.md#WM-096, ContractName:Plans/Planning_Wizard.md#PWIZ-036

- 2026-10-21: Owner decision DL-231 on Chat Room rounds, recorded in plain words (`Plans/Decision_Log.md#DL-231`): a Chat Room runs its rounds by itself, starting round 1 when the room starts and each later round under the same turn policy until its last round or its stop condition, so a finished round alone is no longer the user's move; existing permission, needs-you and Grill Me gates stay in force. A Pause between rounds option (`pause_between_rounds`, off by default, with a Settings default) brings back the wait after every round with Next Round; it is set as a draft on the setup sheet and, while the room runs, can be changed from its card or run view through `cmd.collaboration.reconfigure` (`Plans/Collaborative_Workflows.md#CWR-044`, `#CWR-024`, `#CWR-031`, `#CWR-032`). The room still waits after its last round, and the chat's dock uses yourmove for pacing and other user turns, including every Grill Me session's current Confirm; questions, approvals and failures use needs (`Plans/assistant-chat-design.md#ACD-476`).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-231, ContractName:Plans/Collaborative_Workflows.md#CWR-044, ContractName:Plans/Collaborative_Workflows.md#CWR-024, ContractName:Plans/Collaborative_Workflows.md#CWR-031, ContractName:Plans/Collaborative_Workflows.md#CWR-032, ContractName:Plans/assistant-chat-design.md#ACD-476

- 2026-10-16: Owner decision DL-218 on Wonderer and Grill Me, recorded in plain words (`Plans/Decision_Log.md#DL-218`): in Crew, BrainStorm and Chat Room the Wonderer runs alongside the run and feeds tethered, sourced leads to the agents, who decide each one with a reason; it never votes, argues or sends its own leads to research, a BrainStorm sees its leads only after the blind proposals, and Check it is the user's override in all three kinds (`Plans/Collaborative_Workflows.md#CWR-041`, `#CWR-043`). Grill Me is the grilling Skill turned on by a switch, never a participant: whoever already talks to the user grills the user in frontier rounds, the question cap stays as a safety net, and nothing acts until the user confirms what was agreed (`#CWR-042`, `Plans/Assistant_Plan_Runtime.md#APR-072`). The two methods are `Plans/Skills_System.md#SS-037` and `#SS-038`, and the Wonderer Persona's stance is `Plans/Personas.md#P-059`. The companions are `Plans/UI_Command_Catalog.md#UCC-205` and `#UCC-206`, `Plans/Commands_System.md#CS-103`, `Plans/Wiring_Matrix.md#WM-094`, `Plans/assistant-chat-design.md#ACD-503`, `Plans/Automated_Testing_System.md#ATS-078`, `Plans/Contracts_V0.md#CV-363`, and `Plans/storage-plan.md#SP-334` with `MIG-021`, plus the collaboration and assistant-chat schema/fixture pairs.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-218, ContractName:Plans/Collaborative_Workflows.md#CWR-041, ContractName:Plans/Collaborative_Workflows.md#CWR-042, ContractName:Plans/Collaborative_Workflows.md#CWR-043, ContractName:Plans/Skills_System.md#SS-037, ContractName:Plans/Skills_System.md#SS-038, ContractName:Plans/Personas.md#P-059, ContractName:Plans/Assistant_Plan_Runtime.md#APR-072

- 2026-10-10: Owner decisions DL-180 to DL-185 on the PMConcept7 home redesign, recorded in plain words with Jared's words of 2026-10-09 and 2026-10-10 (`Plans/Decision_Log.md#DL-180`): the home centre becomes one universal panel system, a split tree of panels that each hold any tab kind, with one tab strip, one "+" menu and one "+N" list for every panel, one opening rule for every file reference a person clicks, four named layouts, a centre-width narrow ladder and a chat column fixed on the right whose only way to move is Pop out (`Plans/FinalGUISpec.md#F3-630` to `#F3-639`, `#F3-647`); the terminal is one session per tab with new chrome and features, shared safely by people and agents, with no AI of its own (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180` to `#SMPFS-184`, `Plans/FinalGUISpec.md#F3-640`, `#F3-641`, `#F3-646`); the complete kitty graphics protocol, sixel and iTerm2 images in the first terminal release (DL-182, `#SMPFS-181`, `#F3-645`); one layered terminal appearance model, effects and the editor's and terminal's faces under Jared's D17a (DL-183, `#F3-642` to `#F3-644`); one shell-wide rule against side stripes, emoji and pills (DL-184, `Plans/DRY_Rules.md#DR-069`, `#F3-648`); the later chat integration requirements (`Plans/assistant-chat-design.md#ACD-501`). The old Home model of four fixed editor panels, a singleton dashboard, terminal sections in a bottom zone and a movable chat is superseded. Companions: commands (`Plans/UI_Command_Catalog.md#UCC-200` to `#UCC-203`, `Plans/Commands_System.md#CS-100`, `#CS-101`; tab operations are `cmd.panel_tab.*`, layout operations extend `cmd.workspace_layout.*`), wiring (`Plans/Wiring_Matrix.md#WM-090` to `#WM-092`, `Plans/UI_Wiring_Rules.md#UIW-040` to `#UIW-042`, `Plans/Wiring_Matrix.production.json` and its exclusions), DRY (`Plans/DRY_Rules.md#DR-065` to `#DR-071`), settings (`Plans/Settings_System.md#SSYS-050`, `#SSYS-051`), storage and contracts (`Plans/storage-plan.md#SP-330` to `#SP-332`, `Plans/Contracts_V0.md#CV-360` to `#CV-362`, `Plans/home_workspace_layout_v2.schema.json`; a v1 layout converts on first read and is never reset), the chat (`Plans/assistant-chat-design.md#ACD-500` to `#ACD-502`), the Guided Tour (`Plans/Planning_Wizard.md#PWIZ-035`), dashboard boards (`Plans/Widget_System.md#WS-030`), file opens (`Plans/FileManager.md#F-090`), the artifact viewer (`Plans/Runtime_Artifacts_Panel.md#RAP-065`), certification (`Plans/Automated_Testing_System.md#ATS-075`, `#ATS-076`), the checklist (`Plans/GUI_Rebuild_Requirements_Checklist.md#GRRC-040`) and the words (`Plans/Glossary.md#G-030`). `workspace.layout_changed` moves to its 2.0.0 payload (`Plans/Contracts_V0.md#CV-361`) only when Jared approves the Event Authority checkpoint; until then the registered family stays 1.1.0.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/Decision_Log.md#DL-181, ContractName:Plans/Decision_Log.md#DL-182, ContractName:Plans/Decision_Log.md#DL-183, ContractName:Plans/Decision_Log.md#DL-184, ContractName:Plans/Decision_Log.md#DL-185, ContractName:Plans/FinalGUISpec.md#F3-630, ContractName:Plans/FinalGUISpec.md#F3-635, ContractName:Plans/FinalGUISpec.md#F3-640, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180, ContractName:Plans/UI_Command_Catalog.md#UCC-200, ContractName:Plans/Wiring_Matrix.md#WM-090, ContractName:Plans/DRY_Rules.md#DR-065, ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/Contracts_V0.md#CV-361

- 2026-10-09: Owner decisions DL-173 to DL-179 on the redesigned Usage page, which replaces the old one in PMConcept7, recorded in plain words (`Plans/Decision_Log.md#DL-173`): the redesign's requirements, its presentation and one owner for its presentation grammar (`Plans/usage-feature.md#UF-107`, `Plans/FinalGUISpec.md#F3-628`, `Plans/DRY_Rules.md#DR-058`), with the review copy `Concepts/UsageTestPMConcept7.html` retired on the owner's instruction, the concept's look freed from the Slint portability notes and no framework pin changed; the Accounts room acting in place, with Use this account as an override through `cmd.account.select_profile` and a per-provider auto-switch whose toggle, switch level, warning level and cooldown gain the provider scope (the cooldown also a global one) and resolve as MA-073 sets out, the toggle and switch level edited by Usage and Settings as one value through the Settings transaction (`Plans/Multi-Account.md#MA-073`, `#MA-049`, `Plans/FinalGUISpec.md#F3-441`, `Plans/Settings_System.md#SSYS-044`, `Plans/usage-feature.md#UF-093`), and every account of a provider listed in Plans & limits (DL-174); pace without countdowns and readable sizes (DL-175); narrower widgets, real move and resize previews, rethought size presets, and Tidy and gravity committing as one settled layout transaction with one receipt and no new command, gravity applied once the gesture settles and Tidy carried by the optional `arrange` field of `cmd.widget.move` (`Plans/Widget_System.md#WS-017`, `#WS-019`, `#WS-020`, `Plans/usage-feature.md#UF-094`, `#UF-096`, `Plans/FinalGUISpec.md#F3-514`, `Plans/Wiring_Matrix.md#WM-045`; DL-176); Live readings on by default with a remembered, view-only Live / Paused control, and the demo hour kept as a concept control (`Plans/usage-feature.md#UF-089`, `#UF-095`; DL-177); heroes, a calm colour ramp, the hero key light and folded facts with nothing dropped (DL-178); and the chat assistant's menus, official provider logos and the family motion voices, Friendly and Glass made distinct from Basic (`Plans/assistant-chat-design.md#ACD-475`, `Plans/DRY_Rules.md#DR-043`; DL-179). Every new or changed Usage control resolves to an existing command or a view-only disposition (`Plans/UI_Command_Catalog.md#UCC-147`, `Plans/Commands_System.md#CS-067`, `#CS-068`), and the Live / Paused choice is the ninth Usage view family of the storage owner (`Plans/storage-plan.md#SP-248`).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-173, ContractName:Plans/Decision_Log.md#DL-174, ContractName:Plans/Decision_Log.md#DL-175, ContractName:Plans/Decision_Log.md#DL-176, ContractName:Plans/Decision_Log.md#DL-177, ContractName:Plans/Decision_Log.md#DL-178, ContractName:Plans/Decision_Log.md#DL-179, ContractName:Plans/usage-feature.md#UF-107, ContractName:Plans/FinalGUISpec.md#F3-628, ContractName:Plans/DRY_Rules.md#DR-058, ContractName:Plans/Multi-Account.md#MA-073, ContractName:Plans/Settings_System.md#SSYS-044, ContractName:Plans/Widget_System.md#WS-019, ContractName:Plans/UI_Command_Catalog.md#UCC-147
- 2026-10-09: Owner request DL-159, the assistant chat opens in the stored look from its first frame (`Plans/Decision_Log.md#DL-159`): a reader that runs before the first frame reads the chat's own look store, never writes it and keeps no copy of the theme, so every theme, NieR Mode with any parts and reduced motion paint correctly from frame 1 (`Plans/FinalGUISpec.md#F3-612`, applying F3-468's boot paint); NieR Mode's boot log and reboot moment are unchanged; one first-paint reader per page, and the chat's reader is dropped when the chat is ported into PMConcept7 (`Plans/DRY_Rules.md#DR-054`). No command, setting or wiring entry changes.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-159, ContractName:Plans/FinalGUISpec.md#F3-612, ContractName:Plans/FinalGUISpec.md#F3-468, ContractName:Plans/DRY_Rules.md#DR-054
- 2026-10-09: Decision DL-163, the Jujutsu view of Source Control gets its own five tabs (`Plans/Decision_Log.md#DL-163`): answering the owner's question whether the Jujutsu view should have tabs, it gets its own strip of Changes, Workspaces, History, Bookmarks and Operation Log beside Git's unchanged Changes, Worktrees, History and Branches, with the engine switch keeping the slot, both strips fitting by their longest label, Publish and review as the footer card in both engines, and Undo and Refresh in the Jujutsu panel head (`Plans/FinalGUISpec.md#F3-623`); the five views' rows, states and actions use existing commands only (`#F3-624`). Consumers updated: `Plans/Source_Control_System.md#SCS-005` (per-engine tab strips, the footer card, bookmark state axes and the rename disclosure), `Plans/FinalGUISpec.md#F3-529` and `#F3-552`, `Plans/UI_Command_Catalog.md#UCC-163` and `Plans/Jujutsu_Integration.md#JJI-008` (the view is called Operation Log), `cmd.source_control.select_tab` and `cmd.source_control.stash` in `Plans/UI_Command_Catalog.md`, `Plans/GitHub_Integration.md#GI-004` and its Source Control surface note, and `Plans/Jujutsu_Integration.md` section 4.1. No command, action, disabled-reason code or wiring row is added.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-163, ContractName:Plans/FinalGUISpec.md#F3-623, ContractName:Plans/FinalGUISpec.md#F3-624, ContractName:Plans/Source_Control_System.md#SCS-005
- 2026-10-09: Owner decision DL-162, the left rail takes the Polish design (`Plans/Decision_Log.md#DL-162`): the nine rail panels keep the Cozy Shelves structure and coloured shelf boxes with tighter geometry, one type ladder with nothing under 11 px and the looks' own faces (`Plans/FinalGUISpec.md#F3-618`; F3-474 and section 3.5 amended for the rail); statuses are a glyph and a coloured word, counts are plain numbers, and nothing is a pill or carries a coloured side bar (`#F3-619`); text fits by layout and is never abbreviated, tab strips included (`#F3-620`; `#F3-480` (3), `#F3-445`, `#F3-196`, `Plans/Containers_Registry_and_Unraid.md#CRAU-098`, `Plans/UI_Command_Catalog.md#UCC-136` and `Plans/GitHub_Integration.md#GI-039` amended); every rail dropdown is the chat picker and motion follows each theme family (`#F3-621`); the worktree owner filter is an Owner dropdown and the publish and review card folds, with no new command (`#F3-622`, `Plans/WorktreeGitImprovement.md#W-075` amended); and one owner keeps the rail's look (`Plans/DRY_Rules.md#DR-057`). Consumers updated: `Plans/Runtime_Artifacts_Panel.md#RAP-049`, `Plans/FileManager.md#F-074` and `Plans/Automated_Testing_System.md#ATS-028`. Later the same day under this decision: tab switches are redone per theme family (`#F3-621`); the remaining six panels and the bottom Debug tab take the design in their owner units with no new command, action or wiring row (`Plans/FinalGUISpec.md#F3-045`, `#F3-046`, `#F3-477`, `#F3-483`, `#F3-484`, `#F3-485`, `#F3-488`, `#F3-490`, `#F3-528`, `Plans/GitHub_Integration.md#GI-035`, `#GI-036`, `#GI-040`, `Plans/Runtime_Artifacts_Panel.md#RAP-050`, `#RAP-051`, `Plans/FileManager.md#F-076`); the status glyphs gain paused, immutable and errored (`#F3-619`); and the More tray opens as the chat picker (`#F3-625`, `#F3-419` amended). The Jujutsu view's tabs are DL-163's. `Concepts/PMConcept7.html` now carries the Polish rail through its opus-5.5 build, with `Concepts/LeftRailPMConcept7.html` kept for comparison (`Plans/UI_Wiring_Rules.md` section 0.1 note).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-162, ContractName:Plans/FinalGUISpec.md#F3-618, ContractName:Plans/FinalGUISpec.md#F3-619, ContractName:Plans/FinalGUISpec.md#F3-620, ContractName:Plans/FinalGUISpec.md#F3-621, ContractName:Plans/FinalGUISpec.md#F3-622, ContractName:Plans/FinalGUISpec.md#F3-625, ContractName:Plans/DRY_Rules.md#DR-057
- 2026-10-09: Owner decision DL-153 on the next steps of the NieR onboarding showpiece (`Plans/Decision_Log.md#DL-153`): the pre-paint layer shows the look stored for the Project the application opens on, NieR Mode included, read from that Project's Settings and stored nowhere else (`Plans/FinalGUISpec.md#F3-468`, amended); a new install's onboarding always starts in Basic Dark and Run Onboarding Again starts in the look on screen, each preselected (`Plans/FinalGUISpec.md#F3-520`, amended); onboarding's wake, act card and curtain call take five styles, NieR's whenever the NieR family is selected and otherwise the painted family's own in both its variants (`Plans/FinalGUISpec.md#F3-600`, new; `#F3-598` and `#F3-599`, amended); and the application's own notices about the Guided Tour's restore stay quiet in every look (`Plans/FinalGUISpec.md#F3-521`, amended). No settings key, theme variant, NieR part, sound setting, command id, route or tour action is added. The lead's wiring rulings under existing canon (agent rulings, not owner answers) give DL-152's look controls their commands and actions: the live ones compose `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply`, the NieR Mode editor opens, closes and replays through `ui.settings.nier_editor.*`, onboarding's look controls use one new typed local action, `ui.onboarding.choose_look` (fourteen in all), the sound library's Which look switch and Show N more takes are typed local actions beside `cmd.sound.preview`, the Tour's Look menu is not a tour action, and `Plans/DRY_Rules.md#DR-056` (new) keeps one NieR Mode editor, reboot plate, look store and set of hero moments. Consumers updated: `Plans/Planning_Wizard.md` Product Onboarding and Guided Tour owner addendum and PWIZ-021, PWIZ-022 and PWIZ-023; `Plans/UI_Wiring_Rules.md#UIW-015` and its result table; `Plans/Wiring_Matrix.md#WM-041` and `#WM-046`; `Plans/UI_Command_Catalog.md#UCC-106`, `#UCC-108` and `#UCC-120`; `Plans/Settings_System.md` section 4.4, `#SSYS-010` and `#SSYS-043`; `Plans/FinalGUISpec.md#F3-082`; `Plans/Automated_Testing_System.md#ATS-020`; `Plans/Decision_Log.md#DL-152` (amended); and the machine companions `Plans/product_onboarding_contracts.schema.json`, `Plans/product_onboarding_contract_fixtures.json`, `Plans/touch_closure.json` and `Plans/Wiring_Matrix.production.json`.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-153, ContractName:Plans/FinalGUISpec.md#F3-600, ContractName:Plans/FinalGUISpec.md#F3-468, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/FinalGUISpec.md#F3-521, ContractName:Plans/FinalGUISpec.md#F3-598, ContractName:Plans/FinalGUISpec.md#F3-599, ContractName:Plans/DRY_Rules.md#DR-056, ContractName:Plans/Settings_System.md#SSYS-043, ContractName:Plans/UI_Wiring_Rules.md#UIW-015, ContractName:Plans/Wiring_Matrix.md#WM-041
- 2026-10-09: Owner request DL-161, PMConcept7 carries its own fonts (`Plans/Decision_Log.md#DL-161`): PMConcept7 embeds Inter, Poppins with Nunito, and IBM Plex Mono at the weights and italics its looks use, with Gelasio standing in for Georgia, its symbols drawn as SVG and built in as PM Symbols, and form controls in the look's face (F3-430 amended), and shares its Inter, Poppins and IBM Plex Mono files byte for byte with the 5.6 Pro chat concept (DR-050).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-161, ContractName:Plans/FinalGUISpec.md#F3-430, ContractName:Plans/DRY_Rules.md#DR-050
- 2026-10-09: Owner decision DL-158 on long answers in the questions card (`Plans/Decision_Log.md#DL-158`): the Ask Card grows with its content up to the room above the composer, then scrolls its body with Back, Skip, Next or Submit and close in reach; long text and web addresses wrap; option and question descriptions show; Something else and the note grow as typed; review keeps answers whole; a card whose content fits is unchanged (`Plans/FinalGUISpec.md#F3-609`; `Plans/assistant-chat-design.md` section 7.4 gains one rule pointing at it).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-158, ContractName:Plans/FinalGUISpec.md#F3-609
- 2026-10-09: Owner decision DL-154 on keeping the collaboration graphs in view as teams and rounds grow, recorded in plain words (`Plans/Decision_Log.md#DL-154`): a setup sheet's cast plate never yields past the leanest drawing that fits its width and draws a team too wide for one row as the wrap, two or three rows with a fork from the lead and a join to You, with the roster scrolling instead and the plate staying at the top of a narrow one-column sheet (`Plans/FinalGUISpec.md#F3-601`); a run card's track shows every Chat Room round up to 20 and wraps a long track down with its words on their own row (`#F3-602`); one plate fit rule, one cast grammar with its wrap and one track primitive carry it (`Plans/DRY_Rules.md#DR-045`). Consumers updated: `Plans/FinalGUISpec.md#F3-566` and `#F3-595`, `Plans/DRY_Rules.md#DR-044`. No command, settings key or wiring row changes.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-154, ContractName:Plans/FinalGUISpec.md#F3-601, ContractName:Plans/FinalGUISpec.md#F3-602, ContractName:Plans/DRY_Rules.md#DR-045
- 2026-10-09: Owner decision DL-156 on the Plan card's buttons, recorded in plain words (`Plans/Decision_Log.md#DL-156`): every Plan surface's actions use one shared action row with one height and type size (`Plans/DRY_Rules.md#DR-047`); the transcript card loses its tinted footer band for one hairline and a status zone on the content edge (`Plans/FinalGUISpec.md#F3-606`); the schedule line reads in rows with its decision on a row of its own (`#F3-607`); and a schedule invalidated with no newer version reads Schedule ended (`Plans/Scheduling_and_Quota_Resume.md#SQR-015`, amended).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-156, ContractName:Plans/FinalGUISpec.md#F3-606, ContractName:Plans/FinalGUISpec.md#F3-607, ContractName:Plans/DRY_Rules.md#DR-047, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-015
- 2026-10-09: Coverage audit of the landed 5.6 Pro chat round (DL-140 to DL-151): commands, wiring and DRY now cover it. Every control the round adds, moves or retires is mapped in `Plans/UI_Command_Catalog.md#UCC-188` and `Plans/Commands_System.md#CS-093`, and no command is added: opening a subagent's live transcript reuses `cmd.agents.open_thread`, and a Subagents preview row opens Activity Detail (`Plans/assistant-chat-design.md#ACD-485` corrected). Wiring: the subagent openers, the Send and Stop chip, and the Goal and To-Do controls gain acceptance checks on five existing entries of `Plans/Wiring_Matrix.production.json` (`Plans/Wiring_Matrix.md#WM-073`, `#WM-074`, `#WM-075`), under two new rules, a control slot that binds one command at a time with a click-count guard (`Plans/UI_Wiring_Rules.md#UIW-030`) and the read-only child transcript document (`#UIW-031`). DRY: one icon registry and one status set (`Plans/DRY_Rules.md#DR-051`), and one transcript renderer for the chat and its child transcripts (`#DR-052`). FinalGUISpec gains the release-candidate polish that landed after DL-151 (Activity Detail tab fit, the collaboration domains' activity bar tone, the one-line Waiting on chip, Back Seat Driver's plain read line; `Plans/FinalGUISpec.md#F3-616`) and decision card 8's full scope, Technical details only on a setup sheet's Advanced page (`#F3-617`). The Goal preview draws the compact Goal projection with no Details button (`#F3-593`, section 7, `Plans/Goal_Runtime_System.md` Goal Activity domain surface).
  ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-188, ContractName:Plans/Commands_System.md#CS-093, ContractName:Plans/Wiring_Matrix.md#WM-073, ContractName:Plans/Wiring_Matrix.md#WM-074, ContractName:Plans/Wiring_Matrix.md#WM-075, ContractName:Plans/UI_Wiring_Rules.md#UIW-030, ContractName:Plans/UI_Wiring_Rules.md#UIW-031, ContractName:Plans/DRY_Rules.md#DR-051, ContractName:Plans/DRY_Rules.md#DR-052, ContractName:Plans/FinalGUISpec.md#F3-616, ContractName:Plans/FinalGUISpec.md#F3-617, ContractName:Plans/assistant-chat-design.md#ACD-485
- 2026-10-09: Owner decision DL-160 removes the Last item button from the To-Do panel's navigation line, which keeps the visible count and Expand all (`Plans/Decision_Log.md#DL-160`); F3-593 is amended to match (`Plans/FinalGUISpec.md#F3-593`). No command or wiring entry existed for the button, so none is retired.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-160, ContractName:Plans/FinalGUISpec.md#F3-593
- 2026-10-09: Owner decisions DL-157 (`Plans/Decision_Log.md#DL-157`): the Schedule ended wording after Build on a scheduled Plan is approved (`Plans/Scheduling_and_Quota_Resume.md#SQR-015`; DL-156 notes it); a bound Goal's Open exact Plan · Vn gets the new command `cmd.chat.plan.open_version`, which opens Plan Vn's document and never Plan Details, and on 2026-10-10 every Open plan button uses it with the version its surface names (`Plans/FinalGUISpec.md#F3-606`, APR-014; `Plans/UI_Command_Catalog.md#UCC-176`, `Plans/Commands_System.md#CS-088`, `Plans/Wiring_Matrix.md#WM-065` with the production entry `assistant.redesign.cmd.chat_plan_open_version`, `Plans/UI_Wiring_Rules.md#UIW-026`, `Plans/FinalGUISpec.md#F3-593`); and activity bar previews are the one exception to the hover tag rule, with the controls it covers listed (`Plans/FinalGUISpec.md#F3-590`, `Plans/UI_Wiring_Rules.md#UIW-013`, F3-523's census).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-157, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-015, ContractName:Plans/UI_Command_Catalog.md#UCC-176, ContractName:Plans/Commands_System.md#CS-088, ContractName:Plans/Wiring_Matrix.md#WM-065, ContractName:Plans/UI_Wiring_Rules.md#UIW-026, ContractName:Plans/FinalGUISpec.md#F3-593, ContractName:Plans/FinalGUISpec.md#F3-590, ContractName:Plans/UI_Wiring_Rules.md#UIW-013
- 2026-10-08: Owner decisions DL-145 to DL-151 on sixteen tweaks to the assistant chat and the eight decision cards of 2026-10-07, recorded in plain words (`Plans/Decision_Log.md#DL-145`): the chat's hover labels follow the app's deliberate-intent hover tag, which gains press-to-close, and activity previews wait for a deliberate dwell (`Plans/FinalGUISpec.md#F3-590`, `#F3-523`); More keeps a message's chrome on its row and the Context capability boxes draw their whole outline (`#F3-591`); a setup sheet's dropdown closes from its own trigger (`#F3-568`); the capabilities wand is drawn in colour (ink under NieR Mode), the Fast bolt strikes top-down without going dark, and Grill Me's glyph is a kettle grill (`#F3-588`, `#F3-584`, `#F3-589`); step tiles, a readable In your chat preview and a draggable send time, with Technical details gone from Schedule Message, Build At, the Scheduled manager and message records (`#F3-592`, `#F3-573`); a tidy Goal panel, one-line To-Do rows (a second scoped exception to the 2026-09-08 rollback) and a read-only live subagent transcript whose work stretches collapse to one row each (`#F3-593`, `Plans/assistant-chat-design.md#ACD-485`); agents drawn as puppets and the agent graphs as cast plates, with Technical details gone from run cards and run views (`#F3-594`, `#F3-595`); the Ask Card's new look (`#F3-596`); and the Retro themes following PMConcept7's colours and box grammar, with the app's Retro token tables taking PMConcept7's values and Retro Light's focus turning blue (`#F3-597`, `#F3-426`, `#F3-201`). Consumers updated: `Plans/FinalGUISpec.md` sections 7, 8, 13, 13.2 and 24 and F3-542/562/566/569/580, `Plans/assistant-chat-design.md#ACD-469` and v3 item 20, `Plans/Collaborative_Workflows.md#CWR-018` and `#CWR-019`, `Plans/Goal_Runtime_System.md` Goal Activity Detail, `Plans/ToDo_Runtime.md` Activity projection and section 9, `Plans/Scheduling_and_Quota_Resume.md#SQR-013` and `#SQR-015`, `Plans/UI_Command_Catalog.md#UCC-170`, `Plans/Commands_System.md#CDRY-021`, `Plans/DRY_Rules.md#DR-044`, and `Plans/Decision_Log.md#DL-122` and `#DL-140`.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-145, ContractName:Plans/Decision_Log.md#DL-146, ContractName:Plans/Decision_Log.md#DL-147, ContractName:Plans/Decision_Log.md#DL-148, ContractName:Plans/Decision_Log.md#DL-149, ContractName:Plans/Decision_Log.md#DL-150, ContractName:Plans/Decision_Log.md#DL-151, ContractName:Plans/FinalGUISpec.md#F3-590, ContractName:Plans/FinalGUISpec.md#F3-591, ContractName:Plans/FinalGUISpec.md#F3-592, ContractName:Plans/FinalGUISpec.md#F3-593, ContractName:Plans/FinalGUISpec.md#F3-594, ContractName:Plans/FinalGUISpec.md#F3-595, ContractName:Plans/FinalGUISpec.md#F3-596, ContractName:Plans/FinalGUISpec.md#F3-597, ContractName:Plans/assistant-chat-design.md#ACD-485
- 2026-10-07: Owner decision DL-152 on NieR Mode where a look is chosen and on onboarding and Guided Tour presentation and sound (`Plans/Decision_Log.md#DL-152`): the title-bar theme selector, the onboarding look choice and the onboarding and Tour Look menus carry a NieR family choice with an Adjust NieR button (Q22) that opens the NieR Mode editor as a popup or, inside onboarding, as a panel of the window, and during setup NieR Mode is a preview written with the look (`Plans/FinalGUISpec.md#F3-082`, `#F3-520`, `#F3-521`, `#F3-598`); while NieR Mode is painted, onboarding and the Tour draw NieR ink marionettes and take a NieR direction gated by the existing parts (`Plans/FinalGUISpec.md#F3-598`); onboarding and Tour cues become one Notifications & Sounds category with variants per cue, new moments with fixed fallbacks, a NieR kit while NieR Mode is painted with Menu sounds installed, merged coincident cues and one player for every sound, and the sound library lists every cue (`Plans/FinalGUISpec.md#F3-599`, `#F3-405`). The showpiece pass is part of the same decision: the hero moments, typed text and no large-area flashes (`Plans/FinalGUISpec.md#F3-598`), and the added cues, per-look motifs and a 354-entry library (`Plans/FinalGUISpec.md#F3-599`). NieR Mode gets its own Settings unit (`Plans/Settings_System.md#SSYS-043`), which DL-144 and `Plans/FinalGUISpec.md#F3-589` now cite in place of SSYS-042. No settings key, NieR part, theme variant or onboarding or tour action is added. Consumers updated: `Plans/Settings_System.md` section 4.4 and section 10, `Plans/Planning_Wizard.md` Product Onboarding and Guided Tour owner addendum, `Plans/DRY_Rules.md#DR-043`, `Plans/FinalGUISpec.md` section 6.6 and the F3-426 NieR amendment.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-152, ContractName:Plans/FinalGUISpec.md#F3-598, ContractName:Plans/FinalGUISpec.md#F3-599, ContractName:Plans/FinalGUISpec.md#F3-082, ContractName:Plans/FinalGUISpec.md#F3-405, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/FinalGUISpec.md#F3-521, ContractName:Plans/DRY_Rules.md#DR-043, ContractName:Plans/Settings_System.md#SSYS-043
- 2026-10-07: Owner decisions DL-140 to DL-144 on the assistant chat's look (`Plans/Decision_Log.md#DL-140`): every chat icon is one neon family drawn from one registry, lit like the activity bar with its own part-by-part motion, controls lighting on hover (`Plans/FinalGUISpec.md#F3-584`); one shared set of 13 status marks, with thread-row marks in the wide history drawer only (`Plans/FinalGUISpec.md#F3-585`); the working activity's live step is a dark disc with a lit icon (`Plans/FinalGUISpec.md#F3-586`); the composer's Send and Stop is the solid-living control (`Plans/FinalGUISpec.md#F3-587`); the wand and the Fast-mode lightning bolt (`Plans/FinalGUISpec.md#F3-588`); NieR Mode covers the whole chat and scene changes cross-fade (`Plans/FinalGUISpec.md#F3-589`).
  ContractRef: ContractName:Plans/Decision_Log.md#DL-140, ContractName:Plans/Decision_Log.md#DL-141, ContractName:Plans/Decision_Log.md#DL-142, ContractName:Plans/Decision_Log.md#DL-143, ContractName:Plans/Decision_Log.md#DL-144, ContractName:Plans/FinalGUISpec.md#F3-584, ContractName:Plans/FinalGUISpec.md#F3-585, ContractName:Plans/FinalGUISpec.md#F3-586, ContractName:Plans/FinalGUISpec.md#F3-587, ContractName:Plans/FinalGUISpec.md#F3-588, ContractName:Plans/FinalGUISpec.md#F3-589
- 2026-10-02: DL-139 completed with the owner's answers on the external critique and the GPUI research (`Plans/Decision_Log.md#DL-139`): Slint stays the native framework and the Skia extensions are a fixed, centrally implemented property set (`Plans/FinalGUISpec.md#F3-582`); on a software GPU adapter Puppet Master always uses Skia's CPU raster, even over an explicit GPU choice, warns that no GPU was detected and shows a one-time notice, returns to the GPU automatically after device loss or resume, and keeps motion unchanged on the CPU raster, which is a supported, tested path (`Plans/FinalGUISpec.md#F3-033`); web text has no ClearType guarantee, desktop and web share behavior, not pixels, the web terminal tracks its own selection, and the web GUI applies UI Scale through one root-level CSS scale (`Plans/FinalGUISpec.md#F3-583`, `Plans/Contracts_V0.md#CV-188`); development and test builds of both interfaces expose test-build observability (`Plans/Automated_Testing_System.md#ATS-067`); a GPUI fork was researched and rejected; Jared holds a Slint license. Consumers updated: `Plans/FinalGUISpec.md` §2.1–2.4, §2.7, §9, §11.3, §14.1, the Rendering Surface Addendum, the Theme Token Tables backdrop-filter budget, Appendix B and F3-033/157/158/193/271/297/417/431/473/566/582/583, `Plans/Automated_Testing_System.md#ATS-023`, `Plans/Release_Supply_Chain.md#RSC-012`, `Plans/Contracts_V0.md` §8 and CV-188, `Plans/Decision_Log.md#DL-114`, `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-072` and `#SMPFS-158`, `Plans/Settings_System.md#SSYS-016` and `#SSYS-017`, `Plans/assistant-chat-design.md` §24 and ACD-235, `Plans/rewrite-tie-in-memo.md#RTIM-013`, and this index's FinalGUISpec row and 0PI-010. Slint and Rust version pins are unchanged.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-139, ContractName:Plans/FinalGUISpec.md#F3-033, ContractName:Plans/FinalGUISpec.md#F3-582, ContractName:Plans/FinalGUISpec.md#F3-583, ContractName:Plans/Automated_Testing_System.md#ATS-067, ContractName:Plans/Contracts_V0.md#CV-188
- 2026-10-01: Owner decision DL-139 on the GUI stack (`Plans/Decision_Log.md#DL-139`): the native desktop compiles and ships only Slint's Skia renderer, Skia on the GPU then Skia's own CPU raster, with FemtoVG and Slint's separate software renderer retired; Puppet Master's own Skia renderer extensions add element and backdrop blur, masks, blend modes, saturate/contrast/brightness filters, ClearType text on Windows and selectable rich text (`Plans/FinalGUISpec.md#F3-582`); the web GUI is a Rust Leptos client drawn with browser elements and CSS, replacing the Slint/WASM canvas client (`Plans/FinalGUISpec.md#F3-583`). The owner then confirmed that Slint's own software renderer goes too, that "Slint portability" bans no longer bind for the F3-582 effects, that setup-popup sheets are frosted on the Skia GPU path and solid on the CPU raster with F3-431's blur budget admitting that sheet blur only (`Plans/FinalGUISpec.md#F3-566`, `#F3-431`), and that the web terminal draws reused visible page-text rows from the Rust terminal grid (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-072` web exception, `Plans/FinalGUISpec.md#F3-193`). Consumers updated: `Plans/FinalGUISpec.md` §2.1–2.4, §2.8, §11.3, Appendix B and F3-026/029/030/033/193/271/417/431/566, `Plans/Automated_Testing_System.md#ATS-023`, `Plans/Release_Supply_Chain.md#RSC-012`, `Plans/rewrite-tie-in-memo.md#RTIM-005`, `Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-072` and the Graphics Engine row of `Plans/settings_inventory.json`. Slint and Rust version pins are unchanged.
  ContractRef: ContractName:Plans/Decision_Log.md#DL-139, ContractName:Plans/FinalGUISpec.md#F3-582, ContractName:Plans/FinalGUISpec.md#F3-583, ContractName:Plans/Automated_Testing_System.md#ATS-023, ContractName:Plans/Release_Supply_Chain.md#RSC-012, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-072

- 2026-09-27: User decisions on the Settings rework: family-specific appearance rows (Glass, Retro, Basic) show only while their theme family is active (`Plans/Settings_System.md#SSYS-010`); Commands & Shortcuts uses guided New command and Add shortcut helpers and exposes the clash-handling choice (`Plans/Commands_System.md#CS-081`, S8); one-time registry and Unraid setup flows may run in Settings while container operations stay with Docker Manager (`Plans/Settings_System.md#SSYS-013`); Agent Config is realized inside Settings by the AI Providers, Personas & Crews and Skills managers (`Plans/FinalGUISpec.md` §7.4.7); eleven hand-drawn rows are admitted to `Plans/settings_inventory.json` and Corner roundness, Border width and Scrollbar width default to the theme's own (`Plans/FinalGUISpec.md#F3-441`).
- 2026-09-27: Recorded the Settings rework demonstrated in `Concepts/onboarding/opus-5.5/src/settings`. `Plans/Settings_System.md` gains SSYS-040 (every view draws short everyday groups and one More options disclosure; the plain pages App & Input, Editor & Terminal, Containers, Planning & Interviews and Advanced Settings with their groups; manager tab groups; 44 canonical-id moves between pages; retired hand-written duplicate rows and manager-owned copies; plain-language labels with a sentence-case fallback and worded options, units and bounds; dependent-row visibility; owner routes and form/check/confirm/list/order flows instead of the generic action panel; structured editors; per-account and per-service rows) and SSYS-041 (appearance rows apply as overrides over the per-variant token contract, write nothing while unchanged, and reset removes only what they wrote), with §4.4 and §22 amended. `Plans/FinalGUISpec.md` §25, the Home reset-layout note and the theme-token addendum, `Plans/UI_Wiring_Rules.md` §16 and the Home checklist in `Plans/GUI_Rebuild_Requirements_Checklist.md` consume them. Manager keys, routes, command ids and inventory ids are unchanged; no command, handler, wiring row, inventory row or governance seal is added, and the concept remains fixture-only evidence.
  ContractRef: ContractName:Plans/Settings_System.md#SSYS-040, ContractName:Plans/Settings_System.md#SSYS-041, ContractName:Plans/FinalGUISpec.md#F3-551, ContractName:Plans/UI_Wiring_Rules.md#UIW-020

- 2026-09-27: Registered `Plans/collaborative_workflows_contracts.schema.json` and `Plans/collaborative_workflows_contract_fixtures.json`, the owner schema that `Plans/Commands_System.md` names for every collaborative command, as the static contract family of `Plans/Collaborative_Workflows.md` §12 and the Wand Modules Redesign Addendum (`CWR-018`..`CWR-039`): the section 12 records, the participant disposition, the completion and participant activity projections, the team preset, and the request and result of every collaborative command including `cmd.chat_room.end` and `cmd.brainstorm.research_lead`. The pair joins the closed `CONTRACT_PAIRS` manifest of `scripts/pm-new-contracts-verify.py` and is registered as `ATS-062`. Fields that wait on an open owner question are not admitted. Static contract validation only: no writer, storage key, EventRecord, native handler or production wiring, every command stays `handler_unavailable`, and no readiness unlock or governance seal. Planning lineage is `Plans/ledgers/v2/pldg-20260927-001-wand-collab-workflows/`.
  ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Automated_Testing_System.md#ATS-062, ContractName:Plans/Commands_System.md#CS-085

- 2026-09-27: Registered `Plans/assistant_chat_contracts.schema.json` and `Plans/assistant_chat_contract_fixtures.json`, the owner schema that `Plans/Commands_System.md` (central table and `CS-087`) and `Plans/UI_Command_Catalog.md` (`UCC-156`, `UCC-174`, `UCC-175`) name for the assistant chat commands: the goal editor route, the composer destination set and clear, thread title regeneration, `cmd.chat.eli5.set` (`ELI5ThreadOverrideRequest`: on, off or inherit) and `cmd.chat.eli5.explain_reply` (`ELI5ExplainReplyRequest`/`ELI5ExplainReplyResult`: one extra reply, refused while the reply streams), owned by `Plans/assistant-chat-design.md` (`ACD-462`, `ACD-479`, `ACD-484`, DL-126). The pair joins the closed `CONTRACT_PAIRS` manifest of `scripts/pm-new-contracts-verify.py`. Static contract validation only: no writer, storage key, EventRecord, native handler or production wiring, no handler availability change, and no readiness unlock or governance seal. Planning lineage is `Plans/ledgers/v2/pldg-20260927-005-wand-chat-gui-contract/`.
  ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-484, ContractName:Plans/Commands_System.md#CS-087, ContractName:Plans/UI_Command_Catalog.md#UCC-174

- 2026-09-23: Registered `Plans/back_seat_driver_contracts.schema.json` as the typed machine companion for the six `pm.bsd.*` record families declared by `Plans/Back_Seat_Driver.md` §16, with the central storage disposition row `scd.back_seat_driver.durable.v1` under new storage-plan unit `SP-318`. Routing/contract-materialization only: no physical family, no storage key, no EventRecord registration, no writer, and no handler availability or readiness change; the CS-078 `cmd.bsd.*` rows keep `handler_unavailable` and the command request/result definitions remain future owner-authored artifacts. The legacy `pm.shared_runtime.bsd_runtime_record.v1` completed-review summary is not extended.
  ContractRef: ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/storage-plan.md#SP-318, ContractName:Plans/Commands_System.md#CS-078

- 2026-09-17: Registered `Plans/External_Research.md` as the canonical New Plan Authoring Profile owner of the external research capability (`ERS-001`..`ERS-014`): the five research stages and their admitted inputs with the frozen-plans snapshot, the product brief and the decision-leakage boundary; the four finding classes `correction | capability | product_choice | unsupported_or_covered` and the adjudicated union with candidates that an adjudicator never promotes; delivery of capability and product-choice findings as `DL-036` decision packets; the correction landing path under the standing repair authorization with a currentness re-check, an independent review and a ledger; capabilities and product choices waiting for the user's answer; budget accounting from captured usage plus a bounded in-flight allowance plus retained unresolved charges against lifetime caps, reconciled at job end from native records; the four Project-scoped research limits the user sets; review configuration as one strong model with a turn budget sized to finish plus an optional cheap breadth stage, with admissions as the reported bound; the 60-to-75-minute per-topic latency target with per-stage wall, summed job time and concurrency; adjudication truthfulness with a receipt per credit, source verification of code facts and a same-family disclosure; and run provenance from freeze hashes, installed-binary runtime identity, output manifests and quiesced telemetry before hashing. Contracts `Plans/external_research_contracts.schema.json` and fixtures `Plans/external_research_contract_fixtures.json` join the closed `CONTRACT_PAIRS` manifest of `scripts/pm-new-contracts-verify.py` and are registered as `ATS-054`; consumer references were added to `Plans/assistant-chat-design.md` (`ACD-467`), `Plans/Planning_Ledger_System.md` (`PLS-023`) and `Plans/Settings_System.md` (`SSYS-037`). Planning lineage is `Plans/ledgers/v2/pldg-20260917-002-external-research-canon/`. Every measured figure belongs to the September 2026 Jujutsu research continuations on one frozen case and is cited by path and SHA-256; continuation 5 had not reported, so its review-configuration and latency results are open ledger questions rather than canon placeholders. Static contract validation only: runtime, provider, recovery, security, visual and performance proof remains NOT_RUN; no WorkNodes, NodeSeeds, executable queues, readiness unlocks or governance seal.
  ContractRef: ContractName:Plans/External_Research.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Settings_System.md, ContractName:Plans/Automated_Testing_System.md

- 2026-09-10: Reconciled Product Onboarding with the accepted September 3 draft/copy/late-commit flow. PWIZ-021/022/024/025 and the v2 machine contracts preserve an uncreated durable draft, Settings-owned explicit copy preview/rebind (SSYS-036), narrowly authorized selected-source authentication/read-only account listing (MACS-005 / FGI-011), exact once-only Project commit binding (PJCT-007), and actual-Project-bound paid-provider then Free Models setup. The same thirteen local actions and existing owner commands remain; Final GUI, testing, Crosswalk, UI wiring and Touch Closure consume owner definitions rather than predecessor stage/field lists. SP-252 bundles the v2 Session into the existing Onboarding physical family with coordinator-only predecessor migration; 88 families and 24 retention policies remain. Guided Tour retains its separate v3 Chat/Teacher -> workspace -> Planning contract. This is Plans/schema/static-test reconciliation, not browser-concept implementation, native dispatch/auth/storage/runtime proof, global packet-audit closure, WorkNode/readiness admission or a governance seal.
  ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-021, ContractName:Plans/Project_System.md#PJCT-007, ContractName:Plans/Settings_System.md#SSYS-036, ContractName:Plans/Multi-Account_Connection_Spec.md#MACS-005, ContractName:Plans/Forge_Integrations.md#FGI-011, ContractName:Plans/Models_System.md#MS-122, ContractName:Plans/storage-plan.md#SP-252, ContractName:Plans/FinalGUISpec.md#F3-520, ContractName:Plans/Automated_Testing_System.md#ATS-020

- 2026-09-09: Second Settings manager pass under user correction `USER-SETTINGS-MANAGER-REFRESH-20260909` (chained after `USER-SETTINGS-MANAGER-REFRESH-20260908`): manager-topic canonical settings render inline inside their owning manager before its Advanced disclosure through the authored placement map `Concepts/pm7-tools/settings_refresh/placement.json` (674 inventory rows; 10 of the 12 generated reference pages and the concept-only Assistant page retired; core settings on six plain pages; the planning domain relabelled Planning; the five `branching.plan`/`branching.deep-plan` ids the reference builder dropped are hosted by the map pending subgroup registration); every select and menu in Settings is a concept-drawn listbox with the chat assistant's popout motion; status tokens replace pills; side panels are hero sheets; rosters scroll inside their manager; Notifications regain inline event sounds and event creation with a two-column sound grid; provider accounts show priority, usage windows, and per-account models inline; the New command dialog follows the User Command preset (template, arguments, optional overrides); Away From Home is an ordered private-first route list with user priority; Back Seat Driver is a tabbed kit manager over the canonical rows. New units SSYS-035 and F3-551; SSYS-033, F3-543, SSYS-015, and BSD-028 amended; §22 / §25 principles 11 to 13 added. Preserved: the 38-key manager registry, the 887-row inventory, command ids, and the pinned checkpoint base. Governance boundaries strictly maintained: no native implementation, WorkNodes, NodeSeeds, executable queues, PNC-019 closure, governance seal, Spec Lock or evidence refresh, or historical audit rewriting; the plan index and shards were regenerated.
  ContractRef: ContractName:Plans/Settings_System.md#SSYS-035, ContractName:Plans/FinalGUISpec.md#F3-551, ContractName:Plans/Settings_System.md#SSYS-033, ContractName:Plans/Back_Seat_Driver.md#BSD-028

- 2026-09-09: User-approved first conflict batch reconciles four current owner/consumer disagreements: RAS-015 hosted-Tailscale sign-in consumes a Server-owned operation with a newly authorized current-Client handoff through the existing shared authentication commands; Origin review-thread/reviewer actions require the provider-locked typed hosting route rather than ordinary Git data/transport; new shared-runtime records use the successor Full Thread vocabulary with predecessor values retained only for explicit read/import normalization; and Release verification upholds the GUI owner's Skia/default, FemtoVG-wgpu/fallback, software/emergency renderer order. The renderer resolution is an explicit September 9 user adjudication, not a claim that the July GUI text was newer than the August packet or September Release wording. All changes are Plans/contracts/static-test reconciliation only: no Settings GUI or Onboarding/Tour concept edit, native implementation, live provider/security/performance proof, new command or EventRecord, WorkNode, readiness admission, generated governance refresh, or seal is implied. Other packet findings remain separately unapproved and the all-packet review remains open. The service-specific Origin portions of this dated record are historical and superseded by DL-273; they grant no current provider or route admission.
  ContractRef: ContractName:Plans/Remote_Access_System.md#RAS-015, ContractName:Plans/Shared_Integration_Runtime.md#SIR-032, ContractName:Plans/Cursor_Origin_Integration.md#ORI-009, ContractName:Plans/Shared_Integration_Runtime.md#SIR-015, ContractName:Plans/Release_Supply_Chain.md#RSC-012, ContractName:Plans/FinalGUISpec.md

- 2026-09-08: Refreshed every Settings manager of the published concept under user correction `USER-SETTINGS-MANAGER-REFRESH-20260908`: a newbie-first shared manager kit (no top action bars, at most six tabs, one Advanced disclosure and one quiet row per view, one check per connectable entity, plain-language primary copy), one side-panel anatomy for manager drawers and the setting Details inspector, canonical AI-service and code-service inventories, labelled demonstration-tone sounds, a page-scrolled but still virtualized All Settings list, and domain switches that never blank. Concept workspaces regroup registry destinations without changing keys (separate Code & Tools workspaces for Skills, Plugins, MCP Servers, and Commands & Shortcuts; one System workspace Server & Project Location; Single Owners and Browser & SCM governance as Advanced disclosures; Back Seat Driver as its own kit manager). `Plans/Settings_System.md` (§22, SSYS-005, SSYS-006, SSYS-013, SSYS-015, SSYS-016, SSYS-024, SSYS-032, new SSYS-033), `Plans/FinalGUISpec.md` (§25, F3-405, F3-525, the 2026-08-31 lineage note, new F3-543), `Plans/Back_Seat_Driver.md` (new §26, BSD-028), `Plans/Automated_Testing_System.md` (ATS-029). The published `Concepts/TestPMConcept.html` is now generated by `Concepts/pm7-tools/build_testpm_settings_refresh.py` through the authored T50 transform (also registered in `build_pm7.py`); 23 concrete manager workspaces are measured at the pinned base `66cd9ca232ef6017c45ce93e0ab2dcd65a44923f95ea24b580b94f53187ddf30`. Preserves the frozen 38-key manager registry, all command ids, the 887-row `settings_inventory.json`, and `USER-REFERENCE-LAYOUT-ROLLBACK-20260908`. Plan index and shards regenerated; governance boundaries otherwise strictly maintained: no native implementation, WorkNodes, NodeSeeds, executable queues, PNC-019 closure, governance seal, Spec Lock or evidence refresh, or historical audit rewriting.
  ContractRef: ContractName:Plans/Settings_System.md#SSYS-033, ContractName:Plans/FinalGUISpec.md#F3-543, ContractName:Plans/Back_Seat_Driver.md#BSD-028, ContractName:Plans/Automated_Testing_System.md#ATS-029

- 2026-09-08: Reconciled the reference-video layout supersession in canonical Puppet Master Plans under user correction `USER-REFERENCE-LAYOUT-ROLLBACK-20260908`. Selectively supersedes the reference-video-derived flat-row, borderless-section, and forced-single-column layout prescription across `Plans/FinalGUISpec.md` (§24, §25, F3-542), `Plans/Settings_System.md` (§22, SSYS-032), `Plans/assistant-chat-design.md` (cumulative §20), and consuming owners (`Plans/Back_Seat_Driver.md` §25, `Plans/Goal_Runtime_System.md` §18, `Plans/ToDo_Runtime.md` §9). Restores prior native card, section box, and grid presentation across all 38 Settings managers (and 21 concrete manager workspaces measured at the pinned base `28d5fe439257f8dbdc297ae311d6769a6476ab01`), all 9 Activity Detail families, and Context More Details / BSD (native metric cards). Preserves all independent cumulative requirements: concise labels and progressive disclosure, all 892 settings IDs and 38 managers in the inventory, shared model/Persona pickers and help, 16 px inset popup footers, strict elimination of decorative left stripes, transcript zero horizontal overflow (`scrollWidth <= clientWidth`), pinned Activity navigation default, floating Chat Activity Bar with pointer pass-through, in-flow Context Lens, responsive editor/chat split geometry, History thread currentness and responsive icon suppression, working activity styles (Orbit default, Step Rail Simple preference), truthful persistence feedback, source-only checkpoint generation via `Concepts/pm7-tools/build_testpm_layout_b06.py` (preserving all 29 script elements byte-for-byte), functional fixes, and Batches 1–6. Separation of Simple Goal objective and To-Do progress remains intact. Chat Room source delta verified against canonical owner `Plans/Collaborative_Workflows.md`: two local fixtures demonstrate existing-owner discussion and explicit Plan/To-Do promotions without establishing live provider execution, native tool/permission dispatch, restart durability, or every turn policy; unproved real product clauses and motion behavior remain open; prototype-only demonstrations create no implementation obligation. Governance boundaries strictly maintained: no native implementation, WorkNodes, NodeSeeds, executable queues, PNC-019 closure, governance seal, Spec Lock/index/shard/evidence refresh, or historical audit rewriting.
  ContractRef: ContractName:Plans/FinalGUISpec.md#F3-542, ContractName:Plans/Settings_System.md#SSYS-032, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/ToDo_Runtime.md

- 2026-09-07: Guided Tour's v3 owner schema and fixtures now materialize the accepted Chat/Teacher -> workspace -> Planning story, eleven typed tour actions, shared Try it/Show Me predicates, same-answer ELI5, Planning-majority practice, bounded safe checkpoint/revalidation, and default restoration or explicit Keep. Final GUI references the shared story/action definitions, and its tour presentation fixtures reject predecessor behavior. Wiring consumers and Touch Closure add Show Me plus the three already-catalogued Persona/Chat command consumers without new commands, handlers, or production rows. Storage distinguishes transient live UI state from a separate bounded checkpoint disposition marked `physical_family_registration_pending`; all 88 physical families and 24 retention policies are unchanged. These are static contract and source-coverage changes only: durable storage/snapshot adapters, safe reload implementation, full manual/Show Me journeys, native/runtime/provider-usage proof, final visual/motion review, the separate Onboarding reconciliation, and final packet audit remain open. The published concept is unchanged by this contract pass; no Spec Lock, shard/evidence regeneration, governance seal, or readiness admission occurs.
  ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-023, ContractName:Plans/FinalGUISpec.md#F3-521, ContractName:Plans/Automated_Testing_System.md#ATS-020, ContractName:Plans/Wiring_Matrix.md#WM-046, ContractName:Plans/storage-plan.md#SP-251, ContractName:Plans/guided_tour_contracts.schema.json, ContractName:Plans/final_gui_interaction_contracts.schema.json, ContractName:Plans/touch_closure.json

- 2026-09-06: Guided Tour owner reconciliation applies the accepted September 3 newbie-first story to `PWIZ-023`, `F3-521`, and `ATS-020`: Assistant Chat/Teacher -> workspace -> Planning Wizard, shared manual/Show Me predicates, same-answer ELI5, Planning-majority actions/dwell, safe resume, default layout restoration or explicit Keep, and final real-Wizard/no-work-start boundary. At this checkpoint the older v2 schemas, fixture expectations, and Touch Closure profile still required coordinated migration; the September 7 entry above records the static successor, and passing predecessor checks cannot establish current acceptance. Focused concept work repairs genuine answer editing, visible unresolved choices, stable outcome identity, answer-group callout positioning, verified exit/retry, explicit Keep, and local Teacher isolation across pause/replay and composer shortcuts. It reuses catalogued Chat and workspace-resize commands and adds scoped regression checks, not native runtime, durable reload certification, or final visual approval. The Settings adapter retains the four independently added Working Notebook controls in the 887-row inventory, with their missing subgroup registered; their underlying feature work remains owned by Working Notebook.

- 2026-09-06: Automated Testing `ATS-045` also owns the versioned packet-audit census contract. Historical v1 workbooks retain their 8,252-case snapshot; fresh v2 workbooks derive their denominator from every extracted packet case and every current Touch Closure row-by-review-dimension pair, with shared source-freeze validation. This tooling change does not create a final review workbook, populate review results, refresh generated governance, or change the pending onboarding/tour designs.

- 2026-09-05: Registered `Plans/forge_backup_tsnet_acceptance.json` and `Plans/forge_backup_tsnet_acceptance.schema.json` under Automated Testing `ATS-044`. The registry preserves all 67 exact September 1 acceptance scenarios and all 132 requirement-to-test mappings, including additional owner-test obligations where the packet names no E2E scenario. `scripts/pm-forge-backup-acceptance-verify.py` validates custody through `validate-forge-backup-acceptance`, `run-gates`, and `audit-governance`. These records remain unexecuted acceptance obligations; source retention and validator success establish no runtime, provider, recovery, security, visual, motion, performance, native Slint, or readiness result.
- 2026-09-05: Automated Testing `ATS-045` binds separate Onboarding, Guided Tour, Doctor, combined, and overall audit verdicts to their source-manifest case identities through the shared `scripts/pm_packet_audit_verdicts.py` contract. Both chunk metadata and final reports reject empty-scope or incomplete-case passes without changing retained review judgments or evidence.
- 2026-09-07: Repaired the canonical Puppet Master Plans for the cumulative Assistant and Settings changes in packet v3 (work item APR-001..APR-070). Synchronized canonical planning truth across Plans/FinalGUISpec.md (F3-535..F3-542), Plans/assistant-chat-design.md (ACD-452..ACD-458), Plans/Collaborative_Workflows.md (CWR-014..CWR-017), Plans/Back_Seat_Driver.md (BSD-026..BSD-027), Plans/Assistant_Plan_Runtime.md (APR-014..APR-015), Plans/ToDo_Runtime.md (TDR-011), Plans/Goal_Runtime_System.md (GRS-058), Plans/Scheduling_and_Quota_Resume.md (SQR-009..SQR-010), Plans/Settings_System.md (SSYS-030..SSYS-032), Plans/settings_inventory.json (working-activity-style reconciliation), Plans/Commands_System.md (CS-079), Plans/UI_Command_Catalog.md (UCC-159), and Plans/UI_Wiring_Rules.md (UIW-020). Enforces pinned Activity Detail defaults, history rail coexistence, zero transcript horizontal scrolling, card visual rhythm, diff coloring, internal work-note boundaries, single bounded activity hover previews with direct routing, in-flow Context Lens, removal of decorative left stripes, wand submenu grouping, browser composer exclusion, plan tab editor navigation with deduplication and full control parity, responsive editor/chat split geometry, typed agent work presentation, shared collaborator selectors, plain-language option descriptions, 16 px inset popup footers, Single Agent Review invariant, reference video layout principles across all 38 Settings managers and named projections, context-preserving manager navigation, truthful persistence UI feedback, Schedule Manager four-category architecture, atomic schedule mutations, future timezone validation, and canonical command reuse. Governance boundaries strictly preserved: Spec_Lock, shards, evidence bundles, auto_decisions, and PNC-019 closure remain untouched; no native code or WorkNodes/NodeSeeds created.
  ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Settings_System.md, ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md

- 2026-09-05: Implemented packet `PM-WNC-2026-09-05-v1` (work item `wnc-20260905`). Registered `Plans/Working_Notebook.md` as the canonical New Plan Authoring Profile owner for the PM-owned Working Notebook (scopes, entry envelope, CAS revisions, epistemic vocabulary, resume capsule, notebook checkpoints, capture rules, sharing/promotion, validity, retention) with contract schemas `Plans/working_notebook_contracts.schema.json`, fixtures `Plans/working_notebook_contract_fixtures.json`, validator `scripts/pm-working-notebook-contracts.py` (named subcheck `validate-working-notebook-contracts`), and `ATS-046`. Added fresh context-window transition policy (Prompt_Pipeline PP-084..090), notebook/history tools (Tools T-183/184 incl. `chatread`), storage families SP-255..257, transition runtime SIR-036/037, one-effective-controller CBP-030/031, usage fidelity UF-099..101, per-claim memory verification AMS-044..046, restriction propagation PS-140/141, and consumer dispositions across 30+ owners. Static contract validation only; runtime, recovery, security, visual, and performance proof remains NOT_RUN; no WorkNodes, NodeSeeds, queues, or readiness unlocks.
  ContractRef: ContractName:Plans/Working_Notebook.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Automated_Testing_System.md


> **2026-08-30 PMConcept7 supersession routing:** The 2026-08-27 and 2026-08-29 entries below are historical predecessor states. Their T41 tail, old-audit currentness, and Usage frozen-resize-preview clause are superseded by the 2026-08-30 T43 entry; their Dashboard frozen-resize clause remains current.


  ContractRef: ContractName:Plans/Document_Packaging_Policy.md, PolicyRule:Decision_Policy.md§2
- 2026-02-26: Registered Plans/assistant-memory-subsystem.md as canonical Assistant-only memory SSOT.
- 2026-02-25: Registered Plans/GitHub_Integration.md in plan map table.
- 2026-06-11: Registered the PM Bootstrap Planning Ledger, Plan Document System, Plan-to-node compilation boundary, and bootstrap migration owner docs compiled from ledger `pldg-20260610-001-ledger-plan-system`.
- 2026-06-16: Registered `Plans/Goal_Runtime_System.md` as the canonical owner for native Goal Mode runtime/control-plane behavior compiled from ledger `pldg-20260616-001-goal-runtime-system`.
- 2026-06-16: Registered Orchestrator Goal Runtime Flow owner routing compiled from ledger `pldg-20260616-002-orchestrator-goal-runtime-flow`; an explicit governance seal may refresh generated governance artifacts after live Plans and allowed PlanUnit indexes stabilize.
- 2026-06-17: Registered semantic audit closure routing: `Plans/Planning_Ledger_System.md` owns the durable closure registry and reopen policy, `Plans/Plan_Document_System.md` owns deterministic finding keys and closure-matrix validation, and bootstrap prompt/workflow docs consume those owner contracts.
- 2026-06-17: Registered Plans-to-code handoff routing compiled from ledger `pldg-20260617-001-plans-to-code-handoff`; PlanCompile remains design-only/disabled, `Plans/Automated_Testing_System.md` is the automated-testing SSOT, `Plans/plans_to_code_handoff.schema.json` is a design-only schema draft, governance registration is metadata-only, and no WorkNodes, NodeSeeds, executable queues, runtime dispatch, implementation files, dispatched GoalRuns, or production build tasks are authorized.
- 2026-06-18: Registered PRD Builder and Planning Wizard owner routing compiled from ledger `pldg-20260618-001-prd-planning-wizard`; bootstrap compile remains Plans/index-only and does not run finished-product Plan Compile or create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.
- 2026-06-21: Registered PRD/Planning runtime-contract repair: `Plans/prd_planning_runtime_contracts.json` and schema carry strict Native Ledger Service, ProjectContextSnapshot, stage-card, WorkNode, activation, testing, UICommand, clean-room, and retired-search-exclusion contracts; `scripts/pm-prd-planning-runtime-validate.py` is part of standard gates.
- 2026-06-21: Retired `Plans/chain-wizard.md` and `Plans/chain-wizard-flexibility.md` from active product canon. Their `CW-*` and `CWF-*` PlanUnits are compatibility/source-lineage only and must not be accepted/indexed as active current-product truth.
- 2026-06-26: Registered provider-update compile routing from ledger `pldg-20260624-001-provider-updates`: Gemini CLI is retired from active provider support, Gemini Direct remains API-key-backed, Antigravity CLI replaces Gemini CLI for the CLI-backed Google/agent route, Provider -> models catalogs are mandatory, media support splits input/output/generated-media routes, OpenAI/Codex subscription-backed image generation is mandatory alongside official OpenAI API-key image routes, and provider readiness stays route/model/account specific.
- 2026-06-27: Registered miscellaneous PM History, PM-native vision_bridge / see_image, and Teach/Teacher owner routing compiled from ledger `pldg-20260626-001-feature-name`; PMConcept.html remains non-final source-lineage only, and this compile creates no WorkNodes, NodeSeeds, executable queues, implementation files, or governance-seal artifacts.
- 2026-07-01: Registered containerized-hosts owner routing compiled from ledger `pldg-20260630-001-feature-intake`: `Docker/Hosts` is a native Slint routed page/lab reached from Docker Manager and cross-surface links, `docker_manager` remains the Activity Bar side-panel owner and command namespace, Coasts remains source-lineage inspiration only, runtime families are whole-MVP but capability-probed/gated, and this compile creates no WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, or governance-seal artifacts.
- 2026-07-02: Registered GUI / PMConcept implementation-readiness repair artifacts: `Plans/PMConcept_Control_Reconciliation.json` inventories PMConcept controls and dispositions, `Plans/Wiring_Matrix.production.json` is the schema-validated production wiring matrix, `Plans/Wiring_Matrix.production.exclusions.json` records parser/generic/compatibility exclusions, and PMConcept remains concept/source-lineage only rather than canonical implementation HTML/CSS/demo state.
- 2026-07-07: Refreshed Rust/Slint currentness routing: the active GUI/toolchain target is Rust stable 1.96.1 plus Slint 1.17.1 by owner decision, with native Winit + Skia compiled/default, Winit + FemtoVG-wgpu fallback, Winit software emergency fallback, and a first-build Slint/WASM canvas web GUI mediated by a trusted local daemon for OS-owned capabilities. PMConcept terminal transcripts, old audit version strings, and demo version strings are fixture/source-lineage only, and runtime implementation must reverify official stable releases before code/build work.
- 2026-07-05: Registered implementation-readiness buildability gates: `Plans/.implementation_readiness/readiness_blockers.jsonl` is the governed blocker registry, `Plans/.implementation_readiness/readiness_matrix.json` is the governed gate contract, `Plans/.implementation_readiness/buildability_gate_report.json` is the generated consumer report, and `scripts/pm-implementation-readiness.py` owns generation, validation, and fixture self-tests. These artifacts prevent source preservation, schema existence, wiring JSON existence, semantic closure, node-readiness reporting, or validators passing from being treated as proof of implementation buildability; `Approve And Build` remains disabled while open blockers remain or `Plans/.plan_index/node_readiness_report.json` reports a hard-disabled PNC-019 lifecycle boundary. This registration creates no WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime launches, production build tasks, or product repairs.
- 2026-07-06: Registered Tier 0B `execution_unit_context` ownership: `Plans/Executor_Protocol.md` is the sole owner, `Plans/execution_unit_context.schema.json` carries schema_id `pm.execution_unit_context` and schema_version `1.0.0`, and Prompt Pipeline, Contracts_V0, storage-plan, orchestrator-subagent-integration, Plan_To_Node_Compilation, and Planning_Wizard consume the schema by reference. This registration does not close EventRecord, storage value schema, provider stream, runtime lifecycle, clean-room harness, GUI, or security blockers and creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, production build tasks, or product repairs.
- 2026-07-06: Registered Tier 0C-1 `EventRecord` ownership: `Plans/Contracts_V0.md` §1.2 owns the canonical persisted `pm.event.v0` envelope, `Plans/event_record.schema.json` carries the Draft 2020-12 machine-readable schema with `schema_version = 1.0.0`, and `Plans/storage-plan.md` owns seglog/redb persistence, replay, retention, migration, legacy compatibility, and payload-schema registration boundaries. This is partial closure for the EventRecord envelope and storage value boundary only; it does not close provider stream, runtime lifecycle, clean-room harness, GUI, security, behavioral, or broad redb-family blockers and creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, production build tasks, or product repairs.
- 2026-07-06: Registered Tier 0C-2 storage value-schema registry ownership: `Plans/storage_value_registry.json` inventories redb/seglog storage value families and fully materializes the launch-critical values for ApprovedPlanPack, PlanApproved outbox, PlanCompileRun, compiler wave contract, WorkGraph draft, WorkNodeRequest, Executor intake report, attempt receipt, EventRecord index, blocked projection, and goal receipt; `Plans/storage_value_registry.schema.json` owns registry shape; `scripts/pm-implementation-readiness.py` validates parsing, key/value ownership, schema_version, no-secret storage fields, and the rule that `buildability_gate_passed` remains false. Non-critical GUI/provider/analytics/terminal/browser/project-state/worktree/permission families are deferred_not_build_blocking with owner, reason, and reopen condition. This is partial storage-value progress only; it does not close provider stream, runtime lifecycle, clean-room harness, GUI, security, behavioral, currentness, or broad persistence blockers and creates no WorkNodes, NodeSeeds, candidates, queues, manifests, implementation files, runtime launches, production build tasks, or product repairs.
- 2026-07-06: Registered non-executable implementation-readiness closure evidence: `Plans/.implementation_readiness/non_executable_closure_evidence.schema.json` owns the evidence shape and `Plans/.implementation_readiness/non_executable_closure_evidence.json` records owner-routed specs, schema refs, validator coverage, and positive/negative fixture contracts for the non-executable closure lane. This lane closes only the spec/schema/validator/fixture scope for `contract_materialization`, `persistence_materialization`, `provider_stream`, `security_boundary`, `gui_wiring`, `behavioral_acceptance`, `structural_integrity`, `owner_routing`, and `currentness`. It explicitly leaves `runtime_lifecycle` and `clean_room_harness` open, keeps `PNC-019` hard-disabled, keeps `buildability_gate_passed=false`, and creates no WorkNodes, NodeSeeds, candidates, queues, manifests, implementation files, runtime launches, production build tasks, or product repairs.
- 2026-07-09: Registered `Plans/web_operation_contracts.schema.json` as the shared schema owner for PM WebOperation, provider-adapter registry/projection, permissions/cache/egress, async WebOperationJob status, read/extract/research/deep-research citations, research synthesis/subagent records, PageRepresentation, BrowserSession, BrowserActionResult, BrowserRuntimeState, web operation cards, and browser-testing contract shapes. `Plans/web_provider_adapter_registry.seed.json` is the no-secret seed/projection artifact for PM-native Site Reader, direct API, MCP, model-native, CLI/server bridge, and coding-agent projection examples derived from that registry; `Plans/web_provider_projection_fixtures.json` is the no-secret generated-projection fixture for `.claude`, `.cursor`, and `.codex` target shapes without mutating local provider config. `Plans/web_capability_source_packet_receipt.json` and `Plans/web_capability_source_packet_receipt.schema.json` record v3 packet lineage by artifact basename, hash, byte size, and finding IDs without absolute local paths or secrets. `Plans/web_operation_card_fixtures.json`, `Plans/web_operation_job_fixtures.json`, `Plans/web_agent_policy_fixtures.json`, `Plans/web_research_run_fixtures.json`, `Plans/web_intent_routing_fixtures.json`, and `Plans/web_policy_negative_fixtures.json` carry validator fixtures for operation/progress/denied/partial/fallback/batch cards, async job progress/timeout/non-queue constraints, assistant/persona/Goal/PRD/Planning Wizard/Orchestrator/subagent autonomous tool-use policy, standard/deep research source evidence and closure, slash/palette/NL/agent routing parity, and web security/permission/cache/browser-unavailable/citation negative coverage, with `Plans/web_policy_negative_fixtures.schema.json` owning the policy fixture shape. `Plans/web_capability_findings_coverage.json` maps every v3 finding ID to canonical evidence files and validator surfaces, with `Plans/web_capability_findings_coverage.schema.json` owning that coverage shape, while marking generated-governance refresh and live provider projection sync as separate lanes. `Plans/Tools.md`, `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/evidence.schema.json`, runtime artifact schemas, `Plans/Commands_System.md`, chat/GUI, Prompt Pipeline, Run Modes, Goal Runtime, Personas, PRD Builder, Planning Wizard, MCP, Models, Permissions, and Automated Testing consume this owner; it creates no WorkNodes, NodeSeeds, executable queues, runtime code, implementation files, production build tasks, or governance-seal artifacts by itself.
- 2026-07-16: Registered the initial 817-row canonical settings inventory registry: `Plans/settings_inventory.json` is the machine authority consumed by the search-first Settings surface (F3-432), the fuzzy search contract (F3-433), the shelves and curation service (F3-435/F3-436/F3-437), the setting-row renderer contract (F3-438), and the Project Settings Modal derivation (F3-442); `Plans/settings_inventory.schema.json` owns the registry shape (`pm.settings_inventory.v1`). Rows carry id/label/desc/type/options/default/scope/tier/recommended/curated/search/badges plus the sparse authored `related_features` usage-signal mapping; demo runtime fields (value, static status, src attributions) are excluded because per-setting status is derived from live subsystem state per F3-435. Provenance pins the concept sidecar extraction (source-lineage only per `Plans/usage-feature.md`). Registered per `dec-2026-07-16-settings-inventory-registry-registration`; this creates no WorkNodes, NodeSeeds, executable queues, runtime code, implementation files, production build tasks, or governance-seal artifacts by itself.
- 2026-07-17: Registered the Case L seven-row Storage & Retention propagation: `Plans/settings_inventory.json` remains the machine authority and now contains 824 settings across 12 categories, including the seven new `system.advanced.*` rows; `Plans/settings_inventory.schema.json` remains the unchanged registry-shape owner. `Plans/storage-plan.md#Case-L-3` owns retention, hold, compaction, deletion, and quarantine policy; `Plans/FinalGUISpec.md` and `Plans/UI_Command_Catalog.md` consume that policy and the inventory for visible Settings and command routing without becoming policy owners. This is index routing only and creates no WorkNodes, NodeSeeds, executable queues, runtime code, implementation files, production build tasks, or governance-seal artifacts.
- 2026-08-31: Registered `Plans/Settings_System.md` as the sole canonical owner for the Settings shell, project-bound ordinary-setting persistence, All Settings search/facets/virtualization, atomic mutation/default restore, detached exact-ID Project transfer, manager grammar, and Settings-to-domain routing. The 828-ID `Plans/settings_inventory.json` remains the machine inventory; its historical non-Project scope vocabulary is a named deferred normalization and does not authorize global persisted setting values. The K3 Tome Tabs fixture supplies exact shell geometry only; later Server First Backbone, Egolite/Hermes/Origin/Browser/SCM, Full Thread Performance, Onboarding/Doctor Correction, and Settings Bakeoff decisions supersede K3 content/behavior. FinalGUISpec remains the shared GUI-theme/token owner and a Settings consumer; F3-432 shelves/blooms and F3 global/inheritance implications cannot override SSYS-001..SSYS-023. SSYS-023 retains the exact 38-manager and three named-projection registry plus the exact 80-token command-disposition partition (41 canonical reuses, seven typed local actions, one retired bakeoff token, and 31 rejected tokens) without claiming native handlers or runtime evidence. This owner registration creates no inventory edit, command/event registration, generated index, shard/evidence refresh, Spec Lock seal, WorkNode, NodeSeed, runtime implementation, certification, or readiness claim.
- 2026-08-31: Registered the packet-authoritative owner wave: `Plans/Project_System.md`, `Plans/Server_System.md`, `Plans/Remote_Access_System.md`, `Plans/Backup_Restore_System.md`, `Plans/Test_Capture_and_Motion_Evidence.md`, `Plans/Source_Control_System.md`, `Plans/Jujutsu_Integration.md`, `Plans/Forge_Integrations.md`, `Plans/Cursor_Origin_Integration.md`, `Plans/GitLab_Integration.md`, `Plans/Azure_DevOps_Integration.md`, `Plans/Bitbucket_Integration.md`, and `Plans/Named_Plan_System.md`. These are semantic and typed-contract owners; Settings, Product Onboarding, Guided Tour, Doctor, and Final GUI consume them without creating parallel runtimes. Section 15 remains the Browser Program/AuthBrowserSession owner; Planning Wizard remains Product Onboarding/Guided Tour orchestration owner; `newtools.md` N2-151 remains Doctor registry/router owner. Static schemas and fixtures do not establish handlers, runtime, WAN/recovery execution, visual acceptance, native Slint certification, or readiness. Event candidates remain subject to per-family Event Authority admission.
- 2026-09-01: Registered `Plans/egolite_retained_requirement_contracts.schema.json` and `Plans/egolite_retained_requirement_contract_fixtures.json` as the closed static sidecar for the exact retained Egolite rows `HBU-005`, `HBU-013`, `BRW-010`, `BRW-011`, `SCM-005`, `SCM-019`, `ORI-002`, `ORI-020`, `IRT-008`, `IRT-009`, `IRT-010`, `IRT-011`, `SEC-003`, `SEC-007`, and `SEC-008`. Their semantic owners remain Prompt Pipeline, Section 15 Browser Program, Source Control, Cursor Origin, Shared Integration Runtime, and Permissions; the sidecar creates no competing owner, command, handler, EventRecord, GUI runtime, security proof, benchmark, or readiness claim. `validate-new-contracts` consumes this pair through its reviewed manifest rather than an ambient glob, and all runtime/browser/native/security/benchmark obligations remain separately executable evidence requirements. The service-specific Origin portions of this dated record are historical and superseded by DL-273; they grant no current provider or route admission.
- 2026-09-01: Registered the Forge/Backup/tsnet post-integration owner wave. New accepted PlanUnits are `ATS-043`, `BRS-012`..`BRS-016`, `C-052`, `CV-327`, `F-081`, `F3-528`, `FGI-012`, `FGI-013`, `GAAAF-015`, `JJI-008`, `N2-156`, `PJCT-004`, `PS-138`, `PS-139`, `PWIZ-025`, `RAS-015`, `RSC-015`, `RSC-016`, `SCS-013`, `SCS-014`, `SIR-032`, `SIR-033`, `SP-254`, `SRV-013`, and `SSYS-026`; reconciled accepted PlanUnits are `ATS-020`, `ATS-042`, `BRS-002`, `BRS-004`..`BRS-006`, `BRS-008`..`BRS-011`, `CS-073`, `CS-074`, `CV-054`, `CV-163`, `CV-164`, `CV-169`, `CV-294`, `CV-326`, `C-042`, `C-043`, `C-051`, `F-080`, `F3-019`, `F3-028`, `F3-042`, `F3-043`, `F3-049`, `F3-401`, `F3-417`, `F3-476`, `F3-481`, `F3-527`, `FGI-001`..`FGI-003`, `FGI-005`, `FGI-008`..`FGI-011`, `GAAAF-014`, `JJI-007`, `N2-155`, `PJCT-003`, `PS-137`, `PWIZ-024`, `RAS-009`..`RAS-011`, `RAS-014`, `RSC-014`, `SCS-002`, `SCS-005`, `SCS-006`, `SCS-011`, `SCS-012`, `SIR-031`, `SP-252`, `SP-253`, `SRV-012`, `SSYS-013`, `SSYS-015`, `SSYS-020`, `SSYS-025`, `UCC-151`, `UCC-152`, `UIW-016`, `WM-050`, and `WM-051`. The wave establishes provider-neutral repository automation with distinct Forgejo/Gitea identities, typed Project/Full Server backup and recovery ownership, and the PM-owned Go tsnet connector with exact cross-owner route/provenance bindings; its schemas, fixtures, catalogs, wiring rows, and concepts are static design evidence only and establish no native handler, runtime, provider/network execution, backup/restore execution, security proof, visual acceptance, native Slint certification, or readiness claim.
- 2026-07-18: Registered `Plans/storage_recovery_contracts.schema.json` as the strict machine-readable sidecar owner for `migration_preflight_result` and `migration_progress_snapshot`. `Plans/storage-plan.md` owns migration transitions and journal-derived projection behavior; `pm.storage_value.migration_receipt.v1` remains the sole durable terminal migration receipt, and the progress snapshot is not a peer receipt. This registration is routing only: it does not close a finding, Case L, a registry, or any denominator, and it does not authorize event-dependent generation, gates, runtime, harnesses, or certification.
- 2026-07-18 (currentness updated 2026-08-27): Registered `Plans/event_family_registry.json` and `Plans/event_family_registry.schema.json` as the bounded persisted event-family machine registry, owned by `Plans/storage-plan.md#case-l-5-eventrecord-persistence-legacy-normalization-and-dedupe`. The live registry is revision `2026-08-27.1` with 39 rows; the Known-37 material remains a historical bounded static slice, not the current complete registry. The 2026-08-27 revision upgrades the existing `workspace.layout_changed` row and closed payload contract to 1.1.0 without adding a fortieth family. July Event Authority evidence records 37 registered rows plus at least 248 confirmed persisted-unregistered families, at least 40 unresolved exact rows, and 68 excluded rows, proving only a source-dated persisted floor of `>=285` with denominator status `UNKNOWN_OPEN`. The content-addressed external-custody evidence is `EA-27_PRODUCER_UNION_AND_DENOMINATOR.json` (SHA-256 `644c6d0bc913eaed62f41e231fdb7e04f55d270549fcdede73a0869994111e47`; `union_rows_sha256=aa9c365904788eba74df73bb1b5eecaae903a6aa167e0514b7937198aa0dbf4d`) and `EA-29_TERMINAL_FINDINGS_RESIDUALS_CONTRACT_DEPTH_REPAIR_AND_WAVE1_CHECKPOINT.md` (SHA-256 `17820aef1b498acf2e5165bee106171ff1ef35a1b23fa67d0cc23e291a8ed7bf`) under `PuppetMaster-AssuranceLab` custody. `CL-CRIT-EVENT-AUTHORITY-001` remains open: the evidence requires fresh reconciliation, bulk registration is forbidden, material depth is incomplete, and producer-owner decisions are pending. This routing update is not denominator closure, registry completion, Case L closure, PNC-019 certification, buildability, or authority for event-dependent generation, runtime, or harness success.
- 2026-07-07: Registered platform_specs retirement and provider/model capability authority repair: `Plans/Models_System.md` owns active context-window, max-token, fallback-chain, capability provenance, and requested/effective model capability fields; `Plans/Contracts_V0.md` carries only the cross-surface capability snapshot reference envelope; `Plans/assistant-chat-design.md` and `Plans/Provider_OpenCode.md` consume those owners. Legacy `platform_specs` / `platform_specs.rs` references are source-lineage only and cannot be used as active `context_window` or `fallback_model_ids` authority.
- 2026-07-23: Registered the PMConcept7 concept promotion (ChatGuiUpdates2 workstreams, revs 4-9.2). Title-bar notifications: the rightward notification stack + count badge + sprout inbox is the sole in-app notification affordance, replacing the bottom-right toast stack, the status-bar bell, and the Notifications side-panel affordance (F3-447/F3-448/F3-453 amended in place with stale dispositions; F3-460/F3-461 added; shared alert store and ack/snooze lifecycle semantics unchanged). Status-bar mode/platform/model/context chips and the activity-bar Settings/Usage/Notifications/Orchestrator/Run Graph/Planning Wizard shortcuts are retired with successor owners on the assistant chat surface, the chat context ring, and the title-bar page tabs. `Plans/FinalGUISpec.md` adds F3-462..F3-470 (Projects-like page headers, orchestrator tab-strip theme presentation, page-tab sliding ink + directional transitions, magnet + spotlight hover superseding the F3-446 jiggle, friendly editor file tabs, friendly pill field end clearance, boot paint first-paint gate, chats rail presentation and resize collapse, planning wizard runhead one-liner). `Plans/assistant-chat-design.md` adds ACD-439..ACD-444 (corner-origin sprout popout motion, effort/thoroughness option-count resize in place, context ring click sprout, header chrome menu sprouts and theme-matched popout chrome, chat more-options kebab, chats rail cleanup) and re-anchors requested-platform registration to the chat surface per amended ACD-437/ACD-009. `Plans/usage-feature.md` adds UF-089 (usage page head presentation). `Plans/UI_Command_Catalog.md` re-anchors `cmd.chat.platform` and records icon-only `cmd.usage.refresh`/`cmd.usage.export` affordances. `Plans/UI_Wiring_Rules.md` §0.1 names `Concepts/PMConcept7.html` + `Concepts/ChatGuiUpdates2.md` as the current concept reconciliation input, and `Plans/Wiring_Matrix.production.json` updates the affected rows' ui_location and accessibility contracts. `Concepts/PMConcept7.html` and `Concepts/ChatGuiUpdates2.md` remain illustrative source-lineage only; this compile creates no WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, or governance-seal artifacts by itself.
- 2026-08-27 (route disposition corrected 2026-08-28; source tail current through T41 on 2026-08-29): Registered the PMConcept7 recovered-runtime canonical owner wave. `Plans/Widget_System.md` corrects WS-016 and adds WS-017..WS-020; `Plans/storage-plan.md` corrects SP-248 and adds SP-249/SP-250; `Plans/usage-feature.md` adds UF-093..UF-096; `Plans/Commands_System.md` adds CS-068; `Plans/UI_Command_Catalog.md` adds UCC-147; `Plans/Wiring_Matrix.md` adds WM-045; `Plans/UI_Wiring_Rules.md` adds UIW-012; `Plans/DRY_Rules.md` adds DR-039; `Plans/assistant-chat-design.md` adds ACD-448; `Plans/FinalGUISpec.md` adds F3-513..F3-518; and `Plans/Automated_Testing_System.md` adds ATS-036..ATS-040. Together they preserve current Usage disclosure and view-state naming, kind-aware curated widget sizing, one Widget/Home layout owner boundary, existing-command reuse, local preview versus one changed settled commit, silent cancel/no-change cleanup, one shared Assistant/context authority, whole-application GUI fidelity, and fixture/visual/motion acceptance boundaries. The route owner correction is explicit: a PMConcept7 Ledger attempt row dispatches `cmd.nav.open_usage_subject` with `route_target.object_kind = usage_attempt`, `route_target.object_id = attempt_id`, and top-level `attempt_id`; `usage_event_ref` remains correlation/accounting identity and the route carries no `OpenSubject`. Event-primary artifact and other Usage callers retain `usage_event` plus `usage_event_ref`, while aggregate provider/account/panel cards open local inspectors and dispatch no route command, receipt, or domain event. Source lineage is the current pinned PM7 base through source-owned T33-T41 transforms to generated `Concepts/PMConcept7.html`; current follow-up audit status and terminal evidence are owned by `Plans/.audits/audit-20260829-001-pmconcept7-widget-followup/audit_report.json`, and incomplete or failed runtime/visual rows remain `verification_pending`. The 2026-08-13 status-bar removal is superseded: every primary page retains a full-width layout-participating bottom status bar with the trimmed F3-448 workspace/orchestrator/index/ports/branch/sync inventory and no notification or bell item. No new primary command ID, PM7 command family, pointer-preview EventRecord family, or `context.compaction.*` Event Authority registration is created; the sole governed route-vocabulary extension is `usage_attempt`, and no WorkNodes, NodeSeeds, executable queues, implementation tasks, or product-readiness claim are authorized by this registration.
- 2026-08-29: Clarified the existing WS-019, UF-095/UF-096, SP-248, UIW-012, F3-514/F3-515/F3-517/F3-518, and ATS-036..ATS-040 PMConcept7 contracts and companion fixtures for the source-owned T38-T41 follow-up: widget pickup snapshots stable identity, committed order, and measured physical footprint; Usage reorder exposes stable two-dimensional slot candidates, including empty same-footprint cavities, binds pointer targeting to the ghost's anchored top-left, visibly displaces peers while keeping them mounted and fully painted, commits only a confirmed painted intent without pointer-up retarget, restores preview-only board extent, and excludes concurrent controllers while resize peers remain frozen. Horizontal curated resize is directional at the primary far-right edge plus far-left/middle positions, including an in-viewport edge-limited step and same-direction overshoot corridor. Magnetic handle handoff requires current top-hit ownership and rejects occluders, unrelated interactives, expired/foreign leases, and reentrancy; the narrow page-overflow picker remains above the title controls throughout its open/close lifecycle. Cancellation and no-op paths clean up silently. A post-dispatch owner rejection or persistence-adapter failure retains one typed result/receipt, rolls back, and records no settled event or successful owner-store write; the existing static trace contract now distinguishes adapter-write attempts from successful writes. Every painted vertical bar retains exactly one visible, collision-free, in-plot label, including zero bars, with declared-unit formatting and exact cents for attempt-charge money values. Home Dashboard cards remain mutation-owned by their wrapper/host with pointer/keyboard parity even when an outer grid participates only in presentation. Prototype Usage persistence remains non-product source lineage. This clarification adds no primary command, production event, WorkNode, NodeSeed, executable queue, implementation task, audit disposition, or readiness claim, and it does not alter PNC-019 findings.
- 2026-08-30: Superseded only the Usage frozen-resize-preview clause in WS-019 and its F3/UIW/WM/ATS consumers. Under the source-owned T33-T43 pipeline, a held Usage pointer resize advances a real supported target footprint, visibly and deterministically repacks only obstructed mounted peers, keeps unobstructed peer rectangles and peer DOM identity/order/paint/entrance state stable, emits and persists nothing during preview, and carries the exact last-painted topology into one accepted settlement or restores the authoritative snapshot on cancellation, rejection, or adapter failure. Dashboard resize remains frozen-peer. This supersession adds no primary command, registered event, canonical storage key, WorkNode, NodeSeed, executable queue, implementation task, accessibility expansion, PNC-019 disposition, or readiness claim.
- 2026-08-30: Registered fail-closed evidence artifact binding semantics. `Plans/evidence_artifact_binding_modes.json` and its schema classify every repository evidence bundle exactly once as immutable `historical_snapshot` or mutable `live_current`. Historical bundles retain their original bytes and point-in-time artifact hashes; validators check each historical bundle's own pinned hash and schema without comparing its recorded artifacts to today's files, and governance refresh helpers refuse to mutate it. The old 2026-06-09 plan-sharding bundle remains historical; the current rolling shard inventory is `Plans/.evidence/pm7-usage-recovery-plan-sharding-2026-08-29/evidence.json`, which truthfully keeps PNC-019 readiness and audit closure open. This governance repair creates no WorkNodes, NodeSeeds, executable queues, runtime implementation, certification, completeness, or production-readiness claim.
- 2026-07-28: Registered the Run & Debug revival spec wave and the PMConcept7 Cozy Shelves integration wave. Run & Debug revival: `Plans/Commands_System.md` adds §7.2/§7.3/§7.4 + CS-063..CS-065 (the `cmd.run_debug.*` classical DAP dispatch family, the `cmd.run.*` orchestrator run-control trio, and the investigation verification/cleanup pair closing the §1.0B phase-model holes); `Plans/UI_Command_Catalog.md` adds the Run & Debug reconciliation + registration tables + UCC-139..UCC-142; `Plans/FinalGUISpec.md` adds F3-482..F3-495 (Debug & Run panel identity and layout, debug session state machine, F3-484 multi-session policy superseding the F3-259 one-session cap via stale disposition, unified Variables & Watch shelf, Call Stack shelf, Breakpoint canon, Launch Profile schema, bottom Debug tab canon, panel-to-tab handoff contract, debug hotkey bindings, accessibility contract, adapter registry and portability, terminology boundary); F3-496 is retired under DL-260; `Plans/Wiring_Matrix.production.json` adds 44 rows (`catalog.run_debug_*`, `catalog.run_*`, `catalog.debug_record_verification`, `catalog.debug_run_cleanup`) and re-homes the ten `catalog.debug_*` rows to the assistant Debug Mode investigation surface; `Plans/storage-plan.md` adds SP-244 (debug persistence keys); `Plans/Runtime_Artifacts_Panel.md` adds RAP-053 (debug adapter model deferral closure); `Plans/Orchestrator_Page.md` adds OP-034 (run-control trio semantics); `Plans/settings_inventory.json` upgrades `code.execution.debug-configurations` to reference the F3-489 schema. PMConcept7 integration: `Plans/FinalGUISpec.md` adds F3-497..F3-500 (Cozy Shelves panel integration with c2 id canon, F3-471 width envelope applied to the PM7 shell, activity-bar Debug entry, retired panel-unraid/pm6-panel-notify removals); `Plans/FileManager.md` adds F-079 (Cozy Shelves File Manager PM7 integration incl. F2-205 trash-first surfacing); `Plans/UI_Command_Catalog.md` adds UCC-143 (`cmd.chat.open` adjudicated as a compatibility alias of `cmd.chat.open_thread`, exclusions-registered); `Plans/UI_Wiring_Rules.md` §0.1 records the integrated PMConcept7 as concept input; the July 2026 PM7 integrated Cozy control census is deferred pending a current source-hashed recensus, and no Cozy census artifact is registered in this branch. The PM7 build pipeline re-derived `Concepts/pm7-tools/dead_selectors.py` (400 frozen selectors, human-review flag recorded in-file) and `Concepts/pm7-tools/build_pm7.py` census constants for the 31-block base. `Concepts/rail-concepts/**` and `Concepts/pm6-build/**` remain illustrative source-lineage only; this compile creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, production build tasks, or governance-seal artifacts by itself.
- 2026-08-13: Registered `Plans/Shared_Integration_Runtime.md` as the sole canonical owner for the shared service primitives in the 21 approved `adopt_here` rows of `Plans/runtime_integration_disposition.json`; the other 142 rows retain their named subsystem owners. The register is routing evidence rather than product prose or implementation proof. This registration does not create WorkNodes, NodeSeeds, executable queues, runtime launches, production build tasks, or governance-seal artifacts and does not lift PNC-019.

This index is a navigation + canonicalization aid for the `Plans/` folder.
It does **not** remove or override detail in any plan; it exists so implementation stays consistent and rewrite-aware.

- 2026-09-03: Registered the Puppet Master Assistant redesign owner wave. New owner documents are `Plans/Assistant_Plan_Runtime.md` (sole owner of the thread-scoped `AssistantPlan`, its six strategies, read-only document and versions, Build control, PlanRun and adherence, scoped Deep Plan ledger and PlanUnits, and the Planning Wizard handoff boundary), `Plans/ToDo_Runtime.md` (sole owner of the one thread-local To-Do list, hierarchy, bounded leaf outcomes, dependencies, parallel groups, the five-value status enum, `ToDoController`, work bindings, individually receipted transitions, and provider-native reconciliation), `Plans/Collaborative_Workflows.md` (sole owner of the one collaborative runtime behind Crew, BrainStorm, Review and Chat Room, their shared participant/transcript/artifact/card/panel/Usage/recovery/composer-target infrastructure, and the Wonderer participant and Grill Me switch (DL-218)), `Plans/Back_Seat_Driver.md` (sole owner of the passive read-only advisor, its Off/Auto/On policy, OMP-style isolation, held-and-reconfirmed findings, severity, cooldown, quarantine, stage bindings, and distinct Usage attribution), and `Plans/Scheduling_and_Quota_Resume.md` (sole owner of scheduled message snapshots, exact-version scheduled Plan builds, recurring execution windows, wind-down, timezone and DST policy, quota reset truth and consent, the shared eligibility predicate, and the automation precedence order). New accepted PlanUnits are `APR-001`..`APR-012`, `TDR-001`..`TDR-009`, `CWR-001`..`CWR-011`, `BSD-001`..`BSD-024`, `SQR-001`..`SQR-007`, `GRS-048`..`GRS-056`, `UCC-156`, `UCC-157`, `CS-078`, `UIW-018`, `SSYS-027`, `SSYS-028`, and `F3-531`..`F3-534`. `Plans/Goal_Runtime_System.md` is rewritten to the simplified Goal V2 model -- one text-only objective plus durable host continuation -- and `GRS-008`, `GRS-009`, `GRS-010`, `GRS-013`, `GRS-014`, `GRS-015`, `GRS-016`, `GRS-017`, and `GRS-027` are marked `superseded` with `superseded_by` pointers; their text is retained as compatibility/source-lineage only and must not be accepted or indexed as active current-product truth. Goal phases, tranches, child Goals, Goal budgets, and the Goal-specific planner/evaluator/verifier/adjudicator role cast are retired, as are direct user editing of Plan content, a fourth regular Plan depth, Plan status `superseded` in the thread-card model, To-Do verification status, To-Do source grouping, a separate Done section, BrainStorm as a hidden routed overlay, the retirement of Multi-Pass Review, Crew as only an On/Off switch, the blanket no-auto-send rule for browser component capture, Teach/Teacher conflation, Context Lens relocation into the wand, and the user-facing composer Draft product. Eighty-four command IDs are registered in `Plans/UI_Command_Catalog.md` and `Plans/Commands_System.md` after an alias census that found exactly three pre-existing IDs (`cmd.chat.goal.start`, `cmd.chat.goal.update`, `cmd.bsd.set`) which are reconciled in place with no peer row; fifty-five production-intent rows are added to `Plans/Wiring_Matrix.production.json` under the `assistant_redesign.*` namespace; and fifty settings are registered in `Plans/settings_inventory.json` under the existing twelve categories with the packet spellings retained as search aliases. Sixty-seven semantic event names and thirty-nine runtime record families remain `requires_central_adjudication` and may not be emitted or written until Event Authority and storage registration close. Every route in this wave is `handler_unavailable`; the owner documents, schemas, catalog rows, wiring rows, settings entries, and the 5.6 Pro concept are static design evidence only and establish no native handler, dispatcher, runtime, receipt, storage write, provider execution, visual acceptance, native Slint certification, or readiness claim.

## Anti-drift layer (required reading order)

Required reading order for the orchestrator rewrite canon-collapse is:
1. `Plans/rewrite-tie-in-memo.md`
2. `Plans/Decision_Log.md`
3. `Plans/DRY_Rules.md`
4. `Plans/Crosswalk.md`
5. `Plans/Contracts_V0.md`
6. `Plans/storage-plan.md`
7. `Plans/Prompt_Pipeline.md`
8. `Plans/Executor_Protocol.md`
9. `Plans/Decision_Policy.md`
10. `Plans/Progression_Gates.md`

Primary consumer docs then follow:
- `Plans/Orchestrator_Page.md`
- `Plans/Run_Graph_View.md`
- `Plans/FinalGUISpec.md`
- `Plans/UI_Command_Catalog.md`
- `Plans/Widget_System.md`
- `Plans/usage-feature.md`
- `Plans/FileManager.md`

Rules:
- owner docs are reconciled before consumer docs
- consumer docs must not preserve stale tier-era or request-era canon as peer alternatives
- summary and checklist mirrors are reconciled after owner and primary consumer docs

ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Decision_Policy.md, ContractName:Plans/Progression_Gates.md

### Cross-doc owner-map guard

This index records these routing relationships only; it does not re-own contract, storage, UI, chat, run-graph, HITL, executor, or usage behavior. For each seam below, Primary owners and Primary doc entries carry the owning canon; Cross-owner docs implicated by this seam, Strongly implicated adjacent docs, Adjacent owners implicated, stale-consumer, and already-identified owner entries are reconciliation companions that consume or align to that owner canon.

- Contracts/Crosswalk to UI/run seam: Primary owners: `Plans/Contracts_V0.md` and `Plans/Crosswalk.md`; Cross-owner docs implicated by this seam: `Plans/storage-plan.md`, `Plans/UI_Command_Catalog.md`, `Plans/assistant-chat-design.md`, `Plans/Orchestrator_Page.md`, `Plans/Runtime_Artifacts_Panel.md`, and `Plans/FinalGUISpec.md`.
- Contracts/Final GUI seam: Primary owners: `Plans/Contracts_V0.md` and `Plans/FinalGUISpec.md`; Cross-owner docs implicated by this seam: `Plans/storage-plan.md`, `Plans/assistant-chat-design.md`, `Plans/UI_Command_Catalog.md`, and `Plans/Crosswalk.md`.
- Storage/command/UI/contract seam: Primary owners: `Plans/storage-plan.md`, `Plans/UI_Command_Catalog.md`, `Plans/FinalGUISpec.md`, and `Plans/Contracts_V0.md`.
- Contracts/Crosswalk file-surface seam: Primary owners: `Plans/Contracts_V0.md` and `Plans/Crosswalk.md`; Strongly implicated adjacent docs: `Plans/storage-plan.md`, `Plans/FileManager.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md`.
- Contracts routing seam with usage carry-through: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Crosswalk.md`, `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, `Plans/storage-plan.md`, and `Plans/usage-feature.md`.
- Contracts routing seam without usage carry-through: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Crosswalk.md`, `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, and `Plans/storage-plan.md`.
- Contracts usage/UI seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/UI_Command_Catalog.md`, `Plans/FinalGUISpec.md`, `Plans/usage-feature.md`, and `Plans/storage-plan.md`.
- Contracts run-graph seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md`, and `Plans/storage-plan.md`.
- Usage stale-consumer seam: Primary stale consumer: `Plans/usage-feature.md`; Owner docs already identified: `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- Orchestrator command/storage seam: Owner docs already implicated: `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md`, `Plans/Contracts_V0.md`, and `Plans/storage-plan.md`.
- Contracts/HITL/executor seam: Primary doc: `Plans/Contracts_V0.md`; Adjacent owners implicated: `Plans/Crosswalk.md`, `Plans/storage-plan.md`, `Plans/human-in-the-loop.md`, `Plans/Executor_Protocol.md`, `Plans/UI_Command_Catalog.md`, `Plans/FileManager.md`, and `Plans/FinalGUISpec.md`.
- HITL run-graph seam: Primary doc: `Plans/human-in-the-loop.md`; Adjacent owners implicated: `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/UI_Command_Catalog.md`, `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, and `Plans/orchestrator-subagent-integration.md`.
- UI/run adjacent seam: Adjacent owners implicated: `Plans/Contracts_V0.md`, `Plans/Run_Graph_View.md`, `Plans/FinalGUISpec.md`, `Plans/Widget_System.md`, `Plans/storage-plan.md`, and `Plans/UI_Command_Catalog.md`.
- Runtime-artifact/orchestrator adjacent seam: Adjacent owners implicated: `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/Orchestrator_Page.md`, `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- Mixed-era layering seam: `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md` must not preserve `mixed-era` layering where additive patches landed without fully retiring older framing.
- impacted_docs seam: impacted_docs: `Plans/Contracts_V0.md`, `Plans/Executor_Protocol.md`, `Plans/UI_Command_Catalog.md`, `Plans/storage-plan.md`, `Plans/FinalGUISpec.md`, `Plans/assistant-chat-design.md`, `Plans/usage-feature.md`, and `Plans/Orchestrator_Page.md`.
- Priority 3 — Terminology, routing, and anti-drift docs: `Plans/00-plans-index.md`, `Plans/Crosswalk.md`, `Plans/Glossary.md`, `Plans/feature-list.md`, `Plans/OpenCode_Coverage_Matrix.md`, and `Plans/Project_Output_Artifacts.md`.
- Orchestrator/storage/contracts triad: `Plans/Orchestrator_Page.md`, `Plans/storage-plan.md`, and `Plans/Contracts_V0.md`; equivalent source orderings that begin with `Plans/storage-plan.md` or pair `Plans/storage-plan.md` with `Plans/Contracts_V0.md` still route to the same three owner docs.
- Orchestrator/Final GUI storage seam: `Plans/storage-plan.md`, `Plans/Contracts_V0.md`, `Plans/FinalGUISpec.md`, and `Plans/Orchestrator_Page.md`.
- Final GUI/widget storage seam: `Plans/FinalGUISpec.md`, `Plans/Widget_System.md`, `Plans/Contracts_V0.md`, and `Plans/storage-plan.md`.
- Widget/account command seam: `Plans/Widget_System.md`, `Plans/Multi-Account.md`, `Plans/Contracts_V0.md`, and `Plans/UI_Command_Catalog.md`.
- Providers/accounts/cost/auth prompt-pipeline seam: Primary owners: `Plans/Prompt_Pipeline.md`, `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, and `Plans/Multi-Account.md`; source orderings that begin with `Plans/Multi-Account.md` or `Plans/Contracts_V0.md` still route to the same four owner docs.
- Execution-assumption downstream-consumer seam: downstream consumers that depend on these execution assumptions: `Plans/Orchestrator_Page.md`, `Plans/Run_Graph_View.md`, `Plans/FinalGUISpec.md`, `Plans/storage-plan.md`, `Plans/UI_Command_Catalog.md`, and `Plans/human-in-the-loop.md`.
- UI command/user-command contract seam: Adjacent owners: `Plans/UI_Command_Catalog.md`, `Plans/Commands_System.md`, and `Plans/Contracts_V0.md`.
- Crosswalk/contract file-manager storage seam: Primary owners: `Plans/Crosswalk.md`, `Plans/Contracts_V0.md`, `Plans/FileManager.md`, and `Plans/storage-plan.md`; unordered source mentions of the same four paths route to the same owner set.
- Contract UI-command crosswalk seam: Primary owners: `Plans/Contracts_V0.md`, `Plans/UI_Command_Catalog.md`, and `Plans/Crosswalk.md`.
- Final GUI/storage/crosswalk/contract seam: Primary owners: `Plans/FinalGUISpec.md`, `Plans/storage-plan.md`, `Plans/Crosswalk.md`, and `Plans/Contracts_V0.md`.
- Contract/Final GUI/UI-command primary seam: Primary owners: `Plans/Contracts_V0.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md`.
- UI-command/contract/crosswalk/Final GUI seam: `Plans/UI_Command_Catalog.md`, `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, and `Plans/FinalGUISpec.md`.
- Contract UI/chat/file consumer seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Crosswalk.md`, `Plans/FileManager.md`, `Plans/FinalGUISpec.md`, `Plans/storage-plan.md`, `Plans/assistant-chat-design.md`, and `Plans/usage-feature.md`.
- Contract runtime-artifact file/chat consumer seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/storage-plan.md`, `Plans/FinalGUISpec.md`, `Plans/FileManager.md`, `Plans/assistant-chat-design.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- UI-command/storage pair seam: `Plans/UI_Command_Catalog.md` and `Plans/storage-plan.md`.
- Contract run/orchestrator GUI-command seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md`.
- Contract UI-command/crosswalk/Final GUI adjacent seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/UI_Command_Catalog.md`, `Plans/Crosswalk.md`, and `Plans/FinalGUISpec.md`.
- Contract orchestrator/Final GUI/UI-command adjacent seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/Orchestrator_Page.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md`.
- Contract/storage run adjacent seam: Primary owners: `Plans/Contracts_V0.md`; Strongly implicated adjacent docs: `Plans/storage-plan.md`, `Plans/Run_Graph_View.md`, and `Plans/Orchestrator_Page.md`.
- Run/GUI/UI primary stale-consumer seam: Primary stale consumers: `Plans/Orchestrator_Page.md`, `Plans/Run_Graph_View.md`, `Plans/FinalGUISpec.md`, and `Plans/UI_Command_Catalog.md`.
- Contract/Crosswalk/storage already-identified owner seam: Owner docs already identified: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, and `Plans/storage-plan.md`.
- Worktree/chat stale-consumer seam: Primary stale consumer: `Plans/WorktreeGitImprovement.md`; Strong aligned adjacent consumer: `Plans/assistant-chat-design.md`.
- Crosswalk/contract owner-gap seam: Primary owner-gap docs: `Plans/Crosswalk.md` and `Plans/Contracts_V0.md`; Strong aligned consumer: `Plans/storage-plan.md`.
- Contract/Crosswalk shell-adoption strata seam: Stratum 1: owner docs: `Plans/Contracts_V0.md` and `Plans/Crosswalk.md`; Stratum 2: command and shell adoption: `Plans/UI_Command_Catalog.md` and `Plans/FinalGUISpec.md`.
- Contract/storage owner-gap seam: Primary owner-gap docs: `Plans/Contracts_V0.md` and `Plans/storage-plan.md`.
- Contract/storage runtime/chat strong-consumer seam: Primary owner docs: `Plans/Contracts_V0.md` and `Plans/storage-plan.md`; Strong adjacent consumers: `Plans/Runtime_Artifacts_Panel.md`, `Plans/assistant-chat-design.md`, and `Plans/Orchestrator_Page.md`.
- Storage owner-gap/executor-adjacent seam: Primary owner-gap doc: `Plans/storage-plan.md`; Strong adjacent owners: `Plans/Contracts_V0.md` and `Plans/Executor_Protocol.md`.
- Contract/storage chat aligned-consumer seam: Primary owner docs: `Plans/Contracts_V0.md` and `Plans/storage-plan.md`; Strong aligned consumer: `Plans/assistant-chat-design.md`.
- Contracts/Crosswalk/storage/HITL seam: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, `Plans/storage-plan.md`, and `Plans/human-in-the-loop.md`.
- Prompt-pipeline contracts storage run-modes seam: `Plans/Prompt_Pipeline.md`, `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, and `Plans/Run_Modes.md`.
- Storage/HITL/contract primary-owner seam: Primary owner docs: `Plans/storage-plan.md`, `Plans/human-in-the-loop.md`, and `Plans/Contracts_V0.md`.
- UI/run/orchestrator strong stale-consumer seam: Strong stale consumers: `Plans/UI_Command_Catalog.md`, `Plans/Run_Graph_View.md`, and `Plans/Orchestrator_Page.md`.
- HITL/storage/contract primary-owner seam: Primary owner docs: `Plans/human-in-the-loop.md`, `Plans/storage-plan.md`, and `Plans/Contracts_V0.md`.
- UI/executor stale-consumer aligned-owner seam: Strong stale consumer: `Plans/UI_Command_Catalog.md`; Strong aligned owner: `Plans/Executor_Protocol.md`.
- Run/orchestrator/UI primary stale-consumer seam: Primary stale consumers: `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, and `Plans/UI_Command_Catalog.md`.
- UI/run stale-inconsistent consumer seam: Primary stale/inconsistent consumers: `Plans/UI_Command_Catalog.md` and `Plans/Run_Graph_View.md`; retain `/inconsistent` classification when reconciling those consumers.
- Prompt-pipeline adjacent-owner seam: Primary doc: `Plans/Prompt_Pipeline.md`; Adjacent owners implicated: `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/Multi-Account.md`, `Plans/Executor_Protocol.md`, `Plans/Orchestrator_Page.md`, and `Plans/Run_Graph_View.md`.
- Contract/Crosswalk/orchestrator/widget run adjacent seam: Adjacent owners implicated: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, `Plans/Orchestrator_Page.md`, `Plans/Widget_System.md`, `Plans/Run_Graph_View.md`, and `Plans/storage-plan.md`.
- Final-GUI/widget/orchestrator command worktree HITL adjacent seam: Adjacent owners implicated: `Plans/FinalGUISpec.md`, `Plans/Widget_System.md`, `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md`, `Plans/WorktreeGitImprovement.md`, and `Plans/human-in-the-loop.md`.
- Contracts/Crosswalk/storage/HITL repeat seam: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, `Plans/storage-plan.md`, and `Plans/human-in-the-loop.md` remain the owner-map set for repeated source orderings of the same four docs.
- Runtime/storage/policy/UI terminology seam: normalize `safe-point`, `restore-point`, `rollback`, and `contamination` terminology through one authoritative mapping and event taxonomy across runtime, storage, policy, and UI docs; index routing points to `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/Decision_Policy.md`, and `Plans/FinalGUISpec.md`.
- Final GUI/UI/orchestrator repeat seam: listed orderings `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, `Plans/Orchestrator_Page.md` and `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md` route to the same owner-map set.
- Contracts/Crosswalk/legacy chain-wizard source-lineage seam: `Plans/chain-wizard-flexibility.md` is preserved only as compatibility/source-lineage input; active contract and boundary ownership remains with `Plans/Contracts_V0.md` and `Plans/Crosswalk.md`.
- Legacy chain-wizard/contracts/executor source-lineage seam: `Plans/chain-wizard-flexibility.md` (section 1) is preserved only as historical input; active executor/runtime ownership remains with `Plans/Contracts_V0.md`, `Plans/Executor_Protocol.md`, and the current PRD/Planning owner docs.
- Contracts/executor/multi-account seam: `Plans/Contracts_V0.md`, `Plans/Executor_Protocol.md`, and `Plans/Multi-Account.md`.
- Storage/orchestrator pair seam: `Plans/storage-plan.md` and `Plans/Orchestrator_Page.md`.
- Orchestrator-subagent/executor/storage repeat seam: `Plans/orchestrator-subagent-integration.md`, `Plans/Executor_Protocol.md`, and `Plans/storage-plan.md` remain the owner-map set for repeated source orderings of the same three docs.
- Orchestrator/Final GUI source-lineage seam: `Plans/Orchestrator_Page.md` and `Plans/FinalGUISpec.md`; non-Plan source ledger references are source-lineage only and are excluded from live owner docs.
- Contracts/usage Orchestrator spot-checks seam: `Plans/Contracts_V0.md` and `Plans/usage-feature.md`, with spot-checks against `Plans/Orchestrator_Page.md`.
- UI command/commands/chat seam: `Plans/UI_Command_Catalog.md`, `Plans/Commands_System.md`, and `Plans/assistant-chat-design.md`.
- UI command/Final GUI/FileManager seam: `Plans/UI_Command_Catalog.md`, `Plans/FinalGUISpec.md`, and `Plans/FileManager.md`.
- File/runtime progression seam: Cross-owner docs implicated by this seam: `Plans/FileManager.md`, `Plans/Contracts_V0.md`, `Plans/Progression_Gates.md`, `Plans/Orchestrator_Page.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- Storage/file GUI/runtime primary-owner seam: Primary owners: `Plans/storage-plan.md`, `Plans/FileManager.md`, `Plans/FinalGUISpec.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- GUI/usage/runtime/UI/orchestrator primary-owner seam: Primary owners: `Plans/FinalGUISpec.md`, `Plans/usage-feature.md`, `Plans/Runtime_Artifacts_Panel.md`, `Plans/UI_Command_Catalog.md`, and `Plans/Orchestrator_Page.md`.
- Contracts/Crosswalk/FileManager primary-owner seam: Primary owners: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, and `Plans/FileManager.md`.
- Orchestrator/runtime/storage seam: `Plans/Orchestrator_Page.md`, `Plans/Runtime_Artifacts_Panel.md`, and `Plans/storage-plan.md`.
- Contracts/GUI/orchestrator/FileManager primary-owner seam: Primary owners: `Plans/Contracts_V0.md`, `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, and `Plans/FileManager.md`.
- Contracts/Crosswalk/Final GUI primary-owner seam: Primary owners: `Plans/Contracts_V0.md`, `Plans/Crosswalk.md`, and `Plans/FinalGUISpec.md`.
- Storage/chat/orchestrator/Crosswalk seam: Cross-owner docs implicated by this seam: `Plans/storage-plan.md`, `Plans/assistant-chat-design.md`, `Plans/Orchestrator_Page.md`, and `Plans/Crosswalk.md`.
- Binary/DRY/decision/formatter seam: `Plans/BinaryLocator_Spec.md`, `Plans/DRY_Rules.md`, `Plans/Decision_Log.md`, and `Plans/Formatters_System.md`.
- Primary tranche docs seam: Primary docs in this tranche: `Plans/BinaryLocator_Spec.md`, `Plans/DRY_Rules.md`, `Plans/Decision_Log.md`, `Plans/Formatters_System.md`, `Plans/OpenCode_Coverage_Matrix.md`, `Plans/Plugins_System.md`, `Plans/Skills_System.md`, `Plans/feature-list.md`, `Plans/newfeatures.md`, and `Plans/rewrite-tie-in-memo.md`.
- Highest-signal continuation tranche seam: `Plans/Decision_Log.md`, `Plans/Formatters_System.md`, `Plans/OpenCode_Coverage_Matrix.md`, `Plans/Plugins_System.md`, `Plans/Skills_System.md`, `Plans/feature-list.md`, `Plans/newfeatures.md`, and `Plans/rewrite-tie-in-memo.md`; `Plans/DRY_Rules.md` is the mechanical-integrity forcing function, and `Plans/BinaryLocator_Spec.md` is lower-risk but still non-zero.
- Orchestrator source-lineage seam: `Plans/Orchestrator_Page.md`; protected working-ledger source paths are source-lineage only and are excluded from live owner docs.
- FileManager/chat implicit-consumer seam: Primary stale consumer: `Plans/FileManager.md`; Strong aligned-but-implicit consumer: `Plans/assistant-chat-design.md`.
- Runtime/storage/Crosswalk seam: `Plans/Runtime_Artifacts_Panel.md`, `Plans/storage-plan.md`, and `Plans/Crosswalk.md`.
- Contracts/Crosswalk primary-owner seam: Primary owner docs: `Plans/Contracts_V0.md` and `Plans/Crosswalk.md`.
- UI command/Final GUI adoption seam: Primary adoption docs: `Plans/UI_Command_Catalog.md` and `Plans/FinalGUISpec.md`.
- Storage primary-owner seam: Primary owner doc: `Plans/storage-plan.md`.
- Orchestrator/run primary stale-consumer seam: Primary stale consumers: `Plans/Orchestrator_Page.md` and `Plans/Run_Graph_View.md`.
- Prompt pipeline residual stale-scope seam: Strong owner docs with residual stale scope wording: `Plans/Prompt_Pipeline.md`.
- Orchestrator/run/UI targeted-doc seam: `Plans/Orchestrator_Page.md`, `Plans/Run_Graph_View.md`, and `Plans/UI_Command_Catalog.md`.
- Contracts/executor seam: `Plans/Contracts_V0.md` and `Plans/Executor_Protocol.md`.
- Widget owner-consumer hybrid seam: Primary stale owner/consumer hybrid: `Plans/Widget_System.md`.
- Owner-routing adjacent-owner seam: Adjacent owners implicated by this seam: `Plans/Contracts_V0.md`, `Plans/Progression_Gates.md`, `Plans/Widget_System.md`, `Plans/Orchestrator_Page.md`, and `Plans/FinalGUISpec.md`.
- Progression gate command-normalization seam: `GATE-010` cannot express the routing and `command-normalization` checks now needed; the `GATE` layer remains behind the owner contract layer.
- Rewrite/UI/Final GUI primary-doc seam: Primary docs: `Plans/rewrite-tie-in-memo.md`, `Plans/UI_Command_Catalog.md`, and `Plans/FinalGUISpec.md`.
- UI/run/widget seam: `Plans/UI_Command_Catalog.md`, `Plans/Run_Graph_View.md`, and `Plans/Widget_System.md`.
- Widget/orchestrator/Final GUI seam: `Plans/Widget_System.md`, `Plans/Orchestrator_Page.md`, and `Plans/FinalGUISpec.md`.
- Final GUI/widget pair seam: `Plans/FinalGUISpec.md` and `Plans/Widget_System.md`.
- Usage/widget pair seam: `Plans/usage-feature.md` and `Plans/Widget_System.md`.
- Usage/Multi-Account pair seam: `Plans/usage-feature.md` and `Plans/Multi-Account.md`.
- Orchestrator/Final GUI pair seam: `Plans/Orchestrator_Page.md` and `Plans/FinalGUISpec.md`.
- Usage/Final GUI/orchestrator seam: `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, and `Plans/Orchestrator_Page.md`.
- Widget/FileManager/runtime seam: `Plans/Widget_System.md`, `Plans/FileManager.md`, and `Plans/Runtime_Artifacts_Panel.md`.
- Glossary/Final GUI/orchestrator/run seam: `Plans/Glossary.md`, `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, and `Plans/Run_Graph_View.md`.
- Executor-only seam: `Plans/Executor_Protocol.md`.
- Prompt pipeline/Final GUI seam: `Plans/Prompt_Pipeline.md` and `Plans/FinalGUISpec.md`.
- Prompt pipeline/Multi-Account/executor seam: `Plans/Prompt_Pipeline.md`, `Plans/Multi-Account.md`, and `Plans/Executor_Protocol.md`.
- Orchestrator/Source Control-related seam: `Plans/Orchestrator_Page.md` plus Source Control-related docs.
- Crosswalk precedence rewrite-era seam: `Plans/Crosswalk.md` remains structurally unreliable as a boundary/precedence map when rewrite-era ownership disputes peak; preserve `/precedence`.
- Final-pass core owner set seam: Highest-signal docs remain the same core owner set for final pass: `Plans/Commands_System.md`, `Plans/Wiring_Matrix.md`, `Plans/UI_Wiring_Rules.md`, `Plans/Project_Output_Artifacts.md`, `Plans/FileManager.md`, `Plans/Crosswalk.md`, `Plans/Decision_Policy.md`, `Plans/Run_Modes.md`, `Plans/Progression_Gates.md`, `Plans/newtools.md`, and `Plans/assistant-memory-subsystem.md`.
- Orchestrator/Final GUI/FileManager seam: `Plans/Orchestrator_Page.md`, `Plans/FinalGUISpec.md`, and `Plans/FileManager.md`.
- Containers/DRY/decision seam: `Plans/Containers_Registry_and_Unraid.md`, `Plans/DRY_Rules.md`, and `Plans/Decision_Log.md`.
- Orchestrator/run/Final GUI seam: `Plans/Orchestrator_Page.md`, `Plans/Run_Graph_View.md`, and `Plans/FinalGUISpec.md`.
- Crosswalk/usage/Final GUI/orchestrator seam: `Plans/Crosswalk.md`, `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, and `Plans/Orchestrator_Page.md`.
- Spec-integrity primary-doc seam: Primary spec-integrity docs: `Plans/Crosswalk.md`, `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, and `Plans/Orchestrator_Page.md`.
- Executor/orchestrator seam: `Plans/Executor_Protocol.md` and `Plans/Orchestrator_Page.md`.
- Widget/Final GUI/usage seam: `Plans/Widget_System.md`, `Plans/FinalGUISpec.md`, and `Plans/usage-feature.md`.
- Widget/Final GUI spec-integrity seam: Primary spec-integrity docs: `Plans/Widget_System.md` and `Plans/FinalGUISpec.md`.
- Progression Gates adjacent traceability seam: `Plans/Progression_Gates.md`; adjacent references checked through existing owner docs: `Plans/DRY_Rules.md` and `Plans/Crosswalk.md`.
- Run Graph/widget/Progression Gates seam: `Plans/Run_Graph_View.md`, `Plans/Widget_System.md`, and `Plans/Progression_Gates.md`.
- Usage event reference shape seam: `Plans/usage-feature.md`, `Plans/Runtime_Artifacts_Panel.md`, `Plans/storage-plan.md`, and `Plans/Contracts_V0.md` remain the owner/consumer set for `usage_event_ref`; `usage-feature.md` consumers must not rely on timestamp heuristics or a shape that lacks authoritative storage/runtime linkage.
- Orchestrator page-tab routing seam: `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md`, and `Plans/Contracts_V0.md` own `page_tab` route semantics; use `page_tab` only when a routed destination must land inside a known page and force a specific tab.
- Usage cost consumer seam: `Plans/usage-feature.md` owns `cost_usage` routing and duplicate-consumer cleanup, with `Plans/Runtime_Artifacts_Panel.md` and `Plans/storage-plan.md` carrying artifact and persistence alignment so there is one authoritative consumer section.
- Runtime-recovery duplicate-canon seam: `runtime-recovery` addenda and same-file canon duplication are cleanup inputs for `Plans/Crosswalk.md`, `Plans/human-in-the-loop.md`, and `Plans/storage-plan.md`; this index records routing only and does not make duplicated addenda canonical.
- Runtime scheduler/executor blocked-sequence seam: `blocked_sequence` is owned by the runtime scheduler/executor layer through `Plans/Executor_Protocol.md` and `Plans/Contracts_V0.md`; UI/HITL/chat/storage docs, including the legacy `/HITL/chat/storage` bucket shorthand, are consumers and must not re-own the blocked episode.
- Orchestrator subagent coordination-canon seam: `Plans/orchestrator-subagent-integration.md` owns live `coordination-canon` contradictions in its runtime scheduler consumer model; same-file contradictions must be resolved there before `Plans/FileManager.md` or index consumers mirror them.

## Rewrite tie-in (2026-02-21)
The project is intentionally adapting an OpenCode-style architecture and is mid-transition to a deterministic agent-loop core with:
- **Providers** behind one unified **event model**
- **Event-sourced storage**: `seglog` (canonical ledger) -> projections into `redb` (KV state/settings) + Tantivy (search)
- **Central tool registry + policy engine** and a patch/apply/verify/rollback pipeline
- **UI rewrite**: Rust stable 1.96.1 + Slint 1.17.1 by owner decision on 2026-07-07; renderer and web stack amended on 2026-10-01 by DL-139 (Winit + Skia the only desktop renderer on Windows/Linux/macOS, GPU by default then Skia's own CPU raster, with Puppet Master's Skia renderer extensions; FemtoVG and Slint's separate software renderer retired; Leptos web GUI drawn with browser elements and CSS, served by the trusted local daemon for OS capabilities; reverify official stable releases before runtime implementation)
- **Auth**: subscription-first; Gemini Direct (`gemini`, direct key-only/API-key-backed) remains active, while Gemini CLI (`gemini_cli`) is retired from active provider support and preserved only as source-lineage/compatibility terminology. Antigravity CLI is the active CLI-backed Google/agent route replacing the stale Gemini CLI route. Provider identity, requested/effective auth, account identity, account/plan UI, quota/usage labels, media capabilities, and setup/health are route-, account-, and model-dependent across direct providers, CLI-backed providers, coding-plan providers, and generated-media routes.

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD

See: `Plans/rewrite-tie-in-memo.md`, `Plans/Multi-Account.md`, `Plans/usage-feature.md`, and `Plans/FinalGUISpec.md`.

ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md

### Provider/account canon reconciliation note (2026-03-20)

Provider and usage reconciliation spans `Plans/Models_System.md`, `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, and `Plans/rewrite-tie-in-memo.md`; concrete owner docs still carry behavior, while this index records the cross-doc impact map. Additional downstream reconciliation may touch provider-health / auth / doctor-related planning docs when those owner surfaces are expanded.

Provider / account / promoted-shell routing stays split by owner surface. `Plans/Multi-Account.md` and provider-specific docs own requested/effective account, auth, quota, and provider-health semantics; `Plans/Section15_MVP_Promoted_Features_Spec.md` owns the promoted shell and promoted-feature behavior envelope; `Plans/FinalGUISpec.md` consumes that shell-surface canon for visible placement, settings, title-bar, attention, and recovery UI; `Plans/Orchestrator_Page.md`, `Plans/Run_Modes.md`, `Plans/Executor_Protocol.md`, and `Plans/storage-plan.md` own the run/package/lane/runtime records that the shell presents. Stale `pre-promotion` page, `/title-bar/recovery`, or feature-list/newfeatures shell wording is lineage or mirror cleanup input, not a live owner alternative.

ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md

## Plan map

### PM Bootstrap Planning, PlanUnit, and Node-Readiness Map (2026-06-11)

The bootstrap planning packet uses the following owner split:
- `Plans/Planning_Ledger_System.md` owns the Bootstrap Ledger and finished-product Native Ledger Service contracts, compact operating state, source-lineage preservation, per-turn ledger protocol, and ledger-to-Plan compilation boundary.
- `Plans/Plan_Document_System.md` owns standardized Plan doc layout, stable PlanUnits, `gui_related: true|false`, lossless Plan conversion proof, owner adjudication metadata, and generated PlanUnit index boundaries.
- `Plans/Plan_To_Node_Compilation.md` owns the safe PlanUnit-to-node-readiness boundary and future compiler interface; it does not create WorkNodes or executable build tasks.
- `Plans/Bootstrap_Planning_Migration.md` owns current bootstrap workflow usage, AGENTS trigger migration, Codex phase model, controlled Plan conversion batches, governance seal timing, and retired-experiment exclusions.

The ledger `Plans/ledgers/v2/pldg-20260610-001-ledger-plan-system/` is source-lineage/planning memory for these docs, not canonical product prose. Generated governance artifacts remain seal-phase only: ordinary ledger writing, plan drafting, plan conversion, PlanUnit indexing, and node-readiness reporting do not update `Plans/Spec_Lock.json`, `Plans/_shards/**`, `Plans/.evidence/**`, `Plans/plan_graph.json`, or `Plans/auto_decisions.jsonl`.

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### Working Notebook and Context Continuity Map (2026-09-05)

Packet `PM-WNC-2026-09-05-v1` (work item `wnc-20260905`) uses this owner split:
- `Plans/Working_Notebook.md` owns Working Notebook semantics: notebook identity and the closed scope kinds `thread | worker_lineage | coordinator_run | participant | shared_slice`, the typed entry envelope and epistemic/freshness vocabulary, CAS revisions and idempotency, the resume capsule content contract, notebook checkpoint content, materiality-triggered capture, explicit sharing and derivation restrictions, promotion requests through destination owners, validity/staleness, lifecycle/retention, and the four deferred storage-value families (with `Plans/storage-plan.md` SP-255..257 and `Plans/storage_value_registry.json`).
- `Plans/Prompt_Pipeline.md` (PP-084..090) owns context-assembly policy for continuity: the five distinct context operations, proactive fresh-window request/admission lifecycle, checkpoint reserve inside the existing one admission budget, reconstruction from current owner state, read-only continuation, fallback, thrash prevention, and replay-safe tool-result shaping.
- `Plans/Tools.md` (T-183/184) owns the agent tool contracts `chatread`, `notebook_search`, `notebook_read`, `notebook_write`, `notebook_supersede`, and `fresh_context_request`; `Plans/Shared_Integration_Runtime.md` (SIR-036/037) owns transition runtime reconciliation and host-lease fencing; `Plans/CLI_Bridged_Providers.md` (CBP-030/031) owns one-effective-controller strategy and honest observability; `Plans/usage-feature.md` (UF-099..101) owns occupancy/cumulative/quota distinctions, helper attribution, and exactly-once accounting; `Plans/assistant-memory-subsystem.md` (AMS-044..046) owns per-claim support and authorized helper reads with private app-thread separation; `Plans/Permissions_System.md` (PS-140/141) owns derived-content restriction propagation and note-data authority rules.
- Consumers keep their own surfaces: `Plans/assistant-chat-design.md` (ACD-449..451), `Plans/Orchestrator_Page.md` (OP-035), `Plans/orchestrator-subagent-integration.md` (OSI-436/437), `Plans/Collaborative_Workflows.md` (CWR-012/013), `Plans/agent-rules-context.md` (ARC-037), `Plans/Settings_System.md` (SSYS-029), `Plans/Backup_Restore_System.md` (BRS-020), `Plans/UI_Command_Catalog.md` (UCC-158), `Plans/UI_Wiring_Rules.md` (UIW-019), and the workflow/authority owners (GRS-057, EP-115, APR-013, TDR-010, PLS-022, SQR-008, RM-052, MS-138, MI-043, F2-210, RAP-055, MA-072, BSD-025, PJCT-006, PSB-006, SRV-014, PRDB-012, PWIZ-026).
- `Plans/Automated_Testing_System.md` / `ATS-046` owns the static contract-fixture validation family (`validate-working-notebook-contracts`). Static validation only: runtime, recovery, security, visual, and performance proof remains NOT_RUN; no WorkNodes, NodeSeeds, executable queues, or readiness unlocks.

ContractRef: ContractName:Plans/Working_Notebook.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Tools.md, ContractName:Plans/Automated_Testing_System.md

### External Research Capability Map (2026-09-17)

The external research capability uses this owner split:
- `Plans/External_Research.md` (`ERS-001`..`ERS-014`) owns external research semantics: the five research stages `discovery | implementation | history | reconcile | compare` and their admitted input classes `frozen_plans_snapshot | product_brief | arm_artifact | declared_other_arm_artifact`, the last of which is admissible only on `reconcile` and `compare` and only when it names the arm it came from, the decision-leakage boundary, the four finding classes and the adjudicated union with its candidate discipline, the packet content behind each decision card, the correction landing path and the wait for capabilities and product choices, budget accounting and the four user-set limits, review configuration and the optional breadth stage, the per-topic latency target with per-stage reporting, adjudication truthfulness, and run provenance.
- `Plans/Decision_Log.md` (`DL-036`, `DL-043`, `DL-2624`) owns the decision behaviour and the recorded dispositions; `Plans/assistant-chat-design.md` (`ACD-467`) owns the packet artifact; `Plans/Planning_Wizard.md` (`PWIZ-133`) owns the typed decision cards, their panel with one detailed card at a time, their four response types and Accept all suggested answers; `Plans/Planning_Ledger_System.md` (`PLS-023`) owns the landing ledger for a research wave; `Plans/Settings_System.md` (`SSYS-037`) owns the Project-scoped research limit values and their inventory rows.
- Consumers keep their own surfaces and gates: `Plans/Planning_Wizard.md` (placement in a planning run and Approve And Build), `Plans/usage-feature.md` (research spend inside overall usage), `Plans/Models_System.md` and `Plans/CLI_Bridged_Providers.md` (review-model selection and honest unsupported states), `Plans/FileSafe.md` and `Plans/Permissions_System.md` (redaction and restriction propagation), `Plans/storage-plan.md` (persistence and retention), `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md` and `Plans/UI_Wiring_Rules.md` (visible status, commands and wiring). Subject-matter owners are recipients of findings, never edited by this owner.
- `Plans/Automated_Testing_System.md` / `ATS-054` owns the static contract-fixture validation family, registered as a pack pair in the closed `CONTRACT_PAIRS` manifest of `scripts/pm-new-contracts-verify.py` and validated by the `validate-new-contracts` subcheck. Static validation only: runtime, provider, recovery, security, visual and performance proof remains NOT_RUN; no WorkNodes, NodeSeeds, executable queues or readiness unlocks.

ContractRef: ContractName:Plans/External_Research.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Settings_System.md, ContractName:Plans/Automated_Testing_System.md

### Scout Competitive Analysis Map (2026-12-19)

Scout and typed decision cards use this owner split:
- `Plans/Scout_Competitive_Analysis.md` (`SCA-001`..`SCA-025`) owns Scout: its stages and admitted inputs, the rule that a source is a product, verbatim claims and their routing to plan sections, the Scout card contract with its keep ours, borrow and adapt stances, the phone and desk views and the judge's deciding quotes, the conflict check, card identity inside a deck, the must-ask labels, cap and hard-card guard, the rule that silence is never an answer for its cards, the per-plan Scout decision record, its two tiers, and what it measures and what stops it.
- `Plans/Planning_Wizard.md` (`PWIZ-133`) owns typed decision cards for every decision card, Scout's included: the card fields, the decision cards panel with an overview and one detailed card at a time, how DL-036's four response types are given, Accept all suggested answers, silence, not asked against pending and what each answer records. `Plans/Decision_Log.md` (`DL-036`, `DL-2624`) owns the decision behaviour; `Plans/assistant-chat-design.md` owns the decision artifact and the questionnaire mechanism; `Plans/storage-plan.md` (`SP-258`) owns disposition storage; `Plans/Assistant_Plan_Runtime.md` (`QMAX-021`) counts Scout's asked cards as an additive extension of the question counter.
- Consumers keep their own surfaces and gates: `Plans/External_Research.md` (sourcing, provenance and budget accounting; product-borrowing decisions are Scout's), `Plans/Plan_To_Node_Compilation.md` (`PNC-041`, how WorkNode creation reads decision record rows, those of cards that were not asked among them), `Plans/usage-feature.md` (`UF-090`, the Scout competitive analysis purpose), `Plans/Models_System.md` (tier resolution) and `Plans/FinalGUISpec.md` (the phone and desk views and the panel). Subject-matter owners receive answered cards and keep their own gates.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Assistant_Plan_Runtime.md

### PM Semantic Audit Closure Map (2026-06-17)

Semantic audit closure support uses this owner split:
- `Plans/Planning_Ledger_System.md` / `PLS-012` owns `Plans/.audits/_semantic_closure_registry.jsonl`, `audit_scope_manifest.jsonl`, `repair_impact_matrix.jsonl`, durable closure row shape, `previously_closed` reuse, reopen policy, `subject_ref`/`observation_ref`, and ledger `latest_audit_*` terminal-state rules.
- `Plans/Plan_Document_System.md` / `PDS-014` owns deterministic `finding_key` and `check_id` construction, `repair_required`/`finding_level`, `repair_closure_matrix.jsonl`, audit source artifact validation, cross-artifact ref checks, scope/impact coverage, and validator-facing actionable-row coverage.
- `Plans/bootstrap/Bootstrap_Planning_Workflow.md` and `Plans/bootstrap/Codex_Prompts.md` are workflow and reusable-prompt consumers; they must point back to `PLS-012` and `PDS-014` instead of re-owning schema or enum semantics.
- `scripts/pm-audit-closure.py`, `Plans/.audits/_semantic_closure_registry.jsonl`, `Plans/.audits/audit-*/audit_scope_manifest.jsonl`, `Plans/.audits/audit-*/repair_impact_matrix.jsonl`, and `Plans/.audits/audit-*/repair_closure_matrix.jsonl` are support/governance surfaces, not product implementation, WorkNodes, NodeSeeds, executable queues, or build tasks.

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

### Plans-To-Code Handoff Map (2026-06-17)

The Plans-to-code handoff packet compiled from `pldg-20260617-001-plans-to-code-handoff` uses this owner split:
- `Plans/Plan_To_Node_Compilation.md` owns the design-only PlanCompileRun state machine, low-context stage cards, non-executable NodeSeed candidate and review contracts, WorkGraph draft and WorkNode request contracts, handoff matrix, schema boundary, shared compiler core, Codex bootstrap adapter, and native Puppet Master adapter.
- `Plans/Automated_Testing_System.md` owns Test Capability Discovery, Test Harness Probe, Test Strategy v2, WorkNode test binding, Test Run Receipt, test oracle policy, platform adapter policy, automated visual/browser/device evidence policy, and test-gap blockers.
- `Plans/Executor_Protocol.md` owns ExecutorIntakeReport, WorkNode request acceptance, runnable dispatch boundary, source-control/model/test/authority preflights, failure signatures, loop breakers, PlanChangeDetected handling, and execution receipt chain.
- `Plans/Goal_Runtime_System.md` owns future Planning Wizard approval trigger semantics after explicit enablement, hands-off autonomy policy, and HITL consumption boundary.
- `Plans/Models_System.md` owns the seven plans-to-code model controls in the one defaults list: Default Model, Overseer Model, Worker Model, Low-Effort Worker Model (Easy, routine jobs), GUI / Frontend Worker Model, High-Effort Worker Model, and Auditor Model, plus model resolution receipt semantics. There is no user-facing Executor Model setting.
- `Plans/Orchestrator_Page.md` and `Plans/FinalGUISpec.md` own the seven-tab Orchestrator shell, visible Plan Compile tab, animated node-factory UX, Settings placement, progress/status projection, and separation from existing execution views.
- `Plans/WorktreeGitImprovement.md`, `Plans/FileSafe.md`, and `Plans/GitHub_Integration.md` own worktree allocation, safe points, rollback, FileSafe guard inputs, and optional GitHub promotion/output after Executor intake.
- `Plans/Project_Output_Artifacts.md` and `Plans/Runtime_Artifacts_Panel.md` own packaged receipt artifacts and user-visible evidence projection without becoming runtime truth.
- `Plans/Contracts_V0.md` owns shared contract envelopes and points to `Plans/plans_to_code_handoff.schema.json` as the design-only schema draft.
- `Plans/Planning_Ledger_System.md` and `Plans/Plan_Document_System.md` own implementation-readiness/doc-impact matrix handling and the owner/consumer/reference scan gate for this compile class.

The ledger is source-lineage/planning memory only. Metadata-only PlanUnit index and governance registration may refresh `Plans/.plan_index/**` after the live Plans docs are stable. Spec Lock, generated shards, evidence bundles, plan graph, and auto_decisions remain governance-seal-only. Those artifacts remain governance/registering outputs only; this compile does not enable PlanCompile runtime, native Planning Wizard launch, Codex bootstrap launch, WorkNodes, NodeSeeds, executable queues, final node manifests, product implementation files, dispatched GoalRuns, production build tasks, or runtime dispatch.

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Models_System.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/FileSafe.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md


### PRD Builder And Planning Wizard Map (2026-06-18)

The PRD Builder and Planning Wizard packet compiled from `pldg-20260618-001-prd-planning-wizard` uses this owner split:
- `Plans/PRD_Builder.md` owns finished-product PRD Builder intake, source ingestion, PRD projection, Approved PRD Pack creation, annotation/readiness behavior, and the explicit `Approve PRD for Planning Wizard` handoff.
- `Plans/Planning_Wizard.md` owns PlanningRun, dynamic topic graphs, topic-scoped ledger work, Planning Context Capsules, topic conversion/audit, final integration, ApprovedPlanPack, compile readiness, Planning Wizard GUI states, and `Approve And Build`.
- `Plans/Automated_Testing_System.md` owns testing defaults, current official-source capability research, safe installation policy, Auto/On/Off testing settings, visible verification sessions, redaction, and test receipts.
- `Plans/Plan_To_Node_Compilation.md`, `Plans/Executor_Protocol.md`, and `Plans/Goal_Runtime_System.md` own the downstream PlanCompile, Executor intake, WorkNodeRecord materialization, activation, receipt, and runtime boundary contracts. This compile records a runtime-capable v2 contract direction but does not enable runtime launch or emit runtime artifacts.
- `Plans/prd_planning_runtime_contracts.json` and `Plans/prd_planning_runtime_contracts.schema.json` instantiate strict PRD/Planning runtime contracts around Native Ledger Service APIs, ProjectContextSnapshot variants, Plan Compile stage cards, WorkNode and activation records, testing receipts, typed UICommand contracts, clean-room positive/negative scenarios, and retired compatibility retrieval exclusions.
- `Plans/FinalGUISpec.md`, `Plans/Orchestrator_Page.md`, `Plans/UI_Command_Catalog.md`, `Plans/Commands_System.md`, `Plans/assistant-chat-design.md`, `Plans/Crosswalk.md`, and `Plans/Wiring_Matrix.md` consume or route the user-facing surfaces, command families, thread model, and reference terminology.
- `Plans/Contracts_V0.md` owns the shared event, pack, record, exception, and runtime-envelope contract terms consumed by PRD Builder, Planning Wizard, Plan Compile, Executor, and Goal Runtime.
- `Plans/00-plans-index.md`, `Plans/Bootstrap_Planning_Migration.md`, `Plans/FileSafe.md`, `Plans/GitHub_API_Auth_and_Flows.md`, `Plans/GitHub_Integration.md`, `Plans/Media_Generation_and_Capabilities.md`, `Plans/Models_System.md`, `Plans/Multi-Account.md`, `Plans/Permissions_System.md`, `Plans/Personas.md`, `Plans/Plan_Document_System.md`, `Plans/Planning_Ledger_System.md`, `Plans/Progression_Gates.md`, `Plans/Project_Output_Artifacts.md`, `Plans/Run_Graph_View.md`, `Plans/Runtime_Artifacts_Panel.md`, `Plans/WorktreeGitImprovement.md`, `Plans/human-in-the-loop.md`, and `Plans/storage-plan.md` remain valid PlanUnit-index owner docs for lineage/support/consumer addenda from this compile; they are not ContractRef promotion targets for the PRD Builder and Planning Wizard product map.
- `Plans/chain-wizard.md` and `Plans/chain-wizard-flexibility.md` are compatibility/source-lineage consumers for semantically migrated legacy wizard material and are excluded from active product/runtime retrieval by the runtime contract packet; `Chain Wizard`, `Plan Wizard`, `Requirements Doc Builder`, and `Start Chain` are not active current-product names except where explicitly marked historical or compatibility-only.

Generated indexes may refresh under `Plans/.plan_index/**` after live Plans stabilize. Spec Lock, generated shards, evidence bundles, plan graph, and auto_decisions remain governance-seal-only. This compile does not create WorkNodes, NodeSeeds, executable queues, final node manifests, GoalRuns, implementation files, production build tasks, runtime dispatch, or Orchestrator builds.

ContractRef: ContractName:Plans/PRD_Builder.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Crosswalk.md, ContractName:Plans/Wiring_Matrix.md, ContractName:Plans/prd_planning_runtime_contracts.schema.json

### Native Goal Runtime Map (2026-06-16)

The native Goal Runtime packet uses the following owner split:
- `Plans/Goal_Runtime_System.md` owns the stable text objective, durable host continuation, current Goal state, change authority, the initiating chat model/persona boundary, evidence-gated completion, and pause/stop behavior under GRS-048 through GRS-054; DL-478 retires the old Goal role, child-goal, template and certification flow.
- `Plans/assistant-chat-design.md` owns visible Assistant Chat Goal UI and thread-surface behavior, including activation, status, task tracker, controls, evidence/activity display, and completion reports.
- `Plans/FinalGUISpec.md` owns Settings GUI placement for shared Default models; the separate Goal Mode model selectors are retired (F3-393, DL-478).
- `Plans/Planning_Wizard.md` owns current Planning Wizard flow semantics for future invisible Goal Mode ledger-to-Plans transfer. `Plans/chain-wizard-flexibility.md` remains a legacy compatibility/source-lineage consumer only; this compile does not revive Chain Wizard as current product terminology.
- `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, and `Plans/Permissions_System.md` own shared envelope, persistence, and approval-scope registration needed by Goal Runtime data shapes while `Plans/Goal_Runtime_System.md` keeps behavior semantics.
- `Plans/Runtime_Artifacts_Panel.md` consumes Goal Runtime evidence and receipt identities for browsing, retention visibility, and redaction surfaces; `Plans/Project_Output_Artifacts.md` remains a project-output package boundary reference, not a Goal Runtime evidence owner.
- `Plans/Models_System.md`, `Plans/Multi-Account.md`, and provider-specific docs such as `Plans/Provider_OpenCode.md` own concrete requested/effective model, account, and provider capability resolution consumed by Goal Runtime role policy.
- `Plans/Planning_Ledger_System.md`, `Plans/Plan_Document_System.md`, and `Plans/Plan_To_Node_Compilation.md` remain owners for ledger records, PlanUnits, generated indexes, and the readiness-only compiler boundary; Goal Runtime consumes them for ledger-to-Plans goals without creating WorkNodes or NodeSeeds.

The ledger `Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system/` is source-lineage/planning memory for this compile, not canonical product prose. Generated governance artifacts remain seal-phase only: ordinary ledger planning, plan drafting, and ledger compile do not update `Plans/.plan_index/**`, `Plans/Spec_Lock.json`, `Plans/_shards/**`, `Plans/.evidence/**`, `Plans/plan_graph.json`, or `Plans/auto_decisions.jsonl`. A separate explicit PlanUnit index phase may regenerate allowed `Plans/.plan_index/**` outputs after live Plans docs are stable. A later explicit governance seal may refresh governance artifacts without changing product canon or creating node/build artifacts.

ContractRef: ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/chain-wizard-flexibility.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/Models_System.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md

### Instant Grep canon reconciliation note (2026-03-30)

Plans/00-plans-index.md (`/00-plans-index.md`) is the live canon-map and `/index` discoverability map for promoted Instant Grep canon so future agents can find the owner split without relying on stale search terms.

Instant Grep implementation-safe detail stays with the owner docs before any consumer-mirror cleanup: storage owns `ArcSwap` publication and `dirty-layer` lifecycle/recovery, runtime contracts only carry shared `/runtime` event and routing fields if promoted, FinalGUISpec owns project indexing `/degradation/settings` visibility, and Usage analytics consumes `tool.invoked.index_used` without re-owning freshness, publication, or fallback behavior.

Clarification gate ownership remains split by owner map: `/chat` and `/audit` consumers may raise a question when OpenCode coverage, cross-doc `/reference`, runtime identity, TODO routing, or GUI ownership is ambiguous, but the final target decision follows the canonical owner map rather than a consumer-only note.


The Instant Grep packet uses the following ownership split:
- `Tools.md` is the primary owner for grep tool semantics, sparse-n-gram query flow, covering/fallback rules, and `tool.invoked.index_used`
- `storage-plan.md` is the primary owner for regex-index storage layout, binary formats, dirty-layer lifecycle, publication, and startup recovery
- `FinalGUISpec.md` is the primary owner for indexing settings, status-bar disclosure, Search ownership, and remote-cache administration surfaces
- `GitHub_Integration.md` is the primary owner for remote Git/non-Git cache behavior, verification paths, staging, re-anchor, and no-silent-local-fallback reconciliation
- `assistant-chat-design.md`, `UI_Command_Catalog.md`, `Glossary.md`, `Architecture_Invariants.md`, `BinaryLocator_Spec.md`, `usage-feature.md`, and `Wiring_Matrix.md` are required reconciliation consumers

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md


### Browser canon reconciliation note (2026-03-19)

The built-in browser packet uses the following ownership split:
- `Section15_MVP_Promoted_Features_Spec.md` is the browser behavior SSOT for session-class/session classes, runtime model, built-in browser named actions, DevTools, action/command families, capture rules, permissions defaults, persistence hooks, recovery expectations, and anti-drift/non-goals
- `rewrite-tie-in-memo.md` is the rewrite-baseline constraint owner for browser-runtime and preview/browser architectural assumptions, including CEF/editor-tab canon and stale bottom-panel / `wry` wording cleanup
- `FinalGUISpec.md`, `FileManager.md`, and `UI_Command_Catalog.md` are the primary browser consumers for placement, open flows, click-to-context, and user-visible commands
- `assistant-chat-design.md`, `Prompt_Pipeline.md`, `Permissions_System.md`, `storage-plan.md`, `Runtime_Artifacts_Panel.md`, `newtools.md`, and `Wiring_Matrix.md` are reconciliation consumers for chat capture, prompt assembly, permissions, persistence, evidence, live testing/tooling, and command wiring
- `signal_confidence` values used by browser and related recovery evidence are locked to `authoritative`, `structured`, `heuristic`, and `local_only`

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/UI_Command_Catalog.md

`newfeatures.md` remains historical/origin material only for this topic. Normative browser behavior now lives in the promoted Section 15 owner and the reconciled subsystem SSOT docs above.

Browser cleanup rule: `Plans/newfeatures.md §15.18`, stale-reference cues, `/stale-canon`, `/WebView2/WebKitGTK`, detached-first runtime matrices, older `trust-tier` browser permission matrices that predate the locked three-action `allow` / `ask` / `deny` permission model and deterministic precedence rules, `document_selection_context` browser capture wording, bottom-panel-primary host wording, and browser state fields that omit requested/effective capability disclosure are retired origin/stale-canon cues, not live browser owners or implementation alternatives.

Browser consumer map: Section 15 owns browser behavior, session classes, action families, permissions defaults, persistence hooks, recovery expectations, and non-goals; Final GUI, File Manager, and UI Command Catalog are the primary browser consumers for placement, preview/click-to-context, and user-visible commands; Wiring Matrix records open, focus, detach, DevTools, share, takeover, `/promote`, and recovery command routing; `newtools.md` stays a testing/tooling consumer for built-in browser verification rather than the product browser owner.

ContractRef: ContractName:Plans/newfeatures.md, ContractName:Plans/FileManager.md, ContractName:Plans/FinalGUISpec.md

### Slash-Command and Chat-Tools SSOT Map

For the chat/tools reconciliation packet, `Plans/00-plans-index.md` is an index and ownership map only; it is not the SSOT for slash-command schemas, tool permission rules, GUI `/presentation`, or persisted event payloads. Avoid schema duplication here: keep the runtime/event envelope in `Contracts_V0.md`, concrete child payload registration in `Plans/storage-plan.md`, and treat `Plans/feature-list.md` (`/feature-list.md`) plus slash-command summary docs as dependent `/docs` updates after the owning SSOT docs are corrected.

Reconciliation order is locked as follows: phase A resolves slash-command SSOT in `assistant-chat-design.md`, `UI_Command_Catalog.md`, and `Commands_System.md`; phase B resolves tool and permission contracts in `Tools.md` and `Permissions_System.md`; phase C resolves GUI behavior and `/presentation` in `FinalGUISpec.md`; phase D resolves persistence registration in `Plans/storage-plan.md`, with only minimal additive examples in `Contracts_V0.md` / `Contracts_V0` when truly necessary.

Stable ready-now scope includes the `/web` command family, normalized operation set, distinct activity labels, distinct tool keys, permission-key expansion, citation/provenance precedence, bounded operation defaults, and additive web child payload recommendations. Blocked/provider-runtime scope remains provider taxonomy, account-selection or routing algorithm internals, provider settings rows/layout, and global versus per-operation provider ordering UX.

Highest drift-risk pairs stay visible in this index: `Tools.md` versus `assistant-chat-design.md` / `FinalGUISpec.md`; `Permissions_System.md` versus explicit PM Ask `/Plan` semantics; slash-command docs across `assistant-chat-design.md`, `Commands_System.md`, and `UI_Command_Catalog.md`; chat question `/todo` behavior versus storage `/event` docs; and assistant `/chat` display needs versus the shared runtime owner boundary.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md

### Artifact, HITL, and Tool Contract Ownership Map

Artifact, HITL, and tool approval canon uses an owner split rather than a three-way SSOT. `Plans/Runtime_Artifacts_Panel.md` owns runtime artifact presentation and artifact-surface behavior; `Plans/storage-plan.md` owns durable artifact-projection key families and projector storage; `Plans/Contracts_V0.md` owns the shared event envelope, persisted approval events, and compatibility boundary for request-era identifiers; `Plans/Tools.md` owns tool policy flow, `tool.denied`, and headless ask/deny/HITL mapping; `Plans/human-in-the-loop.md` owns HITL configuration and blocked-episode approval UX; and `Plans/Permissions_System.md` owns permission snapshot and approval-ladder semantics.

The `request_id <-> blocked_sequence` relation is compatibility and lineage routing: surviving `request_id` values resolve to the canonical blocked episode before a runtime mutation is allowed. New tool-approval or HITL surfaces use `blocked_sequence`, `approval_scope_key`, and ordered `allowed_action_ids[]`; they do not revive `allowed_actions` as a peer field family or let a generic session approval widen beyond its explicit scope key.

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md, ContractName:Plans/human-in-the-loop.md, ContractName:Plans/Permissions_System.md

### Terminal Ownership Map

The terminal subsystem uses the following ownership split:
- Owner / canonical behavior: `Plans/Section15_MVP_Promoted_Features_Spec.md`, `Plans/FinalGUISpec.md`, and `Plans/storage-plan.md` own terminal section/tab/pane/session identity, terminal placement and settings UI, terminal persistence, and platform capability disclosure.
- Primary terminal consumers: `Plans/assistant-chat-design.md` and `Plans/FileManager.md` consume terminal ownership for command cards, Open in Terminal reveal, editor/file workflows, and terminal/browser tabs without becoming the terminal SSOT.
- Command, routing, and acceptance: `Plans/UI_Command_Catalog.md`, `Plans/Contracts_V0.md`, and `Plans/Wiring_Matrix.md` own terminal command IDs, canonical event/action contracts, and cross-surface wiring.
- Adjacent policy / runtime / terminology: `Plans/Tools.md`, `Plans/Run_Modes.md`, `Plans/Multi-Account.md`, `Plans/Permissions_System.md`, and `Plans/Glossary.md` remain required companions for shell execution policy, provider/account health signals, permission disclosure, and terminal vocabulary.

Terminal anti-drift review starts with the owner specs (`Section15_MVP_Promoted_Features_Spec.md`, `FinalGUISpec.md`, `storage-plan.md`), terminal consumers (`assistant-chat-design.md`, `FileManager.md`), and command, contract, and wiring docs (`UI_Command_Catalog.md`, `Contracts_V0.md`, `Wiring_Matrix.md`). Reconcile those owner and consumer docs before treating older terminal phrasing as canonical.

Terminal packets that omit `Plans/UI_Command_Catalog.md`, `Plans/Contracts_V0.md`, or `Plans/Wiring_Matrix.md` are non-buildable because route, command, and acceptance wiring canon would be absent.

ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md

### File Manager / Editor Reconciliation Ownership Map

The file manager and editor seam is now bounded reconciliation, not additional architecture discovery. Owner-doc posture is now-locked as follows:
- `Crosswalk.md` owns the boundary map for primitive ownership and cross-doc routing.
- `GitHub_Integration.md §C` owns SSH remote target ownership, remote-mode project context, and the one-bounded-auto-retry reconnect behavior.
- `LSPSupport.md` owns the LSP support catalog, server-selection, `/conflict/runtime` rules, and LSP-specific fallback behavior.
- `FileManager.md` owns `OpenFile`, shared-buffer `/editor/file-surface` behavior, file-manager-local search `/filter`, and compact repo/worktree context in the file surface.
- `Section15_MVP_Promoted_Features_Spec.md` plus `storage-plan.md` own terminal/runtime identity, persistence tiers, requested `/effective` runtime state, and cross-surface linkage.
- `FinalGUISpec.md` owns shell realization, GUI placement, inspectors, banners, and user-facing wording that consumes owner docs without re-owning them.

The minimal reconciliation sequence starts with contradictions and stale references in canonical owner and /consumer docs before adding more owner text: normalize SSH reconnect wording to `GitHub_Integration.md §C` now-locked one-bounded-auto-retry behavior, remove stale browser or bottom-panel residue from `FinalGUISpec.md`, repair language-detection and LSP cross-references, and surface remote-mode consequences in `Crosswalk.md`.

File-manager/editor packetization is coherence-gated: `Plans/Wiring_Matrix.md` is required whenever reconciliation introduces `cmd.search.*`, `cmd.file.*`, `cmd.chat.add_file_reference`, or added `cmd.git.*` rows, otherwise command routing is non-coherent. `UI_Command_Catalog.md` and `GitHub_Integration.md` may receive additive deepening, but those additions must retire any implication that the existing smaller `cmd.git` or `cmd.git.*` command sets are complete; `FinalGUISpec.md`, `FileManager.md`, `LSPSupport.md`, `storage-plan.md`, and `assistant-chat-design.md` are replace/retire stale canon surfaces for this packet rather than simple append-only targets.

File-manager/editor packetization register: **MUST CHANGE** docs are `Plans/FinalGUISpec.md`, `Plans/FileManager.md`, `Plans/UI_Command_Catalog.md`, `Plans/LSPSupport.md`, `Plans/GitHub_Integration.md`, `Plans/storage-plan.md`, and `Plans/assistant-chat-design.md`; **MUST RECONCILE** is `Plans/Wiring_Matrix.md`; **MUST VERIFY** docs are `Plans/Section15_MVP_Promoted_Features_Spec.md`, `Plans/rewrite-tie-in-memo.md`, `Plans/Runtime_Artifacts_Panel.md`, `Plans/Prompt_Pipeline.md`, `Plans/Contracts_V0.md`, `Plans/Tools.md`, `Plans/Crosswalk.md`, `Plans/WorktreeGitImprovement.md`, `Plans/FileSafe.md`, and `Plans/newtools.md`. This register supersedes raw coverage-ledger notes; `Plans/sharding_config.json` remains shard configuration and artifact policy rather than the packet-intent owner.

Browser residue cleanup rides with shell-placement, file-action, and remote/recovery reconciliation rather than becoming a separate seventh packet. Stale cues such as `Browser tab (§7.20)`, `Bottom Panel Browser tab`, `browser panel/window`, `preview_mode = browser_panel`, and `max 5 attempts` are retired browser-cleanup markers; live browser/session verification stays in the ring of `Section15_MVP_Promoted_Features_Spec.md`, `rewrite-tie-in-memo.md`, `Runtime_Artifacts_Panel.md`, `Prompt_Pipeline.md`, and `newtools.md`. The retired cue list explicitly includes `FinalGUISpec.md` storage-table `1010-1015` keys `ssh_connections:v1` / `browser_state:v1`, promoted-features `1204-1217`, risk-table `1188-1190`, and `FileManager.md` `570` / `590` line cues so the stale browser names collapse into the new command/state model instead of surviving as peer canon.

Remote/session storage promotion is explicit: if reconciliation canonizes persisted/event-level `host_id`, `root_identity`, or remote freshness/health/write-availability fields beyond storage/UI prose, `Plans/Contracts_V0.md` is promoted from **MUST VERIFY** to **MUST RECONCILE** for that packet instead of being left as a loose verification-only reference. This guard covers `/event-level` identity, `/health/write-availability`, and the browser/session verification ring without treating packetization notes as owner docs.

GUI worktree visibility is part of the seam, not a cosmetic pass. `FinalGUISpec.md` owns visible cross-surface behavior; `FileManager.md` may show compact repo/worktree context in its header or `/strip` but must not own commit `/history/graph/worktree` management; `WorktreeGitImprovement.md` owns worktree lifecycle and `/recovery`; `assistant-chat-design.md` (assistant-chat-design) owns compact preview cards that route into the real owner surfaces.

When multiple roots or worktrees are relevant, File Manager preserves `repo_id` and `worktree_id` when handing off to Source Control, which remains compact, worktree-first, and Git-native. PM should show active worktree context at the `/workspace`, file-surface header, Source Control strip, editor status, or breadcrumb level when ambiguity, non-default roots, or `/conflicted` worktree state matters; it should not repeat a worktree symbol on every file row or `/tab` by default.

ContractRef: ContractName:Plans/Crosswalk.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/FileManager.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/WorktreeGitImprovement.md

### Debug canon reconciliation note (2026-03-23)

The Debug Mode packet uses the following ownership split:
- `Plans/assistant-chat-design.md` is the Assistant Debug Mode owner for mode-strip behavior, Investigation Context visibility, thread lifecycle, attach-to-chat payload handling, and slash-command expectations
- `Plans/Run_Modes.md`, `Plans/Permissions_System.md`, and `Plans/storage-plan.md` own runtime posture, Debug Automation Profile behavior, and persisted investigation identity/state
- `Plans/Section15_MVP_Promoted_Features_Spec.md` owns browser-target debug behavior and the visible browser evidence / automation contract, including browser-backed `automation_session` visibility, Debug-specific auto-ingestion, auth handoff / `attention_required`, session-class consistency, and takeover/`/promote` behavior
- `Plans/Runtime_Artifacts_Panel.md`, `Plans/Contracts_V0.md`, `Plans/Prompt_Pipeline.md`, and `Plans/Tools.md` own artifact grouping, event fields, prompt assembly, and shared debug-capable tool semantics
- `Plans/FinalGUISpec.md`, `Plans/UI_Command_Catalog.md`, `Plans/newtools.md`, `Plans/GitHub_Integration.md`, and `Plans/feature-list.md` are primary consumers for shell placement, command routing, tooling discovery, remote scope, and summary coverage
- `Commands_System.md`, `Glossary.md`, `FileManager.md`, `human-in-the-loop.md`, `Architecture_Invariants.md`, `orchestrator-subagent-integration.md`, `interview-subagent-integration.md`, `Wiring_Matrix.md`, `rewrite-tie-in-memo.md`, and `MiscPlan.md` are required reconciliation companions

Debug packetization must keep `Plans/Commands_System.md`, `Plans/Glossary.md`, and `Plans/Wiring_Matrix.md` in scope together; if it omits any of them, the shipped canon will still drift on slash-command semantics, terminology, and command-routing coverage.

Debug packetization must keep `Plans/Contracts_V0.md`, `Plans/Prompt_Pipeline.md`, and `Plans/GitHub_Integration.md` in scope together; if the packet only follows the earlier minimum checklist and omits any of them, canon will drift on persisted fields, prompt assembly, and remote Debug scope even if the primary UI/runtime docs are updated.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

### Shared Integration Runtime ownership map (2026-08-13)

`Plans/Shared_Integration_Runtime.md` is the sole product owner for the shared lifecycle primitives in `PROV-004`, `PROV-005`, `PROV-007`, `PROV-009`, `PROV-010`, `PROV-012`, `PROV-023`, `PROV-024`, `CTX-020`, `AGT-014`, `AGT-016`, `AGT-020`, `PRM-010`, `PRM-011`, `PRM-012`, `PRM-016`, `PRM-017`, `PRM-018`, `PRM-019`, `PRM-020`, and `PRM-022`.

Its scope is limited to shared installation resolution and post-consent lifecycle mechanics; conditional-rule and BSD execution; operational-awareness and lease coordination; shared DebugSession/EvalSession records; provider-request admission; environment supervision; durable command outbox, replay/snapshot/live buffering, and stream coalescing; host-local `RuntimeResourceGovernor`; truthful `ObservableWork`; and compact Server-first execution identity/projection.

Existing domain docs retain their semantics: BinaryLocator owns candidate discovery; CLI Bridged Providers and Release Supply Chain own explicit provider acquisition and provenance policy; Models/Multi-Account own route/account/auth; Prompt Pipeline owns prompt assembly; Assistant Chat owns visible thread/BSD controls; Goal Runtime, Run Modes, and Orchestrator own their policy; LSP/DAP/Eval/Tools/MCP/Browser owners retain protocol and tool behavior; Contracts owns shared envelopes; storage owns persistence/retention/migration; Permissions/FileSafe own authority and mutation gates; GUI/Commands/Wiring own presentation and dispatch; Usage owns accounting.

The deterministic BSD default and recommended value are `Auto`; explicit stored `Off` remains an explicit user choice. BSD is always read-only; mode changes frequency only and cannot grant tools or authority. Initial provider-CLI acquisition remains explicit, official-source, and exact-Host/Environment; non-provider Auto/On/Off provisioning cannot override that exception. Shared runtime binds authoritative topology inputs but does not own Project Vault content, Project Sync, move, or source-control semantics. `Plans/Project_Sync_and_Backbone.md` is the sole owner for Project/Vault/app-content sync, move, source relocation, update, and Sync bundles. `storage-plan.md` retains persistence only for `RuntimeResourceGovernor` and `ObservableWork` records rather than behavior ownership.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/runtime_integration_disposition.json, ContractName:Plans/BinaryLocator_Spec.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md

### Settings System ownership map (2026-08-31)

`Plans/Settings_System.md` SSYS-002/059–065 is the sole owner for the Settings surface, per-row declared levels and effective resolver, one-writer level records, fresh and No project defaults, All Settings search/facets/virtualization, atomic mutation/reset, detached exact-ID copy, manager home/reach/version grammar and Settings-to-owner routing. DR-084/085/089 keep the resolver, copy and account-readiness engines single.

The owner split is strict:

- `Plans/settings_inventory.json` and its schema own the reviewed ordinary-setting census and row metadata. 1010 is the pre-pass baseline, not a fixed final denominator; accepted additions and dispositions are counted after registration. The 38 manager keys are unchanged. Managers, actions, status, diagnostics, setup and unavailable-capability destinations are outside the row denominator.
- `Plans/FinalGUISpec.md` retains shared GUI/theme-token ownership and consumes Settings placement; its earlier Settings shell/global/inheritance clauses are superseded where SSYS-001..SSYS-023 adjudicate them.
- Storage, Permissions/FileSafe/Multi-Account, Shared Integration Runtime, Commands/Catalog/Wiring, provider, Server, Project Sync, Browser, SCM, Docker Manager, Onboarding, Doctor, and testing docs retain their named domain contracts. Settings renders policy, compact projections, exact availability, owner commands, receipts, and routes without implementing peer runtimes.
- K3 Tome Tabs and the PMConcept7 Settings illustration are geometry/concept lineage only, not production/runtime proof; later Server First Backbone, Egolite/Hermes/Origin/Browser/SCM, Full Thread Performance, Onboarding/Doctor Correction, and Settings Bakeoff decisions control content and behavior.
- Ordinary values use Default → Everywhere → the offered Computer or Device level → Project when present → existing owner/chat/run/tab levels, with Managed and protective combinations as SSYS-059 declares. No project omits Project and permits offered-level writes; it is not an ephemeral-only mode. Explicit stored values win over a fresh seed. The first frame reads the Settings-resolved look without a Basic Dark flash. q-035 is resolved by DL-281; no ledger source history is rewritten.

ContractRef: ContractName:Plans/Settings_System.md, ContractName:Plans/settings_inventory.json, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

### Packet-authoritative systems owner map (2026-08-31)

The five retained implementation packets extend canon through distinct owners rather than a generic integration runtime. The split is strict:

- `Plans/Project_System.md` owns Project registration, open/archive/remove/delete-data semantics and Project identity; `Plans/Named_Plan_System.md` owns named-plan identity and lifecycle. Planning Wizard consumes both but owns neither.
- `Plans/Server_System.md` owns Server catalog, identity, trust, pairing, endpoint, discovery, connection, client, and server lifecycle. `Plans/Remote_Access_System.md` owns route selection, migration, private/public exposure policy, and remote-link continuity without becoming Server identity authority.
- `Plans/Backup_Restore_System.md` owns Project and Full Server backup/restore, verification, quarantine, test restore, replacement/selective restore, recovery points, activation, rollback, and the five typed receipt families. It excludes binaries, caches, derived families (not backed up; rebuilt on restore), active processes, PTYs, live browser state, reconstructable tool binaries, and ordinary secret bytes by default; sealed segments and content-addressed payload packs are not excluded and copy in the background, incrementally (BRS-031, SP-337) (amended 2026-10-31, DL-270); portable secrets require a separate encrypted user-controlled recovery envelope.
- `Plans/Test_Capture_and_Motion_Evidence.md` owns explicit capture, redaction, retention/evidence boundaries, frame indexes, capture provenance, and TCME-007's scenario coverage, artifact identity, and motion evidence integrity. It cannot inspect, record, export, or restore protected `AuthBrowserSession` content and cannot promote browser-concept evidence into native Slint certification.
- `Plans/Source_Control_System.md` owns common Git/source-control repository, workspace, status, diff, history, fetch/sync/publish semantics. `Plans/Jujutsu_Integration.md` owns JJ-specific changes, bookmarks, operations, Git interchange, and workspaces. `Plans/Forge_Integrations.md` owns provider-neutral hosted-forge reviews, pipelines, webhooks, repositories, mirrors, and connections.
- `Plans/Cursor_Origin_Integration.md`, `Plans/GitLab_Integration.md`, `Plans/Azure_DevOps_Integration.md`, and `Plans/Bitbucket_Integration.md` are provider-specific consumers of the common forge/auth/install/connection contracts. They do not create `cmd.origin.*`, `cmd.gitlab.*`, `cmd.azure_devops.*`, or generic `cmd.bitbucket.*` primary namespaces. DL-273 retires the former Preview insertion and its inspector; the named document is retirement lineage only.
- `Plans/Section15_MVP_Promoted_Features_Spec.md` remains the PM-native Browser/Browser Program owner. Protected `AuthBrowserSession` is human-only, ephemeral, non-recordable, non-inspectable, non-exportable, and unavailable to agents and adapters.
- `Plans/Planning_Wizard.md` owns Product Onboarding's v2 bounded modal graphs and fourteen local actions (PWIZ-021; `ui.onboarding.choose_look` added by DL-153): uncreated Project draft, Settings-owned explicit copy preview, narrowly admitted read-only preflight/necessary source sign-in, exact Project-owner commit, then paid-provider and Free Models phases. Connect-existing and explicit Project Later consume their own owner-defined graphs without a fabricated Project. PJCT-007, SSYS-036, MACS-005, FGI-011, MS-122 and SP-252 retain the domain/physical-storage boundaries. PWIZ-023 separately owns the v3 `chat_teacher -> workspace -> planning_wizard` Tour, shared Try it/Show Me predicates, safe checkpoint and default restoration or explicit Keep. Final GUI and wiring consume these definitions rather than a second stage/field roster; `Plans/newtools.md` N2-151 owns Doctor registry/routing. Static schema, fixture and source coverage do not prove native handlers, protected authentication, durable adapters, runtime, motion or visual acceptance.

ContractRef: ContractName:Plans/Project_System.md, ContractName:Plans/Server_System.md, ContractName:Plans/Remote_Access_System.md, ContractName:Plans/Backup_Restore_System.md, ContractName:Plans/Test_Capture_and_Motion_Evidence.md, ContractName:Plans/Source_Control_System.md, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Forge_Integrations.md, ContractName:Plans/Cursor_Origin_Integration.md, ContractName:Plans/GitLab_Integration.md, ContractName:Plans/Azure_DevOps_Integration.md, ContractName:Plans/Bitbucket_Integration.md, ContractName:Plans/Named_Plan_System.md

### Remaining Runtime supersession register (PROC-008, 2026-08-14)

This table is an ownership router, not a peer product owner. Later accepted owner text below supersedes the conflicting live behavior while older text remains source-lineage only.

| Superseded or ambiguous source | Current sole owner/disposition |
|---|---|
| Project/Vault/app-content sync, move, source relocation, update, or Sync-bundle behavior attributed generically to “Project Sync/Backbone” | `Plans/Project_Sync_and_Backbone.md` PSB-001 through PSB-003. |
| Runtime resource quotas/governor behavior in `storage-plan.md` SP-228/SP-229 | Retired as behavior authority; `Plans/Shared_Integration_Runtime.md` SIR-006 is sole governor owner and Storage persists values only. |
| Settings inheritance-only, global-persistence, or no-import/export clauses | SSYS-002/059–065 and DR-084/085 own the accepted ladder, single writers and detached copy. q-035 is resolved in canon. Inventory `layering` determines offered levels; census is recomputed after accepted additions. Source-memory ledgers remain lineage only. |
| One broad onboarding flow | Product Onboarding: `Plans/Planning_Wizard.md`/Final GUI; Installation/Deployment: SIR-003 plus Release Supply Chain/domain installer; Server Claim/Bootstrap: SIR-013. Project-content movement remains the separate downstream PSB service; visible routing is SMPFS-146. |
| Doctor behavior spread across feature owners | `Plans/newtools.md` N2-151 owns the registry/router; domain owners retain probe truth and remediation. |
| Workspace cleanup attributed to Storage or Worktree | `Plans/MiscPlan.md` M-084 is sole cleanup manager; Storage persists and Worktree supplies lifecycle facts. |
| Legacy `auth_session` persistence, capture, recording, generic navigation, inspection, or agent/tool clauses | Retired; protected `AuthBrowserSession` is human-only and ephemeral under SMPFS-143/F3-512 and the protected-session schema discriminator. |
| PM Playwright runtime/facade/compatibility vocabulary | Rejected. PM uses BrowserRuntimeService, Browser Program, and Expert Browser Program; a user Project may run an independent generic external test process only. |
| BSD default Off compatibility prose | Superseded by SIR-010/RM-050: default and recommended value Auto; explicit stored Off remains Off. |
| `cmd.environment.reconnect` normalized to `cmd.remote.reconnect` | Reversed and retired. `cmd.environment.reconnect` is canonical; `cmd.remote.reconnect` is an exact-environment wrapper. |
| T3 as runtime/facade owner | Reference evidence only under CBP-029; BinaryLocator, provider owners, and SIR-003 retain their distinct authority. |
| SQLite as a Puppet Master persistence option | Rejected; seglog/redb/Tantivy remain canonical. Opaque provider-owned files remain outside PM authority. |

PROC-008 is closed only by the exact owner text and machine contracts cited above. This index does not turn source-lineage or retired PlanUnits into implementation evidence, WorkNodes, runtime artifacts, or governance seal proof.

| Plan | Primary scope | Notes / canonical intent |
|------|--------------|--------------------------|
| `rewrite-tie-in-memo.md` | Locked rewrite decisions | Canonical for rewrite constraints + deltas to apply elsewhere |
| `Contracts_V0.md` | Shared typed contract envelopes | Owns cross-owner route scope, immutable selection identity, provenance binding, and common request/result envelope semantics; domain owners retain effects and state. |
| `Crosswalk.md` | Cross-owner routing and precedence | Owns exact Forge/Backup/PM-connector owner precedence and consumer-route context without becoming a domain runtime owner. |
| `Section15_MVP_Promoted_Features_Spec.md` | Promoted Section 15 feature owner | Canonical owner for the promoted Section 15 shell, browser, project-switch, workspace-tab/window, thread-usage, catalog-lifecycle, terminal/dev-loop, and cross-feature defaults/identities/non-goals set. |
| `agent-rules-context.md` | Application/project rules pipeline | Canonical for rules sourcing + injection into every agent/provider run |
| `orchestrator-subagent-integration.md` | Main run loop policy: tiers, subagents, wiring validation | Registry-driven Persona set (canonical list §4: Phase, Task lang/domain/framework, Subtask, Iteration, Cross-phase including `explorer` and `requirements-quality-reviewer`). DRY:DATA:subagent_registry; task tool (Tools.md §3.6) validates against this list. Persona definitions, storage, schema, and injection: `Plans/Personas.md` (SSOT). Treat platform specifics as Provider concerns. |
| `interview-subagent-integration.md` | Interview phases + subagent use | `Plans/interview-subagent-integration.md` owns interview-phase subagent use. Phase assignments use the registry-driven Persona set; cross-phase (`ux-researcher`, `knowledge-synthesizer`, `explorer`, `requirements-quality-reviewer`, etc.). Mirrors orchestrator patterns at interview-phase boundaries. Persona injection per `Plans/Personas.md` §5.2. `context-manager` is source-lineage/import seed vocabulary, not a PM Persona catalog entry. |
| `assistant-chat-design.md` | Assistant/Chat UX and modes | Canonical for chat/thread/session navigation, PM-native Ask/Plan semantics, slash-command behavior, shared question flows, activity transparency, `/web`, `/skill`, and plan/TODO semantics. |
| `assistant-memory-subsystem.md` | Memory: reusable notes and authorized helper reads | Canonical SSOT for the shared Memory page, This project / Every project notes, private app-thread separation, owner writes/read-only helper access, local `assistant_memory.redb` and lexical/semantic indexes, internal fading/budgets and held archive-only upkeep. Separate from written rules and task notes. |
| `FinalGUISpec.md` | Shared GUI contract (Slint desktop, Leptos web) and theme contract | Canonical UI source for application shell/layout/view placement, shared theme palettes/tokens (one design-token source generating Slint theme globals and CSS custom properties), the Skia renderer extensions (F3-582), the Leptos web client (F3-583), provider-neutral Actions & Pipelines, Backup/Recovery and PM-connector projections, chat widgets/activity cards/plan tracker, Agent Config placement, browser/terminal surfaces, and Expert/ELI5 presentation. Domain owners retain runtime truth; `Settings_System.md` owns the Settings shell and routing. Also storage health and last-verified-backup display (F3-457, F3-528), the record inspector (F3-666) and chat load-older paging (F3-667). |
| `Settings_System.md` | Canonical Settings System | Sole owner for exact K3 Tome Tabs Settings geometry, project-bound ordinary-setting persistence, live inventory consumption from `Plans/settings_inventory.json`, search/facets/virtualization, atomic mutation/default restore, detached Project transfer, manager grammar, and provider/backup/connector owner projections. Retained domain owners keep runtime truth. |
| `Project_System.md` | Project identity and lifecycle | Owns Project registration, create/open/archive/remove/restore/delete-data boundaries, typed Project records, and Project-facing backup/history/restore-as-new consumption; it does not own source-control engines, Vault movement, or backup execution. |
| `Server_System.md` | Server identity, catalog, trust, pairing, endpoints, and lifecycle | Sole Server identity and trust owner, including backup-continuity and remote-endpoint provenance consumption; discovery never implies consent or trust. |
| `Remote_Access_System.md` | Remote route policy and continuity | Owns private/public route configuration, the PM-owned Go tsnet connector, durable connector authorization, availability, migration, testing, and exact-return continuity while Server System retains identity/trust. |
| `Backup_Restore_System.md` | Project and Full Server backup/recovery | Owns RecoverySet/Recovery Kit/key-slot custody, destination profiles, capture, scheduling/retention, verification/drills, browse/retrieve/export, quarantine, restore activation/rollback, recovery points, and typed receipts. |
| `Test_Capture_and_Motion_Evidence.md` | Explicit test capture and motion evidence | Owns capture sessions, redaction, provenance, actual delivered-frame cadence, frame indexes, review/defect-recapture, exact-artifact browser receipts, approval-gated cleanup, retention routing, and evidence-scope separation; protected AuthBrowserSession is excluded. |
| `Source_Control_System.md` | Common source-control operations | Owns provider-neutral repository/workspace/status/diff/history/fetch/sync/publish semantics, Git compatibility, distinct hosted-provider consumption, and backup/rebind/remote-validation handoffs. |
| `Jujutsu_Integration.md` | Jujutsu integration | Owns JJ change/bookmark/operation/Git-interchange/workspace semantics, complete JJ backup closure and safe restore handoff, and `cmd.jujutsu.*`; `cmd.jj.*` is compatibility-only. |
| `Forge_Integrations.md` | Provider-neutral hosted-forge operations | Owns distinct forge/provider bindings, reviews, threads, repositories, mirrors, connections, independent automation bindings, event-silent `cmd.forge.*` admissions, and separate Forgejo/Gitea identities. |
| `Cursor_Origin_Integration.md` | Retired source-control proposal | DL-273 retired proposal; nine stable retirement anchors, no operational authority. |
| `GitLab_Integration.md` | GitLab forge consumer | Provider-specific projection over common forge/auth/install contracts; no provider-specific primary command namespace. |
| `Azure_DevOps_Integration.md` | Azure DevOps forge consumer | Provider-specific projection over common forge/auth/install contracts; no provider-specific primary command namespace. |
| `Bitbucket_Integration.md` | Bitbucket forge consumer | Provider-specific projection over common forge/auth/install contracts; no generic provider-specific primary command namespace. |
| `Named_Plan_System.md` | Named Plan identity and lifecycle | Owns named-plan create/open/rename/archive/restore/priority semantics and durable bindings; Planning Wizard remains the guided authoring consumer. |
| `GitHub_Integration.md` | GitHub/Git IDE integration spec | Git panel (repo/branch/diff/operations), GitHub API (OAuth device-code, PRs, Actions), SSH remote dev servers, no-wizard project flows (Add Existing / New Local / New GitHub Repo). Cross-refs: Plans/GitHub_API_Auth_and_Flows.md, Plans/FileManager.md, and legacy/source-lineage examples in Plans/chain-wizard-flexibility.md. |
| `FileManager.md` | File Manager panel, IDE-style editor, @ mention, click-to-open | Canonical for file tree, editor, image/HTML preview, detached preview, `@` mention integration, terminal/browser tabs, and immutable Backup snapshot browse/download/extract/compare/export consumption without owning backup or restore execution. |
| `LSPSupport.md` | LSP client support for rewrite | **LSP is MVP** -- in scope for desktop release. Canonical for LSP diagnostics, navigation, chat/editor LSP behavior, server registry/root discovery, and the widened canonical `lsp` tool surface used by Assistant Chat and editor workflows. |
| `storage-plan.md` | seglog, redb, Tantivy, projectors, analytics scan | Canonical persistence and restore model for project identity, EventRecord boundaries, workspace/browser/terminal/dev state, plan/TODO/question/activity state, usage projections, analytics rollups, and consolidated Forge/Backup/tsnet durable-metadata and redaction boundaries. |
| `chain-wizard-flexibility.md` | Retired legacy Chain Wizard / Interview source-lineage | Compatibility/source-lineage only for historical intent, requirements, interview, GitHub, fork, PR, blocked-state, and route examples; current PRD intake and planning authority is owned by `PRD_Builder.md`, `Planning_Wizard.md`, `FinalGUISpec.md`, and downstream contract/runtime/PlanCompile/Executor owner docs. |
| `Document_Packaging_Policy.md` | Deterministic packaging for large Markdown/text artifacts | Canonical Document Set contract: sharded set + `00-index.md` + `manifest.json` + full audits with non-bypassable run failure on verification breach. |
| `Planning_Ledger_System.md` | Bootstrap planning ledger and finished-product Native Ledger Service | Canonical for the Bootstrap Ledger, Native Ledger Service import/export boundary, compact operating capsules, per-turn ledger protocol, design_atom lifecycle, exact source-lineage preservation, owner ambiguity handling, ledger-to-Plan compilation boundary, semantic closure registry row shape, audit scope manifests, repair impact matrices, and reopen policy. |
| `Plan_Document_System.md` | Standardized Plan docs and PlanUnit contract | Canonical for Plan doc layout, PlanUnit fields including `gui_related: true|false`, owner adjudication metadata, lossless Plan conversion proof, generated PlanUnit indexes, node-readiness metadata, deterministic semantic finding keys, and repair closure matrix validation. |
| `Plan_To_Node_Compilation.md` | PlanUnit index and node-readiness boundary | Canonical for future PlanUnit-to-NodeSeed-to-WorkNode compiler inputs and the current readiness-only boundary. It does not create WorkNodes, executable build tasks, or NodeSeed candidates until the compiler contract is complete and the `PNC-019` executable lifecycle certification harness has passed with recorded evidence. |
| `Bootstrap_Planning_Migration.md` | Bootstrap ledger migration and governance seal workflow | Canonical for AGENTS trigger use, Codex Goal-phase migration, less-than-4,000-character goal prompt posture, controlled Plan conversion batches, Spec Lock seal timing, and retired prompt-packet/tranche experiment exclusions. |
| `Goal_Runtime_System.md` | Native Goal Mode runtime/control-plane system | Canonical owner for the stable objective, durable host continuation, current Goal state, change authority, initiating chat model/persona boundary, evidence-gated completion and pause/stop behavior (GRS-048 through GRS-054). The old child-goal, role, template and certification flow is retired by DL-478. |
| `human-in-the-loop.md` | HITL semantics at tier boundaries | Canonical for pause-for-approval toggles + tier boundary meaning |
| `FileSafe.md` | Safe-edit guards + context compilation | Canonical blocked destructive-command behavior and restore-before-rerun integration; maps to central tool policy + patch pipeline. |
| `Prompt_Pipeline.md` | Prompt assembly pipeline + compaction contract | SSOT for prompt assembly stage ordering and compaction/rotation contracts (pairs with FileSafe Part B for compilation details). |
| `Multi-Account_Connection_Spec.md` | Account-connection and authentication-profile contracts | Canonical for provider-neutral `AuthenticationProfile`, `CredentialAttachment`, requested/effective connection state, account-connection lifecycle, and scoped consumer attachment. `Multi-Account.md` retains account selection, pressure, quota, and provider-account policy; this document owns the reusable connection/authentication contract rather than duplicating those policies. |
| `WorktreeGitImprovement.md` | Worktree/git correctness + GUI wiring | Canonical for stable project identity vs path rebinding and worktree-aware project-switch/restore behavior. |
| `Project_Sync_and_Backbone.md` | Project/Vault/app-content sync, move, source relocation, update, and Sync bundles | Sole semantic owner for exact-topology Project-content movement and recovery. Consumes Shared Runtime topology; does not own Git, transports, secrets, or storage engines. |
| `MiscPlan.md` | Cleanup + runner contract + artifact retention | Maps to patch pipeline + event artifacts retention |
| `newtools.md` | GUI testing/tools discovery + MCP tooling | Canonical for MCP settings/UI flow, cited search, testing-tool discovery, runtime-health-oriented MCP GUI behavior, and read-only Backup/PM-connector Doctor descriptor families. |
| `Tools.md` | Built-in tools, custom tools, permissions (allow/deny/ask) | Canonical for tool semantics, MCP integration, requested-vs-effective tool availability, normalized `question` / TODO tool contracts, expanded web operations, Site Reader structured browser runtime, `task`, widened `lsp`, and permission-adjacent tool behavior. |
| `OpenCode_Deep_Extraction.md` | OpenCode pattern extraction procedure + known-good baseline | Provenance doc for extracting upstream patterns and mapping them into Puppet Master SSOT docs. Covers 8 subsystems (run modes, agents, permissions, commands, formatters, skills, plugins, models) with file pointers, behavior summaries, SSOT mapping table (§8), and delta hooks (§9). |
| `Decision_Log.md` | Decisions made during plan updates | Records decisions not captured in `auto_decisions.jsonl`; timestamped and final. |
| `usage-feature.md` | Usage UX + dashboards | Canonical for app-wide Usage plus per-thread usage in chat, shared UsageRecord ownership, and cost_usage deep-link behavior. |
| `Runtime_Artifacts_Panel.md` | Artifacts panel (runtime artifacts) | Canonical for 19 artifact types, seglog `runtime_artifact.*`, redb `artifacts_index.v1:{project_id}:{artifact_id}`, cost_usage, Show in Ledger/Usage, browser recordings, and JSON schemas. Distinct from Project Plan Package (`Project_Output_Artifacts.md`). |
| `Project_Output_Artifacts.md` | Project Plan Package outputs | Canonical owner for user-project Project Plan Package artifacts under `.puppet-master/project/**`, including plan graph indexes/nodes, acceptance and requirements quality reports, requirements coverage outputs, quickstart derivation, and deterministic validation rules. Distinct from runtime artifacts, permission approval scope, and transfer packet recovery policy. |
| `newfeatures.md` | Feature ideas + patterns | Historical/origin source for promoted Section 15 ideas; normative behavior for promoted items now lives in the promoted Section 15 owner and reconciled subsystem SSOTs. |
| `Widget_System.md` | Cross-cutting widget catalog, grid layout, add-widget flow | Canonical for portable page widgets, grid-based resizing, layout persistence. Referenced by Dashboard, Usage, Orchestrator pages. Single widget catalog shared across all widget-composed surfaces. |
| `Run_Graph_View.md` | Node Graph Display (Airflow-style DAG view) | Canonical for the full-page graph visualization tab on the Orchestrator page. NOT a portable widget. Includes Slint implementation guide, data model contract, 5 layout presets, 8-section detail panel, HITL controls, performance targets (500 nodes). |
| `Orchestrator_Page.md` | Orchestrator single-page seven-tab structure | Canonical for tab layout (`Progress` / `Plan Compile` / `Seams` / `Node Graph` / `Evidence` / `History` / `Ledger`). `Progress` is the only widget-composed Orchestrator tab. `Node Graph` references `Run_Graph_View.md`; `Plan Compile` references design-only plans-to-code projection contracts. Terminal widgets, prose summaries, and data source documentation remain consumers of this shell. |
| `GUI_Rebuild_Requirements_Checklist.md` | Auditable summary checklist for 2026-02-23 GUI rebuild handoff requirements | `Plans/GUI_Rebuild_Requirements_Checklist.md` is the single verification table confirming coverage for widget system, Usage page, chat context enhancements, Dashboard widget grid migration, Orchestrator seven-tab structure with `Plan Compile`, and Node Graph image-backed spec. |
| `Executor_Protocol.md` | Deterministic overseer flow and lifecycle semantics | Canonical for Builder/Verifier/Overseer roles, next-ready selection, verifier-driven auto completion to `done`, and the versioned `execution_unit_context` contract in `Plans/execution_unit_context.schema.json`. |
| `Shared_Integration_Runtime.md` | Shared cross-domain runtime coordination | Sole canonical owner for the approved shared-runtime lifecycle primitives and post-integration auth-candidate normalization. It consumes Forgejo/Gitea, repository automation, Backup, protected auth, and PM-connector owners without re-owning domain semantics. |
| `UI_Wiring_Rules.md` | UI wiring rules + verification | Canonical for Rule 1 (UI dispatches only typed UICommands) and Rule 2 (every UI element maps to one UICommandID). Defines UI Command Dispatcher boundary and Wiring Matrix verification concept. |
| `Provider_Stream_Mapping_External_Reference_A2A.md` | Upstream external-framework + A2A bridge → V0 stream mapping | Canonical mapping of upstream native events and A2A bridge concepts to V0 normalized stream events. Diagnostic instrumentation categories, deterministic rules, and Overseer audit protocol instrumentation. Cross-refs: CLI_Bridged_Providers.md, Architecture_Invariants.md#INV-001, Glossary.md, Executor_Protocol.md. |
| `Provider_OpenCode.md` | OpenCode server-bridged provider integration | Optional provider; user installs OpenCode locally; Puppet Master connects via HTTP REST + SSE. See also CLI_Bridged_Providers.md (extended for HTTP transport). |
| `BinaryLocator_Spec.md` | Deterministic provider CLI discovery | Canonical algorithm for locating + validating external Provider CLIs (initially Cursor Agent + Claude Code) across OS using only official install footprints (override/PATH/common locations/launchers). |
| `Run_Modes.md` | Canonical run-mode definitions + CLI-bridged strategy selection | SSOT for Mode enum (ask/plan/regular/yolo), HTE vs DAE strategy selection, budget defaults, kill conditions, outcome taxonomy, and mode-specific context-management deltas. |
| `Personas.md` | Canonical Persona system definitions | SSOT for Persona vs Agent vs Subagent definitions, storage layout (`.puppet-master/personas/` + `~/.config/puppet-master/personas/` plus PM-owned built-ins), PERSONA.md schema (YAML frontmatter + body), validation rules, protected core IDs (`assistant`, `general-purpose`, `overseer`, `bash`, `teacher`, `collaborator`, `researcher`, `deep-researcher`, `explorer`), the explicit non-core `Document Writer` boundary, Agent Config > Personas management rules, prompt visibility, specialty curation, context-injection rules, and registry relationship. |
| `Permissions_System.md` | Canonical permission system definitions | SSOT for permission actions (`allow`/`ask`/`deny`), multi-layer precedence (mode > session > Persona > project > global > defaults), PM-native Ask/Plan mode semantics, granular rules (wildcard syntax, last-match-wins), special guards (`doom_loop`, `external_directory`), question/TODO/web tool defaults, `.env` deny rules, resolution algorithm, TOML persistence, permission profiles, and GUI requirements (Settings > Permissions). |
| `Commands_System.md` | Canonical User Commands system | SSOT for User Commands (user-authored command presets): definitions (User Command vs UICommand distinction), storage layout (`.puppet-master/commands/` + `~/.config/puppet-master/commands/`), command schema (YAML frontmatter + Markdown template body), template syntax (`$ARGUMENTS`, `$N`, `@path`, `` !`cmd` ``), execution semantics (subtask and Persona/mode controls; MD2 retires command-saved model overrides as inert compatibility reads; model/depth comes from the common defaults list or explicit run picker), reserved built-in slash-command collision rules, permissions integration, GUI requirements (Settings > Rules & Commands > Commands), and dry-run preview. |
| `Skills_System.md` | Canonical skills system | SSOT for skill discovery/storage roots, SKILL.md schema (frontmatter + body), validation rules, permission integration, Persona skill refs (`default_skill_refs`), runtime surface (via `skill` tool), and GUI requirements under Agent Config > Skills. |
| `Plugins_System.md` | Canonical plugin system | SSOT for plugin discovery (internal/project/global/config paths), load order (deterministic), plugin context, 10 hook events with typed I/O and return enums, compaction hook (InjectContext/ReplacePrompt), custom tool registration with collision policy, structured plugin logging, GUI requirements (Settings > Plugins), and OpenCode baseline/deltas. |
| `Formatters_System.md` | Canonical formatter system | SSOT for formatter lifecycle (HTE-only, triggered on File.Edited), built-in formatter table (21 formatters), per-formatter config (disabled/command/environment/extensions, `$FILE` placeholder), evidence tracking via `format.applied` events, GUI requirements (Settings > Formatters), and OpenCode baseline/deltas. |
| `Models_System.md` | Canonical model system | SSOT for canonical model ID (`provider_id/model_id`), 6-level selection priority, model options (per-provider+model), MD2 retirement of per-Persona model/provider/preset/depth fields (`default_model`/`default_variant` and companions remain inert compatibility reads; use the common defaults list or explicit run picker), variants (built-in default/fast/powerful + custom + disabling + cycling), canonical media model alias table (§6.8: Nano Banana, Nano Banana Pro, Veo fast, TTS flash, TTS pro), GUI requirements (Settings > Models, Chat model picker, variant picker), and OpenCode baseline/deltas. |
| `Media_Generation_and_Capabilities.md` | Media generation and capability system SSOT | Canonical for `capabilities.get` (internal tool returning all media + provider-tool capabilities with enabled/disabled + disabled_reason + setup hints), `media.generate` (uniform media generation interface with per-request `model_override`, artifact-path output, route-specific provider/model generated-media capabilities, artifact-path output, and stable error codes), natural-language slot extraction grammar, capability picker dropdown UI/UX, OpenAI/Codex subscription and API-key image routes, MiniMax Image-01, Gemini Direct where verified, provider-specific gated/unsupported rows, and media alias resolution. Cursor image-input proof and media aliases such as Nano Banana are not provider availability proof without route/catalog/artifact evidence. |
| `OpenCode_Coverage_Matrix.md` | OpenCode-to-SSOT coverage audit | Audit of all OpenCode-derived capabilities (extraction §7A–§7H) vs Puppet Master SSOT docs. Coverage matrix, DRY authority audit, GUI/config wiring audit, and mandatory fix list (anchors/subsections). |
| `Wiring_Matrix.md` | Wiring matrix template + examples | Canonical routing for UI command producer/consumer mappings and required runtime/browser/dev/catalog wiring coverage; example/template posture is subordinate to the canonical runtime wiring sections. |


### Instant Grep (sparse n-gram index) canon reconciliation note


The Instant Grep packet uses the following ownership split:
- `Tools.md` is the primary owner for grep tool semantics, index-accelerated query flow, covering algorithm, fallback behavior, and `tool.invoked` analytics fields
- `storage-plan.md` is the primary owner for regex index storage layout (§2.1), binary file formats, generation directory scheme, file watcher dual-consumer model (§2.4), and sensitive indexing guards
- `FinalGUISpec.md` is the primary owner for status bar Indexing indicator (§3.2), Indexing settings section (§7.4.2 Indexing settings subsection), and Search panel index-acceleration UX (Search side-panel owner)
- `GitHub_Integration.md` is the primary owner for remote project search index cache (§C.3), bare Git clone lifecycle, non-Git remote indexer binary, and cache settings
- `assistant-chat-design.md`, `UI_Command_Catalog.md`, `Glossary.md`, `Architecture_Invariants.md`, `BinaryLocator_Spec.md`, `usage-feature.md`, `Wiring_Matrix.md`, and `00-plans-index.md` are reconciliation consumers

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md

## Known cross-cutting duplication hotspots


The highest-risk duplication hotspots for this planning set are now:

- child-run canon versus provider-native subagent language
- Persona selection versus subagent registry language
- crew shared-state versus legacy memory-manager language
- dynamic context shrinking versus compaction and Subcompact language
- requested/effective runtime surface and effort language
- blocked/awaiting-parent versus older denial or recovery aliases
- Context Lens UI wording versus command and wiring ownership
- storage-profile numbers and retention windows repeated across SP-335..SP-345, RAS-016, UF-108 and BRS-031 (single owners in DR-082)

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Personas.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md

Rewrite-era guidance:
- owner docs define the canon.
- consumer docs should reference owner docs rather than re-describing the full model.
- packetization and reconciliation should prefer rewrite-outright where stale canon would remain misleading if left in place.

ContractRef: ContractName:Plans/Crosswalk.md, ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Progression_Gates.md
## Shard indexes

Agent-friendly shards for long plan docs. Regenerate with `python3 scripts/pm-shard-plans.py --generate` and verify with `python3 scripts/pm-shard-plans.py --check`; `Plans/_shards/**` and `Plans/.evidence/**` remain regen-only after canonical doc edits, with evidence outputs regenerated/validated as applicable; do not hand-edit them during packetization or any transfer work. Post-edit validation/checks remain required after actual packet doc edits, including packet validation / gates as appropriate. `Plans/Spec_Lock.json` is validated through its locked protocol with `python3 scripts/pm-plans-verify.py verify-spec-lock`, and `Plans/auto_decisions.jsonl` is deterministic-log managed; stale `packet-decision` references are source-lineage only, not live packet doc intents.

| Source doc | Shard index |
| --- | --- |
| `Scout_Competitive_Analysis.md` | [`Plans/_shards/scout_competitive_analysis/00-index.md`](Plans/_shards/scout_competitive_analysis/00-index.md) |
| `External_Research.md` | [`Plans/_shards/external_research/00-index.md`](Plans/_shards/external_research/00-index.md) |
| `Working_Notebook.md` | [`Plans/_shards/working_notebook/00-index.md`](Plans/_shards/working_notebook/00-index.md) |
| `orchestrator-subagent-integration.md` | [`Plans/_shards/orchestrator-subagent-integration/00-index.md`](Plans/_shards/orchestrator-subagent-integration/00-index.md) |
| `FinalGUISpec.md` | [`Plans/_shards/finalguispec/00-index.md`](Plans/_shards/finalguispec/00-index.md) |
| `interview-subagent-integration.md` | [`Plans/_shards/interview-subagent-integration/00-index.md`](Plans/_shards/interview-subagent-integration/00-index.md) |
| `newtools.md` | [`Plans/_shards/newtools/00-index.md`](Plans/_shards/newtools/00-index.md) |
| `rewrite-tie-in-memo.md` | [`Plans/_shards/rewrite-tie-in-memo/00-index.md`](Plans/_shards/rewrite-tie-in-memo/00-index.md) |
| `agent-rules-context.md` | [`Plans/_shards/agent-rules-context/00-index.md`](Plans/_shards/agent-rules-context/00-index.md) |
| `OpenCode_Deep_Extraction.md` | [`Plans/_shards/opencode_deep_extraction/00-index.md`](Plans/_shards/opencode_deep_extraction/00-index.md) |
| `LSPSupport.md` | [`Plans/_shards/lspsupport/00-index.md`](Plans/_shards/lspsupport/00-index.md) |
| `FileManager.md` | [`Plans/_shards/filemanager/00-index.md`](Plans/_shards/filemanager/00-index.md) |
| `FileSafe.md` | [`Plans/_shards/filesafe/00-index.md`](Plans/_shards/filesafe/00-index.md) |
| `Project_Output_Artifacts.md` | [`Plans/_shards/project_output_artifacts/00-index.md`](Plans/_shards/project_output_artifacts/00-index.md) |
| `chain-wizard-flexibility.md` | [`Plans/_shards/chain-wizard-flexibility/00-index.md`](Plans/_shards/chain-wizard-flexibility/00-index.md) |
| `assistant-chat-design.md` | [`Plans/_shards/assistant-chat-design/00-index.md`](Plans/_shards/assistant-chat-design/00-index.md) |
| `assistant-memory-subsystem.md` | [`Plans/_shards/assistant-memory-subsystem/00-index.md`](Plans/_shards/assistant-memory-subsystem/00-index.md) |
| `MiscPlan.md` | [`Plans/_shards/miscplan/00-index.md`](Plans/_shards/miscplan/00-index.md) |
| `newfeatures.md` | [`Plans/_shards/newfeatures/00-index.md`](Plans/_shards/newfeatures/00-index.md) |
| `WorktreeGitImprovement.md` | [`Plans/_shards/worktreegitimprovement/00-index.md`](Plans/_shards/worktreegitimprovement/00-index.md) |
| `Tools.md` | [`Plans/_shards/tools/00-index.md`](Plans/_shards/tools/00-index.md) |
| `GitHub_Integration.md` | [`Plans/_shards/github_integration/00-index.md`](Plans/_shards/github_integration/00-index.md) |
| `feature-list.md` | [`Plans/_shards/feature-list/00-index.md`](Plans/_shards/feature-list/00-index.md) |
| `usage-feature.md` | [`Plans/_shards/usage-feature/00-index.md`](Plans/_shards/usage-feature/00-index.md) |
| `Run_Graph_View.md` | [`Plans/_shards/run_graph_view/00-index.md`](Plans/_shards/run_graph_view/00-index.md) |
| `Orchestrator_Page.md` | [`Plans/_shards/orchestrator_page/00-index.md`](Plans/_shards/orchestrator_page/00-index.md) |
| `storage-plan.md` | [`Plans/_shards/storage-plan/00-index.md`](Plans/_shards/storage-plan/00-index.md) |
| `Runtime_Artifacts_Panel.md` | [`Plans/_shards/runtime_artifacts_panel/00-index.md`](Plans/_shards/runtime_artifacts_panel/00-index.md) |
| `Permissions_System.md` | [`Plans/_shards/permissions_system/00-index.md`](Plans/_shards/permissions_system/00-index.md) |
| `Contracts_V0.md` | [`Plans/_shards/contracts_v0/00-index.md`](Plans/_shards/contracts_v0/00-index.md) |
| `Crosswalk.md` | [`Plans/_shards/crosswalk/00-index.md`](Plans/_shards/crosswalk/00-index.md) |
| `Section15_MVP_Promoted_Features_Spec.md` | [`Plans/_shards/section15_mvp_promoted_features_spec/00-index.md`](Plans/_shards/section15_mvp_promoted_features_spec/00-index.md) |
| `MCP_Integration.md` | [`Plans/_shards/mcp_integration/00-index.md`](Plans/_shards/mcp_integration/00-index.md) |
| `CLI_Bridged_Providers.md` | [`Plans/_shards/cli_bridged_providers/00-index.md`](Plans/_shards/cli_bridged_providers/00-index.md) |
| `Models_System.md` | [`Plans/_shards/models_system/00-index.md`](Plans/_shards/models_system/00-index.md) |
| `Run_Modes.md` | [`Plans/_shards/run_modes/00-index.md`](Plans/_shards/run_modes/00-index.md) |
| `Goal_Runtime_System.md` | [`Plans/_shards/goal_runtime_system/00-index.md`](Plans/_shards/goal_runtime_system/00-index.md) |
| `PRD_Builder.md` | [`Plans/_shards/prd_builder/00-index.md`](Plans/_shards/prd_builder/00-index.md) |
| `Planning_Wizard.md` | [`Plans/_shards/planning_wizard/00-index.md`](Plans/_shards/planning_wizard/00-index.md) |
| `Commands_System.md` | [`Plans/_shards/commands_system/00-index.md`](Plans/_shards/commands_system/00-index.md) |
| `Executor_Protocol.md` | [`Plans/_shards/executor_protocol/00-index.md`](Plans/_shards/executor_protocol/00-index.md) |
| `UI_Command_Catalog.md` | [`Plans/_shards/ui_command_catalog/00-index.md`](Plans/_shards/ui_command_catalog/00-index.md) |
| `Skills_System.md` | [`Plans/_shards/skills_system/00-index.md`](Plans/_shards/skills_system/00-index.md) |
| `Multi-Account.md` | [`Plans/_shards/multi-account/00-index.md`](Plans/_shards/multi-account/00-index.md) |
| `Personas.md` | [`Plans/_shards/personas/00-index.md`](Plans/_shards/personas/00-index.md) |
| `Provider_OpenCode.md` | [`Plans/_shards/provider_opencode/00-index.md`](Plans/_shards/provider_opencode/00-index.md) |
| `human-in-the-loop.md` | [`Plans/_shards/human-in-the-loop/00-index.md`](Plans/_shards/human-in-the-loop/00-index.md) |
| `00-plans-index.md` | [`Plans/_shards/00-plans-index/00-index.md`](Plans/_shards/00-plans-index/00-index.md) |
| `Architecture_Invariants.md` | [`Plans/_shards/architecture_invariants/00-index.md`](Plans/_shards/architecture_invariants/00-index.md) |
| `BinaryLocator_Spec.md` | [`Plans/_shards/binarylocator_spec/00-index.md`](Plans/_shards/binarylocator_spec/00-index.md) |
| `Containers_Registry_and_Unraid.md` | [`Plans/_shards/containers_registry_and_unraid/00-index.md`](Plans/_shards/containers_registry_and_unraid/00-index.md) |
| `DRY_Rules.md` | [`Plans/_shards/dry_rules/00-index.md`](Plans/_shards/dry_rules/00-index.md) |
| `Decision_Log.md` | [`Plans/_shards/decision_log/00-index.md`](Plans/_shards/decision_log/00-index.md) |
| `Decision_Policy.md` | [`Plans/_shards/decision_policy/00-index.md`](Plans/_shards/decision_policy/00-index.md) |
| `Document_Packaging_Policy.md` | [`Plans/_shards/document_packaging_policy/00-index.md`](Plans/_shards/document_packaging_policy/00-index.md) |
| `Formatters_System.md` | [`Plans/_shards/formatters_system/00-index.md`](Plans/_shards/formatters_system/00-index.md) |
| `GitHub_API_Auth_and_Flows.md` | [`Plans/_shards/github_api_auth_and_flows/00-index.md`](Plans/_shards/github_api_auth_and_flows/00-index.md) |
| `Glossary.md` | [`Plans/_shards/glossary/00-index.md`](Plans/_shards/glossary/00-index.md) |
| `Media_Generation_and_Capabilities.md` | [`Plans/_shards/media_generation_and_capabilities/00-index.md`](Plans/_shards/media_generation_and_capabilities/00-index.md) |
| `OpenCode_Coverage_Matrix.md` | [`Plans/_shards/opencode_coverage_matrix/00-index.md`](Plans/_shards/opencode_coverage_matrix/00-index.md) |
| `Plugins_System.md` | [`Plans/_shards/plugins_system/00-index.md`](Plans/_shards/plugins_system/00-index.md) |
| `Progression_Gates.md` | [`Plans/_shards/progression_gates/00-index.md`](Plans/_shards/progression_gates/00-index.md) |
| `Provider_Stream_Mapping_External_Reference_A2A.md` | [`Plans/_shards/provider_stream_mapping_external_reference_a2a/00-index.md`](Plans/_shards/provider_stream_mapping_external_reference_a2a/00-index.md) |
| `UI_Wiring_Rules.md` | [`Plans/_shards/ui_wiring_rules/00-index.md`](Plans/_shards/ui_wiring_rules/00-index.md) |
| `Planning_Ledger_System.md` | [`Plans/_shards/planning_ledger_system/00-index.md`](Plans/_shards/planning_ledger_system/00-index.md) |
| `Plan_Document_System.md` | [`Plans/_shards/plan_document_system/00-index.md`](Plans/_shards/plan_document_system/00-index.md) |
| `Plan_To_Node_Compilation.md` | [`Plans/_shards/plan_to_node_compilation/00-index.md`](Plans/_shards/plan_to_node_compilation/00-index.md) |
| `Automated_Testing_System.md` | [`Plans/_shards/automated_testing_system/00-index.md`](Plans/_shards/automated_testing_system/00-index.md) |
| `Bootstrap_Planning_Migration.md` | [`Plans/_shards/bootstrap_planning_migration/00-index.md`](Plans/_shards/bootstrap_planning_migration/00-index.md) |
| `Prompt_Pipeline.md` | [`Plans/_shards/prompt_pipeline/00-index.md`](Plans/_shards/prompt_pipeline/00-index.md) |
| `Wiring_Matrix.md` | [`Plans/_shards/wiring_matrix/00-index.md`](Plans/_shards/wiring_matrix/00-index.md) |
| `GUI_Rebuild_Requirements_Checklist.md` | [`Plans/_shards/gui_rebuild_requirements_checklist/00-index.md`](Plans/_shards/gui_rebuild_requirements_checklist/00-index.md) |
| `Widget_System.md` | [`Plans/_shards/widget_system/00-index.md`](Plans/_shards/widget_system/00-index.md) |
| `prd_planning_runtime_contracts.json` | [`Plans/_shards/prd_planning_runtime_contracts/00-index.md`](Plans/_shards/prd_planning_runtime_contracts/00-index.md) |
| `prd_planning_runtime_contracts.schema.json` | [`Plans/_shards/prd_planning_runtime_contracts.schema/00-index.md`](Plans/_shards/prd_planning_runtime_contracts.schema/00-index.md) |
| `event_record.schema.json` | [`Plans/_shards/event_record.schema/00-index.md`](Plans/_shards/event_record.schema/00-index.md) |
| `storage_value_registry.schema.json` | [`Plans/_shards/storage_value_registry.schema/00-index.md`](Plans/_shards/storage_value_registry.schema/00-index.md) |
| `storage_value_registry.json` | [`Plans/_shards/storage_value_registry/00-index.md`](Plans/_shards/storage_value_registry/00-index.md) |
| `settings_inventory.schema.json` | [`Plans/_shards/settings_inventory.schema/00-index.md`](Plans/_shards/settings_inventory.schema/00-index.md) |
| `settings_inventory.json` | [`Plans/_shards/settings_inventory/00-index.md`](Plans/_shards/settings_inventory/00-index.md) |
| `non_executable_closure_evidence.schema.json` | [`Plans/_shards/non_executable_closure_evidence.schema/00-index.md`](Plans/_shards/non_executable_closure_evidence.schema/00-index.md) |
| `non_executable_closure_evidence.json` | [`Plans/_shards/non_executable_closure_evidence/00-index.md`](Plans/_shards/non_executable_closure_evidence/00-index.md) |
| `web_agent_policy_fixtures.json` | [`Plans/_shards/web_agent_policy_fixtures/00-index.md`](Plans/_shards/web_agent_policy_fixtures/00-index.md) |
| `web_capability_findings_coverage.json` | [`Plans/_shards/web_capability_findings_coverage/00-index.md`](Plans/_shards/web_capability_findings_coverage/00-index.md) |
| `web_capability_findings_coverage.schema.json` | [`Plans/_shards/web_capability_findings_coverage.schema/00-index.md`](Plans/_shards/web_capability_findings_coverage.schema/00-index.md) |
| `web_capability_source_packet_receipt.json` | [`Plans/_shards/web_capability_source_packet_receipt/00-index.md`](Plans/_shards/web_capability_source_packet_receipt/00-index.md) |
| `web_capability_source_packet_receipt.schema.json` | [`Plans/_shards/web_capability_source_packet_receipt.schema/00-index.md`](Plans/_shards/web_capability_source_packet_receipt.schema/00-index.md) |
| `web_intent_routing_fixtures.json` | [`Plans/_shards/web_intent_routing_fixtures/00-index.md`](Plans/_shards/web_intent_routing_fixtures/00-index.md) |
| `web_operation_card_fixtures.json` | [`Plans/_shards/web_operation_card_fixtures/00-index.md`](Plans/_shards/web_operation_card_fixtures/00-index.md) |
| `web_operation_contracts.schema.json` | [`Plans/_shards/web_operation_contracts.schema/00-index.md`](Plans/_shards/web_operation_contracts.schema/00-index.md) |
| `web_operation_job_fixtures.json` | [`Plans/_shards/web_operation_job_fixtures/00-index.md`](Plans/_shards/web_operation_job_fixtures/00-index.md) |
| `web_policy_negative_fixtures.json` | [`Plans/_shards/web_policy_negative_fixtures/00-index.md`](Plans/_shards/web_policy_negative_fixtures/00-index.md) |
| `web_policy_negative_fixtures.schema.json` | [`Plans/_shards/web_policy_negative_fixtures.schema/00-index.md`](Plans/_shards/web_policy_negative_fixtures.schema/00-index.md) |
| `web_provider_adapter_registry.seed.json` | [`Plans/_shards/web_provider_adapter_registry.seed/00-index.md`](Plans/_shards/web_provider_adapter_registry.seed/00-index.md) |
| `web_provider_projection_fixtures.json` | [`Plans/_shards/web_provider_projection_fixtures/00-index.md`](Plans/_shards/web_provider_projection_fixtures/00-index.md) |
| `web_research_run_fixtures.json` | [`Plans/_shards/web_research_run_fixtures/00-index.md`](Plans/_shards/web_research_run_fixtures/00-index.md) |
| `Release_Supply_Chain.md` | [`Plans/_shards/release_supply_chain/00-index.md`](Plans/_shards/release_supply_chain/00-index.md) |
| `storage_recovery_contracts.schema.json` | [`Plans/_shards/storage_recovery_contracts.schema/00-index.md`](Plans/_shards/storage_recovery_contracts.schema/00-index.md) |
| `Shared_Integration_Runtime.md` | [`Plans/_shards/shared_integration_runtime/00-index.md`](Plans/_shards/shared_integration_runtime/00-index.md) |
| `runtime_integration_disposition.json` | [`Plans/_shards/runtime_integration_disposition/00-index.md`](Plans/_shards/runtime_integration_disposition/00-index.md) |
## 2026-03-07 addendum — containers, registry, and Unraid

- Registered `Plans/Containers_Registry_and_Unraid.md` as the canonical SSOT for first-class DockerHub image publishing, contextual Docker management UI, managed Unraid template repositories, and `ca_profile.xml` behavior.

| Plan | Primary scope | Notes / canonical intent |
|------|--------------|--------------------------|
| `Containers_Registry_and_Unraid.md` | First-class DockerHub publishing, container runtime management, and Unraid template workflows | Canonical for DockerHub browser/PAT auth UX, requested vs effective auth capability, protected repo creation, contextual Docker Manager UI, managed template-repo defaults, `ca_profile.xml` scope/editability, and maintainer-asset handling. |

## Runtime Packet Index Coverage Consolidation Addendum (2026-03-09)


Update index descriptions so readers can find the owning docs for:
- scheduler semantics and queue analysis
- event/contracts and storage for attempts, safe points, and remediation lineage
- blocked-state UX and recovery actions
- provider/auth/permission mappings into runtime taxonomy
- glossary ownership for new runtime terms

Index descriptions for this packet MUST point readers to:
ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Glossary.md
- `Plans/Contracts_V0.md` for canonical events, enums, identities, and action fields
- `Plans/Executor_Protocol.md` for scheduler semantics, attempt lifecycle, and graph-lock behavior
- `Plans/storage-plan.md` for persistence and restart rules
- `Plans/Run_Graph_View.md`, `Plans/Orchestrator_Page.md`, and `Plans/FinalGUISpec.md` for rendering and interaction
- `Plans/assistant-chat-design.md` and `Plans/interview-subagent-integration.md` for active paused/degraded planning-state semantics; `Plans/chain-wizard-flexibility.md` preserves legacy examples only as compatibility/source-lineage input
- `Plans/Glossary.md` for canonical runtime terminology

## 2026-03-12 addendum — source control, GitHub Actions, and Docker Manager

- `Plans/GitHub_Integration.md` now owns two distinct operational surfaces: Git-first Source Control and the GitHub automation binding under Actions & Pipelines.
- `Plans/WorktreeGitImprovement.md` remains canonical for worktree correctness and runtime alignment, but Source Control is the primary user-facing worktree surface.
- `Plans/Containers_Registry_and_Unraid.md` is the canonical owner for Docker Manager, including Publish / Unraid and project-focused Kubernetes placement.
- `Plans/newtools.md` remains canonical for Docker/Actions doctor and result minima and must be read alongside the feature-owner docs.
- `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/Permissions_System.md`, and `Plans/usage-feature.md` are required anti-drift companions for this packet.

Restart-pass by-doc owner map:
- `Plans/FinalGUISpec.md` owns the activity-bar and side-panel vocabulary for Source Control, Actions & Pipelines, Docker Manager, cross-surface deep links, blocked-state presentation, and mirror/owner attention behavior.
- `Plans/GitHub_Integration.md` owns the Source Control versus GitHub Actions split, including GitHub Actions `Current Branch` / `Workflows` / `Settings`, secrets, variables, `/environments`, rerun/cancel/pin, and workflow authoring help. `Git (GitHub)` is retained only as a retired migration alias.
- `Plans/WorktreeGitImprovement.md` owns worktree-native Source Control details, including worktree inventory, compare/lineage/recovery, review mode, conflict assistant, and blocked-state handoff.
- `Plans/Containers_Registry_and_Unraid.md` owns Docker Manager operational subviews, `/auth/Unraid`, Publish / Unraid, Kubernetes placement, and the retirement of `Docker Manage` as a canonical surface name.
- `Plans/Orchestrator_Page.md` owns lane/run/package truth, Orchestrator receipts, run-blocking recovery pivots, and deep links into Source Control, Actions & Pipelines, Docker Manager, and Kubernetes owner surfaces.
- Highest `stale-canon` replacement risk for this source-control/GitHub Actions/Docker Manager sweep remains concentrated in `Plans/rewrite-tie-in-memo.md`, `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, and `Plans/Media_Generation_and_Capabilities.md`; reconcile those consumer docs against the feature owners above before treating older wording as authoritative.

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/newtools.md, ContractName:Plans/storage-plan.md


## Web Tools + Firecrawl + Missing-Spec Owner Alignment Note (2026-03-30)

The reconciled owner and consumer set for web tools, Firecrawl, questions, planning/TODO, permissions, runtime identity, and MCP now spans:
- `Plans/Tools.md`
- `Plans/assistant-chat-design.md`
- `Plans/FinalGUISpec.md`
- `Plans/Permissions_System.md`
- `Plans/storage-plan.md`
- `Plans/Commands_System.md`
- `Plans/UI_Command_Catalog.md`
- `Plans/Skills_System.md`
- `Plans/Contracts_V0.md`
- `Plans/Run_Modes.md`
- `Plans/Section15_MVP_Promoted_Features_Spec.md`
- `Plans/MCP_Integration.md`
- `Plans/LSPSupport.md`
- `Plans/CLI_Bridged_Providers.md`
- `Plans/Provider_OpenCode.md`
- `Plans/newfeatures.md`

ContractRef: ContractName:Plans/MCP_Integration.md, ContractName:Plans/Tools.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md

Consumer summaries in orchestration, interview, provider, account, and index surfaces defer to those repaired owner sections instead of keeping competing canon. Verify-only docs were checked during reconciliation and are intentionally out of packet scope because no edits were required.

Anchor-level regeneration for this packet must keep the live owner references discoverable and exact enough for repacketization:
- `Plans/assistant-chat-design.md#4.1`, `#8.6`, `#13.1`, `#13.2`, `#13.3`, and `#28.2`
- `Plans/storage-plan.md#4.1`, `#4.3`, and `#4.4`, plus the inline-visualizer persistence section after `#4.4`
- `Plans/Tools.md#3.6`, `#10.3`, `#10.7`, `## 11`, `## 12`, `## 13`, and the new non-Firecrawl provider-detail landing between `## 11` and `## 12`
- `Plans/Permissions_System.md#6`, `#10.4`, and the acceptance-criteria residue term `reject`
- `Plans/Commands_System.md#7` and `#2.4`
- `Plans/Skills_System.md#4` and `#6`
- `Plans/Section15_MVP_Promoted_Features_Spec.md#1.3A`
- `Plans/MCP_Integration.md` new owner sections after `## 4`
- the `Plans/FinalGUISpec.md` audit surface after `### 7.19 Agent Activity` and deeper replacements in `## 15`

The drift-risk heading labels remain exact for validation and regeneration: `### 4.1`, `### 8.1`, `### 8.6`, `### 4.3`, `### 4.4`, `### 3.6`, `### 10.3`, `### 10.7`, `## 11`, `## 12`, `## 13`, `## 6`, and `### 10.4`.

Obligation routing remains explicit:
- `Plans/Tools.md` owns `obl-013`, `obl-014`, `obl-053`, `obl-054`, `obl-066`, and `obl-067`.
- `Plans/Contracts_V0.md` owns `obl-044`, `obl-055`, and `obl-056`.
- `Plans/storage-plan.md` owns `obl-040`, `obl-059`, and `obl-060`.
- `Plans/assistant-chat-design.md` owns or mirrors `obl-036`, `obl-037`, `obl-042`, and `obl-048`.
- `Plans/FinalGUISpec.md` owns or mirrors `obl-035` and `obl-045`.
- `Plans/Commands_System.md` owns `obl-046`.
- `Plans/UI_Command_Catalog.md` owns `obl-047` and `obl-051`.
- `Plans/Permissions_System.md` owns `obl-062`.
- `Plans/LSPSupport.md` owns `obl-064`.

Ownership/index descriptions are drift-sensitive: when a packet changes command/skills/LSP/chat/tool responsibilities, this index text must be updated in the same reconciliation tranche so the owner map does not silently lag the repaired command, skills, LSP, chat, or tool contracts.

`Plans/newfeatures.md` is a summary rollup consumer for repaired web/question/MCP/LSP surfaces; the `/newfeatures.md` map carries the `/question/MCP/LSP` traceability cue and the file-end reconciliation note, while normative behavior remains in the owner docs above.

Slash-command cleanup is locked: `XV2` and `XV-FIX` are AUTHORITATIVE for the reserved-command family, `/clear` is LOCKED and REMOVED from the reserved set, and `assistant-chat-design.md` plus `Commands_System.md` own that locked-removed decision. Native PM structured reading uses `/detail-level` with `minimal`, `summary`, and `full`; it is not MCP-based.

Web-provider drift checks must preserve `/effective-state`, cache-persistence, under-specification, `Rerun in Terminal`, `/TODO/Plan/Deep`, `Plans/Provider_OpenCode.md`, and `Plans/CLI_Bridged_Providers.md` in the cross-doc map so provider, terminal, question/TODO, and command surfaces do not silently diverge from the repaired owner sections.

Firecrawl and missing-spec index drift guard: `Plans/Tools.md` remains the owner for Firecrawl/web tool behavior, no-silent-fallback contracts, and repaired web tools; `Plans/CLI_Bridged_Providers.md` is a Firecrawl provider consumer summary, not competing owner canon; `Plans/assistant-chat-design.md` mirrors web activity/provenance and chat/widget behavior without stale fallback wording; `Plans/Permissions_System.md`, `Plans/storage-plan.md`, and `Plans/Commands_System.md` carry permission, cache, and command consumers. Runtime identity references route through `Plans/Multi-Account.md`; any legacy account-doc mention is a retired shorthand, not a live owner. `plan-mode` `auto-deny`, `question`/`TODO`, `/TODO`, `/widget`, question/TODO contracts, and MCP availability must stay pointed at the repaired owner docs rather than summary-only index prose.

Firecrawl/missing-spec packet-conflict reset (2026-04-06): the section titled `RECONCILIATION / COVERAGE PASS — PACKET-CONFLICT RESET (2026-04-06)` supersedes the older three-bucket, 12-doc, 13-doc, 23-blocker, and coverage-consuming registers for this work-item scope. The scope is the full Firecrawl gap analysis plus missing-spec owner-alignment surface, not only the earlier Firecrawl owner-doc repair: web/provider canon, `/feature` and Settings/chat carry-through, commands and slash families, terminal/inline operation cards, planning/TODO and question contracts, visualizer/Mermaid, skills/Agent Config, subagent/task, LSP, MCP auth/effective-state, runtime identity payloads, permissions, and logging/audit. The reset consumes `54 active` obligations from `canonical_obligations.json` and `7` active coverage blockers into `MUST CHANGE` owner docs (`Plans/Tools.md`, `Plans/Contracts_V0.md`, `Plans/storage-plan.md`, `Plans/Section15_MVP_Promoted_Features_Spec.md`, `Plans/assistant-chat-design.md`, `Plans/FinalGUISpec.md`, `Plans/Commands_System.md`, `Plans/UI_Command_Catalog.md`, `Plans/Skills_System.md`, `Plans/Permissions_System.md`, `Plans/LSPSupport.md`, and `Plans/MCP_Integration.md`) plus `MUST RECONCILE` consumers (`Plans/Models_System.md` and `Plans/newtools.md`); `already_resolved` / `verify_only` obligations `obl-023` through `obl-032`, `obl-058`, `obl-060`, and `obl-067` may stay verify-only only when covered by stronger buckets plus `MUST VERIFY`. Recovery-plan targeting stays exact enough that `Plans/Skills_System.md` remains the `/skill` owner and `Plans/Section15_MVP_Promoted_Features_Spec.md` remains the WebAction/browser consumer. Packet operations must be re-packetized as `replace_section` where stale canon or `packet-appended` section families would survive, especially in `Plans/Tools.md`, `Plans/FinalGUISpec.md`, `Plans/Commands_System.md`, `Plans/newtools.md`, and `Plans/storage-plan.md`; weaker `append`, `insert_after`, or `verify_only` hints and weak obligation hints must not weaken owner-correction operations or active blocker repair for `obl-060`, `obl-067`, `obl-044`, `obl-055`, or `obl-056`. `research_packet.json`, packet-shape reports, verifier outputs, shards, and evidence exports are process artifacts to regenerate or revalidate after canonical docs change; they are not live packet doc intents.

Legacy Firecrawl/missing-spec coverage labels remain live only as reset traceability for owner/consumer routing, not as separate GitHub Integration canon or packet-shape artifacts: `FIDELITY-LF-007` maps to `MUST CHANGE` in `Plans/Permissions_System.md` and `Plans/Tools.md`; `FIDELITY-LF-008` maps to `MUST CHANGE` in `Plans/Permissions_System.md` plus `Plans/Tools.md` and `Plans/Run_Modes.md` carry-through; `FIDELITY-LF-009` maps to `MUST CHANGE` in `Plans/Tools.md` and `MUST RECONCILE` in `Plans/CLI_Bridged_Providers.md`, `Plans/Models_System.md`, and `Plans/newtools.md`; `FIDELITY-LF-011` maps to `MUST CHANGE` in `Plans/Tools.md`; `FIDELITY-LF-012` maps to `MUST CHANGE` in `Plans/Contracts_V0.md` and `Plans/Tools.md`; `FIDELITY-LF-015` maps to `MUST CHANGE` in `Plans/Tools.md` and `MUST RECONCILE` in `Plans/orchestrator-subagent-integration.md`; `FIDELITY-LF-017` maps to `MUST CHANGE` in `Plans/storage-plan.md` and `Plans/Contracts_V0.md` and `MUST RECONCILE` in `Plans/Multi-Account.md` and `Plans/Personas.md`. Older packet-count summaries `13`, `10 MUST CHANGE`, `3 MUST RECONCILE`, `12`, `9 MUST CHANGE`, `2 MUST VERIFY`, `1 MUST VERIFY-only packet extra`, and `11 / 11` are retired by the reset; earlier `canonical_obligations` / `canonical_obligations.json` summaries such as `32`, `doc-local`, `verify_only`, and `already_resolved` are retained only as audit vocabulary when covered by the stronger current buckets. Packet validation is `path-level` and anchor-exact through `GATE-014`, but a `/operation` defect is packet content/operation verification work, not evidence that `Plans/GitHub_Integration.md` or another missing impacted-doc path must be added.

Additional Firecrawl/lost-spec fidelity routing is traceability-only under the same reset: `FIDELITY-01` and `FIDELITY-02` map to `MUST CHANGE` in `Plans/Tools.md`; `FIDELITY-03` maps to `MUST CHANGE` in `Plans/Tools.md`; `FIDELITY-04` maps to `MUST CHANGE` in `Plans/storage-plan.md`; `FIDELITY-05` maps to `MUST CHANGE` in `Plans/MCP_Integration.md`; `FIDELITY-06` maps to `MUST CHANGE` in `Plans/LSPSupport.md`; `FIDELITY-07` maps to `MUST CHANGE` in `Plans/UI_Command_Catalog.md`; `FIDELITY-LF-003` maps to `MUST CHANGE` in `Plans/assistant-chat-design.md`; `FIDELITY-LF-004` maps to `MUST CHANGE` in `Plans/assistant-chat-design.md` and `Plans/FinalGUISpec.md`; `FIDELITY-LF-006` maps to `MUST CHANGE` in `Plans/assistant-chat-design.md`, `Plans/storage-plan.md`, and `Plans/FinalGUISpec.md`; `FIDELITY-LF-010` maps to `MUST CHANGE` in `Plans/Section15_MVP_Promoted_Features_Spec.md`; `FIDELITY-LF-013` maps to `MUST CHANGE` in `Plans/Commands_System.md` and `Plans/assistant-chat-design.md` and `MUST RECONCILE` in `Plans/UI_Command_Catalog.md`; `FIDELITY-LF-014` maps to `MUST CHANGE` in `Plans/Skills_System.md` and `Plans/Tools.md` and `MUST RECONCILE` in `Plans/FinalGUISpec.md`; `FIDELITY-LF-018` maps to `MUST CHANGE` in `Plans/FinalGUISpec.md` and `MUST RECONCILE` in `Plans/assistant-chat-design.md` and `Plans/storage-plan.md`; `FIDELITY-LF-019` maps to `MUST CHANGE` in `Plans/Run_Modes.md`. These mappings do not promote `Plans/GitHub_Integration.md` from adjacent consumer to owner for web, chat, storage, command, skill, MCP, LSP, browser, or run-mode recovery canon.

Index-only fidelity guard: `webmap` remains a minimal `url: string` input that returns `site map + source refs`, with the operation contract owned by `Plans/Tools.md` / command docs. Chat-thread docs are authoritative only from the chat-perspective for UX presentation, while GUI/runtime/system docs are authoritative from the system-perspective for contracts; when they disagree, system-perspective canon wins for contracts and chat-perspective canon wins for UX. The uppercase source term `PERSPECTIVE` is retired as audit vocabulary rather than a live UI label.

## A2A / OpenCode research packet map (2026-03-28)

The A2A / OpenCode research packet is an index and owner-map note only; live runtime, event, permission, usage, prompt, tool/provider, storage, and UI behavior remains in the owner docs below. Draft research-packet artifacts, verifier reports, and other pipeline files are process artifacts, not packet docs and not canonical evidence. For the next packet, the missing owner/consumer docs are `Plans/Executor_Protocol.md`, `Plans/Contracts_V0.md`, and `Plans/assistant-chat-design.md`; `Plans/Prompt_Pipeline.md` is resolved-only unless a fresh contradiction appears.

Broad A2A/OpenCode coverage considered `31` docs, with a final impacted-doc set of `27` and packet scope narrowed away from process artifacts. Clearly implicated owner docs (`16`) are `Run_Modes.md`, `Permissions_System.md`, `Tools.md`, `CLI_Bridged_Providers.md`, `Models_System.md`, `usage-feature.md`, `Contracts_V0.md`, `FileSafe.md`, `storage-plan.md`, `Prompt_Pipeline.md`, `orchestrator-subagent-integration.md`, `GitHub_API_Auth_and_Flows.md`, `LSPSupport.md`, `Executor_Protocol.md`, `Architecture_Invariants.md`, and `Plugins_System.md`. Cross-doc reconciliation seams (`5`) are `Crosswalk.md`, `interview-subagent-integration.md`, `OpenCode_Coverage_Matrix.md`, `WorktreeGitImprovement.md`, and `FinalGUISpec.md`. Verification-only drift watchers (`6`) are `Section15_MVP_Promoted_Features_Spec.md`, `Runtime_Artifacts_Panel.md`, `Wiring_Matrix.md`, `MiscPlan.md`, `assistant-chat-design.md`, and `Provider_Stream_Mapping_External_Reference_A2A.md`. Adjacent docs considered but not bucketed (`4`) are `Provider_OpenCode.md`, `GitHub_Integration.md`, `UI_Command_Catalog.md`, and `FileManager.md` because they are downstream consumers or already defer to the actual owner docs above unless a `MUST VERIFY` check fails.

Intermediate narrowing retained this owner/consumer taxonomy: runtime / orchestration owners are `Run_Modes.md` and `orchestrator-subagent-integration.md`; tool / provider / MCP owners are `Tools.md` and `CLI_Bridged_Providers.md`; mutation / durability owners are `FileSafe.md` and `storage-plan.md`; usage / event / protocol surfaces are `usage-feature.md`, `Contracts_V0.md`, `Executor_Protocol.md`, and `Runtime_Artifacts_Panel.md`; chat / auth / UI consumers are `assistant-chat-design.md`, `GitHub_API_Auth_and_Flows.md`, `FinalGUISpec.md`, and `WorktreeGitImprovement.md`; resolved packet-only blockers are `Prompt_Pipeline.md` and `Media_Generation_and_Capabilities.md`.

Confirmed remaining owner-doc changes (`10`) narrowed into confirmed remaining owner-doc gaps (`8`): `Plans/orchestrator-subagent-integration.md`, `Plans/CLI_Bridged_Providers.md`, `Plans/FileSafe.md`, `Plans/Prompt_Pipeline.md`, `Plans/usage-feature.md`, `Plans/storage-plan.md`, `Plans/Run_Modes.md`, and `Plans/Tools.md`. Consumer / mirror docs that still drift if left untouched (`2`) are `Plans/OpenCode_Coverage_Matrix.md` and `Plans/assistant-chat-design.md`. Verify-only watchers that should not stay as packet doc intents unless a fresh conflict is found (`3`) include `Plans/Contracts_V0.md`, `Plans/FinalGUISpec.md`, and `Plans/Models_System.md`. Current packet docs rechecked and demoted to verify-only (`2`) are `Plans/OpenCode_Coverage_Matrix.md` and `Plans/assistant-chat-design.md`. Additional verify-only drift watchers (`4`) are `Plans/Contracts_V0.md`, `Plans/Permissions_System.md`, `Plans/WorktreeGitImprovement.md`, and `Plans/FinalGUISpec.md`. Additional adjacent docs rechecked and kept out of the final impacted set are `Plans/Architecture_Invariants.md`, `Plans/Executor_Protocol.md`, `Plans/GitHub_API_Auth_and_Flows.md`, `Plans/Models_System.md`, and `Plans/Provider_Stream_Mapping_External_Reference_A2A.md` because the current capability / external-reference framing already matches the narrowed owner set unless the next owner edits expose a fresh contradiction.

An intermediate recheck found no remaining packet-time changes needed for `Plans/Models_System.md`, `Plans/GitHub_API_Auth_and_Flows.md`, `Plans/LSPSupport.md`, `Plans/Executor_Protocol.md`, `Plans/Plugins_System.md`, `Plans/Crosswalk.md`, `Plans/interview-subagent-integration.md`, `Plans/WorktreeGitImprovement.md`, `Plans/FinalGUISpec.md`, and `Plans/Media_Generation_and_Capabilities.md`; those docs stay visible for traceability without becoming stale packet write targets.

Packetization-ready cleanup is explicit: remove direct packet intents for `Plans/Permissions_System.md` and `Plans/Provider_Stream_Mapping_External_Reference_A2A.md`; demote `Plans/Contracts_V0.md` to verify-only unless a fresh schema conflict is found during packet rebuild; retarget packet anchors where current candidates are stale in `orchestrator-subagent-integration.md`, `CLI_Bridged_Providers.md`, `storage-plan.md`, and `assistant-chat-design.md`; keep verifier reports out of packet buckets while preserving auditability of the verify-only watcher set. Verify-only watchers missing from the comparison set include `Plans/FinalGUISpec.md` and `Plans/Models_System.md`.

Current packet over-coverage cleanup also drops `Plans/Run_Modes.md` unless a fresh contradiction appears, drops `Plans/storage-plan.md` unless the `Plans/FileSafe.md` owner rewrite exposes a real neighboring-owner contradiction, drops `Plans/Contracts_V0.md#Billing entity field contract` unless the `### 4.1 AuthState` rewrite exposes same-file drift, and drops `Plans/FileSafe.md#9. Implementation Checklist` unless the owner rewrite proves the checklist must echo the exact identifiers. Major drift risks remain owner-routing drift between `Run_Modes.md` and `Plans/Prompt_Pipeline.md`, storage-owned rewrite canon thinner than FileSafe-managed rewrite canon, stale FileSafe checklist residue, contradictory billing-entity semantics inside `Plans/Contracts_V0.md`, and packet anchor coverage that is path-complete but still misses exact stale sections.

The final narrowed remaining packet surface is the `4` owner-doc set `Plans/Run_Modes.md`, `Plans/FileSafe.md`, `Plans/storage-plan.md`, and `Plans/Contracts_V0.md`. Major drift risks are stale owner routing, stale checklist residue, under-specified storage-owned rewrite canon, contradictory billing/auth examples, stale `AuthState` example residue, and softened optimistic-concurrency identifiers in `FileSafe.md`. Packet-scope narrowing after blocked owner correction preserves the owner split: `auth-state` example cleanup and `omission/null-padding` canon stay with `Contracts_V0.md`, `billing-entity` and attribution tuple consumers stay with Usage and runtime contracts, and `mutable-rewrite` integrity plus git snapshot materialization stay with `FileSafe.md`. Run-scoped ledger repair IDs and active recovery targets stay transfer-state/process evidence only; they are not live index canon.

All active fidelity blockers consumed by this reconciliation result must land as explicit owner-doc fixes in `MUST CHANGE` or as dependent consumer `/mirror` alignment in `MUST RECONCILE`; none may remain implicit or `MUST VERIFY`-only. Validation artifacts such as verifier and packet-shape reports are process evidence for packet rebuilds, not packet doc intents or Project Plan Package outputs. For the Firecrawl/lost-spec packetization basis, `ledger_fidelity_report.txt` ending `<ledger_fidelity_blocked/>` and `fidelity_recovery_plan.txt` ending `<recovery_plan_ready/>` are run-scoped process-readiness markers; `ledger_fidelity_blocked` and `recovery_plan_ready` do not become `Plans/Permissions_System.md` permission states or UI labels.

AuthState fidelity closure: `LFA-001` is `CONFIRMED RESOLVED` by live `Contracts_V0.md#4.1` null-padding / omission semantics. `Plans/.pipeline/ledger_fidelity_report.txt` and `/.pipeline/ledger_fidelity_report.txt` are source-lineage paths only and do not become `Plans/Personas.md` persona schema canon.

Packet section coverage for this research result is anchor-exact, not path-only: `Plans/Run_Modes.md` evidence must reach the kill-condition tables and run outcome taxonomy, `Plans/CLI_Bridged_Providers.md` must reach `### HTTP/status to failure-class mapping`, `### Stream cancellation and replay safety`, and `### Normalized usage event minimum fields`, `Plans/FileSafe.md` must account for `### 15.12 Integration Checklist` lineage without substituting generic managed-mutation background, `Plans/storage-plan.md` must preserve `lock-path` wording in durability / multi-instance / startup sections as well as broader `storage-root` selection, and `Plans/Prompt_Pipeline.md` must reach `### 2.3 Post-filter integrity rules` instead of only compaction-adjacent context. `Plans/orchestrator-subagent-integration.md` and `Plans/usage-feature.md` stay in the packet as `MUST RECONCILE` alignment surfaces; they are not owner-gap add-ons or raw `/anchor` placeholders.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/00-plans-index.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### 0PI-001 - Plans Index Retired Source-Preserving Bridge

```yaml
plan_unit_id: 0PI-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 0PI-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 112 because 00-plans-index-S0001
  through S0027 are covered by 0PI-002 through 0PI-054 or explicit structural, retired, and migration-coverage dispositions.
  0PI-001 no longer carries source_preserving_planunit compile mode and must not own product coverage.
gui_related: false
gui_classification_reason: The live unit is retired migration-lineage compatibility only; GUI-related source coverage is carried
  by fine-grained Plans index PlanUnits and coverage_map proof.
split_recommended: false
depends_on:
- 0PI-002
- 0PI-003
- 0PI-004
- 0PI-005
- 0PI-006
- 0PI-007
- 0PI-008
- 0PI-009
- 0PI-010
- 0PI-011
- 0PI-012
- 0PI-013
- 0PI-014
- 0PI-015
- 0PI-016
- 0PI-017
- 0PI-018
- 0PI-019
- 0PI-020
- 0PI-021
- 0PI-022
- 0PI-023
- 0PI-024
- 0PI-025
- 0PI-026
- 0PI-027
- 0PI-028
- 0PI-029
- 0PI-030
- 0PI-031
- 0PI-032
- 0PI-033
- 0PI-034
- 0PI-035
- 0PI-036
- 0PI-037
- 0PI-038
- 0PI-039
- 0PI-040
- 0PI-041
- 0PI-042
- 0PI-043
- 0PI-044
- 0PI-045
- 0PI-046
- 0PI-047
- 0PI-048
- 0PI-049
- 0PI-050
- 0PI-051
- 0PI-052
- 0PI-053
- 0PI-054
unblocks: []
acceptance_criteria:
- 0PI-001 no longer uses node_compile_hint.mode source_preserving_planunit after Phase 2B batch 112.
- 00-plans-index-S0001 through S0027 coverage is owned by 0PI-002 through 0PI-054 or explicit structural, retired, and migration-coverage
  dispositions.
- 0PI-001 remains only to preserve migration lineage for the former source-preserving bridge.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0026
preserved_exact_tokens:
- 0PI-001
- Plans Index (authoritative map) Source-Preserving PlanUnit
- Plans Index Residual Source-Preserving Bridge
- source_preserving_planunit
- source_preserving_bridge_retired
- PlanUnits
- Migration Coverage
negative_constraints:
- 0PI-001 must not re-own 00-plans-index-S0001 through S0027 after Phase 2B batch 112.
- 0PI-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Retired bridge lineage must not be treated as implementation-ready product coverage.
- The retired bridge must not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes:
- 0PI-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former 0PI-001 residual source-preserving bridge is retired by Phase 2B batch 112.
owner_boundary_notes:
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Personas.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md'
- 'ContractRef: ContractName:Plans/Crosswalk.md, ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Progression_Gates.md'
```

### 0PI-002 - Index Authority And Compliance

```yaml
plan_unit_id: 0PI-002
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Plans index is the authoritative map and preserves the plans-index-authoritative-map alias, compliance with Plans/DRY_Rules.md and Plans/Contracts_V0.md, Puppet Master naming, no open questions, and deterministic defaults.
gui_related: false
gui_classification_reason: The unit records document authority and compliance metadata, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: index_authority_and_compliance
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: index_authority_and_compliance
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0001'
preserved_exact_tokens:
- 'Plans Index (authoritative map)'
- 'plans-index-authoritative-map'
- 'Plans/DRY_Rules.md'
- 'Plans/Contracts_V0.md'
- 'Puppet Master'
- 'Plans/Decision_Policy.md'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-003 - Change Summary And Index Role

```yaml
plan_unit_id: 0PI-003
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The change summary preserves dated registration entries including assistant-memory-subsystem, GitHub_Integration, PM Bootstrap Planning Ledger, Plan Document System, Plan-to-node compilation boundary, bootstrap migration owner docs, and ledger pldg-20260610-001-ledger-plan-system; the index is navigation and canonicalization aid only and does not override detail in any plan.
gui_related: false
gui_classification_reason: The unit records index metadata, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: change_summary_and_index_role
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: change_summary_and_index_role
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0002'
preserved_exact_tokens:
- '2026-02-26'
- 'Plans/assistant-memory-subsystem.md'
- '2026-02-25'
- 'Plans/GitHub_Integration.md'
- '2026-06-11'
- 'pldg-20260610-001-ledger-plan-system'
- 'navigation + canonicalization aid'
negative_constraints:
- 'It does not remove or override detail in any plan.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Document_Packaging_Policy.md, PolicyRule:Decision_Policy.md§2'
```

### 0PI-004 - Anti Drift Reading Order

```yaml
plan_unit_id: 0PI-004
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The anti-drift layer preserves the required owner-doc reading order, primary consumer docs, and reconciliation rules that owner docs precede consumer docs, consumer docs must not preserve stale tier-era or request-era canon as peer alternatives, and summary/checklist mirrors reconcile after owners and primary consumers.
gui_related: false
gui_classification_reason: The unit records reading-order governance, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: anti_drift_reading_order
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: anti_drift_reading_order
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0003'
preserved_exact_tokens:
- 'rewrite-tie-in-memo.md'
- 'Decision_Log.md'
- 'DRY_Rules.md'
- 'Crosswalk.md'
- 'Contracts_V0.md'
- 'storage-plan.md'
- 'Prompt_Pipeline.md'
- 'Executor_Protocol.md'
- 'Decision_Policy.md'
- 'Progression_Gates.md'
negative_constraints:
- 'consumer docs must not preserve stale tier-era or request-era canon as peer alternatives'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Owner docs are reconciled before consumer docs.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Decision_Policy.md, ContractName:Plans/Progression_Gates.md'
```

### 0PI-005 - Owner Map Guard And Initial Seams

```yaml
plan_unit_id: 0PI-005
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The owner-map guard records routing relationships only and does not re-own contract, storage, UI, chat, run-graph, HITL, executor, or usage behavior; initial seams route primary owners and adjacent consumers for contracts, crosswalk, storage, UI, Final GUI, file surfaces, usage, run graph, HITL, and mixed-era layering.
gui_related: true
gui_classification_reason: The unit maps GUI/UI owner seams and runtime consumers.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_map_guard_and_initial_seams
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: owner_map_guard_and_initial_seams
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0004'
preserved_exact_tokens:
- 'does not re-own'
- 'Contracts/Crosswalk to UI/run seam'
- 'Contracts/Final GUI seam'
- 'Storage/command/UI/contract seam'
- 'mixed-era'
negative_constraints:
- 'Mixed-era layering must not preserve older framing as peer canon.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Primary owner entries carry owning canon; adjacent docs consume or align.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-006 - Owner Map Routing And Stale Consumer Seams

```yaml
plan_unit_id: 0PI-006
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The owner-map routing section preserves priority/routing docs, source-order equivalence, stale-consumer, owner-gap, shell-adoption strata, /inconsistent, /precedence, and repeated-owner-set notes so reconciliation follows the same owner sets regardless of source ordering.
gui_related: true
gui_classification_reason: The unit includes GUI/run/UI routing and stale-consumer owner-map facts.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_map_routing_and_stale_consumer_seams
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: owner_map_routing_and_stale_consumer_seams
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0004'
preserved_exact_tokens:
- 'Priority 3'
- 'source orderings'
- 'stale-consumer'
- 'owner-gap'
- '/inconsistent'
- '/precedence'
- 'repeated source orderings'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Stale consumer and owner-gap labels are routing facts, not new product owners.'
owner_boundary_notes:
- 'Plans/00-plans-index.md records routing; named docs retain canon.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-007 - Owner Map Runtime File Storage Seams

```yaml
plan_unit_id: 0PI-007
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The owner-map runtime/file/storage seams preserve terminology and routing for safe-point, restore-point, rollback, contamination, source-lineage exclusions, runtime/storage/policy/UI terminology, GATE-010 limitation, and owner/consumer boundaries for runtime, file, storage, policy, executor, and contracts.
gui_related: true
gui_classification_reason: The unit includes runtime and UI owner-map seams affecting visible recovery and command surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_map_runtime_file_storage_seams
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: owner_map_runtime_file_storage_seams
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0004'
preserved_exact_tokens:
- 'safe-point'
- 'restore-point'
- 'rollback'
- 'contamination'
- 'source-lineage only'
- 'GATE-010'
- 'command-normalization'
negative_constraints:
- 'GATE-010 cannot express the routing and command-normalization checks now needed.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Index routing points to owner docs; it does not replace them.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-008 - Owner Map GUI Widget Usage Final Pass Seams

```yaml
plan_unit_id: 0PI-008
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The owner-map GUI/widget/usage/final-pass seams preserve GUI widget and usage routing, usage_event_ref shape, page_tab, cost_usage, runtime-recovery duplicate-canon cleanup, blocked_sequence ownership, and /HITL/chat/storage compatibility-only bucket handling.
gui_related: true
gui_classification_reason: The unit directly covers GUI/widget/usage routing and user-visible command destinations.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_map_gui_widget_usage_final_pass_seams
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: owner_map_gui_widget_usage_final_pass_seams
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0004'
preserved_exact_tokens:
- 'usage_event_ref'
- 'page_tab'
- 'cost_usage'
- 'runtime-recovery'
- 'blocked_sequence'
- '/HITL/chat/storage'
- 'coordination-canon'
negative_constraints:
- 'usage-feature.md consumers must not rely on timestamp heuristics or a shape that lacks authoritative storage/runtime linkage.'
- 'UI/HITL/chat/storage docs must not re-own the blocked episode.'
compatibility_only_notes:
- 'Legacy /HITL/chat/storage bucket shorthand is a compatibility label, not an owner.'
stale_retired_dispositions: []
owner_boundary_notes:
- 'Executor_Protocol and Contracts_V0 own blocked_sequence runtime scheduler/executor semantics.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-009 - Rewrite Agent Loop Architecture Baseline

```yaml
plan_unit_id: 0PI-009
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The rewrite tie-in records adaptation of OpenCode-style architecture into a deterministic agent-loop core with unified event model, seglog to redb and Tantivy projections, central tool registry and policy engine, and patch/apply/verify/rollback pipeline.
gui_related: false
gui_classification_reason: This split unit records backend architecture and storage/tooling behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
- "A reader following the agent-loop rewrite entry finds one provider event model and projections from seglog into redb and Tantivy."
- "Following the OpenCode adaptation reference in the plans index leaves the named Puppet Master owner document as the source of the product rule."
- "Following the rewrite tie-in from the plans index reaches the owner’s explicit patch, apply and verify steps and its rollback path."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rewrite_agent_loop_architecture_baseline
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: rewrite_agent_loop_architecture_baseline
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0005'
preserved_exact_tokens:
- 'OpenCode-style architecture'
- 'deterministic agent-loop core'
- 'event model'
- 'seglog'
- 'redb'
- 'Tantivy'
- 'tool registry + policy engine'
- 'patch/apply/verify/rollback'
negative_constraints: []
compatibility_only_notes:
- 'OpenCode-style architecture is adaptation baseline, not ownership transfer.'
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-010 - Rewrite UI Auth Account Carry Through

```yaml
plan_unit_id: 0PI-010
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The rewrite tie-in preserves the Rust UI rewrite (Rust + Slint native desktop on Slint's Skia renderer and a Leptos web GUI, DL-139), subscription-first auth, Gemini Direct as active direct API,
  Antigravity CLI as the active Google-owned CLI-runtime route, retired Gemini CLI split vocabulary as source-lineage
  only, key-exception lineage, and requested/effective auth, account identity, account/plan UI, quota, and usage labels
  carrying across storage, runtime, setup/health, media capabilities, and usage.
gui_related: true
gui_classification_reason: The unit covers the Rust UI rewrite (Rust + Slint desktop, Leptos web GUI per DL-139), account/plan UI, and visible auth/quota/usage labels.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rewrite_ui_auth_account_carry_through
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: rewrite_ui_auth_account_carry_through
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0005'
preserved_exact_tokens:
- 'Rust + Slint'
- 'subscription-first'
- 'Gemini Direct'
- 'gemini'
- 'Gemini CLI'
- 'gemini_cli'
- 'key-exception'
- 'requested/effective auth'
- 'account/plan UI'
negative_constraints:
- 'Do not treat Gemini CLI as an active provider entry.'
compatibility_only_notes:
- 'Gemini Direct and Gemini CLI split is retained only as source-lineage; current active split is Gemini Direct plus Antigravity CLI.'
stale_retired_dispositions:
- 'Gemini is modeled as two provider entries, not one stale-canon mixed-account provider.'
- 'Active Gemini CLI provider-entry support is retired by provider-update ledger pldg-20260624-001-provider-updates.'
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
- 'ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md'
```

### 0PI-011 - Provider Account Owner Split

```yaml
plan_unit_id: 0PI-011
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Provider/account reconciliation keeps Multi-Account and provider docs as requested/effective account, auth, quota, and provider-health owners; Section 15 owns the promoted shell; FinalGUISpec consumes shell placement and recovery UI; orchestrator, run modes, executor, and storage own runtime records; stale pre-promotion, /title-bar/recovery, and similar shell wording are lineage or mirror cleanup input.
gui_related: true
gui_classification_reason: The unit covers visible promoted shell, settings, title-bar, attention, recovery, and account UI consumers.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_account_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: provider_account_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0006'
preserved_exact_tokens:
- 'Multi-Account.md'
- 'Section15_MVP_Promoted_Features_Spec.md'
- 'FinalGUISpec.md'
- 'pre-promotion'
- '/title-bar/recovery'
- 'lineage or mirror cleanup input'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Stale pre-promotion page, /title-bar/recovery, and feature-list/newfeatures shell wording are not live owner alternatives.'
owner_boundary_notes:
- 'Provider/account/promoted-shell routing stays split by owner surface.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Orchestrator_Page.md'
```

### 0PI-012 - PM Planning And Node Readiness Owner Split

```yaml
plan_unit_id: 0PI-012
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The PM Bootstrap Planning map preserves owner split for Planning_Ledger_System, Plan_Document_System, Plan_To_Node_Compilation, and Bootstrap_Planning_Migration; it preserves literal gui_related: true|false and states that ordinary ledger writing, plan drafting, conversion, indexing, and node-readiness reporting do not update governance artifacts or create WorkNodes, executable build tasks, or NodeSeed candidates.
gui_related: false
gui_classification_reason: This unit is plan/governance metadata rather than GUI behavior, while preserving the literal gui_related token.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: pm_planning_and_node_readiness_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: pm_planning_and_node_readiness_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0008'
preserved_exact_tokens:
- 'Planning_Ledger_System.md'
- 'Plan_Document_System.md'
- 'Plan_To_Node_Compilation.md'
- 'Bootstrap_Planning_Migration.md'
- 'gui_related: true|false'
- 'Spec_Lock.json'
- 'WorkNodes'
- 'NodeSeed'
negative_constraints:
- 'It does not create WorkNodes, executable build tasks, or NodeSeed candidates until the compiler contract is complete and the PNC-019 executable lifecycle certification harness has passed with recorded evidence.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
```

### 0PI-013 - Instant Grep Live Canon Map

```yaml
plan_unit_id: 0PI-013
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Instant Grep note makes 00-plans-index.md the live canon-map and /index discoverability map for promoted Instant Grep canon, preserving owner boundaries for implementation-safe detail and clarification-gate routing to owner maps.
gui_related: true
gui_classification_reason: The unit covers user-visible /index discoverability and clarification flows.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: instant_grep_live_canon_map
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: instant_grep_live_canon_map
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0009'
preserved_exact_tokens:
- '/00-plans-index.md'
- '/index'
- 'Instant Grep'
- 'ArcSwap'
- 'dirty-layer'
- 'clarification gate'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Storage, runtime contracts, FinalGUISpec, and Usage analytics retain their owner boundaries.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-014 - Instant Grep Owner Split

```yaml
plan_unit_id: 0PI-014
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Instant Grep packet owner split preserves Tools ownership for grep semantics, storage ownership for regex-index layout and dirty-layer lifecycle, FinalGUISpec ownership for indexing settings/status/Search UX, GitHub ownership for remote cache behavior, and named reconciliation consumers.
gui_related: true
gui_classification_reason: The unit includes FinalGUISpec settings, status-bar, Search ownership, and remote-cache administration surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: instant_grep_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: instant_grep_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0009'
preserved_exact_tokens:
- 'Tools.md'
- 'storage-plan.md'
- 'FinalGUISpec.md'
- 'GitHub_Integration.md'
- 'sparse-n-gram'
- 'tool.invoked.index_used'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md'
```

### 0PI-015 - Browser Owner Split

```yaml
plan_unit_id: 0PI-015
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Browser owner split preserves Section 15 as browser behavior SSOT, rewrite-tie-in as browser-runtime baseline owner, FinalGUISpec/FileManager/UI_Command_Catalog as primary browser consumers, related reconciliation consumers, and signal_confidence values authoritative, structured, heuristic, and local_only.
gui_related: true
gui_classification_reason: The unit covers browser UI placement, preview/click-to-context, user-visible commands, DevTools, and evidence surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: browser_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: browser_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0010'
preserved_exact_tokens:
- 'Section15_MVP_Promoted_Features_Spec.md'
- 'rewrite-tie-in-memo.md'
- 'FinalGUISpec.md'
- 'FileManager.md'
- 'UI_Command_Catalog.md'
- 'signal_confidence'
- 'authoritative'
- 'structured'
- 'heuristic'
- 'local_only'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/UI_Command_Catalog.md'
```

### 0PI-016 - Browser Stale Cleanup And Consumer Map

```yaml
plan_unit_id: 0PI-016
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Browser cleanup preserves newfeatures.md as historical/origin material only, retires stale cues such as /stale-canon, /WebView2/WebKitGTK, older trust-tier browser permission matrices, bottom-panel/browser panel wording, and maps Section 15, Final GUI, File Manager, UI Command Catalog, Wiring Matrix, and newtools consumer responsibilities.
gui_related: true
gui_classification_reason: The unit covers visible browser/session behavior, command routing, placement, and stale GUI terminology cleanup.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: browser_stale_cleanup_and_consumer_map
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: browser_stale_cleanup_and_consumer_map
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0010'
preserved_exact_tokens:
- 'newfeatures.md'
- 'historical/origin material only'
- '/stale-canon'
- '/WebView2/WebKitGTK'
- 'trust-tier'
- 'bottom-panel'
- 'browser panel/window'
- 'preview_mode = browser_panel'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- 'Browser stale-reference cues are retired origin/stale-canon cues, not live browser owners or implementation alternatives.'
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/newfeatures.md, ContractName:Plans/FileManager.md, ContractName:Plans/FinalGUISpec.md'
```

### 0PI-017 - Slash Chat SSOT Boundary

```yaml
plan_unit_id: 0PI-017
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Slash-Command and Chat-Tools map preserves that 00-plans-index.md is index and ownership map only, not SSOT for slash-command schemas, tool permissions, GUI /presentation, or persisted event payloads; it locks phase A through D reconciliation order across chat, commands, tools, permissions, GUI behavior, and storage registration.
gui_related: true
gui_classification_reason: The unit covers chat tools, slash commands, GUI /presentation, and persisted payload routing.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: slash_chat_ssot_boundary
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: slash_chat_ssot_boundary
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0011'
preserved_exact_tokens:
- 'Slash-Command and Chat-Tools SSOT Map'
- 'not the SSOT'
- 'GUI `/presentation`'
- 'phase A'
- 'phase B'
- 'phase C'
- 'phase D'
negative_constraints:
- 'Avoid schema duplication here.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Runtime/event envelope stays in Contracts_V0 and concrete payload registration in storage-plan.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-018 - Slash Chat Scope And Drift Risks

```yaml
plan_unit_id: 0PI-018
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Slash/chat scope preserves ready-now /web command family, normalized operation set, distinct activity labels and tool keys, permission-key expansion, citation/provenance precedence, bounded operation defaults, additive web child payload recommendations, blocked provider-runtime scope, and highest drift-risk pairs.
gui_related: true
gui_classification_reason: The unit covers chat command UX, activity labels, permission behavior, and provider settings UX boundaries.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: slash_chat_scope_and_drift_risks
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: slash_chat_scope_and_drift_risks
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0011'
preserved_exact_tokens:
- '/web'
- 'permission-key expansion'
- 'citation/provenance precedence'
- 'bounded operation defaults'
- 'provider taxonomy'
- 'account-selection'
- 'provider settings rows/layout'
- 'global versus per-operation provider ordering UX'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Named owner docs resolve drift-risk pairs.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Commands_System.md, ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md'
```

### 0PI-019 - Artifact HITL Tool Owner Split

```yaml
plan_unit_id: 0PI-019
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Artifact, HITL, and tool approval canon preserves owner split across Runtime_Artifacts_Panel, storage-plan, Contracts_V0, Tools, human-in-the-loop, and Permissions_System for artifact presentation, durable projections, event envelope, tool policy, HITL approval UX, and permission snapshot semantics.
gui_related: true
gui_classification_reason: The unit includes runtime artifact presentation and approval UX surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: artifact_hitl_tool_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: artifact_hitl_tool_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0012'
preserved_exact_tokens:
- 'Runtime_Artifacts_Panel.md'
- 'storage-plan.md'
- 'Contracts_V0.md'
- 'Tools.md'
- 'human-in-the-loop.md'
- 'Permissions_System.md'
- 'approval UX'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'Artifact, HITL, and tool approval canon uses owner split rather than a three-way SSOT.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md, ContractName:Plans/human-in-the-loop.md, ContractName:Plans/Permissions_System.md'
```

### 0PI-020 - Approval Compatibility Boundary

```yaml
plan_unit_id: 0PI-020
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: |-
  The approval compatibility boundary preserves request_id to blocked_sequence as lineage routing, canonical blocked episode resolution before runtime mutation, approval_scope_key, ordered allowed_action_ids[], and the negative constraint that allowed_actions is not revived as a peer field family or generic approval widener.

  The blocked_sequence/node form remains the Orchestrator compatibility branch. PS-145/148 and CV-365 define a separate scope-aware ordinary chat tool-approval envelope with real thread/run/Computer/tool/target; no fake node or blocked sequence is introduced for application work. Human, mode and build_grant authority stay distinct, and the owner's current approval/decline route is reused.
gui_related: false
gui_classification_reason: The unit records compatibility and runtime mutation boundary semantics rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
- "A surviving `request_id` resolves to the canonical blocked episode before the runtime mutation is applied."
- "An approval for ordinary chat tool work is recorded in the scope-aware envelope with a real thread, run, Computer, tool and target, and introduces no fake node or blocked sequence."
- "Human, mode and build_grant authority stay distinct, and a generic session approval is not widened past its explicit scope key."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: approval_compatibility_boundary
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: approval_compatibility_boundary
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0012'
preserved_exact_tokens:
- 'request_id <-> blocked_sequence'
- 'approval_scope_key'
- 'allowed_action_ids[]'
- 'allowed_actions'
negative_constraints:
- 'Do not revive allowed_actions as a peer field family.'
- 'Do not let a generic session approval widen beyond its explicit scope key.'
compatibility_only_notes:
- 'Surviving request_id values resolve to canonical blocked episode before runtime mutation.'
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-021 - Terminal Ownership Map

```yaml
plan_unit_id: 0PI-021
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The terminal ownership map preserves Section 15, FinalGUISpec, and storage-plan as terminal owners; assistant-chat-design and FileManager as primary consumers; UI_Command_Catalog, Contracts_V0, and Wiring_Matrix for commands/contracts/wiring; adjacent policy/runtime/terminology companions; anti-drift review order; non-buildable omission rule; and ContractRefs.
gui_related: true
gui_classification_reason: The unit covers terminal placement, settings UI, session identity, command cards, file workflows, and terminal/browser tabs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: terminal_ownership_map
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: terminal_ownership_map
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0013'
preserved_exact_tokens:
- 'Terminal Ownership Map'
- 'Section15_MVP_Promoted_Features_Spec.md'
- 'FinalGUISpec.md'
- 'storage-plan.md'
- 'assistant-chat-design.md'
- 'FileManager.md'
- 'UI_Command_Catalog.md'
- 'Wiring_Matrix.md'
- 'non-buildable'
negative_constraints:
- 'Terminal packets that omit UI_Command_Catalog.md, Contracts_V0.md, or Wiring_Matrix.md are non-buildable.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/storage-plan.md'
```

### 0PI-022 - File Manager Editor Owner Posture

```yaml
plan_unit_id: 0PI-022
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The file manager/editor map preserves bounded reconciliation posture and owner boundaries for Crosswalk, GitHub_Integration SSH remote behavior, LSPSupport, FileManager file/editor behavior, Section15 plus storage terminal/runtime identity, and FinalGUISpec shell realization and banners.
gui_related: true
gui_classification_reason: The unit covers file manager/editor shell, inspectors, banners, remote mode, LSP, and terminal/runtime UI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_editor_owner_posture
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: file_manager_editor_owner_posture
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0014'
preserved_exact_tokens:
- 'Crosswalk.md'
- 'GitHub_Integration.md §C'
- 'LSPSupport.md'
- 'FileManager.md'
- 'Section15_MVP_Promoted_Features_Spec.md'
- 'storage-plan.md'
- 'FinalGUISpec.md'
- 'one-bounded-auto-retry'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-023 - File Manager Editor Packetization Gates

```yaml
plan_unit_id: 0PI-023
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The file manager/editor packetization gates preserve stale cleanup order, Wiring_Matrix requirement for introduced command rows, MUST CHANGE/MUST RECONCILE/MUST VERIFY register, browser residue cleanup, remote/session storage promotion guard, and Contracts_V0 promotion when event-level host or freshness fields are canonized.
gui_related: true
gui_classification_reason: The unit covers GUI/file command wiring, stale browser cleanup, and remote/session visibility gates.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: file_manager_editor_packetization_gates
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: file_manager_editor_packetization_gates
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0014'
preserved_exact_tokens:
- 'Wiring_Matrix.md'
- 'MUST CHANGE'
- 'MUST RECONCILE'
- 'MUST VERIFY'
- 'browser residue cleanup'
- 'host_id'
- 'root_identity'
- '/event-level'
- '/health/write-availability'
negative_constraints:
- 'Command routing is non-coherent without Wiring_Matrix when relevant commands are introduced.'
compatibility_only_notes: []
stale_retired_dispositions:
- 'Browser residue cleanup cues are retired markers, not peer canon.'
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-024 - GUI Worktree And Source Control Handoff

```yaml
plan_unit_id: 0PI-024
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  GUI worktree visibility is part of the seam: FinalGUISpec owns visible cross-surface behavior, FileManager may show compact repo/worktree context without owning commit history or worktree management, WorktreeGitImprovement owns worktree lifecycle/recovery, assistant-chat-design owns preview cards, and File Manager preserves repo_id and worktree_id when handing off to Source Control.
gui_related: true
gui_classification_reason: The unit covers visible worktree context, File Manager headers, Source Control handoff, editor status, and breadcrumbs.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_worktree_and_source_control_handoff
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: gui_worktree_and_source_control_handoff
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0014'
preserved_exact_tokens:
- 'GUI worktree visibility'
- 'repo_id'
- 'worktree_id'
- 'Source Control'
- '/workspace'
- '/strip'
- '/tab'
- '/conflicted'
negative_constraints:
- 'Do not repeat a worktree symbol on every file row or tab by default.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- 'WorktreeGitImprovement owns worktree lifecycle and recovery.'
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Crosswalk.md, ContractName:Plans/GitHub_Integration.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/FileManager.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/WorktreeGitImprovement.md'
```

### 0PI-025 - Debug Ownership And Packet Coupling

```yaml
plan_unit_id: 0PI-025
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Debug canon note preserves assistant-chat-design as Assistant Debug owner, Run_Modes/Permissions/storage as runtime posture owners, Section 15 as browser-target debug owner, Runtime_Artifacts/Contracts/Prompt/Tools as artifact/event/prompt/tool owners, primary consumers, reconciliation companions, and mandatory Commands/Glossary/Wiring plus Contracts/Prompt/GitHub packet coupling.
gui_related: true
gui_classification_reason: The unit covers Debug Mode UI, investigation context, thread lifecycle, visible browser evidence, automation, shell placement, command routing, and debug tooling discovery.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: debug_ownership_and_packet_coupling
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: debug_ownership_and_packet_coupling
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0015'
preserved_exact_tokens:
- 'Debug Mode'
- 'Investigation Context'
- 'automation_session'
- 'attention_required'
- 'Commands_System.md'
- 'Glossary.md'
- 'Wiring_Matrix.md'
- 'Contracts_V0.md'
- 'Prompt_Pipeline.md'
- 'GitHub_Integration.md'
negative_constraints:
- 'Packets omitting required coupled docs leave drift.'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md'
```

### 0PI-026 - Plan Map Table Core UX Owners

```yaml
plan_unit_id: 0PI-026
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Plan map table core UX owner rows preserve rewrite, promoted Section 15, agent rules, orchestrator subagents, interview subagents, assistant chat, assistant memory, FinalGUISpec, GitHub, FileManager, LSPSupport, and storage-plan scopes and canonical intent.
gui_related: true
gui_classification_reason: The table rows include GUI shell, chat UX, file manager, LSP editor behavior, Git panel, and storage-backed user-visible state.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: plan_map_table_core_ux_owners
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: plan_map_table_core_ux_owners
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0015'
preserved_exact_tokens:
- 'rewrite-tie-in-memo.md'
- 'Section15_MVP_Promoted_Features_Spec.md'
- 'agent-rules-context.md'
- 'orchestrator-subagent-integration.md'
- 'assistant-chat-design.md'
- 'FinalGUISpec.md'
- 'GitHub_Integration.md'
- 'FileManager.md'
- 'LSPSupport.md'
- 'storage-plan.md'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-027 - Plan Map Table Planning Runtime Artifacts

```yaml
plan_unit_id: 0PI-027
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Plan map table planning/runtime/artifact rows preserve chain wizard, document packaging, planning ledger, Plan Document System, Plan-to-node compilation, Bootstrap migration, HITL, FileSafe, Prompt Pipeline, WorktreeGitImprovement, MiscPlan, newtools, Tools, OpenCode Deep Extraction, Decision Log, usage, runtime artifacts, project output, and newfeatures scopes.
gui_related: true
gui_classification_reason: The table rows include usage dashboards, runtime artifacts panel, project output artifacts, testing tools, and HITL user-visible behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: plan_map_table_planning_runtime_artifacts
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: plan_map_table_planning_runtime_artifacts
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0015'
preserved_exact_tokens:
- 'chain-wizard-flexibility.md'
- 'Document_Packaging_Policy.md'
- 'Planning_Ledger_System.md'
- 'Plan_Document_System.md'
- 'Plan_To_Node_Compilation.md'
- 'Bootstrap_Planning_Migration.md'
- 'human-in-the-loop.md'
- 'FileSafe.md'
- 'Prompt_Pipeline.md'
- 'WorktreeGitImprovement.md'
- 'newtools.md'
- 'Tools.md'
- 'OpenCode_Deep_Extraction.md'
- 'usage-feature.md'
- 'Runtime_Artifacts_Panel.md'
- 'Project_Output_Artifacts.md'
- 'newfeatures.md'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-028 - Plan Map Table Widgets Config Media Wiring

```yaml
plan_unit_id: 0PI-028
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: |-
  The Plan map table widgets/config/media/wiring rows preserve Widget_System, Run_Graph_View, Orchestrator_Page, GUI checklist, Executor_Protocol, UI_Wiring_Rules, provider reference docs, BinaryLocator, Run_Modes, Personas, Permissions, Commands, Skills, Plugins, Formatters, Models, Media Generation, OpenCode Coverage Matrix, and Wiring Matrix scopes.

  Current Settings, app workflow and Projects routing is registered by 0PI-069. Widget layouts and Home layout remain distinct owner records, now with explicit app/Project variants; app Goal/Crew/Plan/schedule availability does not admit Project-only Wizard/PRD/Orchestrator engines or change widget hostability.
gui_related: true
gui_classification_reason: The table rows cover widgets, graph view, orchestrator tabs, GUI checklist, UI wiring, permissions/settings, commands, skills/plugins/formatters/models/media GUI, and wiring matrix.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: plan_map_table_widgets_config_media_wiring
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: plan_map_table_widgets_config_media_wiring
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0015'
preserved_exact_tokens:
- 'Widget_System.md'
- 'Run_Graph_View.md'
- 'Orchestrator_Page.md'
- 'GUI_Rebuild_Requirements_Checklist.md'
- 'Executor_Protocol.md'
- 'UI_Wiring_Rules.md'
- 'Provider_OpenCode.md'
- 'BinaryLocator_Spec.md'
- 'Run_Modes.md'
- 'Personas.md'
- 'Permissions_System.md'
- 'Commands_System.md'
- 'Skills_System.md'
- 'Plugins_System.md'
- 'Formatters_System.md'
- 'Models_System.md'
- 'Media_Generation_and_Capabilities.md'
- 'OpenCode_Coverage_Matrix.md'
- 'Wiring_Matrix.md'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-029 - Instant Grep Sparse N Gram Owner Split

```yaml
plan_unit_id: 0PI-029
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Instant Grep sparse n-gram owner split preserves Tools ownership for grep semantics and analytics, storage ownership for regex index layout and file watchers, FinalGUISpec ownership for status bar/settings/Search panel UX, GitHub ownership for remote project search index cache, and reconciliation consumers including assistant chat, UI command catalog, Glossary, Architecture Invariants, BinaryLocator, usage, Wiring Matrix, and this index.
gui_related: true
gui_classification_reason: The unit covers indexing status bar, settings, Search panel UX, and remote-cache settings.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- 'Covered source spans remain losslessly available for exact-text audit.'
- 'The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.'
- 'Plans/00-plans-index.md remains a navigation and canonicalization aid; named owner docs retain product canon.'
- 'No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.'
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: instant_grep_sparse_n_gram_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: instant_grep_sparse_n_gram_owner_split
  create_worknodes: false
source_lineage:
- 'Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0016'
preserved_exact_tokens:
- 'Instant Grep'
- 'sparse n-gram index'
- 'Tools.md'
- 'storage-plan.md'
- 'FinalGUISpec.md'
- 'GitHub_Integration.md'
- 'status bar Indexing indicator'
- 'Search panel index-acceleration UX'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/GitHub_Integration.md'
```


### 0PI-030 - Cross-Cutting Backend Duplication Hotspots

```yaml
plan_unit_id: 0PI-030
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Known cross-cutting duplication hotspots section preserves backend and runtime duplication risks for child-run
  canon versus provider-native subagent language, Persona selection versus subagent registry language, crew shared-state versus
  legacy memory-manager language, dynamic context shrinking versus compaction and Subcompact language, requested/effective
  runtime surface and effort language, and blocked/awaiting-parent versus older denial or recovery aliases.
gui_related: false
gui_classification_reason: The unit records backend/runtime owner-routing duplication risks rather than user-visible presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: cross_cutting_backend_duplication_hotspots
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: cross_cutting_backend_duplication_hotspots
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0017
preserved_exact_tokens:
- Known cross-cutting duplication hotspots
- child-run canon
- provider-native subagent language
- Persona selection
- subagent registry language
- crew shared-state
- legacy memory-manager language
- dynamic context shrinking
- Subcompact
- requested/effective runtime surface and effort language
- blocked/awaiting-parent
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Named owner docs carry the underlying canon; this index records the duplication hotspot map.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Personas.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md'
```

### 0PI-031 - Context Lens UI Hotspot

```yaml
plan_unit_id: 0PI-031
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Known cross-cutting duplication hotspots section preserves Context Lens UI wording versus command and
  wiring ownership as a GUI-related owner-routing risk that must be reconciled through command and wiring owners rather than
  duplicated index prose.
gui_related: true
gui_classification_reason: The unit explicitly covers Context Lens UI wording and command/wiring ownership for a user-visible
  surface.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: context_lens_ui_hotspot
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: context_lens_ui_hotspot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0017
preserved_exact_tokens:
- Context Lens UI wording
- command and wiring ownership
- Known cross-cutting duplication hotspots
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Command and wiring owner docs must carry implementation canon for this UI hotspot.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Personas.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md'
```

### 0PI-032 - Rewrite-Era Owner Guidance

```yaml
plan_unit_id: 0PI-032
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: Rewrite-era guidance preserves that owner docs define the canon, consumer docs should reference owner docs
  rather than re-describing the full model, and packetization and reconciliation should prefer rewrite-outright where stale
  canon would remain misleading if left in place.
gui_related: false
gui_classification_reason: The unit records governance and owner-doc routing guidance, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rewrite_era_owner_guidance
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: rewrite_era_owner_guidance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0017
preserved_exact_tokens:
- Rewrite-era guidance
- owner docs define the canon
- consumer docs should reference owner docs
- rewrite-outright
- stale canon
negative_constraints:
- Consumer docs must not re-describe a competing full model when owner docs carry the canon.
compatibility_only_notes: []
stale_retired_dispositions:
- Stale canon should be rewritten outright when leaving it in place would remain misleading.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Crosswalk.md, ContractName:Plans/rewrite-tie-in-memo.md, ContractName:Plans/Progression_Gates.md'
```

### 0PI-033 - Shard Governance Boundaries

```yaml
plan_unit_id: 0PI-033
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The shard index governance text preserves regeneration and check commands, declares Plans/_shards/** and Plans/.evidence/**
  regen-only after canonical doc edits, forbids hand-editing them during packetization or transfer work, keeps post-edit validation
  required, validates Plans/Spec_Lock.json through verify-spec-lock, manages Plans/auto_decisions.jsonl as a deterministic
  log, and treats stale packet-decision references as source-lineage only.
gui_related: false
gui_classification_reason: The unit covers generated governance artifact handling rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "After a canonical doc edit, `Plans/_shards/**` and `Plans/.evidence/**` are produced by regeneration, and post-edit validation is still run."
- "During packetization or transfer work a change made by hand under `Plans/_shards/**` or `Plans/.evidence/**` is not the way those trees are updated."
- "`Plans/Spec_Lock.json` is validated with `python3 scripts/pm-plans-verify.py verify-spec-lock`."
- "`Plans/auto_decisions.jsonl` is written as a deterministic log, so the same decisions in the same order give the same file contents."
- "A stale `packet-decision` reference is read as source lineage only, not as a live packet doc intent."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: shard_governance_boundaries
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: shard_governance_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0018
preserved_exact_tokens:
- Shard indexes
- python3 scripts/pm-shard-plans.py --generate
- python3 scripts/pm-shard-plans.py --check
- Plans/_shards/**
- Plans/.evidence/**
- do not hand-edit
- Plans/Spec_Lock.json
- python3 scripts/pm-plans-verify.py verify-spec-lock
- Plans/auto_decisions.jsonl
- packet-decision
- source-lineage only
negative_constraints:
- Plans/_shards/** and Plans/.evidence/** must not be hand-edited during packetization or transfer work.
compatibility_only_notes:
- Stale packet-decision references are source-lineage only, not live packet doc intents.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-034 - Shard Index Routing Table

```yaml
plan_unit_id: 0PI-034
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The shard index table preserves every Source doc to Plans/_shards/<doc-slug>/00-index.md mapping in the index, including
  orchestrator subagents, FinalGUISpec, bootstrap, prompt, wiring, GUI checklist, widget, and 00-plans-index.md shard entries.
gui_related: false
gui_classification_reason: The unit records document-to-shard routing metadata, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: shard_index_routing_table
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: shard_index_routing_table
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0018
preserved_exact_tokens:
- Source doc
- Shard index
- orchestrator-subagent-integration.md
- FinalGUISpec.md
- Planning_Ledger_System.md
- Plan_Document_System.md
- Plan_To_Node_Compilation.md
- Bootstrap_Planning_Migration.md
- Prompt_Pipeline.md
- Wiring_Matrix.md
- GUI_Rebuild_Requirements_Checklist.md
- Widget_System.md
- 00-plans-index.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The table is an index routing aid and does not replace the listed source docs.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-035 - Containers Registry Unraid Owner Scope

```yaml
plan_unit_id: 0PI-035
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The 2026-03-07 containers, registry, and Unraid addendum registers Plans/Containers_Registry_and_Unraid.md
  as the canonical SSOT for first-class DockerHub image publishing, container runtime management, managed Unraid template
  repositories, ca_profile.xml behavior, protected repo creation, managed template-repo defaults, ca_profile.xml scope/editability,
  and maintainer-asset handling.
gui_related: false
gui_classification_reason: The unit records container/registry owner scope and operational canon rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: containers_registry_unraid_owner_scope
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: containers_registry_unraid_owner_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0019
preserved_exact_tokens:
- 2026-03-07 addendum — containers, registry, and Unraid
- Plans/Containers_Registry_and_Unraid.md
- canonical SSOT
- first-class DockerHub image publishing
- managed Unraid template repositories
- ca_profile.xml
- protected repo creation
- managed template-repo defaults
- maintainer-asset handling
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Containers_Registry_and_Unraid.md owns the canonical container, registry, and Unraid behavior.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-036 - Docker Manager Auth UX Routing

```yaml
plan_unit_id: 0PI-036
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The containers, registry, and Unraid addendum preserves contextual Docker management UI and Docker Manager
  UI routing, including DockerHub browser/PAT auth UX, requested vs effective auth capability, Publish / Unraid, project-focused
  Kubernetes placement, and contextual Docker Manager UI scope.
gui_related: true
gui_classification_reason: The unit covers Docker Manager UI, auth UX, and user-facing placement surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: docker_manager_auth_ux_routing
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: docker_manager_auth_ux_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0019
preserved_exact_tokens:
- contextual Docker management UI
- Docker Manager UI
- DockerHub browser/PAT auth UX
- requested vs effective auth capability
- Publish / Unraid
- project-focused Kubernetes placement
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Containers_Registry_and_Unraid.md owns Docker Manager operational subviews and related UI canon.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-037 - Runtime Packet Owner Routing

```yaml
plan_unit_id: 0PI-037
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Runtime Packet Index Coverage Consolidation Addendum preserves owner routing for scheduler semantics and
  queue analysis, event/contracts and storage for attempts, safe points, and remediation lineage, provider/auth/permission
  mappings into runtime taxonomy, glossary ownership for runtime terms, canonical events/enums/identities/action fields, scheduler
  semantics, attempt lifecycle, graph-lock behavior, persistence, and restart rules.
gui_related: false
gui_classification_reason: The unit records runtime contract and owner routing rather than rendering or UI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A reader looking up runtime event identities and action fields is directed to Contracts_V0.md. A reader looking up how those records persist or restart is directed to storage-plan.md."
- "For a runtime term, the packet index points to Glossary.md for its canonical meaning."
- "Looking up scheduler semantics, attempt lifecycle or graph-lock behavior in the runtime packet index leads to Executor_Protocol.md."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_packet_owner_routing
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: runtime_packet_owner_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0020
preserved_exact_tokens:
- Runtime Packet Index Coverage Consolidation Addendum (2026-03-09)
- scheduler semantics and queue analysis
- event/contracts and storage
- attempts, safe points, and remediation lineage
- provider/auth/permission mappings
- runtime taxonomy
- Glossary.md
- canonical events, enums, identities, and action fields
- graph-lock behavior
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Runtime contracts, executor protocol, storage, and glossary docs own their respective details.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md,
  ContractName:Plans/Glossary.md'
```

### 0PI-038 - Runtime Rendering And Blocked UX

```yaml
plan_unit_id: 0PI-038
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Runtime Packet Index Coverage Consolidation Addendum preserves blocked-state UX and recovery actions plus
  rendering and interaction routing through Plans/Run_Graph_View.md, Plans/Orchestrator_Page.md, and Plans/FinalGUISpec.md,
  with planning-state semantics consumed by chain wizard, assistant chat, and interview subagent docs.
gui_related: true
gui_classification_reason: The unit covers blocked-state UX, recovery actions, rendering, and interaction surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_rendering_and_blocked_ux
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: runtime_rendering_and_blocked_ux
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0020
preserved_exact_tokens:
- blocked-state UX and recovery actions
- Plans/Run_Graph_View.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- rendering and interaction
- Plans/chain-wizard-flexibility.md
- Plans/assistant-chat-design.md
- Plans/interview-subagent-integration.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Rendering and blocked-state UX consumers must defer to runtime and GUI owner docs.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/storage-plan.md,
  ContractName:Plans/Glossary.md'
```

### 0PI-039 - Source Control Actions Docker Owner Split

```yaml
plan_unit_id: 0PI-039
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The 2026-03-12 source control, GitHub Actions, and Docker Manager addendum preserves the owner split: Plans/GitHub_Integration.md
  owns Git-first Source Control and the GitHub automation binding under Actions & Pipelines, Plans/WorktreeGitImprovement.md owns worktree correctness and runtime
  alignment, Plans/Containers_Registry_and_Unraid.md owns Docker Manager, Plans/newtools.md owns Docker/Actions doctor and
  result minima, and Contracts, storage, Permissions, and usage are anti-drift companions.'
gui_related: false
gui_classification_reason: The unit records owner-doc routing and runtime/worktree/container responsibilities rather than
  visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: source_control_actions_docker_owner_split
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: source_control_actions_docker_owner_split
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0021
preserved_exact_tokens:
- 2026-03-12 addendum — source control, GitHub Actions, and Docker Manager
- Git-first Source Control
- GitHub Actions
- Plans/WorktreeGitImprovement.md
- worktree correctness and runtime alignment
- Docker Manager
- Docker/Actions doctor and result minima
- anti-drift companions
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Feature-owner docs own their surfaces; anti-drift companions must be read alongside them.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/newtools.md,
  ContractName:Plans/storage-plan.md'
```

### 0PI-040 - Visible Source-Control Surface Routing

```yaml
plan_unit_id: 0PI-040
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The source control, Actions & Pipelines, and Docker Manager restart-pass owner map preserves FinalGUISpec ownership
  of activity-bar and side-panel vocabulary, Source Control, Actions & Pipelines, Docker Manager, cross-surface deep links, blocked-state
  presentation, mirror/owner attention behavior, GitHub Actions Current Branch / Workflows / Settings, secrets, variables,
  /environments, rerun/cancel/pin, workflow authoring help, Docker Manager operational subviews, /auth/Unraid, Publish / Unraid,
  Kubernetes placement, Orchestrator receipts, and deep links into owner surfaces.
gui_related: true
gui_classification_reason: The unit covers visible source-control, actions, Docker Manager, side-panel, and deep-link UI surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visible_source_control_surface_routing
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: visible_source_control_surface_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0021
preserved_exact_tokens:
- activity-bar and side-panel vocabulary
- Source Control
- GitHub Actions
- Docker Manager
- Current Branch
- Workflows
- Settings
- secrets
- variables
- /environments
- rerun/cancel/pin
- workflow authoring help
- /auth/Unraid
- Publish / Unraid
- Kubernetes placement
- Orchestrator receipts
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- FinalGUISpec and feature-owner docs own visible shell vocabulary and deep-link behavior.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/newtools.md,
  ContractName:Plans/storage-plan.md'
```

### 0PI-041 - Retired Git Alias And Stale-Canon Risk

```yaml
plan_unit_id: 0PI-041
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The source-control/GitHub Actions/Docker Manager addendum preserves Git (GitHub) only as a retired migration
  alias and records the highest stale-canon replacement risk in rewrite-tie-in-memo.md, usage-feature.md, FinalGUISpec.md,
  and Media_Generation_and_Capabilities.md, which must be reconciled against feature owners before older wording is treated
  as authoritative.
gui_related: true
gui_classification_reason: The unit covers a user-facing retired Git label and stale GUI/usage/media consumer risk.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: retired_git_alias_and_stale_canon_risk
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: retired_git_alias_and_stale_canon_risk
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0021
preserved_exact_tokens:
- Git (GitHub)
- retired migration alias
- stale-canon
- Plans/rewrite-tie-in-memo.md
- Plans/usage-feature.md
- Plans/FinalGUISpec.md
- Plans/Media_Generation_and_Capabilities.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Git (GitHub) is retained only as a retired migration alias.
- Older source-control/GitHub Actions/Docker Manager wording must not be treated as authoritative before reconciliation.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/Containers_Registry_and_Unraid.md, ContractName:Plans/newtools.md,
  ContractName:Plans/storage-plan.md'
```

### 0PI-042 - Web Firecrawl Owner Set

```yaml
plan_unit_id: 0PI-042
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Web Tools + Firecrawl + Missing-Spec Owner Alignment Note preserves the reconciled owner and consumer
  set for web tools, Firecrawl, questions, planning/TODO, permissions, runtime identity, and MCP across Tools, assistant chat,
  FinalGUISpec, Permissions, storage, Commands, UI Command Catalog, Skills, Contracts, Run Modes, Section 15, MCP Integration,
  LSPSupport, CLI Bridged Providers, Provider OpenCode, and newfeatures.
gui_related: true
gui_classification_reason: The unit includes web/chat/widget/tool/provider owner routing with user-visible web and chat surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: web_firecrawl_owner_set
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: web_firecrawl_owner_set
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- Web Tools + Firecrawl + Missing-Spec Owner Alignment Note (2026-03-30)
- web tools
- Firecrawl
- questions
- planning/TODO
- permissions
- runtime identity
- MCP
- Plans/Tools.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/Permissions_System.md
- Plans/storage-plan.md
- Plans/Commands_System.md
- Plans/UI_Command_Catalog.md
- Plans/Skills_System.md
- Plans/Contracts_V0.md
- Plans/Run_Modes.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
- Plans/MCP_Integration.md
- Plans/LSPSupport.md
- Plans/CLI_Bridged_Providers.md
- Plans/Provider_OpenCode.md
- Plans/newfeatures.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Consumer summaries defer to repaired owner sections rather than keeping competing canon.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MCP_Integration.md, ContractName:Plans/Tools.md, ContractName:Plans/CLI_Bridged_Providers.md,
  ContractName:Plans/Provider_OpenCode.md'
```

### 0PI-043 - Firecrawl Consumer Deference And Anchors

```yaml
plan_unit_id: 0PI-043
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The Firecrawl alignment note preserves the consumer-deference rule, verify-only out-of-packet scope, exact
  anchor-level regeneration targets, and drift-risk heading labels including #4.1, #8.6, #13.1, #13.2, #13.3, #28.2, storage
  #4.1/#4.3/#4.4, Tools #3.6/#10.3/#10.7/## 11/## 12/## 13, Permissions #6/#10.4, Commands #7/#2.4, Skills #4/#6, Section15
  #1.3A, MCP owner sections after ## 4, and FinalGUISpec audit/replacement surfaces.'
gui_related: true
gui_classification_reason: The unit covers exact anchors for chat, storage, tool, permission, command, skill, browser, MCP,
  and GUI audit surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_consumer_deference_and_anchors
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: firecrawl_consumer_deference_and_anchors
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- Consumer summaries
- defer
- Verify-only docs
- out of packet scope
- '#4.1'
- '#8.6'
- '#13.1'
- '#13.2'
- '#13.3'
- '#28.2'
- '#4.3'
- '#4.4'
- '#3.6'
- '#10.3'
- '#10.7'
- '## 11'
- '## 12'
- '## 13'
- '## 6'
- '### 10.4'
- Plans/FinalGUISpec.md
- '### 7.19 Agent Activity'
- '## 15'
- drift-risk heading labels
negative_constraints:
- Verify-only docs are intentionally out of packet scope when no edits are required.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/MCP_Integration.md, ContractName:Plans/Tools.md, ContractName:Plans/CLI_Bridged_Providers.md,
  ContractName:Plans/Provider_OpenCode.md'
```

### 0PI-044 - Firecrawl Obligation Routing

```yaml
plan_unit_id: 0PI-044
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Firecrawl alignment note preserves explicit obligation routing for obl-013, obl-014, obl-053, obl-054,
  obl-066, obl-067, obl-044, obl-055, obl-056, obl-040, obl-059, obl-060, obl-036, obl-037, obl-042, obl-048, obl-035, obl-045,
  obl-046, obl-047, obl-051, obl-062, and obl-064, keeps ownership/index descriptions drift-sensitive, and keeps Plans/newfeatures.md
  as a summary rollup consumer for repaired web/question/MCP/LSP surfaces.
gui_related: false
gui_classification_reason: The unit records obligation-to-owner routing and index drift governance rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_obligation_routing
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: firecrawl_obligation_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- Obligation routing remains explicit
- obl-013
- obl-014
- obl-053
- obl-054
- obl-066
- obl-067
- obl-044
- obl-055
- obl-056
- obl-040
- obl-059
- obl-060
- obl-036
- obl-037
- obl-042
- obl-048
- obl-035
- obl-045
- obl-046
- obl-047
- obl-051
- obl-062
- obl-064
- drift-sensitive
- Plans/newfeatures.md
- /question/MCP/LSP
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Normative behavior remains in the owner docs, while newfeatures is a summary rollup consumer only.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-045 - Slash And Provider Drift Guards

```yaml
plan_unit_id: 0PI-045
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The Firecrawl alignment note preserves slash-command cleanup and provider drift guards: XV2 and XV-FIX are
  AUTHORITATIVE for the reserved-command family, /clear is LOCKED and REMOVED from the reserved set, native PM structured
  reading uses /detail-level with minimal, summary, and full and is not MCP-based, and web-provider drift checks must preserve
  /effective-state, cache-persistence, under-specification, Rerun in Terminal, /TODO/Plan/Deep, Provider_OpenCode, and CLI_Bridged_Providers.'
gui_related: true
gui_classification_reason: The unit covers slash commands, command labels, structured reading UX, terminal rerun, and provider/chat
  command surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: slash_and_provider_drift_guards
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: slash_and_provider_drift_guards
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- Slash-command cleanup is locked
- XV2
- XV-FIX
- AUTHORITATIVE
- /clear
- LOCKED
- REMOVED
- /detail-level
- minimal
- summary
- full
- not MCP-based
- /effective-state
- cache-persistence
- under-specification
- Rerun in Terminal
- /TODO/Plan/Deep
- Plans/Provider_OpenCode.md
- Plans/CLI_Bridged_Providers.md
negative_constraints:
- Native PM structured reading uses /detail-level and is not MCP-based.
compatibility_only_notes: []
stale_retired_dispositions:
- /clear is locked and removed from the reserved-command family.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-046 - Firecrawl Packet-Conflict Reset Scope

```yaml
plan_unit_id: 0PI-046
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Firecrawl/missing-spec packet-conflict reset preserves the reset title RECONCILIATION / COVERAGE PASS
  — PACKET-CONFLICT RESET (2026-04-06), supersedes older three-bucket, 12-doc, 13-doc, 23-blocker, and coverage-consuming
  registers, covers the full Firecrawl gap analysis plus missing-spec owner-alignment surface, consumes 54 active obligations
  and 7 active coverage blockers into MUST CHANGE owner docs plus MUST RECONCILE consumers, and keeps WebAction/browser consumer
  routing exact.
gui_related: true
gui_classification_reason: The unit includes web/provider, feature/settings/chat, terminal/operation cards, visualizer, skills,
  LSP, MCP, permission, and browser consumer routing.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_packet_conflict_reset_scope
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: firecrawl_packet_conflict_reset_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- Firecrawl/missing-spec packet-conflict reset (2026-04-06)
- RECONCILIATION / COVERAGE PASS — PACKET-CONFLICT RESET (2026-04-06)
- three-bucket
- 12-doc
- 13-doc
- 23-blocker
- coverage-consuming registers
- full Firecrawl gap analysis
- missing-spec owner-alignment surface
- 54 active
- '7'
- MUST CHANGE
- MUST RECONCILE
- already_resolved
- verify_only
- MUST VERIFY
- WebAction/browser consumer
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Older three-bucket, 12-doc, 13-doc, 23-blocker, and coverage-consuming registers are superseded for this work-item scope.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-047 - Reset Operation Constraints

```yaml
plan_unit_id: 0PI-047
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The packet-conflict reset preserves operation constraints: packet operations must be re-packetized as replace_section
  where stale canon or packet-appended section families would survive, especially in Tools, FinalGUISpec, Commands, newtools,
  and storage-plan; weaker append, insert_after, or verify_only hints and weak obligation hints must not weaken owner-correction
  operations or active blocker repair for obl-060, obl-067, obl-044, obl-055, or obl-056; research_packet.json, packet-shape
  reports, verifier outputs, shards, and evidence exports are process artifacts, not live packet doc intents.'
gui_related: false
gui_classification_reason: The unit records packet operation and process-artifact constraints rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A packet operation on a Tools, FinalGUISpec, Commands, newtools or storage-plan section whose canon is stale is re-packetized as `replace_section`, not as an append that leaves the stale section text in place."
- "A weaker `append`, `insert_after` or `verify_only` hint does not displace an owner-correction operation or the active blocker repair for obl-060, obl-067, obl-044, obl-055 or obl-056."
- "`research_packet.json`, packet-shape reports, verifier outputs, shards and evidence exports are process artifacts, not live packet doc intents."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: reset_operation_constraints
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: reset_operation_constraints
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- replace_section
- stale canon
- packet-appended
- Plans/Tools.md
- Plans/FinalGUISpec.md
- Plans/Commands_System.md
- Plans/newtools.md
- Plans/storage-plan.md
- append
- insert_after
- verify_only
- weak obligation hints
- obl-060
- obl-067
- obl-044
- obl-055
- obl-056
- research_packet.json
- packet-shape reports
- verifier outputs
- shards
- evidence exports
negative_constraints:
- Weaker append, insert_after, or verify_only hints and weak obligation hints must not weaken owner-correction operations
  or active blocker repair.
- Process artifacts are not live packet doc intents.
compatibility_only_notes:
- Research packet, verifier, shard, and evidence outputs are process artifacts to regenerate or revalidate after canonical
  docs change.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-048 - Legacy Fidelity Traceability

```yaml
plan_unit_id: 0PI-048
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Firecrawl/missing-spec reset preserves legacy fidelity labels only as reset traceability for owner/consumer
  routing, including FIDELITY-LF-007, FIDELITY-LF-008, FIDELITY-LF-009, FIDELITY-LF-011, FIDELITY-LF-012, FIDELITY-LF-015,
  and FIDELITY-LF-017 mappings, retired packet-count summaries 13, 10 MUST CHANGE, 3 MUST RECONCILE, 12, 9 MUST CHANGE, 2
  MUST VERIFY, 1 MUST VERIFY-only packet extra, and 11 / 11, canonical_obligations audit vocabulary, path-level and anchor-exact
  GATE-014 validation, and /operation as packet content/operation verification work.
gui_related: false
gui_classification_reason: The unit records audit traceability and validation vocabulary rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: legacy_fidelity_traceability
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: legacy_fidelity_traceability
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- FIDELITY-LF-007
- FIDELITY-LF-008
- FIDELITY-LF-009
- FIDELITY-LF-011
- FIDELITY-LF-012
- FIDELITY-LF-015
- FIDELITY-LF-017
- '13'
- 10 MUST CHANGE
- 3 MUST RECONCILE
- '12'
- 9 MUST CHANGE
- 2 MUST VERIFY
- 1 MUST VERIFY-only packet extra
- 11 / 11
- canonical_obligations
- canonical_obligations.json
- '32'
- doc-local
- verify_only
- already_resolved
- path-level
- anchor-exact
- GATE-014
- /operation
negative_constraints:
- Legacy fidelity labels do not create separate GitHub Integration canon or packet-shape artifacts.
compatibility_only_notes:
- Legacy labels remain live only as reset traceability for owner/consumer routing.
stale_retired_dispositions:
- Older packet-count summaries are retired by the reset.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-049 - Additional Fidelity And Webmap Guard

```yaml
plan_unit_id: 0PI-049
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'Additional Firecrawl/lost-spec fidelity routing remains traceability-only under the same reset for FIDELITY-01
  through FIDELITY-07 and FIDELITY-LF-003, FIDELITY-LF-004, FIDELITY-LF-006, FIDELITY-LF-010, FIDELITY-LF-013, FIDELITY-LF-014,
  FIDELITY-LF-018, and FIDELITY-LF-019; these mappings do not promote Plans/GitHub_Integration.md from adjacent consumer to
  owner. The index-only fidelity guard preserves webmap as a minimal url: string input returning site map + source refs, perspective
  precedence between chat/system UX and contracts, and the uppercase source term PERSPECTIVE as retired audit vocabulary rather
  than a live UI label.'
gui_related: true
gui_classification_reason: The unit covers webmap behavior, chat UX presentation, GUI/runtime/system perspective, and retired
  UI-label vocabulary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: additional_fidelity_and_webmap_guard
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: additional_fidelity_and_webmap_guard
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0022
preserved_exact_tokens:
- FIDELITY-01
- FIDELITY-02
- FIDELITY-03
- FIDELITY-04
- FIDELITY-05
- FIDELITY-06
- FIDELITY-07
- FIDELITY-LF-003
- FIDELITY-LF-004
- FIDELITY-LF-006
- FIDELITY-LF-010
- FIDELITY-LF-013
- FIDELITY-LF-014
- FIDELITY-LF-018
- FIDELITY-LF-019
- Plans/GitHub_Integration.md
- webmap
- 'url: string'
- site map + source refs
- chat-perspective
- system-perspective
- PERSPECTIVE
negative_constraints:
- These mappings do not promote Plans/GitHub_Integration.md from adjacent consumer to owner for web, chat, storage, command,
  skill, MCP, LSP, browser, or run-mode recovery canon.
compatibility_only_notes: []
stale_retired_dispositions:
- The uppercase source term PERSPECTIVE is retired as audit vocabulary rather than a live UI label.
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-050 - A2A OpenCode Packet Boundary

```yaml
plan_unit_id: 0PI-050
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The A2A / OpenCode research packet map is an index and owner-map note only; live runtime, event, permission,
  usage, prompt, tool/provider, storage, and UI behavior remains in owner docs. Draft research-packet artifacts, verifier
  reports, and other pipeline files are process artifacts, not packet docs and not canonical evidence. The next packet missing
  owner/consumer docs are Executor_Protocol, Contracts_V0, and assistant-chat-design, while Prompt_Pipeline is resolved-only
  unless a fresh contradiction appears.
gui_related: true
gui_classification_reason: The unit references UI behavior and chat owner/consumer surfaces while preserving packet boundary
  governance.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: a2a_opencode_packet_boundary
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: a2a_opencode_packet_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0023
preserved_exact_tokens:
- A2A / OpenCode research packet map (2026-03-28)
- index and owner-map note only
- live runtime, event, permission, usage, prompt, tool/provider, storage, and UI behavior
- Draft research-packet artifacts
- verifier reports
- process artifacts
- not packet docs
- not canonical evidence
- Plans/Executor_Protocol.md
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/Prompt_Pipeline.md
- resolved-only
negative_constraints:
- Draft research-packet artifacts, verifier reports, and other pipeline files are process artifacts, not packet docs and not
  canonical evidence.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-051 - A2A Impacted-Doc Taxonomy

```yaml
plan_unit_id: 0PI-051
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The A2A/OpenCode packet map preserves the considered and narrowed doc taxonomy: 31 docs considered, final
  impacted-doc set of 27, 16 clearly implicated owner docs, 5 cross-doc reconciliation seams, 6 verification-only drift watchers,
  4 adjacent docs not bucketed, plus intermediate owner/consumer categories for runtime/orchestration, tool/provider/MCP,
  mutation/durability, usage/event/protocol, chat/auth/UI consumers, and resolved packet-only blockers.'
gui_related: true
gui_classification_reason: The taxonomy includes chat/auth/UI consumers and GUI-related FinalGUISpec/WorktreeGit surfaces.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: a2a_impacted_doc_taxonomy
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: a2a_impacted_doc_taxonomy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0023
preserved_exact_tokens:
- '31'
- '27'
- '16'
- '5'
- '6'
- '4'
- Run_Modes.md
- Permissions_System.md
- Tools.md
- CLI_Bridged_Providers.md
- Models_System.md
- usage-feature.md
- Contracts_V0.md
- FileSafe.md
- storage-plan.md
- Prompt_Pipeline.md
- orchestrator-subagent-integration.md
- GitHub_API_Auth_and_Flows.md
- LSPSupport.md
- Executor_Protocol.md
- Architecture_Invariants.md
- Plugins_System.md
- Crosswalk.md
- OpenCode_Coverage_Matrix.md
- WorktreeGitImprovement.md
- FinalGUISpec.md
- Provider_OpenCode.md
- GitHub_Integration.md
- UI_Command_Catalog.md
- FileManager.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Docs not bucketed remain downstream consumers or already defer to actual owners unless a MUST VERIFY check fails.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-052 - A2A Cleanup And Final Narrowing

```yaml
plan_unit_id: 0PI-052
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'The A2A/OpenCode packet map preserves packetization-ready cleanup and final narrowing: remove direct packet
  intents for Permissions_System and Provider_Stream_Mapping_External_Reference_A2A, demote Contracts_V0 to verify-only unless
  a fresh schema conflict appears, retarget stale packet anchors in orchestrator-subagent-integration, CLI_Bridged_Providers,
  storage-plan, and assistant-chat-design, keep verifier reports out of packet buckets, drop over-coverage for Run_Modes,
  storage-plan, Contracts_V0#Billing entity field contract, and FileSafe#9 unless fresh contradictions appear, and narrow
  the final remaining packet surface to the 4 owner-doc set Run_Modes, FileSafe, storage-plan, and Contracts_V0.'
gui_related: false
gui_classification_reason: The unit records packet cleanup, owner narrowing, and verification boundaries rather than UI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: a2a_cleanup_and_final_narrowing
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: a2a_cleanup_and_final_narrowing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0023
preserved_exact_tokens:
- Packetization-ready cleanup
- remove direct packet intents
- Plans/Permissions_System.md
- Plans/Provider_Stream_Mapping_External_Reference_A2A.md
- verify-only
- fresh schema conflict
- retarget packet anchors
- orchestrator-subagent-integration.md
- CLI_Bridged_Providers.md
- storage-plan.md
- assistant-chat-design.md
- over-coverage cleanup
- Plans/Run_Modes.md
- Plans/Contracts_V0.md#Billing entity field contract
- Plans/FileSafe.md#9. Implementation Checklist
- '4'
- Plans/Run_Modes.md
- Plans/FileSafe.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
negative_constraints:
- Verifier reports stay out of packet buckets while preserving auditability.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The final narrowed remaining packet surface is the four owner-doc set Run_Modes, FileSafe, storage-plan, and Contracts_V0.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-053 - A2A Evidence And Anchor Exactness

```yaml
plan_unit_id: 0PI-053
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The A2A/OpenCode packet map preserves that all active fidelity blockers consumed by the reconciliation result
  must land as explicit owner-doc fixes in MUST CHANGE or dependent consumer /mirror alignment in MUST RECONCILE, none may
  remain implicit or MUST VERIFY-only, validation artifacts and packet-shape reports are process evidence rather than packet
  doc intents or Project Plan Package outputs, ledger_fidelity_report.txt ending <ledger_fidelity_blocked/> and fidelity_recovery_plan.txt
  ending <recovery_plan_ready/> are run-scoped process-readiness markers, LFA-001 is CONFIRMED RESOLVED by live Contracts_V0.md#4.1
  null-padding / omission semantics, and packet section coverage is anchor-exact rather than path-only.
gui_related: false
gui_classification_reason: The unit records evidence, validation, and anchor-exact governance rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: a2a_evidence_and_anchor_exactness
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: a2a_evidence_and_anchor_exactness
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0023
preserved_exact_tokens:
- MUST CHANGE
- MUST RECONCILE
- MUST VERIFY-only
- Validation artifacts
- packet-shape reports
- process evidence
- Project Plan Package outputs
- ledger_fidelity_report.txt
- <ledger_fidelity_blocked/>
- fidelity_recovery_plan.txt
- <recovery_plan_ready/>
- ledger_fidelity_blocked
- recovery_plan_ready
- LFA-001
- CONFIRMED RESOLVED
- Contracts_V0.md#4.1
- null-padding / omission semantics
- anchor-exact
- not path-only
- '### HTTP/status to failure-class mapping'
- '### Stream cancellation and replay safety'
- '### Normalized usage event minimum fields'
- '### 15.12 Integration Checklist'
- lock-path
- storage-root
- '### 2.3 Post-filter integrity rules'
negative_constraints:
- All active fidelity blockers consumed by this reconciliation result must not remain implicit or MUST VERIFY-only.
- Validation artifacts and packet-shape reports are process evidence, not packet doc intents or Project Plan Package outputs.
- ledger_fidelity_blocked and recovery_plan_ready do not become permission states or UI labels.
- Packet section coverage is anchor-exact, not path-only.
compatibility_only_notes:
- Plans/.pipeline/ledger_fidelity_report.txt and /.pipeline/ledger_fidelity_report.txt are source-lineage paths only and do
  not become Plans/Personas.md persona schema canon.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs: []
```

### 0PI-054 - Standardization Owner Consumer Boundary

```yaml
plan_unit_id: 0PI-054
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The Owner / Consumer Map section preserves that source-preserving standardization keeps the owner and consumer
  boundaries stated in the original document body, keeps Plans/00-plans-index.md as owner for the behavior described by its
  preserved sections during the batch, and routes cross-doc ownership through the ContractRefs and boundary notes already
  present in the original text.
gui_related: false
gui_classification_reason: The unit records plan standardization owner/consumer boundaries rather than GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered index-map fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge.
- Plans/00-plans-index.md remains an index and routing map; named owner docs carry product canon.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: standardization_owner_consumer_boundary
reasoning_tier: standard
context_scope: plans_index_standardization
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: standardization_owner_consumer_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:00-plans-index-S0024
preserved_exact_tokens:
- Owner / Consumer Map
- source-preserving standardization
- owner and consumer boundaries
- Plans/00-plans-index.md
- ContractRefs
- boundary notes
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/00-plans-index.md preserves index-body behavior while cross-doc ownership follows ContractRefs and boundary notes.
owner_hints:
- Plans/00-plans-index.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
```

### 0PI-055 - Goal Runtime System Owner Map

```yaml
plan_unit_id: 0PI-055
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Plans/00-plans-index.md registers the Native Goal Runtime owner split compiled from ledger pldg-20260616-001-goal-runtime-system. Plans/Goal_Runtime_System.md owns native Goal Mode runtime/control-plane behavior; assistant-chat-design owns visible Assistant Chat Goal UI and thread surfaces; FinalGUISpec owns shared Default models placement; separate Goal model selectors are retired by DL-478; Planning_Wizard owns current Planning Wizard flow semantics while chain-wizard-flexibility remains a legacy compatibility/source-lineage consumer; Contracts_V0, storage-plan, and Permissions_System own shared envelope, persistence, and approval-scope registration; Runtime_Artifacts_Panel consumes Goal Runtime evidence/receipt identities while Project_Output_Artifacts remains a project-output boundary reference only; Models_System and Multi-Account own concrete model/account resolution, while provider-specific docs such as Provider_OpenCode own existing provider capability/model discovery surfaces and do not define Goal Runtime provider-default tier mappings unless promoted by a later provider hook; Planning_Ledger_System, Plan_Document_System, and Plan_To_Node_Compilation retain ledger, PlanUnit, generated index, and readiness-only compiler boundaries.
gui_related: false
gui_classification_reason: This unit records index owner routing metadata; GUI owner docs are referenced but not implemented here.
depends_on:
  - GRS-001
unblocks: []
acceptance_criteria:
  - The Plan map names Plans/Goal_Runtime_System.md as the canonical Goal Runtime owner doc.
  - Assistant Chat and Final GUI are recorded as consumers for visible controls and settings placement.
  - Planning Wizard, legacy Chain Wizard compatibility, contract, storage, permission, runtime artifact, project-output boundary, model, account, and provider owner/consumer refs are recorded without moving Goal Runtime behavior out of Goal_Runtime_System.
  - The index preserves the no-WorkNode boundary and separates ledger compile, explicit PlanUnit indexing, and later explicit governance seal phases.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260616-001-goal-runtime-system
risk_class: owner_map_drift
reasoning_tier: standard
context_scope: plans_index_goal_runtime_map
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
  - Plans/chain-wizard-flexibility.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Project_Output_Artifacts.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
node_compile_hint:
  mode: goal_runtime_owner_map
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0080
  - pldg-20260616-001-goal-runtime-system:atom-0082
  - pldg-20260616-001-goal-runtime-system:atom-0083
  - pldg-20260616-001-goal-runtime-system:atom-0103
  - pldg-20260616-001-goal-runtime-system:atom-0104
  - pldg-20260616-001-goal-runtime-system:atom-0105
  - pldg-20260616-001-goal-runtime-system:dec-0012
preserved_exact_tokens:
  - "Goal_Runtime_System.md"
  - "Native Goal Runtime Map"
  - "pldg-20260616-001-goal-runtime-system"
  - "chain-wizard-flexibility.md"
  - "Contracts_V0.md"
  - "storage-plan.md"
  - "Permissions_System.md"
  - "Runtime_Artifacts_Panel.md"
  - "Project_Output_Artifacts.md"
  - "Models_System.md"
  - "Multi-Account.md"
  - "Provider_OpenCode.md"
  - "WorkNodes"
  - "NodeSeeds"
  - "Spec_Lock"
  - "evidence bundles"
negative_constraints:
  - Do not treat Plans/00-plans-index.md as the owner for Goal Runtime behavior.
  - Do not create WorkNodes, NodeSeeds, or governance seal artifacts during the pre-seal compile phase.
  - Do not conflate ledger compile, PlanUnit indexing, and governance seal phases.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Goal_Runtime_System.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
  - Plans/chain-wizard-flexibility.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Project_Output_Artifacts.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
```

### 0PI-056 - Orchestrator Goal Runtime Flow Owner Map

```yaml
plan_unit_id: 0PI-056
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Plans/00-plans-index.md registers the Orchestrator Goal Runtime Flow owner split. Goal_Runtime_System owns the shared Goal Runtime engine, which supplies a stable objective and durable host continuation; Orchestrator_Page owns the Orchestrator projection; Executor_Protocol owns WorkNode readiness, backoff, capacity, dispatch, retries, failure classification; orchestrator-subagent-integration owns ordinary subagent supervision; Plan_To_Node_Compilation owns runtime-object and compiler-boundary readiness without creating WorkNodes; Contracts_V0, storage-plan, Permissions_System, Models_System, Multi-Account, provider-specific docs, Planning_Ledger_System, and Plan_Document_System own their contract, persistence, approval, model/account/provider, ledger, and PlanUnit/index boundaries. Run_Graph_View, FinalGUISpec, Assistant Chat, Planning Wizard (legacy Chain Wizard compatibility), Runtime Artifacts, WorktreeGitImprovement, UI_Command_Catalog, Wiring_Matrix, usage-feature, and Glossary consume or mirror the flow through their owner surfaces, and consumer mirrors may retain old fixed-hierarchy labels only as compatibility/search aliases while DL-478 retires the old GoalRun, SubagentWave and VerificationCycle flow; those names remain historical/source-lineage vocabulary only. Compile-readiness records may state accepted recommendations, no remaining open design questions, and live repo backlink audit requirements for ledger-to-Plans compile, but not direct implementation readiness. The pre-seal compile phase may regenerate allowed Plans/.plan_index outputs only; a later explicit governance seal may refresh Spec_Lock, generated shards, evidence bundles, plan_graph, and auto_decisions without creating NodeSeeds, WorkNodes, executable queues, final node manifests, final build tasks, production build tasks, or final node queues.
gui_related: false
gui_classification_reason: This unit records canonical owner routing metadata; GUI docs are referenced as consumers but not implemented here.
depends_on:
  - 0PI-055
  - PNC-009
  - PDS-006
unblocks: []
acceptance_criteria:
  - The index names the Orchestrator Goal Runtime Flow owner docs and consumer docs.
  - Executor scheduler truth remains separate from Orchestrator projection/control truth.
  - Model, account/provider, permission, storage, receipt, GUI, chat, chain-wizard, runtime-artifact, ledger, PlanUnit, and compiler-boundary owner docs are recorded without reviving the retired Goal flow.
  - Consumer mirrors may retain old fixed-hierarchy labels only as compatibility/search aliases; they do not preserve stale tier labels as active canonical runtime semantics.
  - Compile-readiness records can preserve accepted recommendations, no remaining open design questions, and live repo backlink audit requirements without authorizing direct code implementation.
  - The index preserves the no-WorkNode, no-NodeSeed, no-executable-queue, no-final-node-manifest, no-final-build-task, no-production-build-task boundary across compile, indexing, and governance seal phases.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260616-002-orchestrator-goal-runtime-flow
risk_class: orchestrator_goal_owner_map_drift
reasoning_tier: high
context_scope: plans_index_orchestrator_goal_runtime_flow
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Goal_Runtime_System.md
  - Plans/Orchestrator_Page.md
  - Plans/Executor_Protocol.md
  - Plans/orchestrator-subagent-integration.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Run_Graph_View.md
  - Plans/FinalGUISpec.md
  - Plans/assistant-chat-design.md
  - Plans/chain-wizard.md
  - Plans/chain-wizard-flexibility.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/WorktreeGitImprovement.md
  - Plans/Contracts_V0.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
  - Plans/Permissions_System.md
  - Plans/storage-plan.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/usage-feature.md
  - Plans/Glossary.md
node_compile_hint:
  mode: orchestrator_goal_runtime_flow_owner_map
  create_worknodes: false
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0010
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0070
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0078
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0080
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0081
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0082
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0083
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0084
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0085
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0086
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0088
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0097
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0098
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0099
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0104
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0016
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0027
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0029
preserved_exact_tokens:
  - "Orchestrator Goal Runtime Flow"
  - "GoalRun"
  - "SubagentWave"
  - "VerificationCycle"
  - "WorkNode"
  - "compatibility/search aliases"
  - "ledger-to-Plans compile"
  - "accepted"
  - "no remaining open design questions"
  - "live repo backlink audit"
  - "write_mode"
  - "pending governance seal"
  - "Spec_Lock"
  - "WorkNodes"
  - "NodeSeeds"
  - "final build tasks"
negative_constraints:
  - Do not treat Plans/00-plans-index.md as the owner for runtime behavior.
  - Do not keep stale tier labels as active canonical runtime semantics.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, final build tasks, or production build tasks during compile, indexing, or governance seal.
  - Do not conflate ledger compile, allowed PlanUnit indexing, and governance seal phases.
  - Do not treat plan-compile readiness as direct code implementation readiness.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Goal_Runtime_System.md
  - Plans/Orchestrator_Page.md
  - Plans/Executor_Protocol.md
  - Plans/orchestrator-subagent-integration.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Run_Graph_View.md
  - Plans/FinalGUISpec.md
  - Plans/assistant-chat-design.md
  - Plans/chain-wizard.md
  - Plans/chain-wizard-flexibility.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/WorktreeGitImprovement.md
  - Plans/Contracts_V0.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
  - Plans/Permissions_System.md
  - Plans/storage-plan.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/usage-feature.md
  - Plans/Glossary.md
```

### 0PI-057 - Semantic Audit Closure Owner Map

```yaml
plan_unit_id: 0PI-057
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Plans/00-plans-index.md records the semantic audit closure owner split
  without re-owning closure semantics. Planning_Ledger_System/PLS-012 owns the
  durable Plans/.audits/_semantic_closure_registry.jsonl row shape,
  audit_scope_manifest.jsonl, repair_impact_matrix.jsonl, previously_closed
  reuse, reopen policy, subject_ref/observation_ref, and latest_audit_*
  terminal-state rules. Plan_Document_System/PDS-014 owns deterministic
  finding_key and check_id construction, repair_required/finding_level,
  audit source artifact validation, cross-artifact ref checks,
  repair_closure_matrix.jsonl, scope/impact coverage, and validator-facing
  actionable-row coverage.
  Bootstrap_Planning_Workflow and
  Codex_Prompts consume those owner PlanUnits for workflow and reusable prompt
  text. scripts/pm-audit-closure.py, the global closure registry,
  audit_scope_manifest.jsonl, repair_impact_matrix.jsonl, and audit-scoped
  repair_closure_matrix.jsonl are support/governance surfaces, not product
  implementation files, WorkNodes, NodeSeeds, executable queues, final node
  manifests, or build tasks.
gui_related: false
gui_classification_reason: This unit records canonical owner routing for audit governance support; it does not implement user-visible GUI behavior.
depends_on:
  - PLS-012
  - PDS-014
unblocks: []
acceptance_criteria:
  - The index routes closure registry row shape and reopen policy to PLS-012.
  - The index routes audit_scope_manifest.jsonl and repair_impact_matrix.jsonl process behavior to PLS-012.
  - The index routes subject_ref, observation_ref, and latest_audit_* terminal-state rules to PLS-012.
  - The index routes deterministic finding_key/check_id, repair_required/finding_level, audit source validation, scope/impact coverage, and repair_closure_matrix validation to PDS-014.
  - Bootstrap workflow and prompt docs are recorded as consumers rather than schema owners.
  - Closure support artifacts and scripts are not product implementation, WorkNode, NodeSeed, executable queue, final node manifest, or build-task artifacts.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-audit-closure.py validate
risk_class: owner_routing
reasoning_tier: high
context_scope: bootstrap_audit_repair
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/bootstrap/Bootstrap_Planning_Workflow.md
  - Plans/bootstrap/Codex_Prompts.md
  - scripts/pm-audit-closure.py
  - Plans/.audits/_semantic_closure_registry.jsonl
  - Plans/.audits/audit-*/audit_scope_manifest.jsonl
  - Plans/.audits/audit-*/repair_impact_matrix.jsonl
  - Plans/.audits/audit-*/repair_closure_matrix.jsonl
node_compile_hint:
  mode: owner_routing_only
  create_worknodes: false
source_lineage:
  - source_ref:chat:2026-06-17-semantic-closure-registry-support
preserved_exact_tokens:
  - "Plans/.audits/_semantic_closure_registry.jsonl"
  - "repair_closure_matrix.jsonl"
  - "audit_scope_manifest.jsonl"
  - "repair_impact_matrix.jsonl"
  - "finding_key"
  - "check_id"
  - "previously_closed"
  - "repair_required"
  - "finding_level"
  - "subject_ref"
  - "observation_ref"
  - "scripts/pm-audit-closure.py"
  - "PLS-012"
  - "PDS-014"
negative_constraints:
  - Do not make Plans/00-plans-index.md the owner of closure registry schema or closure matrix validation.
  - Do not make Plans/00-plans-index.md the owner of scope-manifest or impact-matrix schema semantics.
  - Do not route repair_required=false warnings, previously_closed rows, audit-only observations, or hygiene-only runs into repair obligations.
  - Do not treat audit closure support scripts or audit JSONL artifacts as product implementation files.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, or build tasks from closure registry state.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

ContractRef: ContractName:Plans/00-plans-index.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

### 0PI-058 - Plans-To-Code Handoff Owner Map

```yaml
plan_unit_id: 0PI-058
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: |-
  Plans/00-plans-index.md records the Plans-to-code handoff owner split without re-owning behavior. Plan_To_Node_Compilation owns design-only PlanCompileRun, stage cards, NodeSeed candidate, WorkGraph draft, WorkNode request, handoff matrix, and schema boundary. Automated_Testing_System owns automated test discovery, harness, strategy, binding, receipts, oracles, adapters, and test-gap blockers. Executor_Protocol owns intake, dispatch boundary, preflights, loop breakers, PlanChangeDetected handling, and execution receipts. Goal_Runtime_System owns future Planning Wizard trigger semantics after explicit enablement and autonomy/HITL boundary consumption. Models_System owns the model-default controls and model resolution receipts. Orchestrator_Page and FinalGUISpec own the seven-tab Orchestrator shell, visible Plan Compile tab, and Settings projection. WorktreeGitImprovement, FileSafe, and GitHub_Integration own source-control execution contracts. Project_Output_Artifacts and Runtime_Artifacts_Panel own packaged receipt artifacts and evidence projection. Contracts_V0 owns shared envelopes and the design-only schema draft. Planning_Ledger_System and Plan_Document_System own matrix compile inputs and reference-scan gates. The index records backlinks, index docs, UI command docs, and crosswalks as reference-scan consumers, and preserves the boundary: Do not update only the obvious owner docs while leaving stale references in consumer/index/UI docs. It also preserves: Do not do an uncontrolled whole-repo rename as part of this compile; do not leave direct contradictions in touched sections.
gui_related: false
gui_classification_reason: This unit records owner routing in the canonical index; it does not implement the visible UI.
depends_on:
  - PNC-010
  - PNC-014
  - ATS-001
  - EP-099
  - EP-103
  - GRS-028
  - MS-110
  - OP-023
  - F3-397
  - W-072
  - F2-189
  - GI-031
  - POA-048
  - RAP-029
  - CV-289
  - PLS-013
  - PDS-015
unblocks: []
acceptance_criteria:
  - The index names the primary owners and consumer boundaries for the Plans-to-code handoff compile.
  - The index records Automated_Testing_System and plans_to_code_handoff.schema.json as canonical docs/schema drafts.
  - The index explicitly preserves the no-build boundary: PlanCompile disabled, no WorkNodes, no NodeSeeds, no executable queues, no implementation files, no dispatched GoalRuns, and governance registration remains metadata-only.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-shard-plans.py --check
risk_class: owner_routing
reasoning_tier: high
context_scope: plans_to_code_handoff_index
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Automated_Testing_System.md
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
  - Plans/Models_System.md
  - Plans/Orchestrator_Page.md
  - Plans/FinalGUISpec.md
  - Plans/WorktreeGitImprovement.md
  - Plans/FileSafe.md
  - Plans/GitHub_Integration.md
  - Plans/Project_Output_Artifacts.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Contracts_V0.md
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/plans_to_code_handoff.schema.json
node_compile_hint:
  mode: owner_routing_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0058
  - pldg-20260617-001-plans-to-code-handoff:atom-0061
  - pldg-20260617-001-plans-to-code-handoff:atom-0062
  - pldg-20260617-001-plans-to-code-handoff:atom-0063
  - pldg-20260617-001-plans-to-code-handoff:atom-0064
  - pldg-20260617-001-plans-to-code-handoff:dec-0024
  - pldg-20260617-001-plans-to-code-handoff:dec-0026
  - pldg-20260617-001-plans-to-code-handoff:dec-0027
  - pldg-20260617-001-plans-to-code-handoff:dec-0028
preserved_exact_tokens:
  - "Plan_To_Node_Compilation"
  - "Goal_Runtime_System"
  - "Orchestrator_Page"
  - "Executor_Protocol"
  - "Automated_Testing_System"
  - "implementation_readiness_matrix"
  - "doc_impact_matrix"
  - "owner docs"
  - "consumer docs"
  - "reference docs"
  - "no-update evidence"
negative_constraints:
  - Do not run PlanCompile or build WorkNodes from this index entry.
  - Do not update generated governance artifacts during ordinary ledger compile; refresh them only in explicit governance registration/seal scope.
compatibility_only_notes:
  - Pre-rename Plan Wizard tokens may remain in source_lineage, preserved_exact_tokens, historical migration notes, and compatibility aliases only.
stale_retired_dispositions:
  - Plan Wizard is retired as active product/runtime/compile terminology; current prose, PlanUnits, commands, events, prompts, and index rows use Planning Wizard.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Automated_Testing_System.md
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
```

ContractRef: ContractName:Plans/00-plans-index.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Goal_Runtime_System.md


## Migration Coverage

Original hash: `475b95ed4e8e89d86185b6089000b5eaecfe544af05c37b150e269696b4efebd`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batches 111 and 112 atomized source spans `00-plans-index-S0001` through `00-plans-index-S0024` into fine-grained PlanUnits `0PI-002` through `0PI-054`, except for structural heading/container dispositions. `00-plans-index-S0007` is the Plan map heading, `00-plans-index-S0025` is the PlanUnits heading/container, and `00-plans-index-S0027` is Migration Coverage metadata. `00-plans-index-S0026` is the retired `0PI-001` bridge disposition. `0PI-001` is retired to migration-lineage compatibility only and no longer uses `source_preserving_planunit` compile mode. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and they did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### 0PI-059 - PRD Builder And Planning Wizard Owner Map

```yaml
plan_unit_id: 0PI-059
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: 'Create Plans/PRD_Builder.md and Plans/Planning_Wizard.md using the New Plan Authoring Profile and make them authoritative owners for their respective finished-product workflows. Review, split, update, or retire Plans/chain-wizard.md and Plans/chain-wizard-flexibility.md into the new PRD Builder and Planning Wizard owners, preserving still-valid requirements and explicitly retiring stale workflow concepts. Run a doc-impact pass over Assistant Chat, Goal Runtime, Planning Ledger, Plan Document, Plan Compile, Automated Testing, Executor, Orchestrator, Personas, Models, FileSafe, Git/worktree, GitHub, permissions, contracts, commands, GUI, wiring, artifacts, indexes, and reference docs. After canonical owner and consumer docs are stable, regenerate allowed PlanUnit indexes, then shards, evidence, Spec Lock, plan graph, and governance decisions in the established separate phases. The finished-product feature formerly called
  Requirements Doc Builder is named PRD Builder everywhere in user-facing UI and canonical product documentation. The canonical product name is Planning Wizard; Chain Wizard and Plan Wizard are stale names that must be retired from active product prose, UI, commands, events, and contracts. PRD Builder captures and normalizes planning-intake product intent; Planning Wizard consumes an approved PRD Pack or normalized requirements input and resolves implementation-ready planning.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "The feature named PRD Builder in user-facing UI and canonical product documentation is the one formerly called Requirements Doc Builder, which survives only in explicitly historical migration notes."
- "Chain Wizard and Plan Wizard are retired from active product prose, UI, commands, events and contracts, and survive only for historical migration, source-lineage and search compatibility."
- "The input a Planning Wizard run consumes is an approved PRD Pack or a normalized requirements input, so a PRD Pack reaches that run only in its approved state."
- "`Plans/chain-wizard.md` and `Plans/chain-wizard-flexibility.md` are reviewed, split, updated or retired into the PRD Builder and Planning Wizard owners, with still-valid requirements preserved and stale workflow concepts retired explicitly."
- "After the canonical owner and consumer docs are stable, the allowed PlanUnit indexes are regenerated first, then shards, evidence, Spec Lock, plan graph and governance decisions in the established separate phases, with generated shards, evidence, Spec Lock or plan graph not hand-edited during the conversational ledger phase."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/00-plans-index.md
- Plans/Plan_Document_System.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Crosswalk.md
- Plans/Wiring_Matrix.md
- Plans/Planning_Ledger_System.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0158
- pldg-20260618-001-prd-planning-wizard:atom-0159
- pldg-20260618-001-prd-planning-wizard:atom-0160
- pldg-20260618-001-prd-planning-wizard:atom-0161
- pldg-20260618-001-prd-planning-wizard:atom-0001
- pldg-20260618-001-prd-planning-wizard:atom-0002
- pldg-20260618-001-prd-planning-wizard:atom-0004
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/10-doc-and-contract-impact.md#SRC-IMPACT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/01-naming-and-boundaries.md#SRC-NAMING
source_atom_ids:
- atom-0158
- atom-0159
- atom-0160
- atom-0161
- atom-0001
- atom-0002
- atom-0004
decision_refs:
- dec-0029
- dec-0001
- dec-0002
correction_refs:
- corr-0001
- corr-0002
preserved_exact_tokens:
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- PlanProfile
- Plans/chain-wizard.md
- Plans/chain-wizard-flexibility.md
- doc-impact pass
- PlanUnit index
- governance seal
- PRD Builder
- Requirements Doc Builder
- Planning Wizard
- Chain Wizard
- Plan Wizard
- planning-intake
- Approved PRD Pack
- implementation-ready planning
negative_constraints:
- Do not perform a blind filename or term replacement that preserves obsolete ownership and workflow.
- Do not hand-edit generated shards, evidence, Spec Lock, or plan graph during the conversational ledger phase.
- Do not preserve Requirements Doc Builder as a current product feature name except in explicitly historical migration notes.
- Do not use Chain Wizard or Plan Wizard as current terminology.
- Do not collapse PRD Builder and Planning Wizard into one indistinguishable interview.
compatibility_only_notes:
- Chain Wizard, Plan Wizard, Requirements Doc Builder, Run Chain Wizard later, and Start Chain are retained only for historical migration, source-lineage, and search compatibility.
- Current product prose must use PRD Builder, Planning Wizard, Approve PRD for Planning Wizard, and Approve And Build.
stale_retired_dispositions:
- Active Chain Wizard and Plan Wizard ownership is retired.
- Current owner routing is PRD Builder intake -> Planning Wizard planning -> Approve And Build -> Orchestrator Plan Compile.
owner_hints:
- Plans/Plan_Document_System.md
- Plans/00-plans-index.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Crosswalk.md
- Plans/Wiring_Matrix.md
- Plans/Planning_Ledger_System.md
- Plans/FinalGUISpec.md
```

### Native Discovery Owner Map (2026-06-22)

The native fff-inspired discovery packet compiled from `pldg-20260622-001-fff` uses this owner split:
- `Plans/Tools.md` owns `DiscoveryService`, `discover_paths`, ranking/fallback/freshness behavior, ambient agent use, and the boundary between path/context discovery and content verification.
- `Plans/Contracts_V0.md` owns promoted shared discovery enum, event, and receipt envelope terms.
- `Plans/storage-plan.md`, `Plans/WorktreeGitImprovement.md`, `Plans/FileSafe.md`, and `Plans/Permissions_System.md` own persistence, remote/cache/SSH identity, no-leak filtering, permission snapshots, host trust, credential handles, and redaction.
- `Plans/FinalGUISpec.md`, `Plans/assistant-chat-design.md`, `Plans/UI_Command_Catalog.md`, `Plans/FileManager.md`, `Plans/Planning_Wizard.md`, and `Plans/PRD_Builder.md` consume discovery for user-visible pickers, type-ahead, Assistant Chat activity, and source selection.
- `Plans/orchestrator-subagent-integration.md`, `Plans/Executor_Protocol.md`, `Plans/Automated_Testing_System.md`, `Plans/Runtime_Artifacts_Panel.md`, and `Plans/Plan_To_Node_Compilation.md` consume discovery for agent orientation, verification handoff, conformance tests, receipt browsing, and future-boundary-only Plan-to-Node references.

Cursor-style regex acceleration remains the Instant Grep / SparseNgramIndex content-search lane. Direct `fff` and OpenCode implementation details are lineage/reference/prototype-only unless Jared changes direction. Current product prose uses `PRD Builder` and `Planning Wizard`; `Chain Wizard`, `Plan Wizard`, `Requirements Doc Builder`, and `Start Chain` remain historical or compatibility-only terms.

```yaml
plan_unit_id: 0PI-060
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Native PM-owned fff-inspired discovery is routed as one shared path/context discovery substrate. Tools owns DiscoveryService and discover_paths behavior; Contracts_V0 owns promoted shared enum/event/receipt envelopes; storage, worktree, FileSafe, and Permissions owners govern persistence, remote/cache/SSH identity, no-leak filtering, permission snapshots, host trust, credential handles, and redaction; GUI and agent docs consume the shared substrate without re-owning ranking or schema semantics. Instant Grep, grep, and codesearch remain the content regex and exact content verification owners. Direct fff and OpenCode details are source-lineage/reference/prototype-only, and this compile creates no WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, production build tasks, Spec_Lock, shards, evidence, plan_graph, or auto_decisions.
gui_related: false
gui_classification_reason: This is owner-map and governance routing for discovery behavior, not direct GUI implementation.
depends_on: [0PI-014, 0PI-029]
unblocks: [F3-399, ACD-422, OSI-429, ATS-011]
acceptance_criteria:
  - Owner routing points behavior to Tools and shared schema envelopes to Contracts_V0.
  - Cursor-style regex acceleration remains Instant Grep / SparseNgramIndex, not DiscoveryService.
  - fff and OpenCode are preserved only as source-lineage/reference/prototype evidence unless product direction changes.
  - Current product terms remain PRD Builder and Planning Wizard, with legacy wizard names compatibility-only.
  - CV-291, T-160, T-161, and T-162 are owner-routing references from this index map, not PlanUnit build-order prerequisites.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: standard
context_scope: cross_doc_owner_map
implementation_surfaces: [Plans/00-plans-index.md, Plans/Tools.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: owner_map_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0007
  - pldg-20260622-001-fff:atom-0011
  - pldg-20260622-001-fff:atom-0014
  - pldg-20260622-001-fff:atom-0015
  - pldg-20260622-001-fff:atom-0016
  - pldg-20260622-001-fff:atom-0017
  - pldg-20260622-001-fff:atom-0018
  - pldg-20260622-001-fff:atom-0019
  - pldg-20260622-001-fff:atom-0020
  - pldg-20260622-001-fff:atom-0026
  - pldg-20260622-001-fff:atom-0031
  - pldg-20260622-001-fff:atom-0034
  - pldg-20260622-001-fff:atom-0035
  - pldg-20260622-001-fff:atom-0036
  - pldg-20260622-001-fff:atom-0046
  - pldg-20260622-001-fff:atom-0047
  - pldg-20260622-001-fff:atom-0048
  - pldg-20260622-001-fff:atom-0049
  - pldg-20260622-001-fff:atom-0050
  - pldg-20260622-001-fff:atom-0060
  - pldg-20260622-001-fff:atom-0063
  - pldg-20260622-001-fff:atom-0076
  - pldg-20260622-001-fff:atom-0088
  - pldg-20260622-001-fff:atom-0090
  - pldg-20260622-001-fff:atom-0091
  - pldg-20260622-001-fff:atom-0092
  - pldg-20260622-001-fff:atom-0093
  - pldg-20260622-001-fff:atom-0094
  - pldg-20260622-001-fff:atom-0095
  - pldg-20260622-001-fff:state/doc_impact_matrix.json#DIM-001
  - pldg-20260622-001-fff:state/subagent_compile_proposals.json#Helmholtz
source_atom_ids: [atom-0007, atom-0011, atom-0014, atom-0015, atom-0016, atom-0017, atom-0018, atom-0019, atom-0020, atom-0026, atom-0031, atom-0034, atom-0035, atom-0036, atom-0046, atom-0047, atom-0048, atom-0049, atom-0050, atom-0060, atom-0063, atom-0076, atom-0088, atom-0090, atom-0091, atom-0092, atom-0093, atom-0094, atom-0095]
preserved_exact_tokens:
  - "native fff-inspired file discovery"
  - "DiscoveryService"
  - "discover_paths"
  - "Instant Grep"
  - "SparseNgramIndex"
  - "direct fff"
  - "OpenCode"
  - "PRD Builder"
  - "Planning Wizard"
  - "Chain Wizard"
  - "Plan Wizard"
negative_constraints:
  - Do not compile OpenCode or fff prose as product authority.
  - Do not create a second regex/content-search canon beside Instant Grep, grep, or codesearch.
  - Do not revive Chain Wizard, Plan Wizard, Requirements Doc Builder, or Start Chain as current product terms.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, production build tasks, Spec_Lock, shards, evidence, plan_graph, or auto_decisions from this compile.
owner_hints: [Plans/00-plans-index.md, Plans/Tools.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/FinalGUISpec.md]
```

## Ledger Compile Addendum - pldg-20260624-001-provider-updates

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260624-001-provider-updates` into this index. It registers owner routing only; detailed behavior remains owned by the referenced Plans docs. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### 0PI-061 - Provider Updates Owner Map And Retired Gemini CLI Anchor

```yaml
plan_unit_id: 0PI-061
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Provider updates from ledger pldg-20260624-001-provider-updates route to the existing provider owner docs instead of a new owner doc. Gemini CLI and gemini_cli are retired from active provider support and preserved only as compatibility/source-lineage tokens; Gemini Direct remains the API-key-backed direct provider; Antigravity CLI replaces Gemini CLI for the active CLI-backed Google/agent route. Provider support is now Provider -> models, with same-named models allowed under multiple provider entries, direct providers and CLI-backed providers kept separate, and coding-plan/provider-media rows marked green only from route-level E2E proof or explicit capability-gated/unverified status.
gui_related: false
gui_classification_reason: This is index owner routing and stale-anchor disposition, not visual presentation.
depends_on: [PLS-001, PDS-005]
unblocks: [MS-113, MA-062, CBP-019, MGAC-094, F3-400]
acceptance_criteria:
  - Gemini CLI appears only as retired/source-lineage/compatibility terminology after this compile.
  - Provider updates route to Models_System, Multi-Account, CLI_Bridged_Providers, Media_Generation_and_Capabilities, Contracts_V0, usage-feature, FinalGUISpec, Provider_OpenCode, BinaryLocator_Spec, Tools, Permissions_System, Runtime_Artifacts_Panel, and Project_Output_Artifacts as owners or consumers.
  - The index does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: provider_owner_routing_drift
reasoning_tier: high
context_scope: provider_updates_owner_map
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/CLI_Bridged_Providers.md
  - Plans/Media_Generation_and_Capabilities.md
  - Plans/Contracts_V0.md
  - Plans/usage-feature.md
node_compile_hint:
  mode: owner_map_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0005
  - pldg-20260624-001-provider-updates:atom-0015
  - pldg-20260624-001-provider-updates:atom-0016
  - pldg-20260624-001-provider-updates:atom-0024
  - pldg-20260624-001-provider-updates:atom-0025
  - pldg-20260624-001-provider-updates:atom-0115
  - pldg-20260624-001-provider-updates:atom-0123
source_atom_ids: [atom-0005, atom-0015, atom-0016, atom-0024, atom-0025, atom-0115, atom-0123]
decision_refs: [dec-0002, dec-0004, dec-0005, dec-0008, dec-0034]
correction_refs: [corr-0001, corr-0003, corr-0012]
preserved_exact_tokens:
  - "Kill Gemini cli support"
  - "it’s being turned off, so no one can use it"
  - "It has to be replaced by antigravity"
  - "No, kill Gemini completely"
  - "Gemini direct provider via api is ok to keep"
  - "Provider -> models"
  - "gemini_cli"
  - "Gemini CLI"
  - "GEMINI_CLI_HOME"
  - "exactly 7 provider entries"
  - "platform_specs.rs"
  - "compatibility-only"
  - "retired-token"
negative_constraints:
  - Do not preserve Gemini CLI as active provider support.
  - Do not silently alias gemini_cli to antigravity_cli.
  - Do not collapse provider/model identity across providers that expose the same model name.
  - Do not rely on removed Rust/Iced or platform_specs.rs anchors as implementation authority.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/CLI_Bridged_Providers.md
  - Plans/Multi-Account.md
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/usage-feature.md
  - Plans/Media_Generation_and_Capabilities.md
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### 0PI-062 - Miscellaneous History Vision Bridge Teach Owner Map

```yaml
plan_unit_id: 0PI-062
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: The miscellaneous feature ledger pldg-20260626-001-feature-name compiles into existing owner docs
  rather than a new feature owner doc. Historical wizard-created PRD/Plan documents and historical Orchestrator
  runs route through Orchestrator History, history projection/storage, output/export, runtime artifact, permission,
  command, and testing owners. The PM-native vision_bridge / see_image capability routes through Tools, Prompt Pipeline,
  Models, Media Capabilities, Permissions, FileSafe, Runtime Artifacts, Assistant Chat, usage, OpenCode-provider
  lineage, and tests. Teach is the feature and Teacher is the Persona used by it; its threaded guidance, model setting,
  PM knowledge substrate, help/glossary content, guided GUI, command invocation, memory capture, handoff, and tests
  route to the existing chat/persona/model/prompt/GUI/command/storage/glossary/testing owners. PMConcept.html is
  source-lineage only and must not become final UI canon.
gui_related: false
gui_classification_reason: Owner routing and compile registration are index/governance metadata, not GUI implementation.
depends_on:
- PDS-005
- PLS-011
unblocks:
- OP-026
- T-165
- ACD-426
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: owner_routing_drift
reasoning_tier: high
context_scope: misc_history_vision_teach_owner_map
implementation_surfaces:
- Plans/00-plans-index.md
node_compile_hint:
  mode: owner_map_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0007
- pldg-20260626-001-feature-name:atom-0008
- pldg-20260626-001-feature-name:atom-0009
- pldg-20260626-001-feature-name:atom-0069
- pldg-20260626-001-feature-name:atom-0090
- pldg-20260626-001-feature-name:atom-0150
- pldg-20260626-001-feature-name:atom-0151
- pldg-20260626-001-feature-name:atom-0152
- pldg-20260626-001-feature-name:atom-0153
- pldg-20260626-001-feature-name:atom-0154
- chat:misc-history-scope
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Orchestrator_Page.md
- chat:opencode-see-image-request
- chat:teacher-feature-initial-framing
- chat:teach-teacher-correction
- Plans/Personas.md#RESERVED-PERSONAS
- Plans/Personas.md#CORE-PERSONA-CATALOG
- Plans/assistant-chat-design.md#6-Teach
- chat:teach-bundle-accepted-pmconcept-reference
- Concepts/PMConcept.html
- chat:assistant-chat-threads-modeled-in-concept
- Concepts/PMConcept.html#chat-panel
- Concepts/PMConcept.html#chat-thread-sidebar
- Concepts/PMConcept.html#switchToChatThread
- chat:pmconcept-gui-reference
- Concepts/PMConcept.html#orch-tab-history
- Concepts/PMConcept.html#orch-panel-history
- Concepts/PMConcept.html#Screenshot-to-Chat
- Concepts/PMConcept.html#composer-chip
- Concepts/PMConcept.html#activity-card
- Concepts/PMConcept.html#requested-effective-model
- "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
source_atom_ids:
- atom-0007
- atom-0008
- atom-0009
- atom-0069
- atom-0090
- atom-0150
- atom-0151
- atom-0152
- atom-0153
- atom-0154
decision_refs:
- dec-0002
- dec-0014
- dec-0018
- dec-0020
- dec-0024
correction_refs:
- corr-0001
preserved_exact_tokens:
- a bunch of miscellaneous things
- The fist one
- see historical documents that are made
- by documents I mean the plans and PRD docs that are created by the wizard
- plans and PRD docs
- created by the wizard
- historical orchestrator runs in PM
- historical orchestrator runs
- opencode-see-image
- see_image
- models models without vision
- adopt it to PM
- image
- screenshot
- Teach feature
- Teacher persona
- Teacher is also a persona(used for the teacher feature)
- requested_persona
- effective_persona
- For the Gui
- PMConcept.html
- That isnt the final form
- just a concept
- will give you an idea
- figure the gui out for these features
- The assistant chat window and threads are modeled in the concept too.
- Assistant Chat
- Teacher
- thread
- persona
- help icon
- new thread
- Orchestrator page
- History
- tab
- Progress
- Plan Compile
- Node Graph
- Evidence
- Ledger
- Screenshot to Chat
- composer-chip
- activity-card
- Requested Model
- Effective Model
- inspect/rerun
- provider/model disclosure
- dense workbench
- activity rail
- page tabs
- resizable chat panel
- floating chat
- compact chips
- role badges
- runtime popovers
- activity cards
negative_constraints:
  - "Do not treat later miscellaneous items as already specified by this first item."
  - "Do not collapse PRD Builder outputs, Planning Wizard outputs, Plan packs, and runtime artifacts into an anonymous flat document list."
  - "Do not treat mutable draft projections as the same thing as immutable approved packs or historical snapshots."
  - "Do not show historical runs as ambiguous text summaries without stable run identity."
  - "Do not lose links to artifacts, evidence, ledger records, usage, or receipts when a run becomes historical."
  - "Do not let non-vision models guess image contents when a bridge is available."
  - "Do not treat image input as image generation."
  - "Do not compile this requirement to canonical Plans without a future explicit compile request."
  - "Do not introduce `requested_persona_id` or `effective_persona_id` as canonical fields; those are stale aliases in Personas.md."
  - "Do not make Teacher a hidden subagent for this feature; existing Plans say `teacher` is user-facing and not subagent-only."
  - "Do not treat PMConcept.html as final or canonical UI truth."
  - "Do not copy the concept HTML/CSS directly into canonical Plans or implementation."
  - "Do not let the concept override accepted ledger decisions or canonical Plans owner docs during a future compile."
  - "Do not invent a separate Teach-only chat surface when the Assistant Chat thread model can carry Teacher."
  - "Keep Teacher Persona/model and capacity/cost/compaction information when launching from Help or a summon; ordinary PM task evidence stays attributable, without memory-use citations, context inspection or per-run source receipts."
  - "Do not hide thread state such as working, unread, blocked, degraded, draft, archived, or handoff state when relevant."
  - "Do not use PMConcept History table columns as the final complete schema when accepted ledger History atoms specify deeper document/run/package comparison."
  - "Do not let concept-only tab naming override future canonical owner placement."
  - "Do not make vision bridge artifacts feel like detached plugin output."
  - "Do not hide requested/effective model or fallback state when the bridge uses a separate vision-capable route."
  - "Do not replace accepted PM-owned permission/disclosure behavior with PMConcept demo-only controls."
  - "Do not freeze PMConcept colors, CSS, demo data, or HTML class names as canonical implementation details."
  - "Do not use PMConcept visual inspiration to skip responsive, accessibility, overflow, or actual Slint/Rust feasibility checks."
owner_hints:
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Orchestrator_Page.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Models_System.md
- Plans/Prompt_Pipeline.md
- Plans/Tools.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Personas.md
- Plans/UI_Command_Catalog.md
- Plans/Permissions_System.md
compatibility_only_notes:
- Concept/source-lineage references are preserved for routing and audit only; they do not make external plugins
  or PMConcept.html canonical implementation source.
```

## Ledger Compile Addendum - pldg-20260627-001-feature-intake

This addendum records the owner-map impact of compiling bootstrap ledger `pldg-20260627-001-feature-intake`. Product requirements remain in the owner docs listed by the PlanUnit index. This addendum does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### 0PI-063 - Miscellaneous Feature Intake Compile Owner Map

```yaml
plan_unit_id: 0PI-063
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  Bootstrap ledger pldg-20260627-001-feature-intake compiled four miscellaneous feature lanes into canonical owner docs:
  inline visualizer v2, notifications/sounds, manual compaction readiness, and default-on user-disableable DRY Method.
  The live owner docs are assistant-chat-design, FinalGUISpec, storage-plan, Permissions_System, Runtime_Artifacts_Panel,
  Automated_Testing_System, Contracts_V0, UI_Command_Catalog, Wiring_Matrix, agent-rules-context, Prompt_Pipeline,
  DRY_Rules, Decision_Policy, orchestrator-subagent-integration, interview-subagent-integration, and usage-feature.
  Plans/newfeatures.md, PeonPing/OpenPeon references, and external provider docs remain source-lineage or compatibility
  references only unless a live owner PlanUnit says otherwise.
gui_related: false
gui_classification_reason: This index entry records owner routing and compile lineage; GUI behavior is owned by the referenced GUI PlanUnits.
depends_on: []
unblocks: []
acceptance_criteria:
  - The index identifies each compiled lane and the canonical owner-doc set.
  - Source-lineage-only materials are not treated as live product owners.
  - No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - git diff --check
risk_class: owner_map_drift
reasoning_tier: standard
context_scope: miscellaneous_feature_intake_compile_owner_map
implementation_surfaces:
  - Plans/00-plans-index.md
node_compile_hint:
  mode: miscellaneous_feature_intake_owner_map
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/source_compile_readiness_integration_matrix_20260628.json
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/implementation_readiness_fourth_recheck_20260628.json
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/current.json
preserved_exact_tokens:
  - "inline visualizer v2"
  - "notifications"
  - "toast"
  - "Slack"
  - "Discord"
  - "sound"
  - "ntfy"
  - "Pushover"
  - "Telegram"
  - "Compact Now"
  - "using the dry method"
  - "default"
  - "the user can turn it off"
  - "Plans/newfeatures.md"
  - "PeonPing"
  - "OpenPeon"
negative_constraints:
  - Do not treat Plans/newfeatures.md as a live owner for these compiled lanes.
  - Do not treat PeonPing/OpenPeon compatibility references as bundled assets or runtime imports.
  - Do not call this compile governance sealed until an explicit governance seal phase refreshes generated governance artifacts.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/assistant-chat-design.md
  - Plans/FinalGUISpec.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Automated_Testing_System.md
  - Plans/Contracts_V0.md
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/agent-rules-context.md
  - Plans/Prompt_Pipeline.md
  - Plans/DRY_Rules.md
  - Plans/Decision_Policy.md
  - Plans/orchestrator-subagent-integration.md
  - Plans/interview-subagent-integration.md
  - Plans/usage-feature.md
```

## Ledger Compile Addendum - pldg-20260629-001-feature-name

This addendum registers the Free Models compile owner map. It does not create WorkNodes, NodeSeeds, executable queues, generated governance artifacts, or implementation files.

### 0PI-064 - Free Models Compile Owner Map

```yaml
plan_unit_id: 0PI-064
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The Free Models ledger compiles into existing owner docs rather than a new Free Models plan doc. Models_System owns provider/model wrapper identity, Auto Apply source/cadence/runtime-adapter policy, top-10 precedence, and availability reason semantics. Multi-Account owns underlying provider/account setup and shared pressure/cooldown. usage-feature owns paid/costed fallback gates, Usage receipts, and immutable request provenance. Contracts_V0 owns import, adapter, identity, and route eligibility contracts. storage-plan owns import snapshots, aliases, currentness, activation/quarantine/rollback, and diagnostics storage. Permissions_System owns source trust, credential custody, probe, and live-call authority. FileSafe owns upstream side-effect blocking. FinalGUISpec owns visible catalog/settings/top-10/setup/update UX. Runtime_Artifacts_Panel owns diagnostic and provenance projections. Executor_Protocol owns dispatch fallback, in-flight isolation, and adapter activation. Prompt_Pipeline owns requested/effective route snapshot handoff. Provider_OpenCode remains adjacent/reference-only unless a concrete OpenCode-specific Free Models hook is later accepted.
gui_related: false
gui_classification_reason: This index entry records owner routing and compile lineage; GUI behavior is owned by referenced GUI PlanUnits.
depends_on: []
unblocks: []
acceptance_criteria:
  - The index records the canonical owner-doc set for Free Models.
  - Provider_OpenCode is explicitly adjacent/reference-only for this compile.
  - No new Free Models owner doc, WorkNodes, NodeSeeds, executable queues, generated governance artifacts, or implementation files are created.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - git diff --check
risk_class: owner_map_drift
reasoning_tier: standard
context_scope: free_models_compile_owner_map
implementation_surfaces:
  - Plans/00-plans-index.md
node_compile_hint:
  mode: free_models_owner_map
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/state/current.json
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/state/handoff.json
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_upstream_inspection_20260629.json
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_temp_checkout_inspection_20260629.json
source_atom_ids: [atom-0268, atom-0272, atom-0273, atom-0274, atom-0297, atom-0298]
preserved_exact_tokens:
  - "Free Models"
  - "Provider_OpenCode adjacent/reference-only"
  - "Do not compile Free Models ownership into Provider_OpenCode by default"
  - "No canonical Plans, PlanUnit index, governance, WorkNode, NodeSeed, executable queue, runtime/build, or implementation artifacts were touched"
negative_constraints:
  - Do not compile Free Models ownership into Provider_OpenCode by default; keep Provider_OpenCode adjacent/reference-only unless a concrete hook is later accepted.
  - Do not call this compile governance sealed until an explicit governance seal phase refreshes generated governance artifacts.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/FinalGUISpec.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Executor_Protocol.md
  - Plans/Prompt_Pipeline.md
  - Plans/FileSafe.md
```

## Ledger Compile Addendum - pldg-20260630-001-feature-intake

This addendum registers the containerized-hosts compile owner map. It does not create WorkNodes, NodeSeeds, executable queues, generated governance artifacts, implementation files, runtime dispatch, production build tasks, or a governance seal.

### 0PI-065 - Containerized Hosts Compile Owner Map

```yaml
plan_unit_id: 0PI-065
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The containerized-hosts ledger compiles into existing owner docs rather than a new Coasts or Hosts plan doc.
  Containers_Registry_and_Unraid owns PM-native containerized-host capability, Docker Manager ownership, the
  RuntimeHostFamilyProfile whole-MVP matrix, and Docker/Hosts operational boundaries. Contracts_V0 owns
  host_capability_ref, host_profile_id, host instance/assignment/receipt/blocker envelopes, HostCapabilityCommand,
  and HostOperationRequest. storage-plan owns persisted host profile, instance, assignment, build artifact,
  port_access_record, receipt, projection, cleanup, and retention records. Permissions_System and FileSafe own host
  trust, approval, secret, mount, network, Docker socket, remote-side-effect, and FileSafe gates. Automated_Testing_System
  owns the containerized-host adapter, Compose-primary test path, and TestRunReceipt proof fields. Executor_Protocol,
  Run_Modes, Tools, orchestrator-subagent-integration, assistant-chat-design, Orchestrator_Page, Run_Graph_View,
  FinalGUISpec, UI_Command_Catalog, and Runtime_Artifacts_Panel consume those owner contracts for execution lanes,
  agent use, visible readiness, routed Docker/Hosts navigation, command envelopes, and evidence projection without
  becoming host mutation authorities.
gui_related: false
gui_classification_reason: This index entry records owner routing and compile lineage; GUI behavior is owned by referenced GUI PlanUnits.
depends_on: [PDS-003, PNC-001]
unblocks: []
acceptance_criteria:
  - Containerized-hosts ownership is registered without creating a separate Coasts website, a new Activity Bar slot, or a new owner doc.
  - "`Docker/Hosts` remains a routed primary-content page/lab opened from Docker Manager and cross-surface links while `docker_manager` remains the Activity Bar side-panel owner and command namespace."
  - Coasts and PMConcept.html remain source-lineage or directional evidence only.
  - No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260630-001-feature-intake
  - git diff --check
risk_class: owner_map_drift
reasoning_tier: standard
context_scope: containerized_hosts_compile_owner_map
implementation_surfaces:
  - Plans/00-plans-index.md
node_compile_hint:
  mode: containerized_hosts_owner_map
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/state/current.json
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/state/handoff.json
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0006
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0017
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0051
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0054
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0055
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0056
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0076
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/records/design_atoms.jsonl:atom-0082
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/implementation_readiness_hardening_20260701.json
  - Plans/ledgers/v2/pldg-20260630-001-feature-intake/source_shards/subagent_hardening_synthesis_20260701.json
source_atom_ids: [atom-0006, atom-0017, atom-0051, atom-0054, atom-0055, atom-0056, atom-0076, atom-0082]
decision_refs: [dec-0001, dec-0003, dec-0004, dec-0005, dec-0011, dec-0017, dec-0018, dec-0019, dec-0020]
preserved_exact_tokens:
  - "containerized hosts"
  - "Docker/Hosts"
  - "docker_manager"
  - "Activity Bar side-panel owner"
  - "routed primary-content page"
  - "Coasts source-lineage"
  - "PMConcept.html"
  - "whole thing for mvp"
  - "HostCapabilityCommand"
  - "RuntimeHostFamilyProfile"
negative_constraints:
  - Do not compile containerized-host ownership into a separate Coasts website, vendored Coasts daemon, new Hosts owner doc, new Activity Bar slot, or stale `newtools.md` owner bridge.
  - Do not promote Coasts runtime claims, PMConcept.html concept code, or ledger prose into product canon without PM-owned PlanUnits.
  - Do not call this compile governance sealed until an explicit governance seal phase refreshes generated governance artifacts.
owner_hints:
  - Plans/00-plans-index.md
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/FileSafe.md
  - Plans/Automated_Testing_System.md
  - Plans/Executor_Protocol.md
  - Plans/Run_Modes.md
  - Plans/Tools.md
  - Plans/orchestrator-subagent-integration.md
  - Plans/assistant-chat-design.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
  - Plans/FinalGUISpec.md
  - Plans/UI_Command_Catalog.md
  - Plans/Runtime_Artifacts_Panel.md
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. The ordinary compile did not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal; the later explicit seal phase refreshed generated governance/provenance artifacts without creating runtime or build artifacts.

### 0PI-066 - 0PI-066

```yaml
plan_unit_id: 0PI-066
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The external repo system-wide improvement import from pldg-20260703-001-feature-intake is routed to existing Puppet Master subsystem owners plus the new Release_Supply_Chain owner for release/install/provenance gaps. The compile preserves GUI-first/no-PM-CLI constraints, treats terminal/CLI lessons as GUI-native runtime/provider/tool/context/agent-control contracts, keeps imported rows source-lineage-backed rather than ledger-canonical, and creates no WorkNodes, NodeSeeds, executable queues, implementation files, or production build tasks during ordinary compile; the later explicit governance seal refreshes only generated governance/provenance artifacts.
gui_related: false
gui_classification_reason: Index owner-routing metadata, not direct GUI implementation.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- All 113 imported external repo rows and 5 import guardrails have a compiled PlanUnit or existing PlanUnit disposition.
- The 12 rows that arrived with empty target_docs are owner-adjudicated without asking row-by-row.
- Terminal lessons remain GUI-terminal/runtime contracts, not a Puppet Master CLI product surface.
- Only live Plans docs and allowed Plans/.plan_index outputs are changed during ordinary compile; the later explicit governance seal refreshes generated governance/provenance artifacts only.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- git diff --check
risk_class: owner_map_drift
reasoning_tier: high
context_scope: external_repo_system_wide_compile_owner_map
implementation_surfaces:
- Plans/00-plans-index.md
- Plans/00-plans-index.md
- Plans/Automated_Testing_System.md
- Plans/BinaryLocator_Spec.md
- Plans/CLI_Bridged_Providers.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/FileSafe.md
- Plans/FinalGUISpec.md
- Plans/GitHub_Integration.md
- Plans/Goal_Runtime_System.md
- Plans/MCP_Integration.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Models_System.md
- Plans/Multi-Account.md
- Plans/Permissions_System.md
- Plans/Plan_Document_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Planning_Ledger_System.md
- Plans/Plugins_System.md
- Plans/Prompt_Pipeline.md
- Plans/Provider_OpenCode.md
- Plans/Release_Supply_Chain.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
- Plans/Tools.md
- Plans/assistant-chat-design.md
- Plans/assistant-memory-subsystem.md
- Plans/storage-plan.md
- Plans/usage-feature.md
node_compile_hint:
  mode: external_repo_system_wide_owner_map
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/state/current.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/state/handoff.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/import_completion_recheck_20260703.json
source_atom_ids:
- atom-0001
- atom-0002
- atom-0003
- atom-0004
- atom-0005
- atom-0006
- atom-0007
- atom-0008
- atom-0009
- atom-0010
- atom-0011
- atom-0012
- atom-0013
- atom-0014
- atom-0015
- atom-0016
- atom-0017
- atom-0018
- atom-0019
- atom-0020
- atom-0021
- atom-0022
- atom-0023
- atom-0024
- atom-0025
- atom-0026
- atom-0027
- atom-0028
- atom-0029
- atom-0030
- atom-0031
- atom-0032
- atom-0033
- atom-0034
- atom-0035
- atom-0036
- atom-0037
- atom-0038
- atom-0039
- atom-0040
- atom-0041
- atom-0042
- atom-0043
- atom-0044
- atom-0045
- atom-0046
- atom-0047
- atom-0048
- atom-0049
- atom-0050
- atom-0051
- atom-0052
- atom-0053
- atom-0054
- atom-0055
- atom-0056
- atom-0057
- atom-0058
- atom-0059
- atom-0060
- atom-0061
- atom-0062
- atom-0063
- atom-0064
- atom-0065
- atom-0066
- atom-0067
- atom-0068
- atom-0069
- atom-0070
- atom-0071
- atom-0072
- atom-0073
- atom-0074
- atom-0075
- atom-0076
- atom-0077
- atom-0078
- atom-0079
- atom-0080
- atom-0081
- atom-0082
- atom-0083
- atom-0084
- atom-0085
- atom-0086
- atom-0087
- atom-0088
- atom-0089
- atom-0090
- atom-0091
- atom-0092
- atom-0093
- atom-0094
- atom-0095
- atom-0096
- atom-0097
- atom-0098
- atom-0099
- atom-0100
- atom-0101
- atom-0102
- atom-0103
- atom-0104
- atom-0105
- atom-0106
- atom-0107
- atom-0108
- atom-0109
- atom-0110
- atom-0111
- atom-0112
- atom-0113
- atom-0114
- atom-0115
- atom-0116
- atom-0117
- atom-0118
- atom-0119
- atom-0120
- atom-0121
- atom-0122
decision_refs:
- dec-0002
- dec-0003
- dec-0004
preserved_exact_tokens:
- OpenCode v1/dev/beta
- OpenCode v2 specs
- Cline
- Agent Zero
- Pi
- OpenAI Codex
- Ghostty
- Warp
- tmux
- GUI-first
- not building a CLI
- ContextEpoch
- ProviderCapabilityEpoch
- ToolTurnSettlement
- AgentControlEnvelope
- TerminalBackpressureState
- Command approval is a GUI-visible lease
negative_constraints:
- Do not translate terminal/CLI lessons into a Puppet Master CLI product shape.
- Do not collapse the 113 imported rows into a vague summary.
- Do not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs during ordinary compile; refresh governance outputs only in an explicit seal phase.
owner_hints:
- Plans/00-plans-index.md
- Plans/Automated_Testing_System.md
- Plans/BinaryLocator_Spec.md
- Plans/CLI_Bridged_Providers.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/FileSafe.md
- Plans/FinalGUISpec.md
- Plans/GitHub_Integration.md
- Plans/Goal_Runtime_System.md
- Plans/MCP_Integration.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Models_System.md
- Plans/Multi-Account.md
- Plans/Permissions_System.md
- Plans/Plan_Document_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Planning_Ledger_System.md
- Plans/Plugins_System.md
- Plans/Prompt_Pipeline.md
- Plans/Provider_OpenCode.md
- Plans/Release_Supply_Chain.md
- Plans/Section15_MVP_Promoted_Features_Spec.md
- Plans/Tools.md
- Plans/assistant-chat-design.md
- Plans/assistant-memory-subsystem.md
- Plans/storage-plan.md
- Plans/usage-feature.md
```

### 0PI-067 - Shared Integration Runtime Owner Routing

```yaml
plan_unit_id: 0PI-067
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: Shared Integration Runtime is the sole owner for the 21 approved adopt-here shared-service rows; the remaining 142 rows retain their existing owners, domain semantics are not transferred, and the disposition register is routing evidence rather than product canon or implementation proof.
gui_related: false
gui_classification_reason: Index owner-routing metadata is not direct GUI behavior.
depends_on: [PDS-003, PNC-001, SIR-001]
unblocks: []
acceptance_criteria:
  - All 21 adopt-here rows route to Plans/Shared_Integration_Runtime.md as primary owner.
  - Former primary owners remain supporting domain owners or consumers.
  - The 142 non-adopted rows retain their approved owners and dispositions.
  - BSD, provider-first-acquisition, server-topology, and RuntimeResourceGovernor boundaries remain explicit.
  - This routing creates no WorkNodes, NodeSeeds, queues, runtime/code/build artifacts, or governance seal.
validation_surfaces: [runtime integration disposition validation, plan owner-routing audit]
risk_class: owner_map_drift
reasoning_tier: high
context_scope: remaining_runtime_integration_owner_map
implementation_surfaces: [Plans/00-plans-index.md, Plans/Shared_Integration_Runtime.md, Plans/runtime_integration_disposition.json]
node_compile_hint: {mode: shared_integration_runtime_owner_map, create_worknodes: false, create_nodeseeds: false}
source_lineage: [Plans/runtime_integration_disposition.json, PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13]
```

### 203-command Touch Closure owner map — 2026-09-01

The retained Settings, Onboarding/Doctor, Full Thread Performance,
Server-First/WAN/Backup, and Egolite/Browser/SCM packet wave now routes its final
203 previously unbound primary commands through eleven existing domain owners and
four central consumer/dispatch owners. Together with the earlier reconciled set,
every primary command row in the machine Touch Closure inventory is actionable
with static production-intent wiring and exactly one sole future-handler
identity except `cmd.artifacts.open_panel`, which remains the one explicitly
blocked false inventory token and has no production row. The same registry also
carries normalization-only aliases, typed local UI actions, and presentation
rows. The exact primary-command, alias, local-action, presentation, row,
profile, exclusion, and production-intent denominators are the ones
`scripts/pm-touch-closure-verify.py` resolves and reports; this map defers to
that report and carries no literal census.

Domain-owner routes are `Plans/Backup_Restore_System.md`,
`Plans/Forge_Integrations.md`, `Plans/Jujutsu_Integration.md`,
`Plans/Multi-Account_Connection_Spec.md`, `Plans/Named_Plan_System.md`,
`Plans/Remote_Access_System.md`,
`Plans/Section15_MVP_Promoted_Features_Spec.md`, `Plans/Server_System.md`,
`Plans/Shared_Integration_Runtime.md`, `Plans/Source_Control_System.md`, and
`Plans/Test_Capture_and_Motion_Evidence.md`. Central identity, reverse-consumer,
production-intent, and dispatch invariants remain in `Plans/Commands_System.md`,
`Plans/UI_Command_Catalog.md`, `Plans/Wiring_Matrix.md`, and
`Plans/UI_Wiring_Rules.md`. These are static canonical targets, not claims of
native handlers, runtime success, readiness, or Slint certification.

`Plans/touch_closure_action_sources.json`, owned by `Plans/UI_Wiring_Rules.md#UIW-017`, supplies the bounded static system-local, Guided Tour, and required Home layout action census for independent Touch discovery. Its action lists reference the existing semantic owners and are checked against their contracts, the command catalog, and the Touch crosswalk; the file grants no command, handler, runtime, or readiness authority. This live map registers it as a machine input.

### 0PI-068 - 203-Command Touch Closure Owner And Machine-Registry Map

```yaml
plan_unit_id: 0PI-068
unit_type: owner_map
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: >-
  The final 203-command packet closure routes through eleven named domain owners
  and four central consumer/dispatch owners while touch_closure.json remains a
  machine crosswalk rather than a new owner. In the resolved inventory every
  primary command is actionable with production-intent wiring and exactly one
  sole future handler except the one explicitly blocked without wiring; aliases,
  typed local UI actions, and presentation rows complete the registry over its
  production-intent entries. The primary-command, alias, local-action,
  presentation, row, profile, exclusion, and production-intent denominators are
  the ones scripts/pm-touch-closure-verify.py resolves and reports, and this map
  carries no literal census. Plans/touch_closure_action_sources.json is the
  UIW-017-owned bounded static action census for independent Touch discovery,
  registered here as a machine input without granting command, handler, runtime,
  or readiness authority.
  Dedicated server-gap and Touch Closure validators fail closed on drift. Every row remains
  static planning/contract evidence until independently implemented and verified.
gui_related: true
gui_classification_reason: The map routes every intended Settings, Onboarding, Doctor, PMConcept7, owner-workspace, palette, API, and headless consumer without taking presentation ownership.
split_recommended: false
depends_on: [0PI-067, C-051, DR-041, CV-326, ATS-042, CS-074, UCC-152, WM-051, UIW-017, SIR-031, RAS-013]
unblocks: []
acceptance_criteria:
  - "All eleven domain-owner documents and all four central owner documents are explicitly indexed and dependency-closed."
  - "Plans/touch_closure_action_sources.json is registered as the UIW-017-owned independent static action census; its semantic-owner references and bounded discovery role remain explicit."
  - "Plans/Multi-Account_Connection_Spec.md is an explicit indexed owner path rather than an implicit command-row reference."
  - "The primary-command, alias, local-action, presentation-row, total-row, profile, and production-intent denominators are read from the report scripts/pm-touch-closure-verify.py emits; exactly one primary command is blocked and every other one is actionable, and no literal census is carried in canon."
  - "Every actionable primary command has exactly one production-intent route and one sole future-handler identity; the blocked token has neither."
  - "Both dedicated validators are standalone and named in run-gates and audit-governance."
  - "No static target, schema, fixture, registry, concept simulation, or browser result is represented as native runtime or Slint certification."
validation_surfaces:
  - python3 scripts/pm-server-command-gap-verify.py --json
  - python3 scripts/pm-touch-closure-verify.py --json
  - python3 scripts/pm-plans-verify.py validate-server-command-gap
  - python3 scripts/pm-plans-verify.py validate-touch-closure
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
risk_class: packet_owner_map_or_denominator_drift
reasoning_tier: high
context_scope: final_packet_command_touch_closure_owner_map
implementation_surfaces:
  - Plans/00-plans-index.md
  - Plans/Backup_Restore_System.md
  - Plans/Forge_Integrations.md
  - Plans/Jujutsu_Integration.md
  - Plans/Multi-Account_Connection_Spec.md
  - Plans/Named_Plan_System.md
  - Plans/Remote_Access_System.md
  - Plans/Section15_MVP_Promoted_Features_Spec.md
  - Plans/Server_System.md
  - Plans/Shared_Integration_Runtime.md
  - Plans/Source_Control_System.md
  - Plans/Test_Capture_and_Motion_Evidence.md
  - Plans/Commands_System.md
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/UI_Wiring_Rules.md
  - Plans/touch_closure.json
  - Plans/touch_closure_action_sources.json
  - Plans/Wiring_Matrix.production.json
node_compile_hint: {mode: static_owner_and_machine_registry_map, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Crosswalk.md#c-051---touch-closure-authority-and-consumer-routing
  - Plans/Contracts_V0.md#cv-326---touch-closure-registry-and-static-production-intent-boundary
  - Plans/Automated_Testing_System.md#ats-042---touch-and-server-command-gap-aggregate-gates
  - Plans/server_command_gap_adjudication.json
  - Plans/touch_closure.json
preserved_exact_tokens: [Plans/Multi-Account_Connection_Spec.md, cmd.artifacts.open_panel, Plans/touch_closure_action_sources.json]
negative_constraints:
  - "Do not create a new aggregate runtime owner from this cross-document map."
  - "Do not wire the blocked false-inventory token or normalization-only aliases as peers."
  - "Do not infer native implementation, runtime success, readiness, or Slint certification from static closure."
  - "Do not restore a literal Touch Closure census to this map; the denominators belong to scripts/pm-touch-closure-verify.py."
owner_hints: [Plans/00-plans-index.md, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.md, Plans/UI_Wiring_Rules.md]
```

### PMConcept7 tweak wave 8 — 2026-08-15 (kebab ink canon, chat dock back, drag snap, scroll kill)

**Source lineage only (DL-260/DL-280):** This dated wave record describes the retired browser concept. Its selectors, functions, classes, style variables and implementation repairs impose no current product work or validation obligation. Current product behavior remains with the referenced live owner units.

Four re-diagnosed behaviors sealed with dated wave-8 dispositions; the user
rejected all four wave-7 items and each re-diagnosis found wave 7 had missed
the real mechanism, so several wave-7 claims are superseded:

- `Plans/FinalGUISpec.md` — F3-HOME-003: kebab geometry canon — the seat is
  derived from the glyph's INK, which sits at button-local top + 10 px (about
  5 px of glyph-free padding above and below the dots), so wave-7's
  `editor_panel` top 10 px actually seated the ink at surface-y 20, three
  below the 35 px strip's tab-label line at 17. Superseded to `editor_panel`
  `top: 6px` (ink 16) and dashboard `top: 2px; right: 13px` (ink 12, three
  above the 31 px header's title line at 15); `right: 13px` and the 34 px
  dashboard-actions margin are unchanged, and the grip hit-triangle
  concession is confined to glyph-free padding (about 50 px² editor, about
  4 px² dashboard). Also F3-HOME-003: floating Chat regains a `Dock back`
  row, reversing wave 7's retirement while keeping wave 7's single-menu
  exception — the T20 kebab stays skipped for chat and the row is injected
  into the BASE `.pm6-chat-more-menu`
  (`button.pm6-chat-more-item`, `data-pm-home-chat-row="redock"`, inline
  currentColor SVG, before `.closeChatBtn`), shown only while the host is
  `floating` with the base `.popOutBtn` hidden; the capture listener handles
  it ahead of `[data-pm-home-action]`, calls
  `moveSurface("chat", last_docked_host || "home_main")` and deliberately
  does not stop propagation so the base handler still closes the menu. No new
  command id — the move emits the existing `cmd.panel.redock`. F3-421 and
  F3-505: the snap-while-dragging EDSHAPE contract — wave 7's drag-cover fix
  (opacity 1, silhouette at z 39) stands but was incomplete; the residue was
  the GRAB-SPRING, since grabbing a non-active tab flips the active key and
  sprang the plate ~12 frames while the carried tab paints nothing, with
  sub-0.5 px moves parking in the spring-preservation early return. Any sync
  while the strip holds `.tab.dragging` now snaps in-frame (worst lag 0.00 px
  over 2,615 slow-drag samples; selection springs still travel 18 monotonic
  intermediates), plus a glass drag-scoped plate frost at opacity .92 that is
  deliberately not a backdrop blur (T16 count pin stays 134). F3-503: Home
  scroll kill, corrected mechanism — wave 7's `overflow-x: clip` claim is
  false because clip beside `overflow-y: auto` COMPUTES to hidden (CSS
  Overflow 3 §3.1), so hosts stayed scroll containers (programmatic
  scrollLeft moved 12 px) and Safari ≤ 15 drops clip outright. The overflow
  is removed at its three measured sources instead — empty-dock `padding: 0`
  (8 px), a zero-extent PM_EDGE band guard (22 px) and home_main's pairless
  last divider (12 px) — with a both-axes clip belt on the workspace, the
  host grid and `#panel-dashboard.pm-home-owned`, ID-anchored zero-width host
  scrollbars replacing wave 7's `scrollbar-color` rule, and a documented
  sub-1320 px `overflow-x: auto` reachability exception. Wave 7's blame on
  the tab silhouette is retired: its flare box overhangs the START edge,
  which does not count toward scrollWidth in LTR.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — kebab rule
  amended (ink canon, corrected chat clause), scroll rule rewritten with the
  wave-8 supersession, one new rule added for the floating-chat Dock back row
  (18 → 19), `[data-pm-home-chat-row]` added to the semantic selector
  families, and the artifact plus T20 source hashes recomputed.

Artifact sha256 213a3ee9 (3,619,880 bytes) on repinned base 3d82a850
(== PMConcept6.html); receipt 8da26442 (base_pin_ok, 20/20 transforms,
gates_all_pass, zero page errors on load). Live matrix 32/32 checks, 72/72
captures, 0 runtime-error cases, PASS. Governance: seal row
`dec-2026-08-15-pm7-tweak-wave-8`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-8-2026-08-15/`. No new command IDs, no wiring
row changes, no storage shape changes; census unchanged at 56 home rows (the
Dock back row dispatches the existing `cmd.panel.redock` from an existing
surface). No WorkNodes, NodeSeeds, executable queues, final node manifests,
or production build tasks were created.

### PMConcept7 tweak wave 7 — 2026-08-14 (kebab seats, chat menu, drag occlusion, scroll lock)

**Source lineage only (DL-260/DL-280):** This dated wave record describes the retired browser concept. Its selectors, functions, classes, style variables and implementation repairs impose no current product work or validation obligation. Current product behavior remains with the referenced live owner units.

Four verified behaviors sealed with dated wave-7 dispositions:

- `Plans/FinalGUISpec.md` — F3-HOME-003: per-kind kebab seats (editor_panel top
  10 px against the 35 px strip; dashboard top 5 px / right 13 px against the
  31 px header, the right shift clearing the grip's clip-path hit triangle;
  34 px dashboard-actions margin; kind attribute value `editor_panel`), and
  Chat becomes the uniform-kebab exception — attachSurfaceControls skips and
  removes the T20 kebab for chat, the base chat header menu
  (Duplicate/Archive/Pop out/Close) is Chat's single more-options, the
  chat-only Dock Back row is retired (grip-drag re-dock covers it), and Pop
  Out still routes through the T20 float guard (host becomes floating,
  #floatingChat never displays, exactly one chat). F3-421: the dragged tab
  covers tabs it passes — opacity re-tuned .92 to 1 and the silhouette lifts
  to z 39 during a live drag (above neighbour labels z 1, below the carried
  label z 40), watched at 3x zoom. F3-503: Home screen scroll lock —
  overflow-x clip / overflow-y auto / overscroll-behavior none on the
  attribute-doubled .pm-home-host[data-pm-home-host] selector (required
  because scroll-frost enrolment stamps the base pm6-bottom-scroll overflow
  rule onto hosts at runtime); zero horizontal scrollLeft, no gutters,
  vertical intact.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — kebab rule
  amended (chat exception, per-kind seats), scroll-lock rule added, artifact
  and source hashes recomputed.

Artifact sha256 8ab40669 (3,612,010 bytes) on repinned base 33d5ed89
(== PMConcept6.html); receipt 92f0ef8c (base_pin_ok, 20/20 transforms,
gates_all_pass, zero page errors on load). Governance: seal row
`dec-2026-08-14-pm7-tweak-wave-7`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-7-2026-08-14/`. No new command IDs, no wiring
row changes, no storage shape changes; census unchanged at 56 home rows.

### PMConcept7 tweak wave 6 — 2026-08-14 (silhouette path canon)

Silhouette reconstruction wave, sealed with dated wave-6 dispositions in
F3-505:

- Construction canon: ONE JS-composed clip-path path() per frame —
  superellipse-approximating crown cubics (handle factor 0.5523 + 0.35 x
  progress) and per-side ogee descents (concave flare shoulder-max x p into
  convex neck canvas-max x p, tangent on the canvas line). Retires the
  border-radius crown, the engine-split corner-shape/superellipse @supports
  blocks (Chromium-only — the recorded motivation), the masked shoulder
  pseudos, and the glass three-edge inset bevel (now a 1 px --glass-edge crown
  strip clipped by the same path). Identical Safari/Chromium rendering.
- Morph gap canon (measured against the reference explainer's debug HUD):
  linear progress = clamp(gap/20 px, 0, 1); canvas-neck to shoulder-flare
  ratio 10:8; per-side gap to the NEAREST CONTACT (static strip content-box
  edge or adjacent tab's transform-free layout edge); strip-end caps key off
  the strip box only. The first/last-laid-tab gap track is retired (froze the
  morph on end-tab drags; wobbled under FLIP).
- Glass-dark --ed-rail-solid deepened via a 55 percent black canvas-bg mix
  (measured: ~1 sRGB channel level before, 16 levels after).
- Retro tab-motion bake-off: three EXPERIMENTAL pane-gated prototypes
  (phosphor/crt/dos via data-retro-motion on panes 1/2/3, pane 3 lazily
  stamped on first retro activation). RESOLVED same day (third follow-up,
  user decision): all three are canon as a rotating shuffle-bag trio (fair
  rotation, no immediate repeats) on every selection click and reorder
  gesture; pane gates removed everywhere; effects cover all editor strips
  plus the dashboard strip under retro; steady state is the standard retro
  active ring (phosphor 650 ms solid-hold fade, CRT 500 ms scanline-hold
  fade); phosphor/dos reorder glides quantize to 8 px cells, crt glides
  smooth; reduced motion suppresses all of it. The same follow-up corrected
  the silhouette canon: the tab side is a single concave quarter-arc
  (standard kappa, radius = shoulder token x per-side progress) with the
  convex canvas radius exclusive to the strip-end caps; both ogee
  constructions are retired as a misreading of the reference.

`Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` re-pinned to
artifact 22fb085d (3,610,186 bytes) on repinned base f638a30b; T20 source
unchanged this wave (4fa0a286). Governance: seal row
`dec-2026-08-14-pm7-tweak-wave-6`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-6-2026-08-14/`. No new command IDs, no wiring
row changes, no storage shape changes; this wave creates no WorkNodes,
NodeSeeds, executable queues, implementation files, runtime artifacts, or
production build tasks.

### PMConcept7 tweak wave 4 — 2026-08-13 (fourth same-day wave)

Three user-reported defects fixed, live-reproduced before and re-verified after;
sealed with dated wave-4 dispositions. Owner-doc changes:

- `Plans/FinalGUISpec.md` — F3-HOME-001: browser-in-panel deactivation is
  model-first (`deactivateBrowserProjection` clears the persisted
  browser-active domain ref; root cause recorded: restoreOwnerRefs resurrected
  the stale flag on every commit, making cmd.terminal.split_pane appear to have
  editor side-effects; mountActiveBrowser enforces a single active tab and
  un-hides a chip-collapsed browser tab). F3-503: host targeting is latch-based
  and purely geometric (buildDockLatch entry/exit bands frozen at pickup, 44 px
  exit slack; elementsFromPoint retired from drop-target resolution with the
  measured starvation loop recorded — ~9 Hz dock flapping reduced to one host
  transition and one track opening per approach; the wave-3 two-frame
  hysteresis stays for slot flapping). F3-421: HTML5 DnD tab reorder retired
  (with the wave-3 attached-ghost Safari shim) for a pointer-capture gesture —
  gesture-scoped window listeners, 4 px threshold, 1:1 translateX glide,
  220 ms neighbour FLIP, 200 ms low-bounce settle, model re-render at
  settle-end; Safari root causes and the lostpointercapture-on-reparent trap
  recorded; .tab.dragging at .92 opacity / z 40; T07 pointermove pin untouched.
- `Plans/UI_Wiring_Rules.md` — §0.1 concept-input note extended.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — interaction
  rules re-amended; artifact and source hashes recomputed (census unchanged at
  56 home rows).
- `Plans/GUI_Rebuild_Requirements_Checklist.md` — reorder/targeting/browser
  rows updated.

Governance: seal row `dec-2026-08-13-pm7-tweak-wave-4`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-4-2026-08-13/`. No new command IDs, no wiring
row changes, no storage shape changes; this wave creates no WorkNodes,
NodeSeeds, executable queues, implementation files, runtime artifacts, or
production build tasks.

### PMConcept7 tweak wave 3 — 2026-08-13 (third same-day wave)

**Source lineage only (DL-260/DL-280):** This dated wave record describes the retired browser concept. Its selectors, functions, classes, style variables and implementation repairs impose no current product work or validation obligation. Current product behavior remains with the referenced live owner units.

Third same-day wave over the tweak-wave-2 canon, with dated wave-3
dispositions. Owner-doc changes:

- `Plans/FinalGUISpec.md` — F3-421: the overflow chip always sits immediately
  left of the actions cluster, fitting is live on tab add/remove, a newly
  opened overflowing tab stays visible (displacing the chip-adjacent
  non-active tab into the picker), and tab drag-reorder is animated
  (suppressed native ghost, transform-only pointer tracking, ~140 ms neighbour
  FLIP, reduced-motion instant, silhouette glued to the insertion slot).
  F3-505: theme skin tokens (--ed-shape-outline, --ed-shape-crown/-h,
  --ed-tab-inactive-ring/+radius; retro hard outline with square inactive
  rings, basic 2 px accent-blue crown at 9 px radius, glass three-edge bevel
  with rail alpha re-tuned 88 → 84), and the editor minimap becomes the only
  code-pane scrollbar (native bars suppressed, margin-aligned band; the wave-2
  scrollbar-track-margin exclusion is retired). F3-HOME-002 + F3-503: two-frame
  drop-target hysteresis, mid-FLIP hit-test exclusion (data-pm-home-flip),
  movement-gated auto-scroll, proportional-projected-width placeholder
  (mirroring normalizeMainRowBases), and PM_EDGE deferral widened to all Home
  gestures. F3-HOME-003: the kebab is a vertical-dots 16 by 20 control at the
  surface's right edge below the grip (out of the head rows; stray terminal
  control strip removed); spacing re-tuned to 2 px vertical via
  --pm-home-pad-y/--pm-home-gap-y with 4 px sides; terminal empty-section
  guidance truth-gated by data-pm-term-empty and restoreOwnerRefs never drops
  section records.
- `Plans/Wiring_Matrix.production.json` — the 14 kebab-anchored option rows
  carry the new kebab location/geometry; census unchanged at 56 home rows.
- `Plans/UI_Wiring_Rules.md` — §0.1 concept-input note extended.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — interaction
  rules re-amended; artifact and source hashes recomputed.
- `Plans/GUI_Rebuild_Requirements_Checklist.md` — chip/reorder/minimap/kebab/
  spacing/terminal rows updated.

Governance: seal row `dec-2026-08-13-pm7-tweak-wave-3`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-3-2026-08-13/`. No new command IDs, no storage
shape changes; this wave creates no WorkNodes, NodeSeeds, executable queues,
implementation files, runtime artifacts, or production build tasks.

### PMConcept7 tweak wave 2 — 2026-08-13 (same-day follow-up)

Same-day follow-up to the workspace repair below; several of that wave's canon
decisions are REVERSED with explicit dated tweak-wave dispositions. Owner-doc
changes:

- `Plans/FinalGUISpec.md` — F3-HOME-003 + F3-502: the grab handle becomes a
  small lines-only glyph (two diagonal strokes, 18 px hit triangle) at the
  surface's TOP-RIGHT corner, retiring the same-day 28 px top-left corner
  triangle; the kebab Placement section/hint is retired; the top-bar Collapse
  row becomes a TOGGLE with a runtime Expand Bottom Terminal relabel, retiring
  the one-way contract. F3-HOME-001: dock_right spans the full workspace height
  ("top top right" / "left main right" / "bottom bottom right"). F3-HOME-002 +
  F3-503: the drop preview projects TARGET geometry (retiring the same-day
  pickup-footprint preview) with pickup-band and preview-capture guards, and
  row-axis docks gain a full-width track handle writing the new persisted
  size.cross_basis_px field (host-max semantics, host-band clamped, migrated
  from basis_px) alongside within-row pair transfer. F3-505: progress-driven
  silhouette redesign (JS writes --ed-lp/--ed-rp, CSS derives radii; 13 px
  theme-tunable crown, 12 px shoulder/canvas radii retiring the 10/8 maxima;
  40/36 px strips; flush-left tabs; corner caps; per-theme skins) and the
  dashboard tab strip enrolls in the same connected-surface system (F3-464
  page-tab boundary unchanged; editor scrollbar excluded from the frosted
  band). F3-421: the dedicated pane-close glyph is retired (kebab Close Panel
  is the single close affordance). Historical §3.1/§3.2 status-bar removal is
  superseded on 2026-08-27: the full-width F3-448 no-bell status bar remains;
  the 4 px shell-spacing decision remains applicable.
  F3-HOME-003 also records the move-workgroup source reseed and reset
  reconstitution semantics; the move reseed is retired by DL-070 (2026-09-23),
  reset reconstitution is unchanged.
- `Plans/UI_Command_Catalog.md` — UCC-144: top-bar collapse row toggles on
  cmd.workspace_layout.set_collapsed; track handle reuses
  cmd.workspace_layout.resize_surface; no new command IDs.
- `Plans/UI_Wiring_Rules.md` — §0.1 re-pointed; UIW-010 census scope re-worded
  (top-right lines grip, target-geometry preview, home.resizer.dock_track).
- `Plans/Wiring_Matrix.production.json` — 55 → 56 home rows: new
  home.resizer.dock_track; grab rows re-worded to the lines-only grip;
  drop-target rows carry the target-geometry preview acceptance; the collapse
  row records the toggle. No dedicated pane-close rows existed to retire (the
  retired glyph was view chrome; home.editor_panel_N.close remains the kebab
  Close Panel row).
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — census 56,
  interaction rules re-amended, artifact and source hashes recomputed.
- `Plans/Widget_System.md` — grab-handle note re-amended (widgets keep their
  top-left handle; the Home grip is top-right lines-only, owned by F3-HOME-003).
- `Plans/GUI_Rebuild_Requirements_Checklist.md` — grip, preview, dock-track,
  pane-close, collapse-toggle, panels-3/4-real-buffers, and reseed rows updated.

Governance: seal row `dec-2026-08-13-pm7-tweak-wave-2`, evidence bundle
`Plans/.evidence/pm7-tweak-wave-2-2026-08-13/` (records the two
post-inspection integration fixes: dock-track host-max semantics and the
pickup-band/preview-capture drag guards). This wave creates no WorkNodes,
NodeSeeds, executable queues, implementation files, runtime artifacts, or
production build tasks.

### PMConcept7 workspace repair and tab-morph wave — 2026-08-13

Rebuilds the PM7 Home movement, resize, grip, pop-out, reset, and editor-tab
systems (assemble-then-repin base refresh plus the T20 overhaul) and reverts the
notification placement. Owner-doc changes:

- `Plans/FinalGUISpec.md` — F3-HOME-001 amended (floating is never a boot state;
  `storage.boot_demote_floating`). F3-HOME-002 amended (window exit is
  `invalid_target` and floating is explicit-only, dated retirement of the
  2026-08-12 window-exit-floats sentence; footprint-true change-gated drop
  preview; host caps with home_main spill; adjacent-pair pixel resize with
  fair-share minimums, unified host bands, floating corner handle, no settle
  flash, and the no-dead-space invariant). F3-HOME-003 amended (four-row top-bar
  menu including the dual-surface Reset Layout row, dated retirement of the reset
  prohibition; the grab handle is a 28x28 top-left corner triangle). F3-502,
  F3-503, F3-504 (chat overlay retired in PM7; single in-canvas float system) and
  F3-505 (frosted translucent rail, masked shoulder cutouts, ensure-after-measure
  lifecycle, last-child mount) amended. F3-421 amended (tab drag-reorder persists
  on all four panes; portal-family overflow chip). F3-460 re-amended — the
  notification stack returns between the page tabs and the search, exactly
  centred by two auto margins; the 2026-08-12 after-search placement is retired
  with a dated disposition. §3.1/§3.2/§3.4 refreshed to match.
- `Plans/Wiring_Matrix.production.json` — 51 → 55 `home.` rows: new
  `home.more_options.reset_layout` (dual-surface reset), `home.chat.pop_out`,
  `home.dashboard.pop_out`, and `home.resizer.floating_corner`; the grab rows
  describe the corner triangle grip, the drop-target rows carry the hover-preview
  acceptance, and the floating drop target is explicit-action-only.
- `Plans/UI_Command_Catalog.md` — UCC-144 amended (dual-surface reset on
  `cmd.workspace_layout.reset`; Pop Out generalized to Chat and Dashboard on
  `cmd.panel.undock`; window exit dispatches nothing); no new command IDs.
- `Plans/UI_Wiring_Rules.md` — §0.1 concept-input note re-pointed; UIW-010
  census scope amended; the compact-popup prose is four rows.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — census 51 → 55,
  interaction rules refreshed, source and artifact hashes recomputed.
- `Plans/Widget_System.md` — grab-handle wording (position, not glyph).
- `Plans/Automated_Testing_System.md` — ATS-029 amended (new fixtures
  `topbar_reset_layout_row`, `chat_popout_stays_in_canvas`,
  `grip_corner_hit_target_and_zorder`, `boot_never_floating`,
  `dead_space_self_heal`; window-exit-floats fixture branch retired; 72-case
  visual matrix structurally unchanged).
- `Plans/GUI_Rebuild_Requirements_Checklist.md` — Home checklist rows updated to
  the explicit-float, dual-surface-reset, corner-grip, adjacent-pair-resize, and
  frosted-rail canon.
- `Plans/settings_inventory.json` — the Reset Home Layout row records the
  dual-surface route.
- `Plans/assistant-chat-design.md` — PM7 floating-mount clarification (ACD-440/
  ACD-441 mounts re-pointed to the in-canvas float surface; overlay retired).

`Plans/home_workspace_layout.schema.json` and `Plans/storage-plan.md` are
unchanged. `Concepts/PMConcept7.html` remains a generated artifact and
illustrative source lineage only; this wave creates no WorkNodes, NodeSeeds,
executable queues, implementation files, runtime artifacts, or production build
tasks. The governance seal for this wave is
`dec-2026-08-13-pm7-workspace-repair-tab-morph` with evidence bundle
`Plans/.evidence/pm7-workspace-repair-2026-08-13/`.

### PMConcept7 Home Workspace direct-manipulation repair wave — 2026-08-12

Repairs a set of Home regressions and replaces the surface movement affordance.
Ten reported defects were traced to the Home layer projecting over the PM6 shell
rather than to missing features: the layer reparented shell surfaces and then
overrode their layout wholesale, mounted its own controls where the host chrome
already lived, and intercepted two shell controls in the capture phase. Owner-doc
changes:

- `Plans/FinalGUISpec.md` — F3-HOME-002 amended (direct manipulation with live
  neighbour reflow and an in-flow placeholder; drop-target priority; capture loss
  is not a cancellation vector; per-frame resize scope; keyboard movement on the
  grab handle). F3-HOME-003 amended (one top-left grab handle per eligible
  surface; the per-surface Move or dock rows retired; the terminal collapse
  chevron is a toggle and the collapsed strip is the expand affordance). F3-460
  amended (notification stack moves after the title-bar search, centred before the
  theme/settings cluster). F3-464 scope clarified to title-bar page tabs. New
  F3-505 — contact-aware editor tab silhouette.
- `Plans/Wiring_Matrix.production.json` — the 42 `home.*.move.*` and 35
  `home.*.redock.*` rows are retired (128 → 51 `home.` rows); the grab, drop
  target, resizer and terminal-toggle rows carry the new locations and checks.
  `cmd.workspace_layout.move_surface` keeps full catalog↔wiring closure through
  the grab and drop-target rows.
- `Plans/UI_Command_Catalog.md` — UCC-144 amended; no new command IDs.
- `Plans/Widget_System.md` — dashboard widgets adopt the shared
  direct-manipulation vocabulary while `widget_layout:v1:dashboard` keeps
  ownership of widget layout.
- `Plans/FileManager.md` — Open in Panel must render a real buffer in all four
  panels.
- `Plans/Automated_Testing_System.md` and
  `Plans/GUI_Rebuild_Requirements_Checklist.md` — fixtures must assert observable
  geometry and rendered content, not dispatch counts.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — census 128 → 51
  with refreshed source hashes.
- `Plans/UI_Wiring_Rules.md` §0.1 — concept-input note re-pointed.

`Plans/home_workspace_layout.schema.json` and `Plans/storage-plan.md` are
unchanged: the record shape, storage key and revision/readback rules are
unaffected. `Concepts/PMConcept7.html` remains a generated artifact and
illustrative source lineage only; this compile creates no WorkNodes, NodeSeeds,
executable queues, implementation files, runtime artifacts, production build
tasks, or governance-seal artifacts by itself.

### PMConcept7 Home Workspace implementation wave — 2026-08-04

The model-driven Home workspace is routed through these canonical owners and
consumers:

- `Plans/FinalGUISpec.md` — Home shell composition, four stable editor surfaces,
  five hosts, drag/drop previews, resize reliability, themes, scroll treatment,
  and web/native capability matrix.
- `Plans/FileManager.md` — editor panel identity and File Manager open-target
  routing.
- `Plans/Section15_MVP_Promoted_Features_Spec.md` — terminal section/workgroup
  identity and four-section/four-pane limits.
- `Plans/home_workspace_layout.schema.json` and `Plans/storage-plan.md` — typed
  layout record, persistence scope, migration, validation, and recovery.
- `Plans/UI_Command_Catalog.md`, `Plans/Contracts_V0.md`,
  `Plans/event_family_registry.json`, `Plans/UI_Wiring_Rules.md`, and
  `Plans/Wiring_Matrix.production.json` — command/event/wiring boundaries.
- `Plans/Widget_System.md` and `Plans/DRY_Rules.md` — widget non-hostability and
  owner/consumer separation.
- `Plans/Automated_Testing_System.md` and
  `Plans/GUI_Rebuild_Requirements_Checklist.md` — live and visual evidence gates.
- `Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json` — implementation
  control evidence; it does not replace older PMConcept census artifacts.

The former one-floating-editor File Manager limit and two-terminal/editor-area
Section15 limit are superseded by the explicit addenda in their owner documents.
Governance artifacts and Spec Lock are refreshed only after these ordinary docs,
source transforms, generated PM7 output, and evidence stop changing.

#### Post-audit repair registration — 2026-08-05

The implementation-facing Home authority is now formalized by accepted PlanUnits
`F3-501` through `F3-504`, `F-080`, `SMPFS-138`, `SP-245`, `UCC-144`,
`CV-323`, `UIW-010`, and `ATS-029`. `SMPFS-079` is retired compatibility
lineage and no longer supplies a current two-terminal ceiling. The sole layout
schema ID is `pm.home_workspace_layout.v1`; earlier Home schema/key identifiers
are read-only migration inputs.

The title-bar Home popup is the compact exact three-row menu owned by `F3-502`,
not the earlier control-center presentation. Production leaf routing, transactional
receipt/event truth, source-hashed census, executable interaction coverage, exact
72-case visual matrix, Slint 1.17.1 Rust/multi-window ownership, Wayland best-effort
restore, and direct-user-activation popup degradation are routed to the PlanUnits
above. This registration does not broaden Widget System hostability, introduce any
Home `cmd.widget.*` command, or change the native `cmd.file.open_with` enum.


## Certified native source ownership — 2026-09-20

The complete fresh `pm.executor.workflow_source.all_writers.v6` successful native source contract is owned by EP-122 (original prebirth/lifecycle), GRS-082 (original Standard Workflow source), CV-350 (whole isolated contract compositions), SP-314 (physical profiles and original authority families), and ATS-055 (static source and separate native acceptance obligations). The additive whole source package is `Plans/workflow_standard_source_contracts/`; the installation composition binds current complete resources and corrected metadata separately from the preserved frozen source digest. Original profiles and all existing storage family rows remain intact. This source adoption does not admit the certified Event coordinator, registry selection, consumer or checkpoint; native runtime, durability, interleaving and recovery proof remain NOT_RUN. No Step 9, validator edit, WorkNode/NodeSeed, readiness or governance seal.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-122, ContractName:Plans/Goal_Runtime_System.md#GRS-082, ContractName:Plans/Contracts_V0.md#CV-350, ContractName:Plans/storage-plan.md#SP-314, ContractName:Plans/Automated_Testing_System.md#ATS-055


## Certified producer source ownership — 2026-09-21

The complete uninstalled `pm.goal_run_certified.producer_source.v1` source contract is owned by EP-123 (original hooks and fresh installation boundary), GRS-083 (genuine original producer composition), CV-351 (whole source schemas and isolated realms), SP-315 (current/retained disclosure and original custody), and ATS-056 (source preservation and separate native acceptance obligations). Its complete package is `Plans/goal_certified_producer_source_contracts/`. Whole unchanged dependencies are selected from `Plans/workflow_standard_source_contracts/` and the exact original owner resources; no copied dependency tree or extracted replacement schema is authoritative. Frozen source and canonical placement digests remain distinct. This source placement does not extend the closed `pm.executor.workflow_source.all_writers.v6` profile or enroll an old birth: live support requires a separately reviewed fresh native successor and complete producer binding. Certified-v3 identity admission, Event/native/D01 coordination, Event registry selection and certified consumer/checkpoint remain separately unbound. No new physical family, source archive, policy, executable node, native proof, readiness or governance clearance follows.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-123, ContractName:Plans/Goal_Runtime_System.md#GRS-083, ContractName:Plans/Contracts_V0.md#CV-351, ContractName:Plans/storage-plan.md#SP-315, ContractName:Plans/Automated_Testing_System.md#ATS-056


## Complete certified-v3 source family — 2026-09-21

EP-124 owns fresh all_writers.v7 installation and original producer/coordinator phases; GRS-084 owns whole certified Event identity and passive reads; GRS-085 owns the mandatory started/cancelled/certified global-prefix projection; CV-352 owns complete schema/method/resource closure; SP-316 owns seven compact original authority families and eleven v7 wrapper routes; SP-317 owns the two derived families and exact atomic checkpoint/3GEN rules; ATS-057 owns all twelve source-to-native acceptance facets; BRS-029 owns original custody and coherent restore. They qualify the earlier unbound producer-v1/native-v6 source editions only within this separately defined fresh native-v7/producer-v2 family. The complete source packages are `Plans/goal_certified_event_coordinator_contracts/`, `Plans/workflow_standard_source_contracts/native-v7/`, `Plans/goal_certified_producer_source_contracts/` (including `native-v7/`) and `Plans/goal_run_certified_consumer_contracts/`; `Plans/goal_certified_family_composition.json` binds their final whole selections. No native installation, execution, codec/transaction/durability/recovery, Event-depth, executable node, readiness or governance clearance follows from source adoption. Existing native-v6 births and earlier started/cancelled profiles retain their closed original scope.

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-124, ContractName:Plans/Goal_Runtime_System.md#GRS-084, ContractName:Plans/Goal_Runtime_System.md#GRS-085, ContractName:Plans/Contracts_V0.md#CV-352, ContractName:Plans/storage-plan.md#SP-316, ContractName:Plans/storage-plan.md#SP-317, ContractName:Plans/Automated_Testing_System.md#ATS-057, ContractName:Plans/Backup_Restore_System.md#BRS-029

## PMConcept7 campaign owners — 2026-10-14

The campaign decisions are DL-189 through DL-202. FinalGUISpec F3-650/F3-651 own the shared Customize screen and editor behavior; F3-652/F3-653 own Liquid Glass and wallpapers (concept publication completed 2026-10-15); F3-654 owns settled contrast; F3-655/F3-656 own Wizard/Orchestrator and onboarding presentation; F3-657/F3-658 own resize feedback and shared glyphs. Existing notification, hover and panel owners are amended in place.

Settings_System SSYS-052 through SSYS-054 own the admitted editor settings, Settings placement/update behavior and Wallpaper. storage-plan SP-333 owns their storage boundary. UI_Command_Catalog UCC-204, Commands_System CS-102, UI_Wiring_Rules UIW-043 and Wiring_Matrix WM-093 bind the controls. The finite table is `Plans/pm7_control_bindings.json`; static checks are `python3 scripts/pm7-canon-check.py`; ATS-077 and GRRC-041 track acceptance and the remaining native evidence. F3-656 records GLY-4 option B; F3-652 and F3-644 carry the settled Glass Light hover-light and font-range decisions. Native implementation evidence remains required; the Glass/wallpaper publication hold is closed.

This live map registers the following companions as machine inputs for the native Slint application:

- `Plans/appearance_quick_sets.json`, owned by `Plans/FinalGUISpec.md#F3-650`, supplies exact quick-set patches and reset field sets.
- `Plans/appearance_quick_sets.schema.json`, owned by `Plans/FinalGUISpec.md#F3-650`, validates that registry.
- `Plans/editor_appearance.schema.json`, owned by `Plans/UI_Command_Catalog.md#UCC-204` and `Plans/Commands_System.md#CS-102`, defines editor appearance requests and results.
- `Plans/glyph_catalog.json`, owned by `Plans/FinalGUISpec.md#F3-658`, supplies the shared glyph vocabulary and mappings.
- `Plans/pm7_canon.fixtures.json`, owned by `Plans/Automated_Testing_System.md#ATS-077`, supplies static appearance and shell acceptance fixtures.
- `Plans/pm7_control_bindings.schema.json`, owned by `Plans/Wiring_Matrix.md#WM-093`, validates the finite control-binding table.
- `Plans/wallpaper_catalog.json`, owned by `Plans/FinalGUISpec.md#F3-653`, supplies the wallpaper catalog and look defaults.

The HTML concept remains a look-and-behavior reference only. Paths under `Concepts/` in these companions identify concept reference art or source lineage, not native assets. Registration grants no runtime, handler, native, or readiness authority. Native implementation evidence remains required.

ContractRef: ContractName:Plans/Decision_Log.md#DL-189, ContractName:Plans/FinalGUISpec.md#F3-650, ContractName:Plans/Settings_System.md#SSYS-052, ContractName:Plans/Wiring_Matrix.md#WM-093, ContractName:Plans/Automated_Testing_System.md#ATS-077

## PMConcept7 pass-two owner reconciliation — 2026-10-16

DL-203 through DL-212 record the landed changes through a42713eff4. Existing owners now cover Glass/wallpaper publication, the shared switcher and notification placement, Usage handover, editor delivery, round-3 terminal catalogs/housing/personal presets, Wizard continuity, picker Back and MA-073 consumer closure. Plans/terminal_background_catalog.json and Plans/terminal_appearance_presets.schema.json join the finite appearance companions; SP-331 owns preset custody. Glyph adoption remains distinct from the approved vocabulary. The consistency pass, Q13, terminal round 5 and Friendly lavender await a top-up. No governance reseal or native certification is claimed.

ContractRef: ContractName:Plans/Decision_Log.md#DL-203, ContractName:Plans/FinalGUISpec.md#F3-642, ContractName:Plans/FinalGUISpec.md#F3-632, ContractName:Plans/storage-plan.md#SP-331, ContractName:Plans/Settings_System.md#SSYS-044

## PMConcept7 top-up owner reconciliation — 2026-10-16

DL-213 through DL-217 record the top-up. Terminal rounds 4 and 5 settle in F3-642, F3-643, F3-644, F3-650 and SSYS-051, with Flicker on or off and Bell Follow look or Off (Jared's P10 and P14) and the ten round-3 rows live. The consistency pass adopts F3-652's switcher in every look, seats the Home tab chip on its panel (F3-631, F3-647) and opens Home pinned from every path (F3-638); Friendly's Usage key light and Live marks are lavender (F3-628, F3-638). ACD-475 holds Jared's motion acceptance bar and its P1000 reading, and his motion calls land in F3-077, F3-464, F3-598, F3-621, F3-628, F3-643, F3-653 and SSYS-009. DL-217 collects the motion fix lanes' contracts: the terminal lane's wallpaper source query (DR-073), the shell lane's busy signal and look cover (ACD-475, F3-077) and Q13 (no new contract), and Jared's approved trains L1 (main a0f844455c: Glass, Settings, editor and six performance lanes) and L2 (main 2b5ed6092d: frost crossfade, seg plate). No governance reseal or native certification is claimed.

ContractRef: ContractName:Plans/Decision_Log.md#DL-213, ContractName:Plans/Decision_Log.md#DL-214, ContractName:Plans/Decision_Log.md#DL-215, ContractName:Plans/Decision_Log.md#DL-216, ContractName:Plans/Decision_Log.md#DL-217, ContractName:Plans/FinalGUISpec.md#F3-652, ContractName:Plans/assistant-chat-design.md#ACD-475

## PMConcept7 F6 owner reconciliation — 2026-10-17

DL-219 through DL-223 record F6, landed on main at 6a3ee2fe90. ACD-475 owns the page-change entrance wait (about 1.5 s from the click; none under Reduce Animations, where the page arrives whole), a held page move that still finishes, acknowledge-then-work, and the one idle-preparation rule. F3-628 owns Usage entry never showing a blank or empty board, and a room change handing off at the new room's first drawn frame. F3-464 owns the click fade through a hold and NieR's wipe band covering at the release. F3-650 owns Terminal Customize prepared at idle and a failed open reported as an error. F3-642 owns a hover preview that stays through the pick. F3-643 records that the bezel's look is unchanged. F3-652 records that Glass's warm-up is best effort and changes no look. DL-223 records wallpaper fade-first; F3-653 and DR-073 own it. DL-219 refuses a platform-specific tier. DL-220 stops concept performance work at "not horribly slow" without replacing ACD-475's bar. DL-221 closes the Q22 pass as best effort and parks five moments. The editor sheet's opening pass-through and focus during unseen preparation were proposed pending Jared; DL-230 records that he kept the pass-through and that the focus rule stands as the coordinator's default. During a page-change hold the leaving page stays interactive until release. Lead B6, Settings place and the generator fix add no product contract. F6 adds no binding, command or stored state (UIW-043). No governance reseal or native certification is claimed.

ContractRef: ContractName:Plans/Decision_Log.md#DL-219, ContractName:Plans/Decision_Log.md#DL-220, ContractName:Plans/Decision_Log.md#DL-221, ContractName:Plans/Decision_Log.md#DL-222, ContractName:Plans/Decision_Log.md#DL-223, ContractName:Plans/assistant-chat-design.md#ACD-475, ContractName:Plans/FinalGUISpec.md#F3-628, ContractName:Plans/FinalGUISpec.md#F3-464, ContractName:Plans/FinalGUISpec.md#F3-650, ContractName:Plans/FinalGUISpec.md#F3-653

## PMConcept7 week sweep reconciliation — 2026-10-17

DL-224 through DL-227 record decisions the week sweeps found only in share notes. DL-224 is Jared's 2026-10-10 quality bar, linked from ACD-475. DL-225 is Friendly's design direction, on the Friendly row of FinalGUISpec section 6.1's theme-family table. DL-226 is Glass carry A, frost while a plate is carried, on F3-652. DL-227 reserves Ctrl+Shift+D for Readiness & Doctor and retires that chord's dashboard-reveal use. DL-218 is recorded separately. F3-586's failed flag is the shared ring with a cross. Family-switch restart, the tour's Planning share, and the wallpaper gallery's arrow keys were proposed pending Jared; DL-230 records his answers. DL-228 records the behaviour, wiring, commands and settings the four week sweeps found, each in its owner, and registers cmd.workspace_layout.restore (UCC-200, CV-361), ui.notifications.mark_all_read (CS-102) and the tour phase review_parts (PWIZ-035); DR-074 gives the board commit shape and hosted Settings controls one owner each. DL-229 records Jared's 2026-10-11 calm-Usage answer for Glass (F3-652). Questions with no Jared answer were marked proposed, pending Jared in their owners: saved named layouts' scope (F3-630), Testing's Errored mark (F3-619), Settings and Usage wording (F3-441, UF-107, G-030), nine unread Usage rows (UF-107) and Glass under reduced transparency or more contrast (F3-652); DL-230 records his answers. No governance reseal or native certification is claimed.

ContractRef: ContractName:Plans/Decision_Log.md#DL-224, ContractName:Plans/Decision_Log.md#DL-225, ContractName:Plans/Decision_Log.md#DL-226, ContractName:Plans/Decision_Log.md#DL-227, ContractName:Plans/Decision_Log.md#DL-228, ContractName:Plans/Decision_Log.md#DL-229, ContractName:Plans/DRY_Rules.md#DR-074, ContractName:Plans/FinalGUISpec.md#F3-586, ContractName:Plans/FinalGUISpec.md#F3-077, ContractName:Plans/FinalGUISpec.md#F3-653

## Jared's answers to the week's open questions — 2026-10-17

DL-230 quotes Jared's answers of 2026-10-17 and maps each to its owners. A family switch is live under the look's cover, and the restart rule is retired (F3-077, F3-244, F3-430). Planning is about half of the tour, which the accepted tour meets; the tour will be redone after the chat port and the Planning Wizard redesign (PWIZ-023, F3-521). The wallpaper gallery's arrows choose as they move (F3-653, SSYS-054). The editor sheet's opening guard stands (F3-650). Saved named layouts belong to the person in `home_named_layouts:v1`, their dashboard boards per project (F3-630, SP-330, UCC-200, CV-361). Testing's Errored uses the shared failed mark (F3-619). The concept's plain Settings wording is adopted with search aliases and option_labels (F3-441, DR-068). Six Usage rows are bound, chart-type starts new charts, and ledger-page-size and CSV export retire (UF-107). A Usage widget is a card everywhere (G-030, UF-093, F3-628). Glass under reduced transparency or more contrast has no requirement (F3-652). No governance reseal or native certification is claimed.

ContractRef: ContractName:Plans/Decision_Log.md#DL-230, ContractName:Plans/FinalGUISpec.md#F3-077, ContractName:Plans/Planning_Wizard.md#PWIZ-023, ContractName:Plans/FinalGUISpec.md#F3-653, ContractName:Plans/FinalGUISpec.md#F3-650, ContractName:Plans/storage-plan.md#SP-330, ContractName:Plans/FinalGUISpec.md#F3-619, ContractName:Plans/FinalGUISpec.md#F3-441, ContractName:Plans/usage-feature.md#UF-107, ContractName:Plans/Glossary.md#G-030, ContractName:Plans/FinalGUISpec.md#F3-652

### 0PI-069 - Pass Two Settings No Project Automation And Projects Owner Map

```yaml
plan_unit_id: 0PI-069
unit_type: requirement
status: accepted
owner_doc: Plans/00-plans-index.md
canonical_text: |-
  Current ownership routes are: SSYS-002/059–065 and DR-084/085 for Settings classification/resolution, writers, detached copy and presentation; SRV-016/017 for same-owner settings follow and app work Computer custody, RAS for existing routes; MA-074/MACS-006 for destination readiness/protected app auth; Models §2 and MS-005/099/100 for the current fixed order: explicit run choice, scoped build-owner policy, surface/stage built-in default, eligible manually selected account default, This project, then Everywhere/factory. Conservative is retained only in versioned historical decoding; no Persona or command owns a model. q-035 is resolved in live canon and source-memory ledgers remain unchanged.

  ACD-508–511 owns No project/place/folder, explicit reads/requests and conversion; T-185/186/187 and PS-145 own access, roots and computer use. GRS-086/087, CWR-045 and OSI-439/440 own app Goal/Crew/continuity/coordination and immutable conversion. APR-073/074, PLS-024, PDS-023 and SQR-019/020 own app Plan/Deep Plan, exact scheduled targets and independent operational pause; ordinary Assistant scoped bundles do not create product Plans or WorkNodes. Only Planning Wizard, PRD Builder and Orchestrator retain no-project workflow gates; real Project-target/capability checks remain distinct.

  PJCT-009/PWIZ-037 owns shared reviewed setup/FO-22 and N15 Later; PJCT-010/FGI-023/024 owns admitted per-service create/recovery/contribution; SCS-025/JJI-023 owns inspection/native backend/Settings-only format; PJCT-011 owns Starters separately from Saved setups; PJCT-012 owns Split Project metadata/actions and BRS-032/033 owns Standard backup/archive/app restore lineage. PS-144–148, RM-053, CRAU-104 and HITL-038 own human/mode/build-grant admission; OSI-441 is the narrower child consumer, not a grant issuer.

  CV-365–368 and SP-348–353 own the shared explicit scope/selected-version/hash/key/source/custody graphs; SP-353 is the dedicated permission snapshot/build-grant/manifest/revocation owner. The finite Plans/projects_refresh_command_bindings.json (pm.projects_refresh_command_bindings.v1) is a static packaged/import input owned by UCC-214, not native dispatch or runtime authority. Commands/Catalog/Matrix retain sole existing/new routes; UIW-048–052 and exact touch sources bind consumers, F3-668–674 renders them, WS-031 supplies app boards without hostability expansion, ATS-080–085 and TCME-007/008 define acceptance/evidence. DL-280–299 records approval and precise supersession; G-032–034 owns vocabulary. Preserve DL-270 substrate and exact historical bytes, DL-273 retirement/token deferral, current FO-22/Glass/return guards and every native NOT_RUN boundary. Canonical acceptance and generated indexes never create native handlers, Event Authority, executable queues, WorkNodes, readiness or governance seal.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-084
- DR-085
- DR-086
- DR-087
- DR-088
- DR-089
- DR-090
- DR-091
- DR-092
unblocks: []
acceptance_criteria:
- Every approved card/default and request is routed to one semantic owner; shared consumers never implement peer engines.
- Latest no-project rulings, resolved q-035, precise historical supersession and admitted service limits are coherent.
- This is owner routing and indexability only, not runtime/readiness/governance or a ledger compile.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-settings-layering-check.py
- scripts/pm-plans-verify.py
risk_class: owner_route_or_supersession_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/00-plans-index.md
- Plans/Settings_System.md
- Plans/assistant-chat-design.md
- Plans/Goal_Runtime_System.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Project_System.md
- Plans/Permissions_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#0PI-069
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- q-035
- No project
- Starters
- Saved setups
- DL-280–299
negative_constraints:
- Do not revive retired services, older no-project workflow bans, duplicate writers/registries, source-memory authority
  or native proof from routing.
owner_hints:
- Plans/Settings_System.md#SSYS-059
- Plans/assistant-chat-design.md#ACD-508
- Plans/Goal_Runtime_System.md#GRS-086
- Plans/Assistant_Plan_Runtime.md#APR-073
- Plans/Scheduling_and_Quota_Resume.md#SQR-019
- Plans/Project_System.md#PJCT-009
- Plans/Permissions_System.md#PS-147
- Plans/Contracts_V0.md#CV-365
- Plans/storage-plan.md#SP-348
```

ContractRef: ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/assistant-chat-design.md#ACD-508, ContractName:Plans/Goal_Runtime_System.md#GRS-086, ContractName:Plans/Assistant_Plan_Runtime.md#APR-073, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-019, ContractName:Plans/Project_System.md#PJCT-009, ContractName:Plans/Permissions_System.md#PS-147, ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/storage-plan.md#SP-348

## Memory and Goals owner alignment — 2026-11-12

DL-475 closes DL-474's Q2 questions. Memory is a single searchable saved-note page shared with the chat sheet, with This project and Every project levels, Add/Edit/Delete, Archived and one switch. AMS-026 permits read-only Project and personal notes for Crews, reviews and chat helpers; private app-thread memory and source restrictions remain. AMS-014/044 own user-statement support, AMS-010/141 durable deletion and non-resurrection, and AMS-022/141 retained maintenance holds. Settings_System owns retired-key compatibility and live census by settings_inventory.settings. Goals use their initiating chat Persona/model, never use Crews, finish on proof under existing pauses, and may be started as separate Goals by Crews/plans/reviews with no parent edge.

ContractRef: ContractName:Plans/Decision_Log.md#DL-475, ContractName:Plans/assistant-memory-subsystem.md#AMS-026, ContractName:Plans/assistant-memory-subsystem.md#AMS-141, ContractName:Plans/Settings_System.md#SSYS-040, ContractName:Plans/Goal_Runtime_System.md#GRS-046, ContractName:Plans/Goal_Runtime_System.md#GRS-052
