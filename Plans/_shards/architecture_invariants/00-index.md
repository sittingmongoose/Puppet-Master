# Shard Index: Plans/Architecture_Invariants.md

Generated: 2026-12-08T23:16:37Z

Source SHA256: `e0b9f133bee85caa60d6cf18fc2b693029f9021955d7d39fdc8a787e81d65540`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L13 `611dbe179b6a8055e30a79f7fa6ed7e64592c78f74cb45f8d2f3e1b35eb46f9d`
- [002 - 0. Scope](002-0.-scope.md) L15-L24 `a81c4da9575a6d594db711dbe5294848604438e3e3b5cd506ed512a7c0e7cabb`
- [003 - INV-001 -- Tool correlation integrity (normalized streams + persisted events)](003-inv-001-tool-correlation-integrity-normalized-streams-persisted-.md) L25-L44 `6fbaec0bef789568c5a7d612ac90412ee80c3967368c5db35fb0fd22ddcbc146`
- [004 - INV-002 -- No secrets in persistent storage](004-inv-002-no-secrets-in-persistent-storage.md) L45-L56 `984bf94d782ef74ad251cfc6a46d97c2e47827e1aa5c4f5ed08f072c0b9f9163`
- [005 - INV-003 -- UI SSOT (no bespoke UI behavior)](005-inv-003-ui-ssot-no-bespoke-ui-behavior.md) L58-L67 `2124d047fb07c25957843c32606f10661a795a474e16a45ca34fe84d12d5312f`
- [006 - INV-004 -- UI command boundary (no business logic in UI)](006-inv-004-ui-command-boundary-no-business-logic-in-ui.md) L68-L77 `759800593b62b6e5fca3ea9bb9c3cbb5fe017cbf97e5c042ecaeef6e20ac8b54`
- [007 - INV-005 -- Deterministic ordering from SSOT lists](007-inv-005-deterministic-ordering-from-ssot-lists.md) L78-L87 `51c43f50808bb4e95f81ba559e1cdf7c2a19b14246b16bc7bb2591e07a51c2a7`
- [008 - INV-006 -- Providers are storage-isolated](008-inv-006-providers-are-storage-isolated.md) L88-L92 `631299b2c5cd6fe7b59ebccb9bfcc50fabee87def6108ca63ce875bcd8944e5f`
- [009 - INV-007 -- No stringly-typed IDs outside SSOT](009-inv-007-no-stringly-typed-ids-outside-ssot.md) L94-L103 `ed3061fa2c982f56b913e6a99ec00726ff39fee31973e159163812e35920f018`
- [010 - INV-008 -- GitHub operations are API-only](010-inv-008-github-operations-are-api-only.md) L104-L113 `1760ecdbd1b2e8df843e75ff51c9e5199fd7a9a3f35c0ec63b4a8a8ec033e239`
- [011 - INV-009 -- Cursor transport is invisible to consumers](011-inv-009-cursor-transport-is-invisible-to-consumers.md) L114-L123 `a75ac15689fd33fa378fc7edfbec8f5416b5d12aaeff598031a781780cbfb295`
- [012 - INV-010 -- Platform naming compliance](012-inv-010-platform-naming-compliance.md) L124-L134 `bbdd44ea9810dd33a8d59e148e853959abd21bacd6db4fcab7fe22a51ff83816`
- [013 - INV-011 -- UI command dispatch only (Rule 1)](013-inv-011-ui-command-dispatch-only-rule-1.md) L135-L146 `33dd1872140a8922bc0008ad10e7617e43f547928e6b624715f270aa30e0ef43`
- [014 - INV-012 -- Wiring matrix coverage (Rule 2)](014-inv-012-wiring-matrix-coverage-rule-2.md) L147-L153 `df959a87389f546e4121f71c104b6df7c037698a6e14257236c249d4aaffe00e`
- [015 - INV-013 -- Pre-dispatch tool validation](015-inv-013-pre-dispatch-tool-validation.md) L154-L163 `844b9015eba141c5ca1e376046a2f290537504fe553d98aa40cd8eeac23a521b`
- [016 - INV-014 -- Shared mutable state requires RWMutex](016-inv-014-shared-mutable-state-requires-rwmutex.md) L165-L176 `eb2caa8c5e70772876fd66d8a1ff0786cd0deb9d329af70f85bdb36488bf9ef0`
- [017 - INV-015 -- Monetary values are integer microdollars](017-inv-015-monetary-values-are-integer-microdollars.md) L177-L189 `4db9288a4caa152541c4577c6f9786a8de5a9a8d8f8b409f31febff34efdc66b`
- [018 - INV-016 -- Token fields are never aggregated at storage layer](018-inv-016-token-fields-are-never-aggregated-at-storage-layer.md) L190-L201 `da42e8f5bd3eb82e79f41ac4e85fd1441955dae0ae352ca52ba2e9ff65b564ad`
- [019 - INV-017 -- Durable atomic replacement and exact-replace recovery](019-inv-017-durable-atomic-replacement-and-exact-replace-recovery.md) L202-L212 `93fb19e826b58b99525bb0c888c131a8836666c33909bb7f1dd0bf938343c493`
- [020 - INV-018 -- Seglog frame integrity and deterministic recovery are mandatory](020-inv-018-seglog-frame-integrity-and-deterministic-recovery-are-ma.md) L213-L236 `0b925c0216a23a01491e93631e8742f542e64904b3806443833e263cb77eb095`
- [021 - Contract-driven code generation (lightweight; DRY)](021-contract-driven-code-generation-lightweight-dry.md) L238-L245 `0e3df97d3b3c464fb23b3a4b1ff7060fe494ac30de78e1ebf52cdc8ee9f2a899`
- [022 - Validation (gated; autonomous)](022-validation-gated-autonomous.md) L247-L262 `2a37e5bfd4ac25bccbd3fe5f80a4630a57c8381f594edfae5f2e6ce061146c45`
- [023 - Debug investigation invariants addendum (2026-03-23)](023-debug-investigation-invariants-addendum-2026-03-23.md) L264-L286 `76d76b476a14e51f50c6dc25375ea98b536b724366e4a636d2c49fbb7aa8c0e6`
- [024 - INV-019 -- Runtime identity and blocked-policy continuity](024-inv-019-runtime-identity-and-blocked-policy-continuity.md) L288-L323 `91c8496cbea412638d7db27e1c887a3b315438cf80e74ef33e7e1fe56b72f5aa`
- [025 - INV-020 -- Project-driven capability activation](025-inv-020-project-driven-capability-activation.md) L325-L337 `9e75c0c480d20002ddc588722de76eed72be1cd8db0b157e04748609cb388ec2`
- [026 - INV-021 -- Dependency-driven seam reconciliation order](026-inv-021-dependency-driven-seam-reconciliation-order.md) L339-L349 `95111041e8b8d8abb23ee500e7bac83429a14f00cec39aebf8d16311b7e95987`
- [027 - INV-022 -- Service-bound native workbench architecture](027-inv-022-service-bound-native-workbench-architecture.md) L351-L374 `dd7f2294d4e6bf08c24841fc8d5b9b89de47b4c0fa44621cff85bb077445ff46`
- [028 - INV-023 -- Investigation lifecycle budgets are typed](028-inv-023-investigation-lifecycle-budgets-are-typed.md) L376-L386 `a500bbcf33f46762216fe27d87884fb601796abc8a85437aa589e425985cb8bb`
- [029 - INV-024 -- Debug Mode evidence planes stay explicit](029-inv-024-debug-mode-evidence-planes-stay-explicit.md) L388-L403 `c268d188c7fc685e6535675ba8ecd2908d3f0daaed39c13635767ed906878521`
- [030 - INV-025 -- Provider profile isolation is not shared mutable state](030-inv-025-provider-profile-isolation-is-not-shared-mutable-state.md) L405-L412 `1415637b23fe3de1b0c40300a593d627c02caa937e9835d3e0f4ad7de07ff5a1`
- [031 - INV-026 -- Web/provider recovery consumers defer to owner contracts](031-inv-026-web-provider-recovery-consumers-defer-to-owner-contracts.md) L414-L423 `0f99bcb1b1322c537604a6a7892c5a88b6ec417b80520956cfcdcd9c2ad722c2`
- [032 - INV-027 -- Durable-state authority, scope, replay, and recovery remain explicit](032-inv-027-durable-state-authority-scope-replay-and-recovery-remain.md) L425-L437 `d4174f1d436e12267b9836e7ca76f965a4edb40a6806589b665e0cc9a8f5810f`
- [033 - INV-028 -- Rust workspace builds stay fast and never name a build host](033-inv-028-rust-workspace-builds-stay-fast-and-never-name-a-build-h.md) L439-L450 `64794572af128cb09c0dcbdc0ed23cd42a727ff1768e39005ff301ba6160d831`
- [034 - Owner / Consumer Map](034-owner-consumer-map.md) L452-L456 `89a2ed89ef76b08063f3c901feb1eb2b8d275c43a8a760a5b0807360f36666b6`
- [035 - PlanUnits](035-planunits.md) L458-L4622 `3b11ca2729f1478ef36f4079d8ed7d7a91e2dbdfdf31c8ea2d6fb88bbbabd951`
- [036 - Migration Coverage](036-migration-coverage.md) L4624-L4634 `9e1aa76703b4f82f332f234a7d1118562223c66223c5a4bcd3945ff0352f6798`
- [037 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](037-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L4636-L4770 `026757f001600a083cc851cf183d70ff27f6f0ae982dc6cdce5aa1d5602151c9`
