# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-12-23T07:00:13Z

Source SHA256: `92b9df06a95b83fb407632f8bd9a952594a0b841b74e3d6c89f4a375dc8b3665`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `22e3ad0298c432d87970d6accd6dbe4ae9ad6735e519331c9c02ec6723f8f573`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `70cb80a8330c7fd364806311f81189eff6c778910d6d9d75ec0eee746631ab62`
- [003 - Change Summary](003-change-summary.md) L14-L30 `18e1bbbaca9037932bb5e502d02417d3b2a26bcf3a5aed66d21606f1182d1b8a`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `f445501e2f93a55a1402e4bd8be76b3620b9026fe8377d2e6e21e7d68394b32a`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `ac123f4f6b7428d39f15ab605a001d5d93a505e77357d9d05cfe4588e6d8cf81`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `ce3fb4973b8c50113440470bdba1ce18b8073a15ff96fda2e068031b3283e54f`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L208 `6a6915e8fb7da0a8c32a1000b10384331b9f79aa59709dfa657b2d46fbb30c89`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L210-L233 `4ee782cd83c77b32b71e80f0a8325d983419196fdf27a4b399aeca767b2793e4`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L235-L241 `230681aa82736af8ff538c5f34f0b03b4d6acfe8db7736406b25e6a4eacde80d`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L243-L292 `f5111665b985aac33bb85d67e683447c4b4fad8d2a70a808ae665e8f03edf13d`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L293-L441 `6a64ece0669f575ae48a82863fa0ea0670536b7d72cb68f64b2662d546fb85c0`
- [012 - 6. Teach](012-6.-teach.md) L442-L480 `47581dea6f278a52f766bae2b3a97db58545b30c9008816bd11935e48781dbc8`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L482-L668 `8a115bc4fb2d0ed6f361ed872ac0ceb25fb8ca11dc14e99be3bb38aa7323141e`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L669-L960 `580d47248f0011d277624c5ffd7f187dc81e0608106b72518e90e0d27b61bb3f`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `c8d93397e915804c9154670db5f3b96ee1a30649a0e26ca040e7c7c9499db5b0`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `811faea233a3553057e402db5c7e0758839809b989d14966c692de562500a185`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `9a935bb8afca5ee3d8ad5d6b661eab7e72b1d7ca2511e23409d3817b38333408`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `0e3c3bb82a6eeda4bb9d577657655a0b778886cf43d5b4fadfe8982f28cd35d8`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `62dca373786acc75fd24a1abb7f4f4bbab281c3166efb06ff91e0af92c4961bd`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `1b9725e08bb017d50bbe079f417b0ca025a9ee8282b25e298977a87ba33f6095`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `b6b30f65ff5118a5584cd16fce65972c5416cba1efd7cb262dbe70a4f187856e`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `c2afeaa2bf3a78ebc6092380575b812c6cf8b024f9f2f51ee96153a2e90e978c`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `b8bb79151acf50116bf1933ffcfe83c1a3bc2f25db3a960d6592c37a2b111a20`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `835ac94f471bc715533d827953af07674e7bc99aa2cf5046dc3c8079635b9510`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `95e78cbc8ffbde7fc69e403eea848f8eb9b6f4cf2060d97f5fa83b7976f35eee`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `083bce2506bf4076f50bf7ce4b21a8bd3b6ca2bbf9166a25f9a59fdbfb91f965`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `48173d42e9f634f06c0be64b154116de065c58f2cede374438fbb5ed65533d15`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `2748d930ef38969a963169623d5411d7bac23e2ef8f51ff91ba52bf97b8f307f`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2332 `d5b80505d66cc6d0c6fcdcdcd178d40a85c54dcbb7b2b7e15d9a0fce6ef24428`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2334-L2388 `df1171a86a01153533f7cf06b8dd2812661b9c3759259599d7ab842150a0fc7f`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2389-L2395 `4a6282459661bd329af00e3ae006a096106df2b1da2d9ce3b4965a286cd45ce8`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2396-L2636 `75362007f012fc86506f4327b76ff5bfd06bcf05858a563407ecfe1920008265`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2638-L2774 `0a59e9f0aec57462abfa8c5043c41b763f58742109112642c7c33a8bcd07396c`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2776-L2821 `3ce328c487a5f05dd2b66f732122dfdc330957a931365f0d79e08f23f1b68852`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2822-L2931 `8e0a75bc40be1ca14b8eec0158801d3b68cc887d4320baf1b8a40c8ef3e908e0`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2933-L2948 `f205e22397e413b853e4c4e7f3ed30c9ea7a24351fb7b695a3098d0f84396bd4`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2949-L2961 `dd4111ed352c3490183ff9ff92b324c05c482be3a724889b89fa3474ef7f00f4`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2963-L3031 `f31f4059b3dd4e56cd41e18adc530823ea0d95c6c497ac90b3757c40b1c09de5`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L3033-L3670 `b82257a0e6069485f7c912cd229e9f36e82d3ddf28efc160759b3d3ad2c34d3c`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3671-L3691 `31d135836fb9682ac36744fb9265d1bb8cf0482909f816cbfdb6efdc359e6794`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3693-L3707 `31a3935561c9e7257b1dfc764dc2f53c537cee333754aa624f099c366f2d6142`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3709-L3723 `131595eda4933fceb41b8922992a5f53f2b9bab8f525d941685035f0c47ec5bd`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3725-L3729 `495e458fa8466ecbfd89c4e3279ae138630efa99ab715745a10cb0aba16d36da`
- [044 - PlanUnits](044-planunits.md) L3731-L3782 `74bae035d4c50c31515f9f5a66805f6a4c1c71f6139e5cf26a8d19ce4afad0ab`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3784-L23231 `3f4518b2cbb6eb3cb4bec0756ffdc5c035d00ca25d6e7a465b99dff620b49397`
- [046 - Migration Coverage](046-migration-coverage.md) L23233-L23263 `1c1eb5e78d24c640acb3e5dd5da46ee440eee006d3b100bf14c83c177817f792`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23265-L23353 `4337809b359713cb402c62697262f53d0267b92a9b199913ca8eb1a2a7f802dd`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23355-L23452 `495c68a06a9dd97b74b5ddba152830e7c00f5d0e64257ef7116c08a227b29a5b`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23454-L23780 `5128f5563d454b89a39d658b8f965c91043734d9324ee0602bb897ea395487c0`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23782-L23855 `6dda06059f578986abf32753b04f8efdd826bb6fe6f32bc70acc807094c4688d`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23858-L23950 `f298fdefaae8d2dc598624d5070a2e4ebecfc362b272c50f18f3892328aba2d7`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23952-L24038 `ed7200aa0eecc1b1dd8b797dcb4f970c94dd962a384061f3d2517281563d3a57`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L24041-L24385 `c91f68054217e26916ba82b805fef0f9df6afb9f723d264f17b102b3d66e2446`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24387-L24598 `230098957ced32f13b15f4f7e0100f668062726640a47185c624ee633327eb31`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24600-L24681 `c1593a21080f44654046b328199408edf40558866723704264f2727ec82c87c9`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24683-L24748 `a7a366caf77b9a60bd6f0969c3a667b64e16d60700c41084680774ead3ebc179`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24750-L24821 `890b562eb27941fd6f30c772d540f475e93b9d831ea64a30c08904c0b984053f`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24823-L24872 `2081cd11f701e58c0f9bf85604f2477ac827ad0cc82431365bca6f08b54b5ccf`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24874-L24961 `bc2b72a9dbf9771d7417c4c129edc474f906c94a24372033f48986ca9f56991b`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24963-L25198 `48581b81d8efc2bd2f40e4e49243e747b60afd781ccce76050324d35938f19ae`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25201-L25218 `2d8b5dc2f9f2e317c744fe356ba56d197544836e6bf4187ecafa50d155b40403`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25220-L25594 `0eca2879d709483eaa675d14a2e12205116fee4a90903c8cbb1205096b934b00`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25596-L25702 `3afbadfd74a55715d457c0b5b5e3be80dd89cd7ec9b1074f8a5211c7e330885a`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25704-L25752 `e6b0517e71218765b2ae522d4b6db3e1535d66582a91497264b727c191dbb6b0`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25754-L25893 `47778177abceb01dd417e1285ab88f26cccad8229955ae0ab67cdc61526cb2dc`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25895-L26288 `03bdb83bcfd3e33f53f630ad440bbb9a13768fe5a581d9b994058e2eb314f9a8`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26292-L26397 `dfcc4b987de596e3931d67e7ec449ed93629c39c76d415ba1e455148a25baeee`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26399-L26463 `906ca48a4f316985530e062c21a9178a5306d04420f1a751c6874c1b20618c89`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26465-L26529 `9923fdf691ed7d592f6f84be4e58dcd4612e49185568070242e05a41e631f755`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26532-L26587 `9d1f238da700757e3f02156e81bdd848e1ca27c118a1b1c0ff7d5a64f4644f0b`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26590-L26785 `723c9aa67cec04276d62e3e5e5e0297d54091e492647fce6526a30937d35779e`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26788-L26854 `feb8fd3b671ac5c15782dddbb6d4a9c8856eac6bd777eccb9da4683f4d627988`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26857-L26926 `2fd4b4d693f2f63a72a70fdd91496fe5164cc496e75b7e47db797a0e05e059a5`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26928-L26981 `1a6af0331ae10f9ae455b82e8a904d0b6ad4f5f35f3d2afee345ab59a31a8fbd`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26983-L27631 `b69b77fb27c5606bc514b035b66929e86c0b82d7d53e3d77c7296b36216b6aff`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27633-L28327 `1b912b5ad6d85ded9bf60ed234168eeb9fcb286432510bb24cadaec5ddb15352`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28329-L28405 `e905b5466d0ca157f79d222c8240bd5efd831ed18f702ec302d43097cdcd7eb2`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28407-L28898 `0808e7d2feb239a7319632e5ce15e1de04aca917d7362f6de42f6dbc0c9c8844`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28900-L29673 `b42f5237095c7283151b89e74a6c151efda7da36786485446665bcab5b431ab9`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29675-L33613 `dc61bdfaa2a15df1ab4375fa9fa3cbe79d20e553ada11719006267a9f3c01e0b`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33615-L33991 `5a9fe0fb795e68f79c999460a27f82742207557835a132c76fead50ff6114801`
- [082 - Addendum — Managed planning paths in Assistant Merge (2026-12-02)](082-addendum-managed-planning-paths-in-assistant-merge-2026-12-02.md) L33993-L33997 `86cb2d46c40239436a09a92659f34618c450f386ee561baa5d1e580a0098515e`
- [083 - Screen buttons addendum (2026-12-22)](083-screen-buttons-addendum-2026-12-22.md) L33999-L34063 `416ebd60d09cbad6e380ea07ef4f899bcc53ef4a78dcafad9da8061c95afd2dc`
- [084 - Whole-plan gap addendum - 2026-12-22](084-whole-plan-gap-addendum-2026-12-22.md) L34065-L34157 `abeff2caa94a34f5620dceb883b1da2f4f4de3e314eb7a0c4bf907f2c20ed15f`
