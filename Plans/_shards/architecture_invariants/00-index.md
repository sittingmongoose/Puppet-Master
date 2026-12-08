# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T19:06:24Z

Source SHA256: `4727f8d26d4dab756a05597d15824ec807e3881a992dbe256441b7b912a503af`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `f89da872670ea7015dfc85625c6ec3c51a6bbf7a6b05ddc989ea3336def3efaa`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `fc3b781f54735540d0d012198201c35ebd578244052fadda92997e65468f5a3d`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `e6d6e09fa588d4c9adebb4c861534b3f557b35ed051786aa6f96781d47cf05cb`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `fc8744aabc82e3de85ca8e87452195a3928b10366756c5a9fbdb494a41a96099`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `fc6945cb44c8a77a5bdca1342970e63d828b99e6c82f3e54aa18665b20384ec5`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `b1f2514827b835f5594abd8b45a9b4c088f874e04694d3b6105c8a84c3320a0e`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `329caf0a1696614228725393307c46e8864823b4c2ba9f3f08cd3e56ea9fbe6a`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `456f854403c4a9f9e8280d6a34d276cb622d9b5b1e6d686a7a70f00a43f5e217`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `5e54419dfdd919b1c8ed18982a07f808ce4e43190404e93bcdc640c8110eb0d2`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `fbb3292970007ed30bc8b9350d97f62daa2a092207842f2de14a7edee9d54c56`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `024f62ba508eb2ed0a4c2e9305d4f97428a58245ac111d13d8b614981a81c237`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `26fcebc5dc5400a81b4121568e8747f34542ee9e9f044d3cadfe72a9ece83ec3`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `864a60b9cf1983412fb4c956a4dc92bbcd7fd94f93abb88466ba43ab56a38288`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `c0ef4f1b266b4c26f73fb3e5cfb1dc7fb0707b3185f13581c446d74ca78b9499`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `5a5725d5d6708935c66846e95bbdd6d6ac77a06e70a591647167de44b872f781`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `02ad01fed4c4827ce1d317e7a095ef0095a317d56241b07532e3e508e1110701`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `055d64f27008f08348bc561567deacfe4f824073f95319c767355879e8444632`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `a137aec3a24ceec0415557ad6098f273888dfa9925797b11d97cc609f5eda376`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `ba4f04c125b8d62fe885631d5548820a495c1511d1a1042769b1e112adb8519d`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `b51f887f283662d5f6dd85f2abaa21da691201903bae6fe02879fbb8b6d71040`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `d55ea066d14647ee9d2c2a60754da0494905be824a13f6f001b6809a243a5131`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `2d86da7c8d0f6078d85f6c63c057f46b6b29e675eaa05ee37b7f6139061fc849`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `7ebc18cf17b7d4f8354c9de86af1b28388f309f75cabe0055f2d72c8e6ce6d0e`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `3edb35159daddca5314f599a0b248e4a79bc2c7243e68949967618d5efdd6892`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `0cf8fe757f9a1db04f017ad7195e321c047eac2e690d8111be177d61c76f1f4a`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `1c4c4d37a49bea6abc3bab9bbb5edf4b5c799fa2ac6d70691279ea10e9836a77`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `6fe17a90f1a42b7238399084c7d734f86ae07b5ea65ae1848470eb146ad3f787`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `27782f7a754866ad40c2eb85a83a4e95955da30d606fa79eaf0bbaafe4fec8cd`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `f678dbf4aecaffac6c67ac1dc423571aa76871d516ba87c69b08d899db3316d2`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `01da9a3e5d729305a1832723b482134ce0319bef7481b83e544f94974296993d`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `9e434f039a643c4d14282007185dddd0fae7e7e50ecd71d7380988a3f4ca1f25`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `07de824f8a24f87f8f9ac003dc6f0f532bcd481fe5de2acc4f3f4dcf9743219e`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L449 `cd1c9c5751d62c9785e04ab3b973f7fcb5412e6e941795907641b1ca9dc4a49b`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L451-L455 `bbf72b009022f49064b14fdbc94041effd2d867d037deabb8d7ea4e2f550ae26`
- [035 - PlanUnits](035-planunits.md) L457-L4621 `66c3571dd321752bb5aa5e8970478a90f3d8ee09b79fdfcb67382e0f9ade75a6`
- [036 - Migration Coverage](036-migration-coverage.md) L4623-L4633 `c383c85e99886747cecb26307d7e7bdd0816ba92171241f8777a01769c8dc81b`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4635-L4765 `e039d69dde52ce1dc02b6ab209bf80e074ddf045efab3bae40d24a3a424fe2ba`
