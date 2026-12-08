# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T17:42:31Z

Source SHA256: `a7d7b267665ee0b9dfb4847bf9f95bb34e422e30f9fec34169ad9a1d0006a4b0`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `ea6c9a4a232ad8070e31b2f330325f87ac281a0cf14c49fecaad3b1f0a05eeed`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `50349cd30c83dff6f2fb80e222cc9d6f155364138f25f7f29e365640ae176b02`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `b3a61b3c519415c2c60458bc083076538c82c767ab1562347c70ed8170827fd3`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `8c728941e74f302dde2ff687151252a2bd70ed5df45f89c0de91cc7cc5de9bc2`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `abeb3832b701726d2e364bdc4793d3bccbb1c03dd435500a69aab2927ec444e8`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `43800c81a3834c7432ebb08e1895d6cc024d2b8e7705daf649a5d24b5df142e6`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `a3951d1f6bc4792eb1187e8cd44fff1f0eab87e4c30e4fc25c17481be79fc447`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `964d3d4e540135ce9b84c28ee195e86efaf55cefd262ee0f7b8341134902bd32`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `20d87990e54ced110ad852b857a2559989c4dae552f3d95e2417f1aa9f43e5ba`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `c786b42311a070e2566e44e1d7554d516e6895a0fbb595e646834accfd442622`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `614917f6f0448c90cb134704c0fa393695dcf020fea51d4d923d9b2b93bc2f7f`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `c0783258f5016fdb99f9484e11e9da7bda22408d6a28c7e9c393005b83f86b66`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `8913825485688997cd4596b2b03b480bf6d845a04e941981046f441f3064d8aa`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `2decfb2d43ec4ab5afd2c618f7bd7f1a3056f864db372c24a09473f2b0570efe`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `e2814b4740648ce67ffb9b9b2d4c7971de2f915b476418eb57b59fa7cfda01ba`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `3144cd2992384a5b5da7ce2526e17301abef466ee76ff0b3c7e3d2dd263b0137`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `ab4832822e6f75ecb11a40282f6456515b1fd558e53b530fc6c674a470bf671d`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `aa4bd639eff62489bd40f78523d348b7cde07c0408ad74d2412f98222ae0f383`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `782c4d2599ee79e7ab380b3acc8d7f36cc8be29e1e1301eae50db7ff50de9dc0`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `9e8e84248e0f1e1e0ba3ef961cca507cb2532129ece9385ff32d429fd5903571`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `196d0d5d95418c03bf0e57ce67129798bca49bbc9b186f4c8f9a1765cb9f4fbc`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `5869767e1a002e530850efe30c4f9c03eca489ca745e136f613f0edda782a207`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `08db6ddf6c28ecca0d39e37dbcb1b7de5e50a6b9d9e4e20b4ed32ee407726ea8`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `b752abb29924fe0df6ef8f5b29ff8cf8efac4fe92a431f15947c076f2cee0740`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `bbcf762e4769e73c4fa8c932d9b64d6d2e0ff1e1fc42f21c59d2b78a1004d851`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `9acbf00c95579c55f88fb36053642c59bdf63cbae344d9ba7ef40f1e9fe85707`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `a8df642e11d0ded84bac110b6ddc8e984a3d9a114edb42efb19800acdef494ce`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `f9fdbd68a20e58a7744f7993720f4e3d5c290f40c907f2d89dded4cc4694c630`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `4867655076c7d392dc3ccb8eb16eff971faa18afdf869b6961bae0d282c7cd82`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `ad9c4a115d08a4fcd268bb36250ee4cf87c779aef85118ae1a5cf6253c3fd8e2`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `ee4dcef06d714b13e4dc23ffb0706d7f49a30f5cb6ee1d14248157fc058bfb8c`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `b597fb7594037477a6716ca0985d350ed340e280b7cc9c32e43237c3fbac2483`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L449 `94616699510dd84a78d247b10ecd2bc9262115c0c79119f9804adc02d14b1742`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L451-L455 `bf65229b850d67611daa0860963805ec5a5d20cac851b088b0ecad93c72393f5`
- [035 - PlanUnits](035-planunits.md) L457-L4621 `770d222e1c905c71ee7e7b5d4d2e57d14d332163ea2947c8825e4f7079e099b7`
- [036 - Migration Coverage](036-migration-coverage.md) L4623-L4633 `9a5e01f6cb7a3a449298c528731d0d07cc454e9c1371479177b6c4d8149d162c`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4635-L4762 `b62553db308d0ef45abe1bada5bd46abe9e0d4c52296ea406af0f7f57a127409`
