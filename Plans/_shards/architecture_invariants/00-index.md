# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-09T00:04:12Z

Source SHA256: `c7874533fc47aea1f9a9481ed0ac7aecdb50ff8b43d5bda9d04ac332c1f569ba`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `621696c0691545f7b885220badf2e8c223d1b07c7608c88d7275d886883f9a65`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `0ed3a1043183353784ad8ee94eb456a12fdce2d8d2b3630fe2d0df1b5753f92f`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `1503118cafb15a433a4592d45a8aae97227ca8620512c9e46dd9410c376f857a`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `4cd0f64833567b2ce7a0332b7ade6746fd8218ee9b07404882c2d3e350a273c0`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `b249f6cf006afe4141c286c667107230f0766a04eb7883509b9f18b00eab84cb`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `429a69b8651067330f7db6f9ce34c8b31cb522f7529a5fdb139eead8a4f02f04`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `1a7d46564f51809c3e347cd9559c33390d9f210326ff86363d738adaee0125d4`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `39ce466ea8330a6142fa508e7191496a589a4f020a23e6ee31e9a7bb090fad28`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `77496a84c85f8f396e192b118476950e6fbe5979161e0efc5bb9691994d6c257`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `285ba3fe83213c56c10ee114b3d46eb1a871fb63cd1cddafff682e8793cbb6a3`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `a2bddfb95f2f3eafd6daad26010a0d52f7d571a678633e854f7816d9b6fefc4d`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `4a0612621bff5b8a243d448b1e8a9bcbb78f28844a5c41096359a60584b96cee`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `8ce2a26dfac43fc2d2d0d439f3fee3fe07a274b7386f5bd8136a92a8c3bac64a`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `94f4e90b9c6aa2f6430937441b25469355b4cac351b14d10af5ed3c2833d5556`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `bd82f49e2bee5ef426b1a3f4a402fa3504f16465b2bd09a1f2b03869bf00ba19`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `c3fa57e523bacc95a17155f3e6c589b3bb54d801280b8f5d10022278131dc493`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `6c0d46f0fe31c82c388601fac43c647ee527054e6750d9c9d7b754e56e080fc7`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `27aa54cc4332f379ce77b0a0ba7d46f1f70c383f09c56e780ea0d4437d54ca82`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `5aded1e030fc2f1de37a7b59f1e55bee784b6c953251dcdeea6bfbd55d79c349`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `6cdc4b7af4c7bee452eb671f2513af9afddc4cec6c8e616c0c715d6cc7f4aac1`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `c20b8401b3d41108d32fd9b0273462b32989aa3d40b7326337476a554ba0086f`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `b600912401e146d8e9a77f21340bb553bada55e33ec7a83f17355b745527458b`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `7049ce273a533fca1127b2b1ada2e1d6951f24776edd40121db4c8c773e25ef7`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `98a97d24c95155f9bee5e686818631e6aa3f571794bbaf5ce0304552c83932e0`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `dd087f02d8c0f4a0cc0c1b494a8dd32855112d5cc06f1efd47c31c1534871315`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `6348bd0e93cb54fd3681e81e03eca46e7a9cbbaaf7e95a926ce5cfa56c824898`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `8297a7ed764bbd640a5f8d66845c5b8b1d73249f950e3dc53a4d5e8854cf9e1d`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `ea2064cdbe55e4677a0dad03b434091a9a18a0b1cb6203c36dda64c745d07cc9`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `2848337f659a7f0f1ae33a9d447b080cd86a1ffc264275baa5ee109ef003d844`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `e18ed465041f9f7a5ee169ccba64143d8bf0f803fb0bab20f0558b5327681fd9`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `f0895d271fd53c087f0aad2d2760786e66f65736b86b28a5b6b0cae1ddf33336`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `903e489902647408d748fa1288b65ceb4de82bf81fb16d3e304f71c076e1f038`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `7ec51565e09f5c3c29bf256fd6a90c95bf056d0f26290f32f91dc4ef41f56e28`
- [034 - PlanUnits](034-planunits.md) L445-L4609 `4f1982d75a9b3d68a958100475cfbc66eece97341f5a74f4727c6acbbe7f03e2`
- [035 - Migration Coverage](035-migration-coverage.md) L4611-L4621 `315ea5f25d5d7a44de4b41f933391d9ad04a650b6155ed2c44c04c1c597a605b`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4623-L4757 `32a4878d4907399ca1f0e3e0dc66d267825628d5267b289ae9c24b657b2c8791`
- [037 - INV-028 -- Rust workspace builds stay fast and never name a build host](037-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L4759-L4770 `445c31e224d061a50f95699e309c49bb3c535dc792301a393f4cbe75d98614e0`
