# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-23T07:31:00Z

Source SHA256: `c401b6848a8e653fc8d6a63299e6a29b7cf266e3bf6635af60b1def4594793dc`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `360b4c39713a3504e265a7255257ab2708093799449e473b17518dac6861d7f9`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `a3eead882a637aa8c230cb148312250979f5442f1c3fa9598c73170f72ba567b`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `6c6e6e4472afb4d49e5944d8b81d02cec89801d6f4aa1852033d0d73244402c7`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `5e96d079066230ef28f24aa8dd989de897ff71ac88fe4438cd409731fce50dae`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `7f04f21fb0960de8ee071e7b0fd47f1cbb225d8b785307be7fe26ac8ac63dd3f`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `1e05aec2308cb3c82042c92c5c0b22578e504da0d37db333530665c22186b1bf`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `e6798bf984fdc94338d7528ca914c4ed937cb8a33d9246f37d60961ec6304fe3`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `ee527759a8e845f63341f862c473d4fd22b4c96fd38030c178a34dca3f13bae5`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `2df06e8fc9985d312eb9d054b9222bd0b6c3ceb9cf0682fee20100aa3b1af0ce`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `61255ca1545c34c4be5e43130bdd3cbba7c0549bcafb9997f27f135062e910fb`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `67d1c8a0213840f95418c848f302aba8edb191263f57acf6606097e2b474dc28`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `813da59b965ec04e0babe1d2d59454649f9df30a0ed27bc5b2a5b07a595b7ab7`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `06601feb6e60d309d3109464d8fa3229f4525be01848a58b2c57ef29e1a5f445`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `43a1d7df7606c9c9b9742a7e3cb038fca6bbbd578f8cd78542adc0ad71b67128`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `ba92f742aa2139d55f12db2b4b2d07e328d0f7aa92870e57d49060d8b526d65f`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `14326db7d548f4fd8d41e8ad69d6097f76dbf0c49489448dc1bc61925119b526`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `0244f53020babb17129be04c4d3ca2889114df117b82e3c3da6233131366d579`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `4c000b5b6c48d356bdd186d7e95ed760bc28a880424575538f8975a482b9b71f`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `763b1e90c332ff003e6e22e12ea4d834db23055d3b6b98fbaa275f20e9ed98af`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `0d50bea5619dd28d6374d6fe48288f10ba54b39b09990dadf433ce350a18f81e`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `5701a79909605816e98acf98b7bde6ee33b091ff71dfe140c20f3efa883c1410`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `80bdffbb8cd102aa809abab6936d84abd7e3c83daec4c2b8f8996e8641438b18`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `ccbb8fe6e81e6b6df8f3ddb019489306e783e268c91f111e639cd398084faa13`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `5d2ef3d81e4651047d6373dbee875d2f0cd6f3297a7abac67a9470663e27db4a`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `6ef9ee42b1aa06ee1fa9797072b5184d6ec73fd2d647fd42aa5743b14e0653b9`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `b52e335ef085ad2eca8a53aa921638b403058b9988065ec550bcb841f42b3f05`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `92f773b7629ab7bf719d9c00c4a856bd3b0dd533b514f17b02df9d5f4e9a55e7`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `3eeb6b14bcb40ac15f70277e4694138af19d5579cc30a97b2399e4016cf06514`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `8924b76836955ee74633940fc4dc9ef64c83ab3aeaebcd0017282f5608f5e815`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `978672ea22e4399c43993c22d4b5e8d0edb5efbe2e1c0ad59384df1a1bf3f237`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `d677e23e82f4d5655751a31ffb920f82d4e55d398494d89b258fd8b69c4aa65c`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `be860560a50871f6a9d1d8a6bbe6b973bdfe2bfe986a16aeed5c307f6430d407`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `54851f2121c1acbd425092489107635a2e1fbcadd8ecb48ea45a41a5b01e2542`
- [034 - PlanUnits](034-planunits.md) L445-L4609 `6fa9b2bb80f98e4671169e1b1e0519a6221f2443f8d0746b953623543fdcc510`
- [035 - Migration Coverage](035-migration-coverage.md) L4611-L4621 `9aed292d8da60290b6b850209d58cadf3fecea40f2bcf9262b7f8aeb436bc912`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4623-L4757 `e79b83540a0b43e4eb006e75848f0112426b5ac9f0f04b1f1bf0185c905f44b5`
- [037 - INV-028 -- Rust workspace builds stay fast and never name a build host](037-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L4759-L4770 `56b116a4a44637625c4fdd97988b740d2fc433278f273c10baf193e937c07ca0`
- [038 - Build practices addendum (DL-2615, 2026-12-02)](038-build-practices-addendum-dl-2615-2026-12-02.md) L4772-L4822 `c463f89f0749db9c409812784aa7bf985e5b7ef75645eb2baa0b73ad92c03cee`
