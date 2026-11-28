# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-11-28T20:41:49Z

Source SHA256: `31e14fcd8a0f94f475feaa5d5c033c02d6b2676b6b201744ba70d183366ed763`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `ecdce5ed8b844a0f3abfb196aad72c7ae66e4c60bc9a7975b8d334e4dfa8cc0f`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `39bbad7e39d43f776eda6cd16195b0e901855622fa372ba13c7758cc3bc5f202`
- [003 - Change Summary](003-change-summary.md) L14-L30 `a814cc3f12ec2c20920705bddd036d66c53e972eeb5beee28911b70c682e8c3a`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `3a0c7e53f0afdfbff0c6f4eb5641f1530c0b6a6d223352e0b173f509dd6cdc51`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `29c85b4c90582e3e330be59c730822b0e54a91a9c4bb36ea0e73d5f1634a36be`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `c34e93a78bb4f7d7ec7dbf66f11821336dded6e4e543051a4d2188df0a8b87d3`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L207 `517a810cf83f8b3f6a07555830305cb596527556d602b870bc574dd50d90f1d3`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L209-L232 `11fbdc5f63168c314c99630418b1a2b1d0f09ad6d88d63b57899508f1840c710`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L234-L240 `02a854de9d668a9a646446507c076686303f247cdb4bcd7077bf3aa7d8a61a1c`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L242-L291 `90a3956b440c5a69cb284e232b179f1b6d071518413b8c6509011a32cc706683`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L292-L440 `fca79854c28506fd3bd17504469a6ce3b625ea2487cc460e0294f9e236ba745a`
- [012 - 6. Teach](012-6.-teach.md) L441-L479 `97eba63c38078e5136818b469770cb3f9bdafcb629ce787e130d00f358c977b0`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L481-L667 `0e5eaa4857e600f319906a53c80a1258051448ed5d7ed9388cfa2aa0c99b03e5`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L668-L960 `aeaf5a94e8ca0fa7174ae83bce8285c1e883d4a10db4736880f8297f9d6edf21`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `354b235ab7fae3362b3022d8fd32db3a13ec8189044dfe749b61e255fd515a23`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `97b53839af9dfff6f0cf4465710ef7e4ae068561c48d2046f9183cd80ea94d85`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `69a85591dac40532dc8e6fe329e3e1b92879ed18f6a6b496bca0bf8b04cb4422`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `872dc107d32748c69e4b7ef82e5bdc5a327c681694b9e8a2732e7122671004fd`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `70ecfad0eb26ef32d94f2e65d7f751c2daa88394fd169939a59a491ceb2e2a86`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `3712de3f2fe601c5b0e7c282dee8b040369413014f043b7533984702ba9f5bfc`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `98f43acc101cbce695f719b27aac8664c94d0fb903c17f00bd8759868a5f8776`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `185a40a8ba38dcda97b2dc8120a1cc6d2876b86585f854b7b98a4d7f9c824f0b`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `2eca2049973d00c89d4b9bb9be8cf57845012ff2c046317b7d8837c87fd3442e`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `9158de0497633e9291111b3f8c1dbdfd9e2fd2327bf3413cf7d836f0978023be`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `cb5010a20594d954b1d31ff7731fee34fb6f9d9fb23c68dd179afec39268d2c0`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `7b4c852bc81a8aeedbfdb61915280ed00dff0b2ca770a8c72faa378268003708`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `bbe5e432c96ef18c88163b0ee453f7de4a09d2a279cac810157224f33ce4c6dd`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `fb1ffd5fac4d381926fe2227e4a3492945701e7f9040b95dc2bdf6455241f519`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2295 `3153255d42eb9f06571f3aa7fcf45aede666df926c1a16c5cef58bb5c4f5c26f`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2297-L2351 `0455282672f48a294244a5317be566846d919d4be66cb546f11226f45b02983a`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2352-L2358 `7fa03ce0b664e6e9d69ba893b1063f183b6303c4da986b32671caf043b115368`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2359-L2599 `e75dd0ce79eb17d0d34fde04a18485c7e8fab4c6cce3794d8f275a83758a1cd3`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2601-L2737 `5f3cd0045d3cd065e2d156a733f261b4282c8c0411c6f82fc76fae7ae5141c0c`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2739-L2784 `4e0de7783c5d44ff31466e64399e472ea1239ea44731693424862c1e5990c0ad`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2785-L2894 `d8c22a4adb1c8bbb5353713340f641040bcb409f2a984abb1d84f0d8b16047f9`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2896-L2911 `0953610671aa9c636d31b893a0f2cd3695990acd57681c50a71a6c2266c3ed6e`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2912-L2924 `4010660c159d9e6d9f1245d2e7e1a1f0b13a39ca702e614b73b8bd497d447ac6`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2926-L2994 `d1fe2c5b648eb9dc0b7dfc0b626a8cb683afeb028903da1353d77c635a34f2e4`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L2996-L3638 `68659c22177d3514dca79d8e75ef9c49685b2261fbb048e6ae72cf50dbd6f7c4`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3639-L3659 `f7d7319cf13932b3bb778d8ad5e127b07acbf9f235ced60660f0255761cfef92`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3661-L3675 `3debb6339751ef93d7416e90234e1d2c4617041227f0946649e50f569cbce581`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3677-L3691 `9c95e99c154e7e8e4e6c4793180ab6fbd68e87840ba0b37f3b4da56afb19705f`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3693-L3697 `985c8e5818e20fa1ff4539d3cfc1996998903fdbf585ac40cfcacaff50005279`
- [044 - PlanUnits](044-planunits.md) L3699-L3750 `97acc1a122c41790d05a7ee0da1311946a7884f7a16d92bc2532f38dde04dacf`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3752-L23163 `1d13a0e0aa981f2cb157103376b136289440f2d4dc9a0dff612372df5d8c90b4`
- [046 - Migration Coverage](046-migration-coverage.md) L23165-L23195 `d7cd34a9261ca3dedb025fa3b751182f4c20b3d30381e155388f83b94805f029`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23197-L23285 `d34fd55158ee20784fbd6f94a4aaa657e7fe9d950e1f5b4aa60629d9f0f93dba`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23287-L23384 `7cde89a91443a8fc27cf214ded7c68ca9519edfa3caf84662ecc2a0dc0a26459`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23386-L23712 `7fcc3eb95a6c9916d91b8aff4682781696b38818ae653a9597dfd03261f53ffa`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23714-L23787 `58e7f610e314e30d833f9b8e137b80fc30c2a68099b75102859caf96b5b30d0a`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23790-L23878 `bf73063d0c8cfc945884e4782d8cb3ef444eedbf25788cce2bd93a9cde997d46`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23880-L23966 `dbfb8b08aecbb77b46c9884b07610713d94592c9c101086b0cc752fafc2a4fa8`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L23969-L24309 `4f2d4606b0fa7782a916eb314b587ef11c429db8be1c18d10bf54925f925a3a3`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24311-L24522 `2b0b327acf19492c1a022596e95cb2601e12a4ad3cf353ef3e6c265c60eaf65f`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24524-L24605 `d9a8761a4ea99168a39718cec04c8efae2030d87909a11862af851665290e742`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24607-L24672 `a558a4a1cda6507a3f3ca046044ab5a4a58016ecd1fbd30d88cc4e83cd31c13b`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24674-L24745 `08bdbc94534c8e40e9591714929b39a68a971eb25d1da3ec8a050641890d9875`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24747-L24796 `a1f9d3ad0b8f9b6d4b5c89598d714166ebfd135b553d0deea61998e4ffe10705`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24798-L24885 `255a06402f05857490e71b3828aebbcc8b4f63e67982dffd4876607543341a3f`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24887-L25122 `08db50a240ed0c97de6aa678c41ce6c3a764016789975af9e1da62e3de42b647`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25125-L25142 `daa479bfa1cc3f123a95bdc000313c3497d26c23a6cfca7980353aae7474b058`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25144-L25516 `217637ca6a511977c265f90ff2b1cc5cd7b26e177a4e360e90622aefc08571d6`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25518-L25624 `888ff9cbb42f509855e132000b2566ffad8b70d309277d674d7a808d4ea79d93`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25626-L25674 `9cff06dc8ef77092eb83a7d72a90b302ec3c86cd3b0521c1eb3d9444c49f2312`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25676-L25815 `bff20806a3ca3be532fc2f848da30a1352b45b5b6bd489019192855a7d43ad2c`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25817-L26210 `ae4bf535e9ec14c63327fcbc6f103b2899813400d1066311ed4de6ef8dbedc46`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26214-L26309 `a67516c88886849c3d5e9468804ca272db1b6ddae64aa0ab270f7248e10a08c3`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26311-L26375 `68672448b14599d2a0eb3026121d1d16f32b1203e5c12be7d2f096f2e8cc60f3`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26377-L26441 `189a80b1bcaff9cf2ac4f30c7dbfae8423604dbe6cc7d37c2edd8b476644c2cc`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26444-L26499 `c4d3aaa7fce2688b087fe2b0891a0985ae567167f56ee8d4ea1505d17bcf73cb`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26502-L26697 `ce2745cd9f47589c9c6a31ba690dbd2e63812a2eea0c9ba4004f0b19a5618ca9`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26700-L26766 `e2bd631dc53a79b70deb257904bd3c955903a8628ccf2fa06ea338357e9eb6bd`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26769-L26838 `510da83cb21be1cb9645e51f20c3c526d9ac9a4e9a392c6c4bf50985258e10a5`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26840-L26890 `ed5b7cc647f83f56d2aed1824242bde7f35abb0d482c8d1d2348596f9a5446be`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26892-L27540 `cb88e53f50a97d95a50663ecf949bfc8a914df2386d1e33dd1018324a18ae844`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27542-L28236 `d394e1cf397a295144bee4f826c1ea4a95f8dfcf287922d98c2014ed06a19faa`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28238-L28314 `fc257bfdc19c5ae70f0001609c4c6d5a8e907b52ce8eb1be30964c4f525e4095`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28316-L28807 `1bca300cf76749c3eed869e7bab0eba48bec4d6ca2b6a5e40bfdca8dbf23a61c`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28809-L29582 `3d7a970057d182c25fc4f3bcec6dc08af9a09fe1dd4d0af8605bef2595b71ae6`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29584-L33493 `0534a8f22085044f1955ab7fab061f22116c79899927827bbcfa86c17b8f1271`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33495-L33872 `51e5516e93f40aaf59a5f441d97ac2713739a26f407168cfc4c35ee3b693dbf4`
