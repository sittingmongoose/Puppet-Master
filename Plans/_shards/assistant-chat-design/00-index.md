# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-23T07:42:43Z

Source SHA256: `a840d331dc7080a0f8bf1a70c3224bb8392f712e486b1750ca0f42f18a0b3227`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `8126fed3cc0a6189fcfdea32d9fd185f088e3f0e193fedf9271d988ccd8a846e`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `1854f9e206fa57c47627a4628d698a1a79e8a118290819871c4cf951fcf7cce6`
- [003 - Change Summary](003-change-summary.md) L14-L30 `8574fc006a43d167707623bc228974fc99c3b2d17414ab0d4fe7018d0e8f340d`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `0a7318c26323048798e1d24a7e77747e06ac27e7b0944b39c520be6c0fb92333`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `56ca00a7dfd9dd73894c60c91aedef53685bf1b71bc93c328bc86629063a41c5`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `f9c65e0756fe1b8677b5e06908c87a5b62431d2324e2b7a151125e672ee52266`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L208 `77b5e6d990e2d17e2e11a9417ee5b9e0b37fecf3e9384df9a5fc2815353e0a3d`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L210-L233 `8296aec606f4d5dcdb867be2f668efa30ae8aecfeb30b84c7d5a928479bbcdbc`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L235-L241 `3a246d3c9a91891a7e866636788e3fb18da0ece466695ce1b970dbdc5d2985d3`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L243-L292 `4a5009a2702723492d5322bb48b69c0cce94fad5261eae88f578d8f1398c7ebc`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L293-L441 `e6ab78ee680b35596bc4b5d916383f1d3ccde835bb0a6cdddb8d0f401eb214c5`
- [012 - 6. Teach](012-6.-teach.md) L442-L480 `4bd86dc2ee1199d4829ee26624bd3a34752102a631ad3c9f93d6a59999f98a5e`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L482-L668 `5321f66a10dea37cbb2dedbc5ee89b258985f46eb70d67fdcc59dfaa67172500`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L669-L960 `4d4105f3a0c8fc1ebc4f1931480c0137e01f385a318fe99c7bad2e2875ef789c`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `5a136855c7f0644c6b1465c3cdf6220a2ad2552b70bad310d9f1373d8083e445`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `62b919643d9e539c5507e4cc62a14367cbbf3b7121e8a69bd7db9c82bb4c9c1f`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `12d218fc7ab2114c2a2cf311790225828fbe42a58cbd6162322c39e7c95e9782`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `ccc62c29faa14801ba74dd68b88013908fa8e30f822147f505f3a8d438aa86f1`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `8094c90f3d752c3a7f9c52c6849caa4069950b87666aff86b8291179e08462a4`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `f544eeb1119f5b0348c9c044d511df4eddd22e4747c78f28686d7fe217848ab0`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `b13b7fa80b368b5090062f7d26395ee9ed5e5662eed024ac6cbdc41bf1baa62b`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `b7b659d4713833ee8f60eb22bc9f9c35af37429053d9dfb9a176a022eda992f4`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `86718956a410b24a5b9c01fa7aac0ee6c87f2f21ede933a0640bda99b601ae06`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `1504cea53e4c865955e9ebee369f21fe928ead2ecd04ec250195157d4286e82c`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `c37454932beec2cc01c2bc02b9e59c4e276056e9b6f6a153d368ff028bbb76e0`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `9d1e0415b1b8de3fbb6808c10de1c5bec3646ed573d6d6cc950bd5fb481f6f36`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `dee0a4b4db89e4d31ca81c53f94783e550aff98ec29b163f0bebb6d69234fa82`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `7128cccc8b2e9491c0e9ba727436a25c66f57940f0a83862c56c6f0051a4e02b`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2332 `628c07675a73e4a441074e1ca5065c04632ab5b96214560786395fba8bb9e22b`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2334-L2388 `c087cefe6f756016172b8ebef1c2bded3ed0292f28ed8d08f7973534f52bf635`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2389-L2395 `962f1040858640a03d86098a5bab4bc7491d60b10e9ba6b323d5cb0538ce5ffb`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2396-L2636 `8d619736a281aefd034bcff6ca5a8846988869a77f2a095ab18d75b51d8b89c2`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2638-L2774 `ef6f81552206eb4b16ca61fde428c6011db19109aea8e1c83a624a40e2eaab8b`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2776-L2821 `838d4303ade966af6e7d8224454e7de781d5d0cf4b3ecd673415e6cad98160fc`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2822-L2931 `522be513991c0095f58d400e4cb72e99bd958f3a7cce4d4f28f65ef0bed0a5fb`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2933-L2948 `64a48a55406ab28f5271e879fdd0be900aaa7c2bcf566d5cc15546f1fc9aa371`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2949-L2961 `c8263c7a659f692d21c8143d2234f8e9e499f15b9642beebf896c952b607495f`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2963-L3031 `d61d16ef52da068bf1e68615b41ed199df4b684d12657f036077f65f74f56ece`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L3033-L3670 `69957e6b7f65e62b5504f47ba5dcec44ed92ee76c24c0940be379fa9b09899d1`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3671-L3691 `c9f0f75d4d07345a2c580cf004a30c29050b82e0042393e3d25185f3c3bca331`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3693-L3707 `552cfaf7f68bfe790774d2326a08184516e1e4c3c05a1f1dc45d9a03b7730dbd`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3709-L3723 `e100cd80ea632545c04617ec42d339ed4f8134769a52f1224a2ba3ad765fca22`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3725-L3729 `21912c0e1f4e8745f7345b256363661b53a5fad61c1b46d7eacab18114d115fd`
- [044 - PlanUnits](044-planunits.md) L3731-L3782 `ebf5c823e36b13a85d6d564c85ce5dc34e2ba7e6c2c732cf89245f0a764942e7`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3784-L23217 `d71bc567f496cbb7325a001e18d19e9206401d5fdd928e35ae7e2f580766c4d3`
- [046 - Migration Coverage](046-migration-coverage.md) L23219-L23249 `71cf0e892eecc10196a97788f7292cab59266081aaaea9f6b281b6739938d408`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23251-L23339 `3e224818591fcb55e1193b6eaad1e81c6feaf6f1d4430e89915cbcd8f0ec3f84`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23341-L23438 `ac9941428b358a723b2b213c3cfe5e37e2b765f31e659e0af9ccc334076908f8`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23440-L23766 `98862dd6e958c42e4b2003a452ade15be8ca3b7c3f9c17639ccdd1b8d7e32f56`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23768-L23841 `8950033936ab51e86073d67470c21ef572141b6d82cf1d2b1db1dda964339b23`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23844-L23936 `26a87cc3edd300639ede94f4b9c93ee8bc22e1567502df1682925492c36057e6`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23938-L24024 `fe3ba7c70f6d8ccd5d4da6baad8397e9c30d92c60f2e9b07d44f9966a3c5da2f`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L24027-L24371 `854258dbd859780c1c8370d459082926a474070b3cbf6897aa1e262b4f0b2183`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24373-L24584 `e0b02a121f0cccf8c41305221ece1f16dbc838a5b2b62584b4722a4f475321c6`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24586-L24667 `05359486da2296d40a98bc563d60a73b1ee0dca635b9081f7c0d43fd1fc69f39`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24669-L24734 `cad8847dd2a9d73d8e629b07ff7e0ce54c8e34c943ca03ec545b8ef768ec3808`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24736-L24807 `e2d77b9bdc2f98c6dcb3a8fbe9566380183ed55656e04df4c09ce8a1bc277df9`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24809-L24858 `0d81bbedfe821d7202af2a3949cbe65d3336cfac6e9ca87e199092e9ec031a43`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24860-L24947 `d6bf04e30047e32dae6f0ed40a18c07650187f572cd4c7191f7992d74f317c41`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24949-L25184 `8f48ef01bf2399b938535080dce9787bbe7e40c07ac60d44ed0a990402f3d673`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25187-L25204 `08642e044a24ffa2d8eb9f732b84a3ad82472629b433c652443f1c100be7e86f`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25206-L25578 `c99cd140ac17d918ac58b119e07d4f05cca026d2d2c596d86bf568894db67401`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25580-L25686 `9b1f0b47be080f101ce090644891254a837112aa8172d55589c183e3fd7e0839`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25688-L25736 `5ffa14864f39056f5121eccc9945f09e4afe6fb9f81ecc8da8e871f273034ef5`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25738-L25877 `15cc207fbd4432f29a3f4e3d6d408430a5ce9b72f04e34a858ab34bca6e8a1db`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25879-L26272 `39bbb124fc088c7d0237c96fefb4b56638daa255c6dbf7959cd776e05b68a41e`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26276-L26381 `5c9f37bf92141f15675f2784a2c43b443ac5be2d2d1b7162f2ecb2716d222a0d`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26383-L26447 `b4898b962dfa162d20c0a04e78a5a7e76f744b1f062622affea5953e9af0abb3`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26449-L26513 `8cfc2137d3cb9d168ecfdd62cf2b8704de94419780c9f0bb1bfd2fdb07d6172b`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26516-L26571 `849957d640e321b2bbf89f761b313a9f939aee2bfa94f1c8538bd84b8e80af1d`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26574-L26769 `425faad41a614251cd8cb6de360f6061ba389b795caeaf48d65bad9c4d93fc32`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26772-L26838 `e401cb9c48b87718b8dfd08b21a7093f6597f12c21baa8834f47ae69869429b4`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26841-L26910 `f32b9e36ac0eaacc1e41068c275fe96a7e8a955a585d1b133d0496dc89833623`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26912-L26965 `c75312561abda85c418c755b59db1df5bff82876e3acad27c424f131d02789ba`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26967-L27615 `80ea08f0c1bd52848a984694c4a6b56c9bd5d1d89cad327d12cbdb0e2257b153`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27617-L28311 `d7ee18c3140bb58fc4f3aa8636c71c12744c18ccf0fbed8e22b79f2c2daddef7`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28313-L28389 `fc988d6e2084de47bbb6605808627af5e32624f8ab327822d91e66aaf0576b3e`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28391-L28882 `91bed75daf6b54f5131cab33d4cc2814acac6aeef27236c7c6e3861a4585a2d0`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28884-L29657 `0312b266fb987d93215ec93b3148f57805ebf2f98df6d9bed888426c4cb87716`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29659-L33580 `afb1fed8434e1068dd16c6f7bb517221b38c3e7e5a65973b5e8e46817826aa61`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33582-L33959 `ca553b96d683f360d69354d6e9828de543125dacef688f35ced6d748a7c88dd9`
- [082 - Addendum — Managed planning paths in Assistant Merge (2026-12-02)](082-addendum-managed-planning-paths-in-assistant-merge-2026-12-02.md) L33961-L33965 `5fa2cc4be025508897e51635541a6bef843558329c047ce2246ec14b15b1fea4`
