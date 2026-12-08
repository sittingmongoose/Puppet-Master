# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T20:15:27Z

Source SHA256: `6e8945cf65eb3a22a06d0a22321f68015c47e282c1f4893c4b4a7adbd04df30b`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `bebadd931b169dc85139277a98699cd599abd4aa367dc2ae852292fdb2901c9b`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `7fa0b097c618bbb885bd242f405798861d1390cb2bc3f9b11d5dfc870a15ac58`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `21573bf512871c347a67a107ae69c775835f89e1cd327dd654d14a3f19808795`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `4a26c42e5ca995aa5de857cbf222d8fbb11570ea17aeb077da3ba70b4aaf3ced`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `412f84814171b3e85da92eec1f932c25034ebb02413962b9b3018a24297a0d68`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `899293128e39c446f935140337cc29cb7d990a5a3c1d8727c98ef1ece7e9056d`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `b05a4addefc9060a2b3252cf6940ded9ad6a75907a760d73efeb54825fb1dd6b`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `5ba61cea6883af08d500940d9c1ccae35599ae41c1d4853aba52e8b49cc50995`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `9caaa7e833eee058af29d8e0cad41faed744d88891a0acadc6b417053599a00c`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `3020e398361e646b86c0c18efdcd2fa339e2777360aea3389a027ec64075372c`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `69504d00749759c259c0ec051355598f3e5821c0ae743dec26746fb473127ffd`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `b93371ce89ed7a059ab3003472f1ddb8d7400b9378cefbde81770024898d7cb8`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `9982c5436d570a490b94f27d56edeec050ab4d7b4be2523cb88f58df379522ca`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `c218034e269aa8a7f352d7642cd7635432856c7814bad453f129559f78c7d268`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `116219b69f8b804b98e67feb779673f9d86b7ac709b61f10e7433554a89a43c8`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `986b0dec58b0822c281c84efe436779c66aa02d808907fa6120bf307ca7d044c`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `2da0b0456f0faa321a590587b23e66e5519c153d689df4119956b9c30f4bc731`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `c64142d7f0ae3eed7a8d308a22a2eb06a55ad6d4b3637ac159c56c10d1ea097a`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `7998293d4742b0b363891da0f1ecaf8080afda93a868098d145e9a3d69624f08`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `8b2aca5cb43e11ac71cc534e031fecd0f756d71ca874a0f9c76857e110627013`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `2a0d41bcc0b520d63905c21599c5f31085f309ee5b5e4ab07e772e37f7bbcb85`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `87adc27ce291c13b60dc5720329ea8dc2197fe61b7477ed6592468fe1569b168`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `b8b7ed91e9223852fce1ca16bbb6a9c5a88160ad640079da577d02c792443731`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `1f5e34e6d23c2e28565749f4654bf3daf343ed476be719d8d510222b64ce1a6e`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `8a4326890ef183a847b69fee60582eb55f004e9ff5e9519e8cf004fa13944a1e`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `852cd06e0f73118c9c0381b5efe80ae51517dff6a3a16304547698089e2216d1`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `c940dedcd7d3b2b1ae72d00dfcf6d5d888e8da3aeb12e4f3c787ca025f586289`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `f0deac08716fd77f4e0685d3349c17e8f1847ba7202a0a3b4de3e07c6b4ebe97`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `e43e374d3e078a6c49c984bcdd97a48efb9014b6201dc3298a09232c4186e39a`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `5e0f4d178281e3c3878f0d75a7d60858740e622a5cc223d883c1e7098e6268a2`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `75247d93e132815e54cf2687c0f3afbf2d7a90c1ceba956928bcb7b8d7f83d34`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `587e63d221480bdc4156442b800e72868089dab4ad576719424781b1a4a6f942`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L450 `53977f364f68d7b72f834cc9082210cc55e6537c604a8b7301043b7cd4f8faf6`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L452-L456 `c7c05bb1f8240c112d51124ed4655326b06262ee171517d160d03d9553eb3e87`
- [035 - PlanUnits](035-planunits.md) L458-L4622 `9d8b704bba276c7bbaab45c7e89e0c9f6c87e500f6b9fcd127440d3af4e8ebe3`
- [036 - Migration Coverage](036-migration-coverage.md) L4624-L4634 `322ddf1b6b7e3d37c322ed59fe210be9801cfc60e3238fafbdf0457137c66ab9`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4636-L4770 `c090377b39e127dfdcc6fab6ee1d4051ec8f912d6331253610f64194e2421e50`
