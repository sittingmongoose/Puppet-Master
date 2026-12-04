# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-04T16:03:21Z

Source SHA256: `6a2e59530663e7d3c3f5f7768b2702900e96e39895d5b27262c0234e498e880d`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `a058101b6f79b0eedd30bd5d40615c6eec18f9da0204058b5dc669dc47344d56`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `0526763ea56395d725b0fcff27764ea5ae6fa34e63f5f75d12f0b68527b0e5c2`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `2b816c6146153d13b1d1f30ea2b141784b1f630ee04eaa6bf0db6c13b5902c55`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `f66ca92afc95a66e4268f231f1be42117fa1cd138dd64f155025d0ab18133c19`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `b342f9624b1ef5aa8d0e8d81468e0143d623ab81e6f5df4a13d704205bfa8946`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `6a91ae2d8ac94fe72a534f53e30755e9b9be8a8924eaefacd01dcf954f28faa9`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `0fb47ab69960f7631f35dfc5b4d0814d50afc7abe1f90ff41380f23ba7ef1426`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `350616ef539c30cd3d439d5f9e47c92c2515dc6d6186ec2ca32468e4e67c1ef3`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `e45af175f663927203373d3a38975c18001f6e7de0a76cfa6b9ce6d0197f3f31`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `d89cea3f4f7652cfc7d1ab9e9f2c8d8cce02ce9f168f3e12423796b8c203a8c4`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `f4e1bf461f23142f4e52650a0f5264b5645ef1a7ec5383c68bfbc2e7855e4773`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `92a51d95aba16a3f964de196de6212c0588d17c54c85dbfcc0d43af38852ce95`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `015080c35958c981f75b6653772e08bd622d18b370bb1723c70e110b2ab22d8c`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `d5b4b7d085feb1335c47b145fe23eb7399341e7c90480f62442bf3f44e3e2d16`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `6ac5f20e79ce37b6b5f78d42da26566546b87be17080d2d0d6b8304b02649e88`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `a59551c6d409880c8ad07a9a18f1eb6990681a3a3c0bbb1144f86fb019dd0c9b`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `2a766ec2050d8da7d0b89840b730ebe12c30b8baf60aa88b7b89e9a0f75c4678`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `6c20805c5f40dda693c2e5230cc07f36b33e65b6a434f535dbd7823a5899a77c`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `019ae0fb56a2c673fb7149ddaf0d2d040d96491b3ee47be42e894971f2d30b14`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `d829d10c5c9e6414b23acd43436448c0073e4439f838cb1e2a46e4d011765bdd`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `7531b1c66548d4c001a37b5108b8ecfacddd1886e9ecf511f978141e8f66f22a`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `47dc3842714ddfaf01b7f5cecffd31b984ee043f26c7406460a6915d00873f5a`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `4923a821c393906926e561cd5071a865af19fad1f95d0508c844f50e85ddf949`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `940fcb681e0fc711dab8e0bf5fecf736cdf4edf3490888290954d989910f677d`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `0860ca987f07e3519c190491c2ea01e240ad07cd22ccb3ad3c76e2c4484310c5`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `35be8c3dfa6cca11845dbb9b8228dd4a8a414d2faf7a8905501e7f2b68339ac2`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `247dc480285b5d2d7a9ae0579a8c757b2dfcff3be6cfc3da52cf4477fb31adf5`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `076bd00779f1bd3a05f80c07697e39fd5c8faa534edf5da76c9ee38bf6db6ff8`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `fc704ccb0d7f964183148ac34ae01806c82665429ef7c8899ca0e385fc66770c`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `9e3a0ff93dbaa24b6368c309671a1320d3f793909056307e8950b6d7c94c9f4f`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `170d8f065d44e177e7d5e5181825a4c05179d375c1ed0bb08de36f5cc178550f`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `19593b3ead9a05b7e9fa117329d1f11237041d0b736d91efb2731f58ed5ef2ff`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `61e068bd23477c733b190fabdfed9175bcaa63972f47f37f6b498128019a6c04`
- [034 - PlanUnits](034-planunits.md) L445-L4609 `c2abae314880aeb3bfb4aa7f958c24d015ad80a9c38145a58b18e889c36edad3`
- [035 - Migration Coverage](035-migration-coverage.md) L4611-L4621 `715fcef81fde52f46b98edb5f8f149aa7b1b2ca924c275e8dec043b946d94c17`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4623-L4696 `a4565cbb15ec7ec5bba2ab15b84b6235c8215b49339f10c82503f070e6b71c2e`
