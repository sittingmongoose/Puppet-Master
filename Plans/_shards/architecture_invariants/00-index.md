# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-22T09:55:10Z

Source SHA256: `2963b5581509876ef333982d544270316cd7d38f3ff851390cf990cbf95a1855`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `35ed4654433c2c2b6e17be3e9b4707926c1467f845bde7fa079e06d3f896b050`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `d8b35a5f7e7942fae6ca1bcd6ddb0a8102eec15aafc3248c657e22d8dcd7fa40`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `0164e682ffb908ec82f9f665122805f4ea3f78d65150d429951439c34e5cef3f`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `9473ff325845e2674c3c69a23c09f27cbae71ec491784381a188085170ee8150`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `1fa2c8dbb8b4588fbfc325004734318109f2ccbc9ed5a1312d89015988020bad`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `6ff8cf456f3ce46568e4f568984674a1aa6310272cb3065f30abe9bb0d73d826`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `eaf79c2bac47b679646be0b06d4c14a703cce23235af91ae54e2b79555cff69c`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `59686255aa4ffbdfc55dc429863d0342879d95100b67858a516efa4e304b1a25`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `cbd38d2617ed2494a074edb6e0a276d12c1f386c8a9fb258b4545f73c6997c48`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `7830c550658e94c666a9489d05f52622539eba311c5ea76fe6ba0de14997893a`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `fee414d4a005df58ad8f9ab493f2868f289b33bda71dfeba09e5e1b0e1198e6b`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `7332bee779e6a472582089fef7eb5c3462a411930ff369cac15685acc0ac8589`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `8fc4354484b6811409bb1277e679932e1fb68c1d6596c256350f020eb65d5d86`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `2c11ddf4d60709800fe9e2f9b831fa875d2e89138a18829b4613a391e1c6287a`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `488fc0f39eab330ea238c837bd8b1143e020c37e666ac13f55961163f997b9b3`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `404a3766f2f80e1efe3751765c45c81a7ff2d59f2d850061e4c6f5d29882021e`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `05d6d9cfc8ad4627fd6abf68fc6971592b6542e921077a8c5123b3b8788623f1`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `ac6d9784c24700a00e1ff4cc97d9815d68ead811be33fceab290032928092f32`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `8057353a5d6a2e3725570c9bf0c63ad57a1574fd7f5386e7c33f8ad05b30ad7a`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `bcbea48dbdeb3078e174f9c0e1dba131a3029022720cdb7834c6ccf71be8db2c`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `2cdc6aba0a5416927706c0eea441321ebd3bc94dd35428f1f77f548a3638e37f`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `b90888770c478627613c64cb49f9d5facf273a8bd623c8c3a7107368efd6a21a`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `554d14e6426fb49e439ba01c8103d5ddebd96d151ce241e58968c370b99ed222`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `93c47c42ac566fbe4de0b473a2c637e975f4edcedd54dfd6ceae6eb4a7bf2113`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `dd9191c9cc31942a13f5bfa1ec8b4ae9fc3bdb2378611e0cd3ee08daef42621b`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `ab6c32cf7c33f6b48712bce27d87e27ce70e883ef004f174b81fbca8168c2e5c`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `432425077c531d27290edf6456843b83dca5c7f0ef9016eabb55fd83275ed4f9`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `1476a22ef0905aa7bdfeed73f8eba333d799fb00194b9d905266dd88b6ba5c33`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `a32bcfba82561dce525f04cfa606b77e245bb6c27ea97b53c516dac7de37cbaf`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `f15bfe1524785102d8d6927641122e5c607e86a474ef6dc8c09bded48f6610c3`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `c9be011a101d58cd024e7486c1868d171028c8a2339f3cf9a850f00d9e78b502`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `8c2c2350a1ba293fb322c8e929ae19ec6a3f81c7a4205639fab430a79bb6dbd0`
- [033 - Owner / Consumer Map](033-owner-consumer-map.md) L439-L443 `fb18025d815a736f2c0af01f60ce678332ca89b053b73bb802718729b79a1498`
- [034 - PlanUnits](034-planunits.md) L445-L4609 `d565d641ee8093c7cc18a46feac5badcc2e0795d0a11d51d8fb5471f4051e89e`
- [035 - Migration Coverage](035-migration-coverage.md) L4611-L4621 `d55964bd2abbf47f808e9ac1b727484ac644fe057f3151f34c6689ea9b6eb583`
- [036 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](036-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4623-L4757 `80868eba850549c07dbeb41cd21ea34896c06ec6a88f278bf165a8f52d0c2176`
- [037 - INV-028 -- Rust workspace builds stay fast and never name a build host](037-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L4759-L4770 `30ffa13d44bf72be690cd117cd086342e9ac95063511268d7a581d1bbaa21d9b`
- [038 - Build practices addendum (DL-2615, 2026-12-02)](038-build-practices-addendum-dl-2615-2026-12-02.md) L4772-L4822 `3ce8f08529be7b16f36b9dd2ecac050d3562921c86dedb295475fdcc25fd1b33`
