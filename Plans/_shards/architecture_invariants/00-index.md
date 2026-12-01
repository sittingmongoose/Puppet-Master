# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-01T17:38:53Z

Source SHA256: `757d5463a00f64ee62f02abb095fd25da8df4cded561947bfbfa3a56a3a1232e`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `cb9921f911bdf244664239233bb72c2b28ea24f9f0335d0c8ae4da7e14ed819d`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `79177559c534e76b6b214b521af24a1de5a86ce9e3632a6dbcbbcad2b47b2bca`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `c6fdbee2672b8bfcfafea6f033eb5ae07deffc3dcea3dc6daf013e8031f0104e`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `c0b265ee529dfa986d03fe0909976ab3132cda0d2440d4829e1a39898323d43d`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `ba92f82ee46c823fb7729e71952b9719e29190cd5c7c82636bb0c738f499c169`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `61cf024cf34c0a6fbd9d6f5321f38e5c0ea6204991434b0be0424559963b1d18`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `38fbf1d7217e0a7216c7d069a038af85f2fdd75b0ac366b3d318810e3cc8580e`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `872acb0ce71cce80132b1682420c9e03ea0ebab6acb200a9a73ad50f8b6e22d7`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `8ff5a5ed0c72b7cbcbec33737fbc3f5ca1a114e695ac6c09e0bb8f04826b7d4e`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `214f62f79b29b247f851a25a68f2f1e0d92a94d4936da651d4a743834e8ea660`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `00741fb86799504bb8614840297fc849264338e6b70479c2a5d8cb71399f5492`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `65b537e2779064bbfc538471874e87d651619f287627c6d09e3179b6da4dc322`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `3cbe4c415e5a8b88a1f1506355b79d2d5cf55f565a9b428def20e847aad89b89`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `37b9d0c7e63e901dde61d587ccdbad9a00c30bd936306a82bc9458d4dd1d26a9`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `9422620e050de28af146d4f5a1c1d8f7b0e52ce4b08309d268d11ca22c7115f5`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `44f7aa0c472617d8c044a088b4daa991174c3927fa2a70e6c4dc8fba03081cee`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `d924d317a394971a2914cfcd4ce817f6936040ed4ba94d40a8c88b62d19c3b36`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `f5d760219fc4eca585417d39315209b53237488330bc905173c103f52848957a`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `16ba499008a558318a69e91b6d04d347af20ba3e1b533f065dff6941d6248745`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `060ed7fbfec465e0ed49d1abbc2c8181eae3c471d62cbe878bcd1f6009cdd180`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `c32f68f907d5c905a89799d782ba1dba1ea434cc56f75f52be58ecc5d57f7145`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `5b658b4c5d94323902192f0626084e464f75b37445cd8e7e34ab5155aea4de46`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `a0f49deb72d6041c766236de0c92ed9d685a4c1d83a3e31178d7254e530cab4d`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `2792c54d929a92093ab6dea16b7987830c21db566058cb36448b1465dd0b33d1`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `3221d7815ea1e9ce808ee45667196d0d9fcbe214cface96e81a3367060b9aaa3`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `b6a02a5ec94cdbffe752ea16f2f5edae06b749f86cadadc5ed1a66044e392584`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `193d9dcd054794046131bc36a5a03495ffddc8d2b9b2e75d755c9b53e952021f`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `a066e28e9ee98f0b8a58735b76e2f18c4af3e5acee71d3c6f15474d73acb8a4b`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `6987c4b4a225636bcb7f5aa87632777ed49118646da010ac1e83a1a5c34f39d7`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `7c8ceabcb611fa173131e8f53aad5e50ac575471af1498fa1e59ea1413feac5c`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `4aa6a33fc80a2e8cba32ea0d0d3617b568b59bb26f2c0b027969fe752ae11078`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `ea293ad6b7dbf55152e5cdfa093c0ee174d0264236c057f60c932ba7dad2cabb`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `8cbae288f1fa75daf79e6f802f7dd412af06b5ce0222c8f05e1c5d3713a1326f`
- [034 - PlanUnits](034-planunits.md) L445-L4532 `e6fc71a8dc2c0912541c58dbb3d9dcdf8ddd05def7253bc88b944fd6de796d9b`
- [035 - Migration Coverage](035-migration-coverage.md) L4534-L4544 `d585fc12f348038f224dc9e2b26842e88fe94a380dbdaf0a0764178a6ac9d1a3`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4546-L4619 `b202199ff5d47546668295833d2460769a060e2a7d927a9625a0ee74b0de8213`
