# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-11-29T22:44:36Z

Source SHA256: `470d7efb290b2d8501eeb3122a7068ced5e139e6af4fd7ddf106e29a3ed13b49`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `caea1f7afebc5b6a8be414bf1b72fba38b0a7b7e62355541f0701420cf97319d`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `d999fef895d3592d3d72327e05b0815133d530a6fa57aef18c69cd6681ff3341`
- [003 - Change Summary](003-change-summary.md) L14-L30 `273241b6c39f8eee3417e9b5102d9fad74489f34e334757939b33fcd8b2ec03d`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `7667d41baa82ccb17c1f67baa609e9e5c57f514c67c86166abb209aca2bb544c`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `7e499585c2360bec708bf52005d1b612106bcca1b95214dabaa38e05f8afdd61`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `3f7e6b6525e90e3c736a32af2207da45503c23fddab4390ab8ed68f4b3c2a9da`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L207 `4a2cedb921bed6d96fda3a413bca37deab6e6ebb9518e3e7b5c1214be8676c35`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L209-L232 `9719b068b1f5798519de75734ec6a9298c323654eb8aaa2aec1ec814dccb6877`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L234-L240 `f8acbe679594c07307d4f1658c1e0ccefec2afd94d7cdac5290aad34d7d9ae82`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L242-L291 `f8979cd0488e147461b877b393d212f8c4512223d9484120386e395d3d9eb509`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L292-L440 `6953d3c8b0d63a0a9d3af583dc11df0a965fdfb9b1b1a26ea7e2a021a62e1c59`
- [012 - 6. Teach](012-6.-teach.md) L441-L479 `4c947d7c16ff4193f007da0d8af2761b4300c1f815bb2e2dd8fd65b93a91f78c`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L481-L667 `1ed2583c5af344d43007f3d07e99f828ebbada9f56969743a00de895e0dc8628`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L668-L960 `f3255a0b078d14f807a3bb32cfd0e65b538f9df8f5a432ec60ce96a64000c04c`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `c0311d9c93d6e5bc5cfa7eb05ad533b5f284891a47168f5cc8f67e198aa37710`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `bc67f153a4f1edde279260f97600f46564fbde7281ffb6c7af232f17945cc10c`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `c5e5399136da00560a3b0cd1f316d161df2d03e5dd82fcd954144b6682d38668`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `49d51abac092ead2be2cdbc593c769ce5cf92560cc0e409360fd88c255991a37`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `3ee09adb54ec7bef957eab57bef9b6bb7f9ce30cdc447665e7bac91dd4ef6624`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `5ba6e40635c9dda4e3a899630347dc4f9a9bc67fb570b1f092f05193c08a4981`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `346dff077fe40645ded570cf388e8ebce807108ed9fa0ab93b101b88fc4d41d8`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `df940a3b4f2431c8a983b073d2b0c242ec3aa0ff161c564a2345fb70f8c7616c`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `9aa5d1af94e42d203acfa521c307be8135602db04e1fba9423d5f083e672464b`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `5a64e0ab7bf1509d75579c3ad3f4362b378af19b438a20bc80e7a75abb758ff1`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `c7b7fe8d40034de8da33b637be04f899a2b6349dd82212c612868ee317331a66`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `8b7f4967ed75f901a868f6fc595b7a1c119324eeb2f3abd6bf86caee115e0a80`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `273ce120df140ccb183507e96d4b63af01380711d0e15737f3937227f2226b2b`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `e2ac563c9afad9054f1e60df54889027fe55e4603a006b1b0883fb9604bc731f`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2295 `d9cf79119dd53d1a7ecccd8d2682635fb79092e5d60689632237407f0f135517`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2297-L2351 `9899e349528f6d9907691f80346f8f1170f471dba4bec6765f39dae14fd5493d`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2352-L2358 `5cfadf046cdd4a5b13f78232c9f127450257ccee4cc51c25d8a20e92f96c9845`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2359-L2599 `6e36f4ebbc9ad1cb16fd71ac6b2330869f5f5ea2a0b59e1e9f2175a61bf766c5`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2601-L2737 `70b25a1002803deb1b30b3a15c1477edcacdc0830418507174e327980a40a4bb`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2739-L2784 `9f29f2ddf38d17bf5bc120cb87a335e4cf1a4332f6f7fcdd5c594aa8ba9ca52d`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2785-L2894 `1d651ca9f43b8a5f1d8ba82d606f3517e2427a9e8dc051ac15c880173fbede9f`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2896-L2911 `10d2a1df579217f7571b8750845deb21a1326feb9d5c8451157007bf540dfd4e`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2912-L2924 `c46128e4f91ad0c6347add2746bf587561704d494ef1ff3be270b463e71df9b5`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2926-L2994 `17764b1adc8aed173494681b1b5df3ddc168739b2cedacd7fd8c7e89d6150b95`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L2996-L3638 `8fc1bac1cbe6c1225199860892e1676a9f758d630c3f82878963c026e842fc0c`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3639-L3659 `3f10c0b92777bc84776ab8b6f5f4a6fcf22848c9c71df241e1fc87488d2b5948`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3661-L3675 `ef15c726bf0a0548a2a2f741819ccbc06ef7b6f993e8856a9979b17d8daef7f6`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3677-L3691 `c13e0a58883d1938fc4d199bbe2b671cda64d30d4026ea8de205823795e9d02a`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3693-L3697 `36fbd9276db1fa56f39503f21f875a5315044510cd6316d020806effcda89a24`
- [044 - PlanUnits](044-planunits.md) L3699-L3750 `c484cb85b8369661114b31406a640ac427c064e2e33c80bec1c4914298021f8e`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3752-L23169 `ea3ea885734813528815d32c316ab374b8f9b9c4e3942d49f5dc186ef40e4e07`
- [046 - Migration Coverage](046-migration-coverage.md) L23171-L23201 `d1da354af76c80d606b629731e77db020083ff3db45e0b3e91a9b65897027211`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23203-L23291 `e4148929219096922f3ad4bbb4b164946ef1154b850522a689577b553d2f63e9`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23293-L23390 `1239d5b14f93d4c704c0add13e034fa49def6709526eef78abcdaccf4237560f`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23392-L23718 `d606c53f50e58be37c8a0d752905ff9d354f45457e9e33eaa45d538ba72d459e`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23720-L23793 `f0db2ba615c173049f327609912c22b94a21e0a453024c602352a29eb3ceecba`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23796-L23884 `8dbc7491e094c22afd508e8e6dafe0a8e14490d192388e1bc3632002df226471`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23886-L23972 `c0f44199d134b47e7db1cd5fec15bd2e327f3fafcc8dfccf98c1585890b66dea`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L23975-L24315 `55466d6302225a42f07a8d4d845d66cc104372d654feb70c804081c9dac59b2b`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24317-L24528 `766c71f05b9267271a324ba32f66ef514f7e26c0a84f5fbd49d02fccb7d7c242`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24530-L24611 `7c23bd4b21f08530e67ea049ded3611d4ede0d5b42166c4e74e97b5984a49e98`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24613-L24678 `40753ace4a8cbf5e2875cbbddb02b4ff10ea86d5a6613894f9dc8e8bffaa6366`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24680-L24751 `3d7d58bd92e0cb5b48340d2642a091e043d4c23b51da9bfe880bfb7c8b06d40b`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24753-L24802 `27be6543b6529eec780ae78641e4313c30434a122f644b6d699a5941b76c9e1c`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24804-L24891 `a737b64a681c3d440d02ce5ac6d9c9c63e7e5bbbce6393d33c062b72d7642583`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24893-L25128 `5399e21483a8b75bd922cd3ad3e891a12b743726e81cf4665d0719906c44f2b0`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25131-L25148 `b774f5ee0315f17be59890232ca2b13eddf04c3ce9ea06d510b3284cb2126291`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25150-L25522 `a0ad6237f5a83f62498983ed3039ca077dd212a9eb83992f90e1e7eaadbe74b4`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25524-L25630 `0aed2f55e8b397000abc60a770fb83d889608744a95cb32aa48dad0d86232aa3`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25632-L25680 `aa15b132bb5fc8549b06fc2b6dd42c18816395aac82e887833169cdc57fbf08b`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25682-L25821 `9a2f70315bb6a690be818a51d702c4ebec600f66ae8f4449d464a467dfdf20d5`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25823-L26216 `ff46ca0d24ea44c90c77661819b7cf7cb583d30429f8729059841540b8dae334`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26220-L26315 `b28bab4072c610ddaab071ac7d40b2a5d697482618d4a47d60ae307f212c3800`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26317-L26381 `9d819a393321a683c99c5780dd5c70741488cf7b1f6adab9aa266b9c8dd48456`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26383-L26447 `836fe8f79339f5e4b9f6faeaf9987ca300f9d87b17001d51f8d5d28a119cff0f`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26450-L26505 `fe8c3c15db31a907d76eae7e15f76003570a9d3c972197689f23328c17fb7b46`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26508-L26703 `f702233191bea214564ac8b22c6cadba3559b707999b62c33275b58f5e07cc00`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26706-L26772 `999e5b2c02f37090d4a1b3205f4a7d6f4fcb2225746a6c1fb6ab4f5de12a79bd`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26775-L26844 `35d9a06b3c76bf7d48352654bd65948c59bd6724a01437fb2e46f4f053acbc08`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26846-L26896 `d1a0366f89ee94961a3adf79e43f8156f1abf453196183101ad58b69e9d0458a`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26898-L27546 `1cb51bff2763b1e61233d52ba038ac83f499f9dbee37eed93552feeba9d91199`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27548-L28242 `8034de9ef7e1017e9c0976ed040152bc7eb95ebaf082f028f3cfa42cce18d073`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28244-L28320 `347854625b0256fff0eb88379a0a1df88ea92ecc3c8d83bffdd834471f72b667`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28322-L28813 `21e1737fdaa5f0107f8990120387f87d8b388db183e7c4be6b3ee53fbd6e19e0`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28815-L29588 `0662471eeb98a44e2df534565d54baf5f4d8b40cb178d00af33c128f5683c4ca`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29590-L33499 `c3d8e587762d1af8b156c6e354b781db3a80b10a763d9d6faec8071a1d18aafa`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33501-L33878 `8428b9a514733dbabb8bde3d240a29480296af59aea58166836b13850cd5a240`
