# Shard Index: Plans/assistant-chat-design.md

Generated: 2026-11-28T21:40:04Z

Source SHA256: `a2d7b44f7ccc087fec66b021dfbb7eed5e2cc361ad62d539c41b2e196a7a0df0`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L1 `d998a0ff949a10b1fc604ff14343eb9de7a318a7241bd73d5908686b56e9f6cf`
- [002 - Canonical owner-section requirements](002-canonical-owner-section-requirements.md) L4-L12 `c1b428528e19b1adba6a5c21b64d5b63130ef44690ed54db1282572bfc3dabb9`
- [003 - Change Summary](003-change-summary.md) L14-L30 `26996cc0a156fac5e235a88636987a9c831d52fc5486b7ad2e1c22bfe5618594`
- [004 - Rewrite alignment (2026-02-21)](004-rewrite-alignment-2026-02-21.md) L32-L47 `211d91f3a55fc4c635c9f41c6f85002c1f531c92bf37a7742de419baaf1e3f95`
- [005 - Executive Summary](005-executive-summary.md) L48-L52 `b5dd17f284764013bea52d4f048746973e1010f08ae1c40b3978200595789e50`
- [006 - Table of Contents](006-table-of-contents.md) L54-L90 `a360f681e8c5c6b95deb9c3e42af13855c667dc04e63fb9bde0a6891d05efb24`
- [007 - 1. Modes Overview](007-1.-modes-overview.md) L92-L207 `aeccf9885a907087c33e269af91ea7cb7df1add30565c8d072f778fb91264d77`
- [008 - 2. ELI5 Mode](008-2.-eli5-mode.md) L209-L232 `3698c5bc81adc94ab4f9d096e167794003d7a1347ac4f5710daae16798e2336d`
- [009 - 3. Permissions: YOLO vs Regular](009-3.-permissions-yolo-vs-regular.md) L234-L240 `c50edd0e8796579b5792af41582a96def57f3bbcc0cdb504bd61d63cb5d79429`
- [010 - 4. Message submission (Steer vs Queue), queued editing, interrupt, and stop](010-4.-message-submission-steer-vs-queue-queued-editing-interrupt-an.md) L242-L291 `ef54d1d22a9152736d5bcf8b5efac4f17913e0ac104c13c8c24bd4df652385ff`
- [011 - 5. Commands (slash commands and custom commands)](011-5.-commands-slash-commands-and-custom-commands.md) L292-L440 `149a646f1c7e71bd48bc32f97c218ecd35d360ee092f5435bec10f768aef4231`
- [012 - 6. Teach](012-6.-teach.md) L441-L479 `098ac91a72d2ea92587c83713d5504ad940ac9fe301034327e4d5bb84cae3b4b`
- [013 - 7. Attachments, Web Search, and Extensibility](013-7.-attachments-web-search-and-extensibility.md) L481-L667 `7543a490efbd79d5f5d4b8cc7bfa89d1078fec9098890853d559ed31dc0493da`
- [014 - 8. Plan Mode, Deep Plan Mode, and Plan Thoroughness (PT)](014-8.-plan-mode-deep-plan-mode-and-plan-thoroughness-pt.md) L668-L960 `8ed946d1684b1e28d299dced3aeb1a580da9449ce1bbf16e8a4a5da2c864db57`
- [015 - 9. File Manager, IDE-style editor, and @ Mention](015-9.-file-manager-ide-style-editor-and-mention.md) L962-L1004 `ca9623774d2ca8861d7deb93aa52009e1966f97986991fc9b252f40a4a0c094c`
- [016 - 10. Chat History Search](016-10.-chat-history-search.md) L1006-L1077 `67469d111c18e1e6ee78ea286d7c7c4521b46f2b01d13dbccd1700c1f9a91ccf`
- [017 - 11. Threads and chat management](017-11.-threads-and-chat-management.md) L1078-L1258 `6dd382cb2ed9391c0a65a616d21df76a8c19cbcbd6adb3d2c670997af19c8266`
- [018 - 12. Context usage display](018-12.-context-usage-display.md) L1259-L1365 `2d9cdbfd102fe13619d6873f0fe84c262960aae0e317853051ee8f9cb589b77b`
- [019 - 13. Activity transparency: search, bash, and file activity](019-13.-activity-transparency-search-bash-and-file-activity.md) L1366-L1783 `fc639976a8ae74359507e47cd5f1b595c80f48bab3e20e363f727d6c22f7f95c`
- [020 - 14. Subagents & Crew](020-14.-subagents-crew.md) L1784-L1901 `dc194d5e25ad574b919ffb9a74d6356ad85ee9df7deddd0e0906f24d3ac2e47e`
- [021 - 15. Plan Mode + Crew Mode](021-15.-plan-mode-crew-mode.md) L1902-L1935 `4c317b50e03c9b0b1cdf7ca290159f3d759f3b6b2d0fca6e3e6bd798c7ae3d03`
- [022 - 16. Interview Phase UX (Chat Surface)](022-16.-interview-phase-ux-chat-surface.md) L1936-L1975 `669859ab28eaf55d03d5a46bcfc71f54e5aa681da41630e15e9a45cd969dde78`
- [023 - 17. Context & Truncation](023-17.-context-truncation.md) L1977-L2090 `21b5daded162712b3a283c03a2515e0c193800514752b0223c2187670b23b1f7`
- [024 - 18. BrainStorm Mode](024-18.-brainstorm-mode.md) L2091-L2102 `51caaa540751fae9733667d32bf09f187be87c5f25c2c264ef91424dc8bc72cd`
- [025 - 19. Documentation Audience (AI Overseer)](025-19.-documentation-audience-ai-overseer.md) L2104-L2113 `998b8618558bbe2a8ebc4bfdc3b0b4aa2b37245f5dc04083c7656e00f252ec71`
- [026 - 20. References](026-20.-references.md) L2115-L2144 `b3b4834e4530a99f0fe0ce86c169173e490bd8c1d626c47f879ce034df5e6fc2`
- [027 - 21. Dashboard Warnings and Calls to Action](027-21.-dashboard-warnings-and-calls-to-action.md) L2145-L2163 `9300ce104d8ecb2a38bbdf50ec0306b3e97c83ce5d2b23575c71238152c58d4b`
- [028 - 22. Live Testing Tools and Hot Reload](028-22.-live-testing-tools-and-hot-reload.md) L2165-L2199 `aac3e01fb4915c0bcf826670ce1521f535b9134a1f74ba096fbd76b6f8a53175`
- [029 - 23. Gaps, Competitive Comparison, and Enhancements](029-23.-gaps-competitive-comparison-and-enhancements.md) L2200-L2295 `d7a653768cf8a04286fe7e72ea21238e55a1f44a1bf1fd244b3c4664aaefdaea`
- [030 - 24. Chat thread performance, virtualization, and flicker avoidance](030-24.-chat-thread-performance-virtualization-and-flicker-avoidance.md) L2297-L2351 `348ef0f3ffcc5ec019b4d1b253b39e174b64dc79fb2b7d8827279831ad3da230`
- [031 - 25. Context Circle Enhancements (Addendum -- 2026-02-23)](031-25.-context-circle-enhancements-addendum-2026-02-23.md) L2352-L2358 `52df79ee240ed70411327ccdb225633f57e535a5c1822dcc8221c0e20dde98e8`
- [032 - 26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification](032-26.-auditor-audit-to-repair-loop-model-provider-settings-invaria.md) L2359-L2599 `738d83fc679fc8e0fe412e0048701eaa3a1404a0a0a19d808fc627cf0dfb5497`
- [033 - 27. Persona Control in Assistant Chat (2026-03-06)](033-27.-persona-control-in-assistant-chat-2026-03-06.md) L2601-L2737 `10678fef9f9bcd769735c6353aa784a0fe8954fe44b7d5b349bd0a0116714041`
- [034 - 28. Markdown and Mermaid Rendering in Chat and Planning Surfaces (2026-03-07)](034-28.-markdown-and-mermaid-rendering-in-chat-and-planning-surfaces.md) L2739-L2784 `66aa7e2169191a751506e1cf177abaf760c18f9a829d9e10358a57c66d710c02`
- [035 - 29. Natural-language Mode Invocation and Wizard Escalation (2026-03-08)](035-29.-natural-language-mode-invocation-and-wizard-escalation-2026-.md) L2785-L2894 `0c8eee47da7872c533abc1f8377fa92c7dbb6ab1e27749322093263d5419d7f3`
- [036 - Unified Thread Blocked-State Lifecycle](036-unified-thread-blocked-state-lifecycle.md) L2896-L2911 `4cf02795989a779a1b0cf0c1ccad7cfe927352201fb1d9985323f78ddd57f2d0`
- [037 - Worktrees in Assistant](037-worktrees-in-assistant.md) L2912-L2924 `1362054ee90bbee5eeed94b3d2a6a1266c5fdaa052ade766536d01ec31d63de2`
- [038 - Ledger Compile Addendum - pldg-20260630-001-feature-intake](038-ledger-compile-addendum-pldg-20260630-001-feature-intake.md) L2926-L2994 `5bed3f3d70b33ea2dc25126dc2796cd4e0e6fa6bdff5918d8d9bbe0f3536a3b9`
- [039 - Ledger Compile Addendum - pldg-20260624-001-provider-updates](039-ledger-compile-addendum-pldg-20260624-001-provider-updates.md) L2996-L3638 `5514e873486ca0d256c467967a784493f27c5dc39dc5f1df4677b41394b7728e`
- [040 - Shared actor-boundary, route payload, and blocked_notice packet](040-shared-actor-boundary-route-payload-and-blocked_notice-packet.md) L3639-L3659 `ed7fb1ef21e924b4d8e05db9b79216c16bf0746b87ea167348975a792c7fa354`
- [041 - Shared Conversational Actor Runtime Identity](041-shared-conversational-actor-runtime-identity.md) L3661-L3675 `d7f843cc882c88b35d3972f022f7be3ce31125c98e6839dd9ee9014f6b8da148`
- [042 - Chat Route, Permission, and History Behaviors](042-chat-route-permission-and-history-behaviors.md) L3677-L3691 `a786e5f54044a248a28a11d0de288189f84b0c81c543b20d4302596f138ec706`
- [043 - Owner / Consumer Map](043-owner-consumer-map.md) L3693-L3697 `e294d0b3a643b5607683d0dd460ca80a9802dcf2bb51defe44cc962a1da618a0`
- [044 - PlanUnits](044-planunits.md) L3699-L3750 `837b4686789cc719e9cef23c6fe2c2bfc4f36bcffe0f7be0a568c3e7a8531659`
- [045 - Shared runtime projection addendum (2026-08-13)](045-shared-runtime-projection-addendum-2026-08-13.md) L3752-L23163 `843f3e4f24464a248627bb8f09e64bf09d280a246a5e6cfab3d81e97975fac92`
- [046 - Migration Coverage](046-migration-coverage.md) L23165-L23195 `7390019aec745f20b2502a22ea847cd809345e96808c8cf8199c6beff689f7df`
- [047 - Ledger Compile Addendum - pldg-20260614-001](047-ledger-compile-addendum-pldg-20260614-001.md) L23197-L23285 `e1cae62c3e07267874d842f4c4ea9b90a5c2da342486a8b735ca88c9bef0ad16`
- [048 - Ledger Compile Addendum - pldg-20260615-001](048-ledger-compile-addendum-pldg-20260615-001.md) L23287-L23384 `994ef76442fcf2c86772eb2429f9891b49062ca51f66df977fffa470b2e8efb7`
- [049 - Ledger Compile Addendum - pldg-20260616-001](049-ledger-compile-addendum-pldg-20260616-001.md) L23386-L23712 `d195382806884d4b9592dd4a7cd2755641158ba0bc12b17f9b654fd4785344f5`
- [050 - Ledger Compile Addendum - pldg-20260616-002](050-ledger-compile-addendum-pldg-20260616-002.md) L23714-L23787 `c9157914d46320369deb99eba0e438f1f2220fb509045300ab539029ff66aeab`
- [051 - Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard](051-ledger-compile-addendum-pldg-20260618-001-prd-planning-wizard.md) L23790-L23878 `dd44d11c9612f02075993c1964a766b50339f91f17e9ac5ee87206f1f32ae765`
- [052 - Ledger Compile Addendum - pldg-20260622-001-fff](052-ledger-compile-addendum-pldg-20260622-001-fff.md) L23880-L23966 `cec99c3b7902a4c172af329adedcb5b34973350e4566bb41ebb65719b9852140`
- [053 - Ledger Compile Addendum - pldg-20260626-001-feature-name](053-ledger-compile-addendum-pldg-20260626-001-feature-name.md) L23969-L24309 `fba1af9b7bfaa7ca86536b613f1dc1bea4b903c9511d2a614df2c47d476c4bf8`
- [054 - Ledger Compile Addendum - pldg-20260627-001-feature-intake](054-ledger-compile-addendum-pldg-20260627-001-feature-intake.md) L24311-L24522 `21d0529624eb0cbbc88e7b649e5af7fbfd3111e7ff009506e3d29b7338c155bf`
- [055 - Ledger Compile Addendum - pldg-20260701-001-feature-intake](055-ledger-compile-addendum-pldg-20260701-001-feature-intake.md) L24524-L24605 `2cc4be5851af5cefaa52fd23d200bd8fa2199ddfcb8fd0542eaa0c10314769a6`
- [056 - Ledger Compile Addendum - pldg-20260703-001-feature-intake](056-ledger-compile-addendum-pldg-20260703-001-feature-intake.md) L24607-L24672 `c009413c72c1d13059398793ab09c5447c7260340282428531b2b8cef67cd45a`
- [057 - FABLE Residual Chat Mechanics Cleanup Addendum - 2026-07-07](057-fable-residual-chat-mechanics-cleanup-addendum-2026-07-07.md) L24674-L24745 `1a3322b03bc08dfab268e87c63baf163940f302fc0af8500f3b1b25905beafb5`
- [058 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](058-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L24747-L24796 `35e61b76e7966b77fcdfb1842010dd52c17eb5f60811944c1977288b3619a334`
- [059 - Usage GUI Propagation Addendum - 2026-07-09](059-usage-gui-propagation-addendum-2026-07-09.md) L24798-L24885 `0e7e12f528fbc20521cd492a18491a065e63519fe2b82e4585f912ac210e6b18`
- [060 - PMConcept6 Chat Polish Addendum - 2026-07-16](060-pmconcept6-chat-polish-addendum-2026-07-16.md) L24887-L25122 `fc3fde84b95b93ed4693aaaa3362e235b74f6b93013ee2b87ee56b3a80e003b5`
- [061 - Immutable conversation restore-point lifecycle - Known-37 completion](061-immutable-conversation-restore-point-lifecycle-known-37-completi.md) L25125-L25142 `f7b683c69023c79b795dec56b9b0c48cafff0185d7b5171eafe8f8e991d7fc80`
- [062 - PMConcept7 Concept Promotion Addendum - 2026-07-23](062-pmconcept7-concept-promotion-addendum-2026-07-23.md) L25144-L25516 `eb7cff38cc0fb06dc10d569f4c7a58181d8de570ecb4fc1bbf0a1efb93eda926`
- [063 - PMConcept7 shared Assistant seating and context surfaces addendum - 2026-08-27](063-pmconcept7-shared-assistant-seating-and-context-surfaces-addendu.md) L25518-L25624 `174aef07ddfa7f34378eaf22af3727159dd882a270688a47677ad469e9ab583a`
- [064 - Additive Correction v4 — Consumed Assistant Behaviour (2026-09-03)](064-additive-correction-v4-consumed-assistant-behaviour-2026-09-03.md) L25626-L25674 `b90fbdb390c0299345052512af1e3fbde9ada338c12c1bae61ee86430f7d2993`
- [065 - Working Notebook Surface Addendum (2026-09-05)](065-working-notebook-surface-addendum-2026-09-05.md) L25676-L25815 `329047f318a9b77deb3fc390d44c73b2339b5d36646cbd6c1921e0005857aafd`
- [066 - Cumulative v3 Assistant Interaction & Surface Specification (2026-09-07)](066-cumulative-v3-assistant-interaction-surface-specification-2026-0.md) L25817-L26210 `9a1e061152f6c26e33d17ccd4d478e1cc270370b0c0fdca83ed9a992edebd639`
- [067 - Research decision packet review](067-research-decision-packet-review.md) L26214-L26309 `06e8407d8307b5fae676d5f0d200520bcd1dd613fdace421b71305147aa99d9d`
- [068 - Context Lens Source and Preview Reconciliation — 2026-09-10](068-context-lens-source-and-preview-reconciliation-2026-09-10.md) L26311-L26375 `29f8a07cd887173bc76f43cbed5c150853e0e162f23b120d7c91158c668be69d`
- [069 - Compaction completion Event Authority (DL-039 and DL-040)](069-compaction-completion-event-authority-dl-039-and-dl-040.md) L26377-L26441 `e9b99b5fa1fd2965f05b66e8c30231025fc422a7bf079ef69ae21a1275d11232`
- [070 - DL-042 — Historical TODO Event Migration Consumer Boundary (2026-09-11)](070-dl-042-historical-todo-event-migration-consumer-boundary-2026-09.md) L26444-L26499 `13e46b59d1769912b90fc14ccaf6f96c3e44d7ffef921c11237fa2c11c3fd5ea`
- [071 - Restore-point created native and historical consumers](071-restore-point-created-native-and-historical-consumers.md) L26502-L26697 `82a60a90ba30beacacccaf9c020fe8774c3a7dd41bf065a2ed4ae51c6ce76b1c`
- [072 - Deleted restore-point passive history admission](072-deleted-restore-point-passive-history-admission.md) L26700-L26766 `ac09b7920e41cf42aaaca3a904efaaebe4364409d02b6ca892a3c280da77f10b`
- [073 - Expired restore-point passive history admission](073-expired-restore-point-passive-history-admission.md) L26769-L26838 `a2812bdbc662a6af388125c1840b72f39500e87efdabd0fe6e4f7d95390d882d`
- [074 - External Research Decision Packet Consumer Addendum (2026-09-17)](074-external-research-decision-packet-consumer-addendum-2026-09-17.md) L26840-L26890 `f0180fa41edb7f38e7ffb3154b6249e6e593ac75cfa6fcea8129149c1da25249`
- [075 - Chat WOW Turn Presentation Addendum (2026-09-27)](075-chat-wow-turn-presentation-addendum-2026-09-27.md) L26892-L27540 `8f5b4f6e12d780a055c5abcb5163390cf35b131a406c4e16e9298e679e1ec681`
- [076 - Wand Modules Redesign Addendum (2026-09-27)](076-wand-modules-redesign-addendum-2026-09-27.md) L27542-L28236 `2d0748e35e958907c8d7f57f7a48fb0b35f56bc03d2f139c73b1f854d4736ba4`
- [077 - Chat Tweaks Addendum (2026-10-08)](077-chat-tweaks-addendum-2026-10-08.md) L28238-L28314 `c7734e0117024c7ad457e263ad2c717b3d200892e18334cec39c372d1b008fa9`
- [078 - DL-180, DL-181 and DL-185 — What The Chat Opens, Its Column, Its Command Card And The Port (2026-10-09)](078-dl-180-dl-181-and-dl-185-what-the-chat-opens-its-column-its-comm.md) L28316-L28807 `d0c5dc1a6446aeaed33d5fc66a115a203bd1a3db93b57154a1830afbf6577783`
- [079 - Grill Me rounds and agreement — DL-218](079-grill-me-rounds-and-agreement-dl-218.md) L28809-L29582 `b358ccba3ed0ff2159444a20e43b370370af983e09739ccb0ac35f0313cdd389`
- [080 - Command payload definitions (DL-333, 2026-11-05)](080-command-payload-definitions-dl-333-2026-11-05.md) L29584-L33493 `9a8352a08820baf752be2ed39b7f47c16c0a90c3aa7b83d097cc3234843d4df6`
- [081 - Markdown Pipeline, Streaming Correctness, Sanitization, And Math Addendum (2026-11-23, DL-2601)](081-markdown-pipeline-streaming-correctness-sanitization-and-math-ad.md) L33495-L33872 `303ad91de2487e19fc3fe098d027fff15355174fac972303fd11178fde8057fc`
