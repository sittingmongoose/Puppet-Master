# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-22T12:21:39Z

Source SHA256: `0aedcbb784d59274f2fe8fab765e09ba3cddcb79e5dda0a570d8a565a8fffbc5`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `11e8f30645cab6daf1e38fd7592c08318d317e20c667ab1bfb54bf260deb7cdf`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `f35f39239d0c2bb3e7e72760800029befa04437cb2a2c5682afeceb70e47c456`
- [003 - Change Summary](003-change-summary.md) L14-L30 `09b6af6a3243b9037bd806e3fdfacf8e5deada253e59ccf834b88ed6572a7c79`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `fc1478d8317f05ec23ef4afa2606834f25c085072e38f5fd3d689c047fed9fee`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `d7b036fcb6ea9021d8c3deee9cfe6abd2f778107ba965355edbc085f0efc8259`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `c9758d8bc845b1f68689d297c391873263eb453dffc41e38ee074e735646111c`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L208 `ea6d0401fdc094e75d2f0261a34b59b2908a6ad433de8a03f4af7e71c96b876a`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L210-L233 `eb0f7730c8a7ad1dbf4035bdc199190471e3dd07cce438b2872db22e11132d09`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L235-L241 `6b098041e4ddf7981cddd677b98fdc9989afda06661d90f886088971c50df2a9`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L243-L292 `ea69a70d5d6b8f188aaae2738be192626b08b6642441a16ca08ec507a9e76917`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L293-L441 `0f9a37b90b77f46527c1de1a4b1ab55a662b47e90166d9f75416654cdd64e8ad`
- [012 - 6. Teach](012-6.-teach.md) L442-L480 `64ff20aec73752845865f4df33f64fee7cdf75f177daba84a5cf5d1ee1ddc16a`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L482-L668 `d79910abbb8f7558b46f5f3f802296cd8729a6b4743a950c8b97eb847b149d02`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L669-L960 `fca54a97cb378befd54c52ef0ecc2dd34b1c335479088e8ea322f720a4056485`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `42fc5ecc7d09fb42c783dfb66d0a89becc1c003c9d092bcbd30d457f295dadb8`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `926d6b681dc2d05e84a12363ab21a0282b4f9cb653deb719d7d8daf11f6b4c96`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `acf5435697f735943c30316c35c0d41caa3b6f6cbb66e8f746fda2ba11a39ca4`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `d886f6d4b493b176ba7b2a0fc7dc6ef1bd3d8e43cbb964cbb422f72c6606e2b2`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `59d57ae3db184c1c5ae9edfea7ef9c09082c3aceba124a70b64c14aa89cd2a08`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `7e05907085b00ca5d9bbc7d0257724675abd695c24edf2c12670a99b74d34afe`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `8477664d67b77b458beef8c7ec1c355774746a215d8c59f9f4f2ece43482dd91`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `f3a9b277d41162a2d9c1188e055ec29eb5862f4c23b1e17584a9d185a266c2b7`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `b2b923dafd2882b47ff515c30586155b1508c265a1015a4ce5eca4804577c992`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `6ab9abf88df182cbe4d73549e4f59817f110695c5648ad3f91033f9080b0a725`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `17b48abcc2eea715e1a1eab68b39116f446a705a7dbd66c0dcca7c85ad182efc`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `12cd260de78c2f7c989b73c3f00a7e0548e7d4eca7e1694496fda3eeaea362ad`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `6152722842c0690d9acceb27d34abb21f523f9b68e8af1bebfcf8a0e4d834322`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `3f0044fbac4bdc5595a22c23996977bc42d3b825be6ad17bb26b28ea5d7e8df9`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2332 `85379ae0f7747fed9f8d6f94a3f201bc4a0da90394eaebc6ff6928027ddaf5ac`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2334-L2388 `e2f9c7219e6842b67b2c7224418ae32aadf7c88eb12d2fd4842ade3ed4a65170`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2389-L2395 `96a4c8311266240054b538c63a4e74999c0c159b203e88b946926b4255dee3de`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2396-L2636 `a6a30092bc6d25af75fd3ba41a8aa947d3e6692883f0af11b6e370c4cc1c249c`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2638-L2774 `9cb88d802d260dd2dd0498837a89765b494d645574295a0697238ea7e07217fe`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2776-L2821 `8c0ca89a528fd7381e07b9473ae1977403ec7e38445a1c36c9403275aee21b3f`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2822-L2931 `eedbdec0e46ba310e5c9462a25773b8001645c127ec0e4ca4916f87ac0391d1c`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2933-L2948 `12c06f8f8236b922944af3d60931d9bce19a1c44b25294626e575812e1ed985a`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2949-L2961 `96b02999bcb212770c9b909bcf4b033d3ac43bc8509cd16c87478dbf5692ed69`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2963-L3031 `0684963caf59146ac6929b4ff0f103c23e3108c92f24295f9c0ee5271eb1d3c2`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L3033-L3670 `b19499b78fc6bf8fa71235cc1505dfaad25def9bde0310228553c6fdbb3446d4`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3671-L3691 `b42053f2cfc28600c047493a28e7e876ba8453897dae2674c3e1a36bf1788e4f`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3693-L3707 `c3d9d45a09e430401b6ff7d0f25e30e591072cabdc43eecb0fd6474adef8a213`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3709-L3723 `079d7fb7378a6a76f0f1792aeab96f9978fdce9f14ecf67c723e48671673c2cd`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3725-L3729 `fe92eac0a3726bdb68e16b7f32bf270e218650eb44053b67e033ed8206928640`
- [044 - PlanUnits](044-planunits.md) L3731-L3782 `d549a70b77b669428ca841c64f96f8a4e9b1c02733f50d88193c06ef0c569d4b`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3784-L23217 `8c4c947a06b4977d30d1550ef11b71086901909c71661e677c3f6a3183912b44`
- [046 - Migration Coverage](046-migration-coverage.md) L23219-L23249 `390a421477fa0765499ab610787fb51de42e612f582f87b0d229186f2c229066`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23251-L23339 `60845721fd50019596f83a3aed14e2eae89bdc5448089de10235fd0545797998`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23341-L23438 `fcba300179b25cc6dd88d4bbc19e8af3528a75edcdbcf4004912134188f4d5aa`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23440-L23766 `12ba0233dc450efb489191fbe338f9b615d9964244d1c97ee8281337a3dad10a`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23768-L23841 `a99331dc88fd133eb292a2e300fc27299c7dfded499df9be4c88948f0f7d0d8c`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23844-L23936 `ed65266598bad5917015ad9cd20c5e7711d255120cacb1ab3b24978a65a57b25`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23938-L24024 `e101dce72386b7728ec1d2047893f8af86c7fa735c8988122f8d529722bc04e4`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L24027-L24371 `a87cf77f21747d7a24ebe0665511af886bb32b2018c96dd39ddb8f2eb4a96185`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24373-L24584 `82151108029de5f51fb2ebec73773bead2d23a2b49a3087ea4f70cb0e411d1ac`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24586-L24667 `3e4f2c130287c980dae835153038b7c0371bcb1a3635e32ced67124cd74f8c04`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24669-L24734 `ddb4288ba63f45c18fc078904e7455a695995f5e3bf2530d7d9443b8e7a8c94f`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24736-L24807 `b347562a9b92355f9d3bc2dbb89654a04f2479d76bbebec41da69760a85ebca8`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24809-L24858 `188c610c46ac314be027eff2ed63d2e7d96ca951a2d7b7313fd0e8738438181c`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24860-L24947 `42f24a754e0cfcbbf5da87b44eb6b574d67a980cd0ede65aeb5f8068111e3a5a`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24949-L25184 `25dbdc5fbe9426484d5337542e550e7531060bf550dc2acc08569dad567e5aad`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25187-L25204 `8b70fe6984d586b2eaedcf42fdd4c8b48a8091a3cd817e822aed8b814e2513a2`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25206-L25578 `692afd96160efcd808be46955d1ce0407d4dde59d537ae14343bb3fdaee37321`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25580-L25686 `92a3821bb4f92de45becdf2ceab6b2afb7c539c78def7952625fbfa07a72d1e9`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25688-L25736 `7c551b3f8f8fd553a314a618a25f34d34ccff2bbbb1e0ec4c5a5f36e889d40bf`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25738-L25877 `6736dc9e9c86942680aba768cafd38758f1f1e90e45fb5979b1593e3a207614f`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25879-L26272 `ce8a2e2663a2736653a18d0507241fd2b8e45a6101c38a716a5b772ebbe3af35`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26276-L26371 `3a441b6b158ff82665458ddf47e127ea835b45bc2cdb4f26453354c0840cc11e`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26373-L26437 `f75d93434331a1b0c8048b20ac272e7d54c4589298bc63361d58b16b3068668c`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26439-L26503 `f7b339b130713b63336f28346935cfa4c3ca4a4931273939e6c6607f6054d628`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26506-L26561 `ab16282a5f9bd3af8dc4d62b6188bde9d225571945d7fff58e69bdade8730746`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26564-L26759 `8e837629bd1063f88984fac88796c94d2cc400ef2c6c5bcba1f047d4dbcf753d`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26762-L26828 `4c98333f642fa14a7bf0c170e3b0c06c4a18e0f4840ae85f14e797b46e697bac`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26831-L26900 `47fe9a744c9237540171673224284706c649dd4a08acf09c542347f514049eae`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26902-L26952 `49c4b29556453eaf8715923f81e7a49dfd99249e4fdf31f63bb0149e14fb2228`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26954-L27602 `22883a7a82dd93b7055f95271db706a75c94c23bff2acee31066f3331d8ca210`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27604-L28298 `1f14accf53ce97b54eaf5f6636dab27031991b55b72d5f6c31d9b8d7f203dc6a`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28300-L28376 `9e7636181ffc0b0a1ae29613615f3c52a76ee16378c59ac896ca4dcd6519409e`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28378-L28869 `859a342c1dcf036281daf537b57f6b612fd6667a236b5fe11f90f7627121c928`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28871-L29644 `4aef6bb8c247ff419184c7e6ecded723d34bc5c01b9157736c04b4e2bd6c9c37`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29646-L33570 `b04742b7a06ea3d3d2ec90ee8872c1f46c5f8c91a0db9afd8bcd5a94f0fe2ff0`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33572-L33949 `c830e2abc6ed3d77b5304fb3351f0d7f1629b98361e3876445cf0f6f3e0d5690`
- [082 - Addendum — Managed planning paths in Assistant Merge (2026-12-02)](082-addendum-managed-planning-paths-in-assistant-merge-2026-12-02.md) L33951-L33955 `8ebd13f978df80c0a32d24879223c4f0fba1d2a27e506b6fdaad97b2d090de7b`
