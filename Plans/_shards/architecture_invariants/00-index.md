# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-02T22:21:45Z

Source SHA256: `d58c001bf53731e5de48d12396e94c5dcbfa4a94f0838d41e8732ac47d3dd3e1`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `367a713dc904e30c180d82bcae040e7d3fcd9d2977268efdb0a13d36a7532c5e`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `2e87060ed519c491244fc41beaeb9d9936805aeaa879255f4ca8454b1659efa6`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `bd491f47044f783d4c417a6ec007174121e9e27951e4ea626b0805dc94ee104f`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `d63da55bdbe860672b40940d89477382ebd6b9013d4de6c8d4a0de7e76d2f1b0`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `d42c5405917a03b30ac4fbbad06ea433dc44f0698fd188c352ff3139354def11`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `f77204c9137f6b7b0bfcac9825367816005193d81997247884e5f6240d438857`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `fc499ca55aa3df6d7f6592458482a831276187e6abd1d11ce55519147576905f`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `ae3c85e420fb50082d96b3961f95fb4a3363b142f8450a72adb40e1ef758fc45`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `9dfc0833290c4f99d9aea73384e799390d972d7c868c7156498006c0b8d5fdb1`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `8f80b8b3ec459d3560559c223633072dd557d645bd17d96639c6894b50035beb`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `49f156e604dc88105f21dfae81d210da2f53268dc521010d9db66979187a5d97`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `b7ec998dd124751af634818c80001ca004df62200caff8661a1afb52b3e9e6b9`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `6b2368af94d8d1056fdba52543221874a25cbe6abd3299f0963070d1995229f5`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `3cf134b768ae2bf8f7c207e5a2625cbc300719e03bb6a276e9db4da76196f4ad`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `9792399d6933d196da49ac09e4c6cc9cd4a53a2b48277347a75b7c14d1463c90`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `378a75775ce101e298f6cf4ac3878e20d940bddab224e6daf54cfd1450c9219e`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `c56be3d9075a642209bb1e0935e90ef8d7ab7c19b3f8045f226bf779dc818d90`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `b774f85ee18d7d075064f772836b1d506c51f92dc518352a4487d2d671504c82`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `8f8bfda783f24538dc95bdb26db70e694140a0c54602fb32ef11f032cae88ac7`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `e718229c7a01b7bef539471d37c5a400efec924534e0be3819f970070ce10b77`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `a37a333a948b3aece059188a8e295fa3e81f95153640ea83e8390cb31d660f74`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `c11924bc489871f735ca6bc0c399d9b57a36c3690f935ca4bc808210251248f0`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `7ccd4ddc00943cbf9e1a886b66ae4d1c40d06d9b0fdea5d5909c99daeda9edb8`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `b5b54cfc49fcd53a6a43f53d334fa506d34be6dddea212a8aff6e255f018e5ce`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `04d6ee06c6b24a8269d1b3d62ab010391ade743158177dbabf9a7656fe347e78`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `f15f1ab984bbeb7c8a8d4e213374ab64a196fb00ff058c4c1aff93ba80041d48`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `8ab97562021843e69c983b06a36fb149e35e9ddb724119427fa494218c113c8a`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `fdd28141aab0404ad0560289a803554b42655c3b4a0a00ac58b9ab20667229bc`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `4fd6e827450bfb4ad2096de71557bd245961678139c90e75867913cb23f0e642`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `9e4ba920f0bc5c80cd8b6bcefd79016ce7606702ebb141145d353ed9cbc0ee14`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `7086880db1d329d43f78fbc40a690faf812f90321ea34221c943798385f8eab4`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `291207fb20f53916beeed2baf8f54e16af66056a8bb700244b9c4ab5f26b536e`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `b1dc0f342175ff37459cd47371a4c80f9be8514d57660b9e7411ec79a33df9bb`
- [034 - PlanUnits](034-planunits.md) L445-L4534 `a4820939db3a2dcf7bda9671ac37671088087e86cd0bf3b43c0d74b23dc741c3`
- [035 - Migration Coverage](035-migration-coverage.md) L4536-L4546 `a2a1d167f7626fe3a261b2ce50adc3619b368b732e7d4e34ac018bdc0ba31681`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4548-L4621 `825f7b01fab67cc516d80557e4f0fb960669264a41ffa44e064b2d417d9558a9`
- [037 - Build practices addendum (DL-2615, 2026-12-02)](037-build-practices-addendum-dl-2615-2026-12-02.md) L4623-L4673 `dabe1cef0d776dc88ef50a36498609bd3976ab0cd5cc9d14550a64c880ea78d0`
