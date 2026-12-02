# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-02T05:18:58Z

Source SHA256: `a5d839897c85293228558249f07510663e790c4d94742f279ecba93eb4667227`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `fbaa043ac8f71d73bd5b75a069525afa034645aad3f4fe798d4043f7addd59f3`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `ca4e1f9051b11af122381d294475b498b1ed8a1b0b64015c50b6213326a569d5`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `752920890cf71d748f0c39dfc0a7c0f555b764746e981a945630a67e6ca69f02`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `99261779143bab2ec92281cb347bf3e3e416df28d4eea2e917f54e3ede254c63`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `98b0909fc68710b8e3c7eaac573003b561ef1722ec73f429a2a5a2300af9f067`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `5bb51d0ae1a4037f6e99ec4197e8cb6d4266a6d1f83e18656f30d964ac94db49`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `9993d6b01f72a2815f126ab68df000aa9aaf6fee3075b32621a4ee4271d60441`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `fe1a2daa6d43c592aa1fc5df23e106a180f38b732ec8ef6d5e9123faf4519f29`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `26755c7c2f4290ebea3e323524ca437524ef04f1cd2583bae05c9ff7e8c73a38`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `585f84ed11b54e46766e82ffc319e6e893b007282c7ba61e5b536a035acc639e`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `ddbfc95af94b660a8c3c2c696370a844a68dd3aaf5fa424f9c4c1f5bee7fced7`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `b04d9201e0952b0321515eaac67d0c79f7aa937f3649e4627c7f2585215249d1`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `89d072e62d0f59a4400d2b6ea2c0cf95ddd663916ac395246d6731e41d0c116c`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `aa66cce1ca459780d271c3b7f92f415b5de39b53234118bb28573ee82e0c0624`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `b5a19ee850d1288694a593b8dd045f1d883cacc25cc741e7e1b6e6ee6e91e13b`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `61cadae122b23748ee9bf6ab6069eebc947c74f22aaeb69aae67777131384a15`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `0be4ea1361f209797219ff988eab9752005950e0a5297a158fc3ec5d9e7ce005`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `2fd0da7358d4ca5ae185108fe80966508673b5faaa9b3a05f9c1dbb93c9d1aef`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `ef49f5b5a4908313559be0b9a3192c0f676519ecb2cc227c3fdf8fab643727bd`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `d56b0e9a51a4aff59090862834aba50175503b550ffb1d1b0d71aca8c476ad04`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `4731c26d526ad8668d15bdc57bec00918b30cf8703b5aefa6f557d107fab7815`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `77030d97fc2e5b94d79aab895e80d6fcb13988dc8bb5ca2ae587ffade7d88645`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `6b14844dd1d1382ab9e07b6cc4766a8d7d237679517ba1b826eca701f42085b5`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `54f38f0a5964895b90ed9731385833373606fc33d6ee18479a47ca9e1ec86ef5`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `37dac1dc6ab85e2ced2ff97e9f7cb67ddfe9cbdfeda8c33dd98399140ffb7cc1`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `46939172ce770dd125017e9484d439ff9c95db1fecf2b700d7a98820d48de985`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `240d5b204ada235eb610d4ba3a9b579214528f05e28dd7189190d9e62e2a0842`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `2461db01ed3f1c2ed319dafc17da26f8fcbfef9abf40e69444c5842ad1989283`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `398f4299e8471b3dc8038629dfacafbdd711321246e7a09a7226530bc5270b29`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `59a33dbfeae35c964ddcf6dbb1751e747424673ff54473aa3a62d84fd50f2bd1`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `f891a88264479c291d3e2a3c861cb8e0c8fbc4596fd0e6c9423983bd8fe2ebfe`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `014717546a32bc21d2d3782ec474007c3ab71875747dcaca5101873ab333e513`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `134c7ba0aba2735ac71660fe9abd7439c196339e3d7b596ce00ea661f19592bd`
- [034 - PlanUnits](034-planunits.md) L445-L4534 `8ccf77dfaac35b13d94a6277797636ef5a56e4dea62be5a4c95431dc1cc22b76`
- [035 - Migration Coverage](035-migration-coverage.md) L4536-L4546 `2497ffeb67f7d4e596e4c5b36888af6457c3fcf389894e6ef579dd40609fdac3`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4548-L4621 `a480eceed46d28283cfde25ee161b6ac00c17b1e1be85284917e8590c8049c32`
