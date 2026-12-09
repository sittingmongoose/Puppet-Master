# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-09T04:01:22Z

Source SHA256: `72e28453b201e2259fe72669a4b000788efdc3b1bde636f22f821591db6f4ed5`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `4d905ef05579dec09338561cef3f98804754af7e131093e96c9571645686313f`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `03d8a9dea0feb73c485829570da9a28730f50e00126c2ead91fa5d5dce6fdda5`
- [003 - Change Summary](003-change-summary.md) L14-L30 `0c7b7a6bbb283c489a4ef2902f089c0cfb2848b85bb6f5ec11e0c733a822054f`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `74559d02e8a7ba610cd12a1195d44b1d8306db75eb9935cddd671e7f9851db2b`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `7b8c9e96b81fae0c2ae3c01347aa0d3872e72c56338e2a5e43cac7b66c2cc336`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `89b9e0fa5472868ba75e5bb4a3dced744e29b3b7e280fbdc9c7d68776e53cfce`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L208 `88c1018b273233d85c9b66bbff4b4fa481c21988ce07ca9f40d072e5a03f8675`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L210-L233 `f012e19aa9bc98f399097c842b35dfa3edda10c2869dfd768068bf0ecc1b0354`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L235-L241 `d33c7468c34cce91d0c3dd98511f36ebb4386afe81c2956540df2441f0f9ba7a`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L243-L292 `509e89f5982c077c0c5e6bf50388d39eab37d01fa58a54479440c7049b0fd438`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L293-L441 `492f5f00887b7c3407bf662425e8d399f06d9082d183f61efa699bbf8d285a20`
- [012 - 6. Teach](012-6.-teach.md) L442-L480 `16ddfe6fcbe04120380e856c63b29723cdaea03117dc6a0a01dc328604d4db95`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L482-L668 `88419e5696fd25af6922d65de9f7342c0b51f8a345f5459cc2fb3749c999c4d1`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L669-L960 `d4a6f65e28b6d1f36aa88e61948dea33ad34915d032cd18237f8e6b63c76f8a7`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `549a8238b535cf3baeef0ebb2b8ab312563091fe7847c20b33465df0b22ba1d8`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `5783119c37e926dd9b5b4e868c2bdfdae4c9ed968319b4957c9dd6de54dc0d05`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `4321c489bfab28c9dce67a9d6ed1dc66e2eaa776b159d1916ff9e469429b511f`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `41d7adbab8e1a517bb2f4808d517def5a2b53e4442c8fde457aca38b4523e1ae`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `d71af86f64d98eb86d6970e29cc8efdcd0ad87f10fecf70261a7b700ad95ba21`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `f8a6fe9b306148da5e9e8c7e66257a1db1ed3577e0b0bac8539dd716a66b1f8f`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `19f829c5063f92f5aa5e24d23629c1f920fb337f16afe2734f2978e776813a19`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `67ed0eecda06b4e9700f0a5c8ee7010438d94641d0fde6aa6bb9fd8be9711df8`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `a693ad46a19e2ea69e12233250cd07b9b221eccc101232ad8701d0314c8618f0`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `57f7ab3068e5ff8befd76b1efbde9c5593e28c2c02d1cbfc2386ab3a138dccaa`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `784292cb9198370f638e8b1bfe1095dd14a899624493851a1d80d4f1a46d6876`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `9007e7fe5305ceccd69342097592908b21031376a247f4a2548286969ebcecec`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `94024f36455de78c5ea5cc425c8bed22178226f2c8db8f6a1dfff82b125797bc`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `69b4c2280599ce5d5ad3e6dc2491f1c96776ac6bd6f9247809707804ab7faf05`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2332 `9d018461612d50f715c3d0de5a96d11efbaf1208e4f6d75a99e5844cc43a5296`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2334-L2388 `b7901afb37bc034debdc4d171af518cf7906df0d9ff5a492cb49adc11040eccb`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2389-L2395 `064d6d36a7b43f24d1c3c96eccf340dd39f112ce33c6b00ba9b0fe914ef84263`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2396-L2636 `9347f36f3b68ef5f585b0c2a79e24d189f27060cff765e34d5a90293c10b7e50`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2638-L2774 `66dd50c59ff5c2760da64d064ca9a9c0e2455775e9678b49532780c96da282a4`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2776-L2821 `3ce114df5ccd90105be85f310eee4bbb87501cb50a5ffec0b2620e79ffd4657c`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2822-L2931 `54bf65ec4195bf18ad30d399803685760669ac8b5fd405c792669688a21db9a5`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2933-L2948 `7f686a445629b33f88735932ec807b9de36a840784c47723e731f88acaddad82`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2949-L2961 `428d521c4ede791d8d93221711045b9a32828ac19f580dda5144c89e0c1da0ae`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2963-L3031 `0f8dc5555b12338bfd4ee411986d713d62868d57481530265fb4863a6ded0322`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L3033-L3670 `c42091886a490fccf8f17a48f85fcb13fbd830c68c064042b6407aaffe3ada81`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3671-L3691 `f866a28d897096da48cff2fa379f0b5ee1b69893d161bd1cb1c795182e508562`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3693-L3707 `be998142b7922df6759c9c679df070785c160d50cd203418eb0cf97ad46a3c99`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3709-L3723 `dc31384c950dbc959d9f15626b3bc1a2997501e63a708691705acd43dff81f6b`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3725-L3729 `d3e114fc39cef8812150a3c9c1c6f46d769ee95e4916ba75142ec5a3addc4416`
- [044 - PlanUnits](044-planunits.md) L3731-L3782 `990989e99621ae785b7483892fc999c8c2b3c641e003a959ba630a0da083f5a6`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3784-L23217 `53fe8c187bad9b9b47b75cbf0242f0962c1037621c675ee2fae1cadc79ba786b`
- [046 - Migration Coverage](046-migration-coverage.md) L23219-L23249 `a92f8d0c809160877236ee7051de52f28786c32c23e25f1baac55c7181fe3ed5`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23251-L23339 `4858df84efb658a5dd1ad4f0f4e963a4e75428d68d1c4f7b3127e4c73b7a255e`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23341-L23438 `66177036ffe1606ef01092b3a9356f52634eca9214e36fca0c99fb47e86945da`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23440-L23766 `eff8a0529482b1aefd0337b0d497ad324787177212e9b9633b409dc64f3d930e`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23768-L23841 `2a327d29c3f6b28e015198615c51819822d6bc8241189c51764fb1c0839fbc66`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23844-L23936 `e6822105869074c22652296701c5c39b67ea5fc120ed56c9517b2be941d10a6b`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23938-L24024 `961af3cfdd27bfe2d45d7bb2d027beef9a0540a89c9807f098db3dae642a9ff2`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L24027-L24371 `849a05bfed859cba6ae686992e4c255dacd31ffe243bddcd1baf46978648cfe9`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24373-L24584 `a6b84d7ef3ad99556685029954dc8168a8e70f99234a36175583479ee520c9d4`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24586-L24667 `603be76cd144142f83e5a18a1d1c5568a911ae7205fe2887c48354fc0d84713e`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24669-L24734 `66d8b372ec87bbe71cfba9b5aef95f7ce1f85be5207b7d012346365c30909b2c`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24736-L24807 `50cd440233fbcbdb8aaadd9bef70fbc033865a96d541626fe642abbc18682b11`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24809-L24858 `e67a19c4a2f5829a1cb94cbbf46d1bb7c494d96d6ede3bd2e04eeb3bfc7f9fa8`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24860-L24947 `9e352f27edb9ac5d307ff95b6e6a3e4c59f1c1c056b4e8fbeadcc1cf4e75bd1f`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24949-L25184 `3da281743201d6c75b787f00e1d176f53f3a71b868f7a1debb1d6f705c0d68c5`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25187-L25204 `9183aaf13e1c3d05c4fa77c2f2ce8dfd6996345bfb1a4a6ce7e0ed4424d6e19e`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25206-L25578 `25605fb5d71405d207ce6338f7fbda5308d60198180411a0dc80c23472929db2`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25580-L25686 `23b51091adf93008603772864ce4f3e3a3a91fa3bcd83166117df0af1e22d55f`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25688-L25736 `b0572879e757d2c06989297f62d3a5f7e546d2c368199d21f22d667a7a560aba`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25738-L25877 `01598185b08f61393d7e8be8c6724a31228ffee210ca92456ec665c8bd3e879e`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25879-L26272 `b8a48b1a09ed28be0fe0caceeea1f2519992d9b57c093f863a3a7715fdf87191`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26276-L26371 `c5236e9ffcb18997b50c96bc9f72a126173a8c1a10bfea484dbd773738e7bc07`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26373-L26437 `a8cf8b5f4a00bc2059796f94a33f82cae45d3a0e4dfacee56cb1fa2c8ef78bbf`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26439-L26503 `8d1e6e50fcea4ad1b92b56141734c218ecad7e018dd9344943deb1e1e0c5e739`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26506-L26561 `f3fece9d2bba1308457d086742cd7647d770d9737bb29c632b7253a22903c264`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26564-L26759 `09c1ad47965f0d15ef6369119f22f718d4f44783f57760a6b10ff07b2812c62b`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26762-L26828 `d6173705b4807a8af123cbed3293896a1a49e8af0c6949e2025493567c162a60`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26831-L26900 `9f0b3538602c92365aaaec4129441151dbcf1d321872e7d77da8da7c74de7d5b`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26902-L26952 `e6bdcb0c06e2be7428d3d175733c2e60fee7f8778202ca31aa6ae3e71f7bc7de`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26954-L27602 `e7a25e9b9a84163f53b0f63e9dae9108f48abea48316ab2c756bbdedf0879e9b`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27604-L28298 `9e5d78abd896dae798298056a1b4b563f9e204c93f498ee34589f38335a4ae44`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28300-L28376 `999430d20062479189ed7ad2cc2c65f8d2df03898c982d474a71211ba457052c`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28378-L28869 `d8a35c013c006ae86ab532efa4cbc3ca39af59f0d0b4148f8c9882ad61750246`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28871-L29644 `4342bedb7bcd7fe7bd0db8b0224ae1c82a30fcb5f5ff61c1135d04da6030836d`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29646-L33566 `975c157283c785273e5779450df518f3fb0446762bd19f18a26109dcff2cb329`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33568-L33945 `a60d3d5970fe070d682bb1feb159b8b06a74113fef52296dbaf62d4404c0fda1`
