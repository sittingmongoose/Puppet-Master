# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T18:11:18Z

Source SHA256: `b43a16bb48c875abfae85615723ddcc390d93b6524004391c034e1e3c6f56b25`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `7fcc729be8d5e600de8fb33f119e37f636ebda7fef61de05c55c9c74f96c7f03`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `9df9934d3253d8e593b09e00f8b5dd6732d7db4210e72bf4a8c947f4d6193972`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `9fcbdcffe5fd781d35a16e609bbb80caaf32b743ee8561726cfea4d95dcd434a`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `a88b99086a0311dc6058204fe7a4f2ab50d59a9a2d8974f51695017d93728459`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `ddb93a4660514deaedf30464de951d32ed5a0a8e20522dfb0676b85f13024b4f`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `fad331e908c5b68d537e6c6c85b962b252a2c93ed3f8de4ef285b065fb25d5ba`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `532cdde9ec29d4464a4e65f563c5737391d14a007a81c06eb040fe224675d08a`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `e3590369fc6ed751bc5d890683aee3ecce9ad8fdc1a9ce8c44e730b7c3ad7d7c`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `00aa1ea28384bef58fb6c8bb0a6796e2bd97d8165a29e9c553b83c27de407f3b`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `83d4901a250b8e1ece3eaf8624ff223473c5e33f6d52c92b1cd9c5b3b0d337f1`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `2f9f6f654775f91db6ce08f8d3bb68911a1c352c9fc2c57efd554723748f1d86`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `192f4db83b7a64fbd7c6ce1221f4f0225ff8876ac312da75e9c39df7d3320db1`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `58871f01224dbf4f97968fe5d3436e5f4e211a7ebd39db54f59158f4fdbeaa14`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `9d0c73f1a1b89197c49d0257d3a4e94b8de63a6cda5a7580d72f5c70c317c9f1`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `558c7312d395119e5aeb699cab71e955b2473130a584632991362ed4847012f9`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `94d1c5e873ffd6c7e9793a91a7dcbbffb613e6d5e30438688e6f95d45364be98`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `23aeb25ed71ffdee9e44d529c15d4b6d8dc610344df720e4a5a6907a484de24f`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `1b66246644284ad771020bac6e7ba7918b77674fe9d9850b57a09333c25ea764`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `57aec3baf75007147d78d769741a1b2e2f72024c4513d949ce457132a8b257dc`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `18394546a0ec159a36a67a211523dc4b56ae0afa2e8b2c3c46e7988c15ffad4e`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `e74c56e037c1eb6c787412316267d71143426d49e4632c582adff63320648322`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `d4b1feeffac10e559fbcd22d4d5e5ec0c3f811a678685b1712d22a3dd013e376`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `ceac8917357ea50778eaf69a8c5bff4b7a2f6d4c5cb0c62a6fac87745bf310d8`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `de95dbc2a0900f7723d9a37f8a28f6405a3c165c9fe91b17a4a112d2f99c0e55`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `2ba00296cb8b7a0adfe617fb31893f4a28b5e45c43ec371248d6b5bb72ccd025`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `a23a5c0d3f37ff74bfdee0dfb02693ac05d057f0c60c1b3691ef047a6e13f1ff`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `d43e36edf4668ea45dc7dc909fe0edd2ed5b2b31a47ab56f46a4d74265d9b8f5`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `1607344780baa0e4d9bd07fc39543e2a1fd19b60aa68be3ef241e992af320095`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `e8ecc67860ffd3c2e01916089bf7c2e144865e479fcf18ce4e3ec392b63c8388`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `9811056c21fcf8422faacb7a308ab66afc88209b55773ff6b1aba6d8899e1768`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `d028060307680cdb42e8a78431eb184200c956ab5c77bf78ef5a5c0f8580849d`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `8caf614be2f6502be990b2496e67fbbff4f4cb7acba7c5c4613b1b4bc83bf216`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L449 `e8301049256ad13d3cba772e383336cf72ab45a26bc3c9a4d055ea1f7efd51e6`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L451-L455 `9a081718c22e71338b3b407f319917261e3d8f2c90355331c7fef231620db361`
- [035 - PlanUnits](035-planunits.md) L457-L4621 `079c586dcda10c685311490ba29fa8744a6e9f6dc91924958a9e03263707a088`
- [036 - Migration Coverage](036-migration-coverage.md) L4623-L4633 `b9b30b6cfcfc7b98f4ac465eb96a79e449eb872bd29487ea56a77876266ce81a`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4635-L4763 `7bb6380cc4b2d02982739a54b8dc0ab13df1153d8c953d5b1f826dc388a0956d`
