# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-11-29T22:27:53Z

Source SHA256: `51327d06853fae4a194dc53b1e12a442a72132220a4a2b4c8089a498ffa9f305`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `b87c7ca1ce3a8064adc2159981218d3b26d589f0dc7053523d6e902184647d4b`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `cc13c95aa6e2d1e821f47329c993c4fd8f2e2f3036276e3ffdd0e99b45a8ef46`
- [003 - Change Summary](003-change-summary.md) L14-L30 `12f072ff20f9c6b8a0f9c21c160c47b06fb581831f2a3ce41df2b66f8e0f7c4e`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `9bc36e79d914069aeab131ac2080ec152cf59d4d317a4e5cebfbb9ff233070cc`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `d9cfd20cbf04d7026c134312d1f545ed2a223b8298b7c58d59cb95ff7ec0e90c`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `47e8bf56147ba11b799bbacaa0ed5cef733bcb12ccb3a127b552ebfed75d24d7`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L207 `4012b6a270cfa256a041f30201ccb739f284c70825a0b48e7727abc982aea1ec`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L209-L232 `54cf19f251504b9f817d44b3f4e90fa163720794c6f3e8716ba3ef600a63e536`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L234-L240 `b7c9b0f74a776ab945fd00789982f1d32c7651c6dffb2c72fb59f6d0bada73d8`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L242-L291 `637bbfdaeb5c72dd5ebb81e2a6baec5577df8fcbca6149cbe243aeec43b2c008`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L292-L440 `b20f62427316c8aa61e53a7cde573a94f73168a8116a4370dc041ed5a4b0ccfa`
- [012 - 6. Teach](012-6.-teach.md) L441-L479 `33a55ec69529fbd4de62e9cea234b25955a0675dc58fe4aa4f17b5c021b76485`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L481-L667 `17b6f50acbfa4bfd9e00a95e76afe84546c5c98d3be0eaf4929a7b7bf4fc4d0e`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L668-L960 `86e404e3973e3f39c431cecf2e994812c6be0ed7df2251f48dd83de498157d44`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `3d5117b72f5b586649ba7cc0e89d034993d063afce92af5a70c3e708c065c6cd`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `e0ec37dedce5efca3ee719325d5f236bcc88a9260cd3491f851f84956ba23b2d`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `833239051633cc8e19b3bdc8e0ed7b2689ae58427a219a5c083d4b6ba69fddce`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `9dcbccb93bf1d47fe1bd59b10f2ca867c502de3de0e11afdf15a9559dbc4e0ee`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `b10bae80029ee28cc4bc5217af0c321fa1794c71bd2b6a30800b3c536be24b88`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `00107cbf1e90e5de719815a441a4c9c93b05bf5507f3df151903a3a71d6f9380`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `79bfa1568cdbd406e7b651a4556941fa59a299d1eb7f184b187ad905fb0eeebe`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `af6c1f64721c1acff5822887074b0a93f1c5f86e1d13dd86fc5277837132122f`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `8d94a2c358173d531a7bc55390b764ece9abafc325bb3a2e424e9225fbfa3b86`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `6e3aa2976f54c39493d12268df63a2fa8c00c9182075ccc2b9a4991dc20b76c8`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `2f0cb2e65702753ae495bef1d63457473f1866e4d5b7ed4bc6ecabdce5560ce0`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `60814326e1be2e17e8d62a9fb688c22922cda96f6a9f7944c4b6eaccabc10e2f`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `972c7dd84a21e6128a695eb00be52f96a17e99ec34699f363cb2bbbdefa6a3c6`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `529c946b9de040136055ca911d893bcd533d00f9cc5595d8211bb2f59740663d`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2295 `b9e22a1407c156fc2948c078e33be468d9a40aa562ee83dadb7da0e4aee51e30`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2297-L2351 `f8d51e783f65576dc5443819615a6d17b612a1b4c37e71557e3d3666e93818b1`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2352-L2358 `2a4a60fc43fc0a6b7d8583a91ff3e64833de20063b70089c3ade25c3d3ffa950`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2359-L2599 `d5ed1e7238fd77843c329577257c469d6563feeb5aba8d3369fb503d82181c08`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2601-L2737 `f5c1dca893989b32232a6f9227b75d11d56c2b6cbaa7bf4f1d13d15e596f57ca`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2739-L2784 `f6985d63fcce0abe99c1ff9da7eb83927f5e33bea5d5b71c0110264515c09104`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2785-L2894 `e07463d28c12d3346114ec1d8e1524d8c7d7e03b5d66a2d93b4b9a7f1fdd47c4`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2896-L2911 `4e454bd182047e94baec356735156f793b161366207929a2a6b43cc339e46045`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2912-L2924 `da9f6b9e02d55b49d6c2b8b74b744d53cbd911dff142ed9de39a6124ce91874d`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2926-L2994 `d3d100803440016c7cb8530415610a7b5fd3250267cc0733944baef16dc71a89`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L2996-L3638 `f5caa5c2d8db07d8b6a37f4982c8cca6f39d1e199c2ec0117f23c9e766cfffd9`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3639-L3659 `2514e3d7a17d682136604e581e52f47b84686418e61860e8c01cee06855bc07f`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3661-L3675 `20c0da501e356a4342e897b7d2cc4539a4afdbc876174dc29a5f472b7217b144`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3677-L3691 `b0dd8bb0634bb6ea9acc2543668a92fad4760bc1176aa846c5648d4a2c7e24c4`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3693-L3697 `01a8a4c94128f87a1ecd682a325d18c6b84078ed7d954853d5af5ca39dc95564`
- [044 - PlanUnits](044-planunits.md) L3699-L3750 `3add6ebd61b159f257fdad1c551b21f38b8ba0d217c25afbbdbca937b88f954c`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3752-L23168 `5b86b9bb1445f23e93e182d1329e473e9df4494c45238f42cb0913acc94e147f`
- [046 - Migration Coverage](046-migration-coverage.md) L23170-L23200 `35c86dfe4e2edc58a98ee187c0167bdcd90661ccef9598b6a27b400540304875`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23202-L23290 `bde60c77b4b80825d1e93a4ce259246aa5e682e4d9a889df0671754d331413f0`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23292-L23389 `5f5a3a8386ee3dc00e9af8d84efe75fbdbe917310fa64f63edfd6437fc3aacbb`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23391-L23717 `663d17af67b5ffbe7e493a11aca68c8621e416f8caa170775b69ea74301bf812`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23719-L23792 `40bee85f711b3a7e8cb8bcc8021ee0f6caa2712ac3ffb9457d2754b8467cf9bf`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23795-L23883 `9716fa64539c7c8c44a352a391b6b3a09baf86a2392c77bee76d6688cb9d6852`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23885-L23971 `3a00a0e5311c5ccc7d5e952d1fc5f78b0b27bc8a0e8da3c90f75e127ddc97ed4`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L23974-L24314 `dd4c7bd66a86a215c778d749ce767eef001264d7f6bfd74f1c5b9095b1c92c78`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24316-L24527 `637172bcc3b7222ebd2757df5ad103754772eb04c7639ed23d5ce3e0bd9cd340`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24529-L24610 `2609ea2129cf66dc020d688b48c6f49bf0c1a8d8473060c4ca01311f0602f5ad`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24612-L24677 `dd6796596acbd544b40bfccbe65bcb9ec34474bb1887d1cbff9afb8a110de4d0`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24679-L24750 `c9b607ca85d600e9937eb4bdd51b2995776df0084a0c1b5df604e4ca3386e7d4`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24752-L24801 `64833d83aa43ca668635d32c14a1fa9789d6eaa11674d7bb4df242ac5bd751cc`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24803-L24890 `8b8b2875f8f0f35e8fd0894c8a44428388228d7a4379818c44727ebe56c996d9`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24892-L25127 `6ed52038c47a2c90881b1a511b07b1fb99b7f95e708cb53d5a66f4cc76e52648`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25130-L25147 `a9835f035c236d58e88b9db7c2ad9e89ec6630247a2ab07515be94479e80f6b8`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25149-L25521 `1e861d81d1b9174aca194f52002af71306cdafe048aab423aef84489f4889af4`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25523-L25629 `0470f00eb58447770cbbc2e98709cea7498545d641da92eaac27269d1779d37b`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25631-L25679 `c8349ac2a894eb2b21023d0b8810899e5063f688c654810b959f04c41bf3726e`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25681-L25820 `24552f4bb90ecc90c78c3ebd4bf4214652985e6887174056ee8d28961a844c7a`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25822-L26215 `f87c8cc93c1248af353b2c48861c8a92c9d1ea1f0ca132fb7dea39ea951fd4cb`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26219-L26314 `460e46d71e64052ecb68015f8cdc96389702f785ac5a99a9da97fded02fb0f13`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26316-L26380 `bb7f73557938d390392bdfcb439a23b15ecd2ec31f0293b523925467aedce38a`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26382-L26446 `9f2617948e81b864ae788f2f4f047c7dc10074023093134a5ad9f79f059f17bc`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26449-L26504 `5c90643c5eb9b7fd26cd49a9e4745ce3e4ea1432291a8121ce8f3437048ce87e`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26507-L26702 `7cf739178c039567e0b32d7f6c8ea1caa66abded68df091c21d1e76585981707`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26705-L26771 `6553d276e536b17bb9a619735a16535020b27077c5a9b427f82ee3f9e6de58ce`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26774-L26843 `b829c39ca2e3fa75465c77d4a45ce54a3666ea5aab09e93bac7481967f0a2d68`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26845-L26895 `6ad20b9c0f8eff53efb0946da3eeccd5d230acac482cf8d0316a9afd089346c8`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26897-L27545 `db3d7cfcdc34c4c0c6de6103d0d64c82acf33020335d9cf52c525076a7dde2f8`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27547-L28241 `36451f2a9e397d38b09fc916b5dc0a9ab16692749478fc69ec247da32565f071`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28243-L28319 `94768687b0a9f0ce6a8a3467d8f04d09fee548a258c9ca7e6b31da776480a9ca`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28321-L28812 `929e3a65a9c7b81539314fd8e3392727deffdcaffca626aff16cf61ed3908c82`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28814-L29587 `418270ceabaf2444caf532f3071454bc72e7c01bda25b03c20da55a586d9b2f5`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29589-L33498 `01d7cfb4f1d0a9833f1c5b21d4a01de77300e38e86450a3916c0e9e69338e49d`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33500-L33877 `12a44e1ef0bb68943ff9868a4fe63767b4f6318f4cae883740fe29e41861c3ea`
