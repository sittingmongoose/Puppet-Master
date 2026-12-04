# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-04T15:06:49Z

Source SHA256: `e80b34bc2d704d99557a729feb5393adf57d8e0e935288ad1cc9a34eee0f0db2`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `8a4c1016d27375c92c1070e5530cc62fa68f2bee59eccadd2eff5fc6b341febf`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `ca04cef64383e1389b2cc3de00bc74a426ba9e0d783e1ec882cbbd1f9e05b5f7`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `4627851419e8a514b0a89025c90431f822d30e87a0edfbd4cd5e397b4cd5eb06`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `a31cf1f97841e2414f14318ea5773b05e186af07f4e5a32e33b759e82f677af6`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `bccd4a4b417b274fc41c4e991908d600b176f97993dc8f74eb78fc7ba69f9fdf`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `584864d0864986e44a49ac124c0ed8a60cb68faffb4221e667384bbe4f6433d1`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `32dc3cfd9c6f289447efded08ea6441233ef22c9b69a6158e40d5101afeec39b`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `69907639dee539fdf93868b81b5d1a20b70024ec5f7c05e9d6320c24d629cab1`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `d6e73ed2241fc1042e0ac7622698439ccbd0c35f8b40d29340d91ac83632492c`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `23e25710f9b63211636fd5f16288ef07895c153008d68578a0227f45d0880859`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `1920edfe52f5cac77e954c7eb412ca69afd2a22d12c8ebf36c50418ecd018dde`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `57d73b0c578b98ae5205a2c80e1e00882f9dab58f7894245b0445417cfc2c38a`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `23ab773800ddfef2423e75aae3a5e268be4801d3e629f5c2428ab622f86ea8b1`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `c3d2382cfa2e1a28389d569c6eddb0e5458ee21ee83d1bede3444213499f3f7d`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `04e3b2eea9415a13bead65e24fa5a2e15304c0c30767cd89569b5159b8ceb385`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `87f0cb3698efe76eacdb40d4d8d93268619d352e2686b3d42a0841cafc939581`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `8c604c383db34ec7727c6616b92e83093a2117c4fe26648665c988d8e46da12a`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `234c95355c55e1c9a1bfa5c11541a27b98e604778c6b9ff5ba0e0c06accb42d9`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `c585374df9cc3c827d508dd0d85df5c40279b9f32b80f478bf56b27a1e82e4fb`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `c8ee0bcab2e4fc00e4e8e70c5bfd079428fc7f2b74dc863dab71a5d512fe6680`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `3bec79b758b3f5619d9e0657ac92e69964ce8106bb24009c427f12f11cbb6f43`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `57a5099d327bf6ea43a3ccbf7c7bc328f61d257a57dc34b32406099933f9d2b4`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `f6a34e51d43dbd9d048492bd46ff7e847c911801916cc1079e8e6cf37400957f`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `62cdf5e89f96cdea8c0ab58b1ad9b3f9f86f807aa9b0bd1d997f061971cb7da4`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `04d310cce299b76adb93e2b881dd31afa954c413ba25cc7ca013b1041b793682`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `1b67d2cf5a16002e018b601d178fa5fb614ef0184c9dd0b01fccafc437837650`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `5bddeb52f6bb7858c286593b61e60fb85b6eb4302293e1c28f1fcb03f4d767a9`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `a12193bb1871d3336a17fc2807c4902bd52ab9d805df20c7f956f9e2848a36e0`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `636adba38491be79922060cc955395b7127bb6f4b82f3fcad64f1f07c111d4f5`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `e7582b296e3039dfc362f5a74f9909ceb0a08bc219d6d59a6a2af488bc3e3065`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `6f7cca36d1c600934664d0cea8a1a40c59de6cb66f2f1dc0817db2ac8354639d`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `6ae1c4309493e3341be7bfb7e9fb29609cec201fad1dc32b530e6812459f79f2`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `ed46c4b40dc96128539e46d3fbccbe9057cafa2cd3ec17370b346da6d266d163`
- [034 - PlanUnits](034-planunits.md) L445-L4606 `70fbd3a6084f29065783c1a7c1f7bfddb73d1120b2f3cc0176d60dd108fd37dc`
- [035 - Migration Coverage](035-migration-coverage.md) L4608-L4618 `67325ae35395f9aaa8f7b69543eed0892ccf860d0a53e1e143f3dae20792e972`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4620-L4693 `911f78d862362cde9e0c8bd8a5480e9f01b6aa2e9d042ae7236255aaec6c73c3`
