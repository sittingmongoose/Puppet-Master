# Shard 075: CV-507 — remediation.resolved prepared Event Authority contract

Source: `Plans/Contracts_V0.md`

Source lines: L40230-L40281

Source SHA256: `1c44cd19092761d52781749a811eea2059344965492cf464c7779dbe65ae6901`

---

## CV-507 — remediation.resolved prepared Event Authority contract

Newly authored owner contract: `remediation.resolved@1.0.0` uses the independently closed schema `Plans/event_payload_remediation_resolved.schema.json` (schema id `https://puppetmaster.local/schemas/event_payloads/remediation_resolved/1.0.0`). It is a proposed payload version only, and grants no current write permission. Required, optional and closed enum fields in that schema reconcile this family's existing minima; additional fields and wrong versions reject. Shape descriptors are redacted structural labels, opaque refs are not retrieval authority, and freeform reason/outcome codes must resolve their actual owner domain; no secrets, source bodies, local absolute paths or capability content may be embedded.

For `remediation.resolved` independently, every timestamp (including nested score observations) must consume its entire RFC3339 UTC string through the final Z, without stripping, normalization or ignored trailing LF/CR/whitespace. Date/time validity remains mandatory. The exact-end schema guard and full-string format checker both apply; source-consistent trailing-LF negatives and isolated schema-field negatives run through the full semantic checker.


`project_id` equals EventRecord.project_id and scope_partition is the Storage project partition for that exact Project. Every payload run_id/thread_id/attempt_id equals the corresponding envelope value when present; no fabricated node/attempt for pre-attempt work. Where the selected closed payload schema carries the field, existing runtime snapshot refs resolve immutable pm.requested_effective_runtime with its package/seam/lane/worktree/account joins and execution_unit_context_ref resolves the versioned Executor schema; a fact the schema does not carry is proven by the source read and is not payload content. All present refs must resolve under source permission/deletion checks. Conditional minima in EP-217 remain normative beyond schema shape checks. `remediation.resolved` retains the current success -> fixed, ceiling_exceeded -> replan_required, terminal failed -> abandoned import mapping; nonterminal failed is never guessed. This compatibility statement changes no sibling's payload.

Exact legacy alias for this family: `run.remediation_completed`. Import normalization uses Case L-5's existing legacy identity recipe, preserves original bytes/IDs and records source provenance; current writers reject aliases and unsupported revisions. Current writes use the schema above only after separate family admission; no upgrading old payloads on read or silent enum/string substitution.

Pass-two source contract for `remediation.resolved`: EP-217 and `executor.remediation_resolved.source_adapter.v1@1.0.0` bind every source join and conditional presence; the exact companion row supplies the lifecycle table and source roles. Static normalized read captures in `Plans/executor_event_semantic_fixtures.json` are not runtime packets or persisted schema substitutes. Existing payload version/schema, closed enum domains, whole runtime/execution schemas and historical import provenance remain authoritative. No silent alias, discarded original discriminator or missing join may enter a current writer. Run `python3 scripts/pm_executor_event_semantics.py` for this family's own source/transition and receipt/replay/withdrawal oracles.

For `remediation.resolved` independently, current timestamps use the complete UTC grammar `[0-9]{4}-[0-9]{2}-[0-9]{2}[Tt][0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z`, with Gregorian calendar validity, hours 00..23, minutes/seconds 00..59, and one or more fractional digits when the dot is present. Leap seconds, missing zones, alternate separators/basic dates, out-of-range dates/times and trailing bytes reject. The standalone schema boundary enforces calendar validity without an optional format plugin. Backoff clock observations require canonical uppercase T and final Z, with the same calendar and range checks, before comparison. Retained records use their authenticated write-time numeric/format edition from SP-507; v0 spelling-only schema checks and its original semantic clock checks remain frozen, so format tightening cannot rewrite or reject a then-valid original. CV-1101 enforcement: every current timestamp of this family, at the payload-schema format boundary and at every owner clock, is checked by the shared `pm_event_datetime.date_time` predicate under the `storage_utc_z` profile and then by the stricter rules above (no second 60; uppercase T for backoff clock observations); a retained original's frozen date-time edition is the one SP-1101 dispatch selects from its authenticated recipe tuple.

```yaml
plan_unit_id: CV-507
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: remediation.resolved@1.0.0 has the exact family-local prepared contract
  in this unit, without Event Authority admission.
gui_related: false
depends_on:
- DL-045
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- remediation.resolved uses its own closed payload, immutable identity, source-backed
  reader and publication/withdrawal fences.
validation_surfaces:
- Plans/executor_event_contract_fixtures.json
- scripts/pm_executor_event_contracts.py
risk_class: unadmitted_or_duplicate_executor_effect
reasoning_tier: high
context_scope: event_authority_wave2_DX
implementation_surfaces:
- Plans/Contracts_V0.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- remediation.resolved
negative_constraints:
- No admission, runtime proof, retention choice, WorkNode or governance seal.
```

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-217, ContractName:Plans/Contracts_V0.md#CV-507, ContractName:Plans/storage-plan.md#SP-507
