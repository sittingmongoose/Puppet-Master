# Shard 018: Ledger Compile Addendum - pldg-20260614-001

Source: `Plans/Runtime_Artifacts_Panel.md`

Source lines: L682-L720

Source SHA256: `bbf5481b7bff1734d907fe3901e41a9421ae55b56163d5aa6a9db34189126a3b`

---

## Ledger Compile Addendum - pldg-20260614-001

### RAP-025 - Structural Parent Section Recovery Compile Addendum

```yaml
plan_unit_id: RAP-025
unit_type: requirement
status: accepted
owner_doc: Plans/Runtime_Artifacts_Panel.md
canonical_text: >-
  The structural defect recorded as "Runtime_Artifacts_Panel missing §2 and §5" is resolved by the Section 2 and Section 5 headings and their anchors.
  Both are level-3 headings, so in the heading outline Section 2 sits under Section 1 and Section 5 under Section 4, and Section 5 is not the parent heading of 5A to 5C; the historical section slugs resolve through the anchors.
  Section 2 routes to the artifact family boundary in RAP-003 and to the index and manifest orientation. Section 5 routes to RAP-006 and the 4B attribution rules for canonical IDs and artifact envelope routing, states the Contracts task_id rule, and routes to 5A to 5C for investigation grouping, export taxonomy and external provider-native artifacts.
  Browser recordings are covered by RAP-021.
gui_related: true
gui_classification_reason: Runtime Artifacts Panel is a user-visible panel, and missing section anchors affect visual/navigation documentation.
depends_on: [RAP-002, RAP-003, RAP-006]
unblocks: []
acceptance_criteria:
  - Section 2 resolves to the two artifact families. Section 5 resolves to canonical IDs and the task_id rule. Historical heading slugs resolve to the restored sections.
  - Artifact envelope routing remains owned by Contracts and storage where applicable.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual heading/anchor review
risk_class: structural_anchor_loss
reasoning_tier: low
context_scope: runtime_artifacts_doc_structure
implementation_surfaces: [Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: structural_heading_recovery, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0020
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0035
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0036
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0037
preserved_exact_tokens: ["Runtime_Artifacts_Panel missing §2 and §5", "artifact envelope routing", "Browser recordings"]
negative_constraints:
  - Do not add new artifact kinds as part of heading recovery.
owner_hints: [Plans/Runtime_Artifacts_Panel.md]
```
