# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-12T04:58:09Z

Source SHA256: `b1286e29774de57f0a7ca233645b256307f2a1bff8f397e036c6c4b5cdcbe37f`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `55ca7d7870895c4b15aeb78416c97b9db999669dcb30c70feba38b1a6f8c5e98`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `e0dc2774370160465781d9048cea25493ae257b558b7e4d531aa8e2a3f99a6d9`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `6cd91a4abe728c91f9f94225e5206fab96fd0ece642622c6aea89b41d5d6b554`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `cbf5276776d4d2bdbb3f581f5c3a50e40ce1f2db1dfe52c8e695db0ad986fb9d`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `f4a463fa37576afbfe0d0509ed6900190ba6aa04490e8b201f01acd9eb71b527`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `1c3e6103c981bd127182b1a5557ff3b15e761311605174714e2dc8fac65f3a02`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `5ade485afa70592d7def7bbb0027333e36a9f5404e34fe1d7d538c45ef676a93`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `8c558c091c70669d0298d18b38fee782a645d2ef90070ab967c0d57022f60564`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `5b7126fcd8fba7de2991223a7af925014a2c938e80e8621fb56522b10fe36827`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `a6a8ddfb8e8abac8f324e68c6cc485f5d6becfc3988f3b66dfe1bad8b8210bd5`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `c4f057ec020500537cc0d3d3e7c46283c582c1ac7238d65673b2da11ad11e884`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `50e66a7bf226d8d105c335248b29f6187ba2a3133e7651893e680f27f12531fc`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `45c38877061fb8bcb8a5a3b54235e59450205e4ce398f2ebefaf0471885d31d3`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `e655dfb15b155f21648efc06291dedfe494816cf874658a7908c4c0a7b40b1d5`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `7af0a517b2a58c43fef3743fe5a9d5398e0a2e4273c7fbd2e8b4cb1d737283b5`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `9d9d7b5fa1644248c76452ecd70de419fe9b1857334bed85e6e9da40d0a0a6f9`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `7111d2062e02e03d0cd8f9be1e32286d49e3c32b0bbfd7bd47130c00e91187d7`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `d5210411a1f5c668cbca947adb61c9b22304864c4155b17fbe252aefef9e78e4`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `a1e1f95e1a568aad48308cb7e3c98610583fb5be1aed3497b8665d2e4742fc44`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `98216734097c5f138e896772bb489325086cc1d43431eb8b980d1df6361b3b5c`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `e52dcce72d4ce52a6e82b804fff945c02e6a69fe1601f5a28699f4a509b372ad`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `0dfd3f09a7272fab30b2e8a03ede8d2db614a9c53d1096be43ce58937cfa0c3b`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `0e8922da2891a836453bba3e61b57c401c7c5fff36406e49bfa460267724ecc1`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `f6ff741d55798bc0c4e11ad965cc3283e7066f31585d154f90b16619fd498bd9`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `84eae3d2f5411ffb6012733b4f6b22d612aa06f0b986a672a80850113925b38b`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `081fd9ba1abe5753c92431f06f34862392b462b12a6fd5876398b6f8d60502a9`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `ece60c62eb6eb0fbdf9469f08de848deda481b031d239e77c84738509c79733a`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `10df8084d051878075d83e1f548aaf3c9af3457c9c8bb40f75f69da53853cf19`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `e4e2ec468d20e59ec165e16f8c55f745fc8a651443de3be74b92b938fab9a057`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `b951bd6a024ef290ed01aabcf8fee1f1a724e7b7cac0de0866aad0bb98eb96d3`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `a54982fe5321c78df31ffccecf7336b81b64aad78ff31b8b13691e67bd3c6457`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `791b0de9618af59477dae56107431b9a23d7e47da55178d0d91000b5b2696dec`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `f29eb5819109711de43dec97c9faaca78ed44e3579aeac462155cce18b945650`
- [034 - PlanUnits](034-planunits.md) L445-L4609 `0023507077892a093bd0326caf244207ea9518e27ce14e1465d7943605d1264d`
- [035 - Migration Coverage](035-migration-coverage.md) L4611-L4621 `1e642d6d89ed22189ee77301c55affc41b43b8cc19d047d24165c3765b5445ee`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4623-L4757 `773585cd63ece5b140feb3e8981edb82e962ec4a4b0f315a244c6b39e475f010`
- [037 - INV-028 -- Rust workspace builds stay fast and never name a build host](037-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L4759-L4770 `26999ad30c945aaf639898b2c824ddfc6b003f2e29dcb4fcfbbf72808e9a52fe`
- [038 - Build practices addendum (DL-2615, 2026-12-02)](038-build-practices-addendum-dl-2615-2026-12-02.md) L4772-L4822 `7366abc5523f6039dc475683e7e113f992dcfa1ab506e9299470aecf0a898bf5`
