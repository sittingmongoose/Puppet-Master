# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-25T07:33:28Z

Source SHA256: `29200a42f2a8a54e4e9e3467e72b9747352aaff3593a246d5f06805c227bb3cd`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `0b37e93130e4d61e59f56ea23fe6755d3a964b9dfd5f6040de891f2a891f5b33`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `cc3d226d143a494dfe8a465f3ae3d4feff4fa7b1977c39182ca1bc8da182255d`
- [003 - Change Summary](003-change-summary.md) L14-L30 `f5d5d1eff9f9b0983a8ed75e84d9335d27dbf1aac6b371b3395954799e209805`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `b127953705d363de62625de0f5dc4c3e88a19602ff754d6dbc6059b960c4c2b1`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `1947051b4a8aec65fdc8a8ab5c3f1b3ae75f5fe66499251e0f0e15c4f981414a`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `9f0ab44d0591bc5737cdf71a16c17d15b581442e979835771e58c739508d1668`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L208 `c61e80cdbce912749da3ad7f48d7dc9f6196480c37df3135dd62dfdb67dae472`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L210-L233 `182a271e2bc663c5f4e1c884adf4008232ae08ff741278f87e2bfd6f40d65c91`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L235-L241 `09b026ddd3ca38a49151d04b87c6431c5fc40cfce71ebb38120909e5e063cb90`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L243-L292 `788a532e9b33029e256eecaf6862fbf600426e87e3078ea4c2e322419b30b7ee`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L293-L441 `97c88e7c7be9290dfc085021fe0e54b39eeba42519c38dcc5f0c20a50dc0a6ce`
- [012 - 6. Teach](012-6.-teach.md) L442-L480 `d54516c9594b6dc6b0a26dc6fa8b587b5076442dda7c9c66e39447ded7274b78`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L482-L668 `58c380a7a705f9fe35dc380b99c6cff576cd130d54f63cf9fb00680c7b1432e0`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L669-L960 `6adf0beb578a7474792d1e2cab28f0e8ef2fca08fb5df1e6201a93a3d01b2f34`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `055a9afa2b49ada9db3e51287cbdb1e8bd5e94780994973e814ecbb650d0547e`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `025bd78125a067fa3b99c438199049fde2552d8ddf89e6fc82b1cb3826ec3d44`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `8c3fdc88c2f64486808e30b644b237238dc62758b12b28ac6e44b134e351124a`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `a35a978cae20ffdba2e1f9d07d39fa904ffa1334a22757d126bdc10d8cd67519`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `4ab0a97ee777ced219d53837225a74d11b36ecc1858550d2f41d2772a5c4df09`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `cc35c7ea7319053e58353a6ca16cfa02a9021e80d696c0e17c8df3c4bc745435`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `62ea5993479f20b47a45a2e6ff8266f4bdd7d01d565fe3d4378dab73eda989d8`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `3312e2baf98b23206241a27067488ba073601e183c467bb319d4c3a6bf35e1db`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `2fbcc2f1219868138d79426897202b9f190124b97e0eed649c56f331f4a8bef1`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `55143c4acb145c61949fad8a8191dafa1a10db9dff5c1500670f8036e06e8405`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `e639e6506aac38e945a3f4a0fcb820f8c8fd8249d08a97c334deda5728c4e409`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `c3584f303f16bd716c7978595cfeb1aa8e8c59cd8130101d16dd75a1e7a5c73f`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `a99104c9351ba712b9088b8a4bf981b9ff6706a742975a6639c83efdfcedfb6e`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `060e67bf336d2ae7853d1bcd13822176a7092a64f98dd04cf5f300302f396658`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2332 `6955647a5cbdd58dc43fd5a30ffa3e1606258baa855aa6b482747d26274ffaeb`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2334-L2388 `e182da001ed1bca05d50a248ba6feb430109743cd4e3e1c45a929be890527419`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2389-L2395 `9809157dfad8fae254887a7c4832d3974159e6f0dad906f1adfa16dd3872aa8d`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2396-L2636 `14e8a0094b916b98f22b36b7f29592c2e45cef05566705a0559a7f26905f29a1`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2638-L2774 `a890a2921b0eb217c629438d6f4de8aa92da1dc1ee1349958643a57facb9c7cc`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2776-L2821 `e589559b85683bddcadcb81e1758283313c805222aeed471ab5e28d177fb83e6`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2822-L2931 `8c9a59709dcf4fb0ffdcef7b05e1a5dc50a2a558e98f64d6abdfe36f816bfa38`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2933-L2948 `7d904b55c20f8632bb5454b3ba521b2747da8c365677633df96b3b3e6e69a336`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2949-L2961 `92f8e3879815050ad249adfecc970836c2d3d516bf3e0312ec81c927e7ba3382`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2963-L3031 `33f272eff994a2da00cce752fc18189da28d3f355f2ebb3d3a5809030ca81b70`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L3033-L3670 `a94c69d949180d90b18105e660060ebc97ea68c991b84f833052bdd08e121231`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3671-L3691 `0c0d35da30538f97fd3c3764f374c8618db430ddeb5c657023802785df82bada`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3693-L3707 `47eb19f62d378d6ed7842ffe69fc43da424af025ca73946dc0cd38196ed0b71b`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3709-L3723 `a7daeb12984ac30b5859418b3f3bb51dddbcbef32f24181e10a47baf4c053e88`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3725-L3729 `40f5635ec891f8b8412fb8869350c314f2b9fa70fef769f59c893da03d999b6e`
- [044 - PlanUnits](044-planunits.md) L3731-L3782 `6061bbbcbfd34172eb9864e036c9b8a169cf0fec4f1eed72e5ee0a48f7991c08`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3784-L23237 `2c3f1024c02cb7142197d63fb918a4bc1cc00f16f3720da51b0e3d1d93164f88`
- [046 - Migration Coverage](046-migration-coverage.md) L23239-L23269 `360f32be72bd7fe2a44ab038693aed44ece89a7c295adf3fdef8faaf10a909e5`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23271-L23359 `651983f71e4ad3944de0f51caefa52c15250334108227a9e1e82ef16b61398db`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23361-L23458 `fdef2ebee876c283cf749a519c0c6ea7799d8bc9d1d20e13c9cb9b9267c4dc0f`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23460-L23786 `19265236f27587ed73892b482c23c0192f73e6f781871347d55c371925593419`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23788-L23861 `f25038b54b96e18405fe5929dab186433de4205c53ddb416eea9ef5cb1c33243`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23864-L23956 `bb184e5fac7a6265c2add6f57886880f8d8d291f1810293887bde3c14c058a22`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23958-L24044 `b5a65113435434b84f75f7473323ddcd9564162462690e9c50616dab0ded29df`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L24047-L24391 `fa3a81bccb097eb088fe8d87fd2c8643592be8bf38165161a3abfe108566c972`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24393-L24604 `9d1b5427df3cdc637776947a995ed1435a7d8c3b3fc33625848bc33c8e2384c2`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24606-L24687 `5289f486deddc62676719e9ee34c188892997f15fecc3801878fb7cf72b6d0db`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24689-L24754 `d2cb1da03f0e1bcdb4d817aaf89fdf832f0299acc98a0160c05f3ac80b41005d`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24756-L24827 `46857107e70285fa2ac870e81221a7bc021fa608a9c21de42e682479d36c5377`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24829-L24878 `31cae2a077ea8543f720558e216718311dec332aaee9224dcf20ced9317eb86c`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24880-L24967 `9aa784dbba699e9cf5950283c16c51f0b5d007713bd2e0903a5a82f723861286`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24969-L25204 `3979786aecd1d05aa07ca3cee26452a2604de28c37345ca7513d5adeb75eae65`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25207-L25224 `e450c889f731b7f338c5ec41ccf341e8dc0d1d8bbecee4718067c667aca6d93d`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25226-L25600 `5a0f4cdc180fd00a141fdabed63a96c9fc3cdbb4cbe6b5062f10c3054aa69c5a`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25602-L25708 `7a6381edaa05c3622045020e03cd6f447b2b847987ee1411ae9165300c2499b1`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25710-L25758 `19918415c03b5531ab97f14466a6ab94e9ddb220d4971f4613ed622a126bc689`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25760-L25899 `75bdf5a820888ad6ddc96f45165b1f117f97d552d7478fe87a2d2f1695f86df9`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25901-L26294 `e79d264f0802d9ce6c64f8c92298ffb87e314d64098299e10de429cae9d411e2`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26298-L26403 `9051ead7a1e636447b1971760716d5036437158b55a7e21790ec1c57706ad259`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26405-L26469 `e481ff99a441f0ce8d37092ea630cf9e7539392a3e62ee2085c85377ed1f94bb`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26471-L26535 `ba423a01586da7b17a4348c398394f970d30ea954c4d69fae5abc60ff4e4470e`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26538-L26593 `ffbaac4b61658dd762e4e230f8d94e83d69c217b25cef7999795633d46e61814`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26596-L26791 `d97160596c54b8a24c17572cc3a44c6926d481dfcd12c9bf99899eab90e5b975`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26794-L26860 `9cd653c9e52cb79344de709f4fb5d954ec8d6670c4773c3bbe8d144832f80bbe`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26863-L26932 `d03d5e696956cbe71b48aa1b7b3d648f22281cbf9440a8749d18bf4436358445`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26934-L26987 `285b4387b80e8b0d0f1623ef3cc12323fd17ab6b60705608edc03a2b8f13b24a`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26989-L27637 `2159dc0f690463e2d5e6deea696cd8838200d9a79685fbf78c23849f18ab161f`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27639-L28333 `689cc5dfe6241ee8153a9869e667673b73e50c23a9b2fed3f98a9cd2aad30639`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28335-L28411 `48e3e89a7907858c210d48be2dddeef1b82e47901bfa16ccbd315daf2e06efcb`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28413-L28904 `261ec06da336d7927e1329a7017b34293a4aea50809aeb163804d794e9a0f557`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28906-L29679 `3896ee230cf93959a43184068e881d7c358d30a8488ca854a6fecd9b7664d1d0`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29681-L33620 `6b573616e50f00c02904f8b5c488f55edafb745090d23f84ba642c9ba6fd7a7d`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33622-L33998 `9ef026e06c382ba020e71baaa16a6d6d60ff9dd343c7d969915088df4a32c467`
- [082 - Addendum — Managed planning paths in Assistant Merge (2026-12-02)](082-addendum-managed-planning-paths-in-assistant-merge-2026-12-02.md) L34000-L34004 `24ae0d49d5d5a6629d102c809888daedbdaee5496b01d2608989d66c3cb0ff4f`
- [083 - Screen buttons addendum (2026-12-22)](083-screen-buttons-addendum-2026-12-22.md) L34006-L34077 `e328d24fc1031f6ef4ee682b79aef752498149edc9ca406819f9ef994eb02864`
- [084 - Whole-plan gap addendum - 2026-12-22](084-whole-plan-gap-addendum-2026-12-22.md) L34079-L34171 `4f966c03fa81526ee806b0a8fb5938b2eb8b2d12f1398a5314703198ee319daf`
