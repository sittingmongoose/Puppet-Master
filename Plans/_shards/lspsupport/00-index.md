# Shard Index: Plans/LSPSupport.md

Generated: 2026-12-24T06:14:08Z

Source SHA256: `f3ffaf32c9d538219afc54140c0d846bffb75e4c82d9c005a7884548b62daf7c`

Manifest: [`manifest.json`](manifest.json)

## Shards

- [001 - Preamble](001-preamble.md) L1-L18 `f92f2bf27312a6624027101a55a71f06f414fabae4b6c42da02e50d4885ddac1`
- [002 - 1. Purpose](002-1.-purpose.md) L20-L70 `48d5f564d326a54ae53d8c813e37ad8a8e88e4f3045504408504e70b3743a992`
- [003 - 2. LSP Basics (Reference)](003-2.-lsp-basics-reference.md) L72-L87 `e00c182f825897ef5c3f7cd8361c4d4a230b0505648e9a63836966f025665d66`
- [004 - 3. How OpenCode Does It (Reference for Rewrite)](004-3.-how-opencode-does-it-reference-for-rewrite.md) L89-L275 `394502a07ae80bd4ca248a90959cc4cf3d8e7c267f099f69c13f041f25fcbd9f`
- [005 - 4. Rust Stack (Client Side)](005-4.-rust-stack-client-side.md) L277-L290 `3ee2671d0da822786c626a2964c2f20d7f9a9793f2d0269936e4f4a70972b806`
- [006 - 5. Integration with Our Editor (FileManager / Rewrite)](006-5.-integration-with-our-editor-filemanager-rewrite.md) L292-L367 `619d90febd52408f6014fb7d774c4af47353c04bfc10d9e0f4386983af8beb38`
- [007 - 6. Scope and Phasing](007-6.-scope-and-phasing.md) L369-L375 `dbeb5b72ccfe26986feb8ea21eb4e1cd4647d3fe1328a5c529fde9a4d70b26c9`
- [008 - 7. Resolved design decisions and implementation constraints](008-7.-resolved-design-decisions-and-implementation-constraints.md) L377-L398 `83df3c105a25e4a8e8e94dbf7864fc6c0d0d576d115e90cc3424fd244a94e144`
- [009 - 8. Potential issues and mitigations](009-8.-potential-issues-and-mitigations.md) L400-L416 `b75262739205e99e5b3dfe1527e30ebc61ac9e69cbf508b12ac07bf05c216966`
- [010 - 9. MVP LSP features (summary)](010-9.-mvp-lsp-features-summary.md) L418-L451 `10ee5300c6f801539a7f875168523c5a16c561519719e18e3ce3e3a064af5b3a`
- [011 - 10. Transport alternatives and bridge pattern](011-10.-transport-alternatives-and-bridge-pattern.md) L452-L468 `7ca7158a4e880e1bdb7aec6e387bfa4fa3e35b5115c1f31c1cae9fc51151604a`
- [012 - 11. References](012-11.-references.md) L470-L487 `eb8bcbd1a78adfd30ba8f86c46a808680ca35bdb50c9cf7efcacdd59b523e09d`
- [013 - 12. Implementation checklist (when phased in)](013-12.-implementation-checklist-when-phased-in.md) L489-L546 `af0487c5801ce301293d640ae197b2fb30a69c21e9745a3112febf1c819ab707`
- [014 - 13. GUI requirements and cross-references](014-13.-gui-requirements-and-cross-references.md) L548-L571 `7ad51756b2aeca8b0819e55be476e5e268a48070c335776b16ba90f91e7035af`
- [015 - 14. Technical implementation (implementation guide source)](015-14.-technical-implementation-implementation-guide-source.md) L573-L802 `0368f16094dc20fbd4828791cec47cbb9cb0e3fd5633c26b34dea6970d750272`
- [016 - 15. Implementation phases and acceptance criteria](016-15.-implementation-phases-and-acceptance-criteria.md) L804-L821 `723c80ae87d0b91837573cd128c1acca0b6fbbdc8d9c4591d1c170e2f9c17446`
- [017 - 16. Open points and decisions for implementer](017-16.-open-points-and-decisions-for-implementer.md) L823-L873 `ad95db71cb6e486b3fc279838fb27c6d32ca469e3ebf424b6cbafe80e1f72886`
- [018 - Appendix: Implementation plan checklist (single ordered list for implementers)](018-appendix-implementation-plan-checklist-single-ordered-list-for-i.md) L874-L929 `b4f0af726b59ec8dcd02958f617b875ae8cc494ecb38eae9491c42aa1dcbcf6f`
- [019 - 17. LSP verification gate, evidence, subagent selection (implementation spec)](019-17.-lsp-verification-gate-evidence-subagent-selection-implementa.md) L931-L1085 `76c8cd655355f42dec69771f53f96c130e48ab25203485872bdb7a9237d62bd3`
- [020 - Owner / Consumer Map](020-owner-consumer-map.md) L1087-L1091 `11bd2e435da88c4de0faab9faeae2fb1722c3dff29b47e30cc879fd4636a5b8b`
- [021 - PlanUnits](021-planunits.md) L1093-L7285 `a6f8d4e47dc7c9d7169ea55eea91999f7ea7b9d47a3c6277d93f5c661a584449`
- [022 - Migration Coverage](022-migration-coverage.md) L7286-L7296 `cf433c5d0486dfbeafd9aeb082973a7fc67d153bc9ace8add3cae6a313f09e50`
- [023 - FABLE Deferred Action Concrete Repair Addendum - 2026-07-08](023-fable-deferred-action-concrete-repair-addendum-2026-07-08.md) L7298-L7306 `ed0212e8596d395d61210763715e407a013c48610ed037465f4008f56e1cabbf`
- [024 - Remaining Runtime Integration Addendum - LSP Write Transaction - 2026-08-13](024-remaining-runtime-integration-addendum-lsp-write-transaction-202.md) L7308-L7557 `0040a3137e39ff1f6e84443a59adfe3ae712399b634268f35dadde2e45bbcdba`
- [025 - Screen buttons addendum (2026-12-22)](025-screen-buttons-addendum-2026-12-22.md) L7559-L7652 `10f4b46d27fb39d22a92fb289f38b88c1058dc4fe0db9ef51756830b665a57f8`
