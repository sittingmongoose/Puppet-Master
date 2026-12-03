# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-02T23:47:47Z

Source SHA256: `fffb3c3e56f78949e671235790a931999d9810dd9cd4325f9b21a46d7468c2a4`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `248af1b91257f45c77a58e9936acb570d7cc79a7a7bc2aec2ed81ccd8385f3d9`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `8a96a489bbaf53807dd0744d743015c1c0d7fe192ec14a04692fb812ac210a75`
- [003 - Change Summary](003-change-summary.md) L14-L30 `bea6a6ef5dabe3652724838614b842efaa870cb45181876784d479fdcea2f33a`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `3262b44f9c981384423b9fd17c733deaf9946c725c24c33a0306f2d27a0b4e12`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `8957c3d7059270f77b9c0056a51f05c25711ab462ae4a9b624a62109f98e6329`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `21e2778a4e906216fafc2b213d96ebd29aa5d6053bb3718d0213df8652d7acdd`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L207 `1b29f7e188f77e7f16d76450ee1840e6755dcecf14d51772cccd8b3829d7c34f`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L209-L232 `97f3646a7132fc130dbff9f86c3aef03809ab875242c8dd98b1b41208ae2d766`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L234-L240 `543af96f13970dc624a48c81e7ee6826f72e12064a99f345b76026d37367b2b5`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L242-L291 `6b0a716e87b5fab649907ef27f1f61d7f07008e7977e7287a08f4982d72c34c3`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L292-L440 `dd8e6008ea0acff2401b8b324193ead77a33ad8ca8e8107f4ab5d3476225f8d0`
- [012 - 6. Teach](012-6.-teach.md) L441-L479 `a59b5b94b4dd3f1a7c14ecf45a537ad4cdf87454e16b0209198e516a9e26aa05`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L481-L667 `dd5770653ae8bf6923cb9553b7a0e551934af7cacf49402bb9ad48b1d1592d4c`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L668-L960 `c914c3c33e8832f46e7cda0b518200204a75487bc340b97cd2d379fdfdd94863`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `7426a8ea01622fba65f86f57ba3480b1481b3e4e8dca99d57f72e5662e4ee054`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `2300a7f36b431362bc789cd6478d27352e64e24f80da7e17e2459f1f26cba15d`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `ec326cb00b6218d0163d2ebac2710dbd3ca8dcfce05902c1d3a8fef71a0d733d`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `9b2c8c0938fe9628a7986d4b81dc55831f14c51f7b521951d7f1cbe2b35d884a`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `a5b26a325394e4d83e85b668716ba75fea25b3aec004d6def8e02140b95be994`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `d165a203f28b1d9b385da34cf6834b50dac87416cced53b48201a9c4dd4b16c7`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `749e8e20f3fa97933c6c0f47e7f5701cb08f38aa49a7198ecf5861aad43ae02d`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `04cc4762f730e8c7221488c7b328cc02e849ef6aa13ed269d19e94e0e3cd28b5`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `f6b9d94a840b6ac154c6afa5730dc1cb6e71f5735fa2da1afb34fba55641afd0`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `34dc6d41a7885cb2ff01e0611c1658c03e9314e866c3d2f1fa6e2a47ce63d484`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `805f8688383b919bb9d51dc7703a4462c261ca3ed23d2be40a1809510a500103`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `42d6a7f25ffa750a702625cee3319c132d034a05d5533b28821bbd5d66038592`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `9f886d75a4bbbd51f2b0dc7ad47a6789a30b8eda184f70f497ed8779a3b7b77e`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `1fd3b94497e8c664ad3afc1a9fab2ab18e77ff6f5b9047628b4c6d1a055c3ab0`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2295 `eab51eb523ab7b5b0c2e2fe568bff80937352d3f547df188e5800f9f87b82e74`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2297-L2351 `76f3553d1dffd99890fe569aaf58b8690c4fc22821382984d7b8d407cdc3cf66`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2352-L2358 `e62b154b8bd7710d131b924a0f86dbbd398095d1a9591a5f579e1adb1ac5e28e`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2359-L2599 `52c18a6f312f63dd8d88cafb64087a58c4a5b61b01a7d7b0e871ff2d0bf882f4`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2601-L2737 `19c2b2ab1997ec74c258998cc966ec6023c9e5770f4afce35a085e67e0a40ebd`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2739-L2784 `dfa13e01bf9a0194f8b9bd7aeec85405ea7af729d490fa5741e5da0d58e009b4`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2785-L2894 `b55f091cefc6ce36be45f88b62fbec5840eefe13032b5e1281c11fc4f2b3d661`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2896-L2911 `616de2032666d08c7b235c22fc1d7cdb657266147f77e9c0408cee9154017f5e`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2912-L2924 `9a6ca959af9af457eb263bc47976fa435cbf6899275bce84ee6e35d5e61bf7f0`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2926-L2994 `0dd9f6ea910a93212ddeda9712c0b97e5e93f3fa6fc15c6285893499790b2978`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L2996-L3638 `f9fdaf9df3244521628ef7b2fdfbe8250f3908d2ec4aa80da63ab4d56a802712`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3639-L3659 `f4c409ca4b63bad800c9cfd8207045a68c6838f4b2b502508997a95ebcbf82a8`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3661-L3675 `f1de4df60c4fd7e15f5374b0540b1519bcc3a9a39424d2b8eb3a829874bfe442`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3677-L3691 `69cf71c74918093cfd048d41d14c06c1f3d941f7fe931901b36565dc81192f46`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3693-L3697 `77ddb5793af41612074772cbbc248ef69615e6ad19839f5ec34c6968412a7e57`
- [044 - PlanUnits](044-planunits.md) L3699-L3750 `e4530f4e6257f29b314fa0cfce67ee285109cd857cffaadddbb175d4f4385b44`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3752-L23169 `e35ed175970af2dc462ad88e559918f9d92c9c18628f7393dfa24576d3f8ea9b`
- [046 - Migration Coverage](046-migration-coverage.md) L23171-L23201 `79bfd7f2b7aa5dc7ce3818d7f8cd0a11c0d4dfdd52935b626712d237c2ef6e75`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23203-L23291 `70a2cd1ae9557fd85186ca6b526b89a6ee05062b8f5bacdc19f3779ad7bb7a85`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23293-L23390 `7a2b28552585efa77eef11285ca183468c4a68985636c54212d34f85af5ee501`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23392-L23718 `7ef5a4c5bc23d77e6909bb446149c4a872f1c26cd4d71c00b71c3441cba9000d`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23720-L23793 `25652df91c89756357f8b403373166f66cc50405d2e1e839109b8a0ea31a2090`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23796-L23884 `a42b6c4632e6ab75f74e3dd018f9b234f779c47389aee61e7a01dd38fc08b8e8`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23886-L23972 `01f673d4ae2b18f04bfae5ce66421be75faf9cb791830d4244847fcbf0c78a25`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L23975-L24315 `95812a8502067aa35e504d68d020eb89c58552b2c2dcb005ef3e81fb7b8ffc0f`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24317-L24528 `a6fb9f2b8f1b7d794960a9c5831f844e6abc6034b98611d1aa700bacf3645b93`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24530-L24611 `38f071e2ced1d43b1f84a8b433a126a01bb1389c18a2b73821ca3a47507131d9`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24613-L24678 `21597fe3eb3823b0e166f27bc9ef9418a6c4a272ef2ffa621191600ec678fe58`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24680-L24751 `6dacf785b9f922f00f0e3864fd7827b696d09b0b124f99a3d808cdb2b69d5b4f`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24753-L24802 `fd88ba585f618edcf7cbe29cd08e34eaf4e99a166430202c156401446dc0d2c1`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24804-L24891 `ea15a4546ee83e9ddbfecb1dcfe79101df2363bba498348145b246fff8f3a2c6`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24893-L25128 `f59a919e035dd759969994d981455e9aba9d6cdcfa47351528690ece82d692b2`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25131-L25148 `1384b78b49b94c9cca884e61d57bea7f8f30a5204f7fb8dc8605d314f7360619`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25150-L25522 `8bf7deaaa6e2bc8fb24cd67a2a1938af1e6472c4c6b15f15371c6b862eb4df68`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25524-L25630 `bbeff35b3defdd2182624082eeb3c285bf52256adbcb65ee6052e4962090529a`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25632-L25680 `122bb0978ba5721fa01f45520d2dc67fea09064b236c7001ac40da09d56614df`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25682-L25821 `7b1d7d7b01d5b58557bc0d734584fcdef7b8e4a196407a5e8508ae33b662aa12`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25823-L26216 `49d2e2665a33f45086ac7f89e4bc8788786194988026eae31788793a4876fb46`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26220-L26315 `e99bc12db697cf6eb06d6b5082b5df05a6cd7f9688ebba732351fd831d09d57d`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26317-L26381 `b69354082ad1253f1c471d831cc30a6b56d3fbe82e392c8d5fb672bf4de2999a`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26383-L26447 `cd3527c2a90f89a2c83074a009ccad9a4b64002bc623574b73641277de672221`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26450-L26505 `b635acd669140a984013df506903f0bc5e57f547294fe9a68454d9b59662c1fb`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26508-L26703 `2275374c1aef35d0240e25402810da4a1b713966cb5e363666428f97d2868435`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26706-L26772 `0e5f098fc582944477ccf2c82d6eac55e2f83bcc255a6da08783b0c7c1534fd9`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26775-L26844 `f721854c2afe58ba01a1247ae0668befa0318a15d96d1363209a46cc9981413f`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26846-L26896 `4193e557741504c5d539eea30ad9519668fa4a8ccb09471bebe90f6d81fccad5`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26898-L27546 `c76cc11c908b17c483515286533800f5be9834e91612ef0b8cd8fe03cd5f3c53`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27548-L28242 `2043d142f6225405b0f8d3711287c4ed6c012a81523279cda925db02d5da56c7`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28244-L28320 `acb15ebf591a8163f090afadbd9d8099419800c7ad8c89ad2db962a07d489537`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28322-L28813 `bfab5a9b86390b69ff97dd10f0ac9fa6d2170c98e16f4bf2e1ea7b66089579d2`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28815-L29588 `62242a14deccbc1ccb5de36b993943bc34354a1d4c99db73279289240739471b`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29590-L33499 `d32f217d5db9acc0cd0297f6f22bac7f2d79622b19467af8de0b2b0d1c77d8f2`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33501-L33878 `000e8c3fa2c0e7b7dbceba96fad3234c5a9dd427713d861fddc34816b01d5d3d`
- [082 - Addendum — Managed planning paths in Assistant Merge (2026-12-02)](082-addendum-managed-planning-paths-in-assistant-merge-2026-12-02.md) L33880-L33884 `811a0648595b03463cd019f0c75c69b4439f75f59dbf5e7ba014343abab74502`
