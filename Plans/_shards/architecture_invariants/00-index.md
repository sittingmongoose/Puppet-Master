# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T18:24:14Z

Source SHA256: `5a90dc64074b1eff226f089d4b2272cd4eb321ad67a55ea61115dbb5cebfdab7`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `f8adb31920b0e70b5ccd5aa5b57d98ee8105cbc136a192ef0ee6ba15150de24a`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `25bfd0ad28bc8e22b4f2cafebf82d6c808f8d13ef4164c34e1ff9cbcc57b069a`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `b540b07bf2629c0b28c01114ea92f6a90b0af37be9779ca8a13236fcc4bdb79e`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `738a5b3f0396042f7e44ebe7b22992e30812d1856414b362ff730919bb48175a`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `9a7d49ff8b242d9e720bd061929a06d3e8f5b84c78c1a75ef1c1efd0b85d4fe9`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `b4fa451d2d6ad6bc8d43343f3108714220407896d156ec33576b1f1fe1e74a79`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `1d91d16c8dd1695693719b2add083b5279aa60ab83369dddc95ce224b8db491a`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `4114434691e049d66d2b5478dda25b4a81fcd98bf09802b2206b48dfa7f3b518`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `5d85550821d4e8199b0cddb67ae3d3014ae67fa56174f5a3ab1ab05a54df54dd`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `7f24d60b102dafef27bab47c327a292f5ea9b4006699a32a166358768c665121`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `a9a1545c03a5eed71ab1bb43978d22dc05fe05f51fab9408d76a7f5d46b1af96`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `b43c93bf4b0a7aa1708de70810609adc836bd7580919038f1f9f413f7e2a3df4`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `152cefeb4b96602432616e5a7b4ab70c858ddbca3379e5db403a78d8ab85458e`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `09e508824a5a656c6f5271ff6c82e241b715c40d075c84ea5dde0a2965f4ff2e`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `4fbdd0f15a058741ba053e8d4671cd8bbe423f2d63bec7463e8e3e9f979b75c5`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `84e78904408efc5314610871eb98c66e17bc9c76570642e385a6bdcde878e6dd`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `bd04ea48f99b0be5682d8bf7c855635c1740021087866e1eaa893c84ae8e889f`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `8bbf17f9455941f1f84ef62677d91745fcba988700e6565cd7df0b2eb1485466`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `f6eddf639c6b4120ad243aad0c12e3fb3ce1e2c46adb2fe9ed4b8c3e74e414cd`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `d3d14babddfe80f4c0bba1a5768d48e8e3f8eb4955fa92b2d6642d899b8ee30b`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `abfad882ec00cc5f289ed924719042ffa4151a6a7be8c12355c447d86a662daf`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `37362e1f142a03c931eb2510ae26543f22c20a5aa69ad5ea2dd101e2bf39c31f`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `b1c2f28dfc7aac3a383048eb45f434063dc51314c8c2140c9a92ef3050be0930`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `01e86f17795a38f0551effd104034b479d12e9d9ce1b9b0e49fd9b9153be2fd5`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `53a0997e66e10c375fb2f02c175ad998cbec4e2508aedafc27ceff22600d1f31`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `2dcb68bec9eac287e2dfd15ed0cdd83a8e2fadf2a7c3bf8314113e9ea215464c`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `3153b77d3108db58ab0e5afcd70b5a304b4f6a182987e78cbf84e396b5c2338d`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `207ecdeddaa2cba048337530f1e4904e2b110859134cc2e42ab90cbd044893e3`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `dc012da6be94eed864360cafeaf7a14449feb5038f5ae1e4971882a12e36f0b9`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `5be860cdd803b7d48480aedb01aa4bfd2faae817910fe764c0e42c1a6c2ed7e1`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `30edf536a41670117d4fdf8bddd5f98aaaf91d54a389dc286cb1e43f7418aef4`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `c1b6cf658bd4ed5741f9679aef170828e7b8ec588c95966c7aafe05ab2290733`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L449 `831dac15d0de3b07131e8ebe6fddd075d4560b217c1597e3e9b3b885287aac08`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L451-L455 `bb91ac615f9633f78ad7c96f590a299cf44775e70744f78f7746dd0b2590b5b6`
- [035 - PlanUnits](035-planunits.md) L457-L4621 `67275e8adacd038e5ead8ccdb8e0fc49b9811efd7adb2a8664544f0cd511aa9c`
- [036 - Migration Coverage](036-migration-coverage.md) L4623-L4633 `3ee53f8ec3ec40e48890fc54ead65fddf2458fe7df746adc21e7b4ced76e45f8`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4635-L4763 `776ebf73fab74454fc3f9082341cf62e58753b9be8488e2643f1645b221793fc`
