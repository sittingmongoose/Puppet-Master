# PM Bootstrap Planning Ledger and PlanUnits

Use this workflow when Jared requests work through the PM ledger system. Ordinary edits, reviews or research alone do not start a ledger. Use the repo skill `$pm-bootstrap-planning-ledger` when available. Otherwise follow `Plans/bootstrap/Bootstrap_Planning_Workflow.md` and `Plans/bootstrap/Codex_Prompts.md`. Read the applicable phase and live owners, including exceptions. Apply `author` to writes, checks and commits.

## Authority and resume

- **Source memory.** The ledger records planning and lineage. Keep it distinct from assistant memory, Plan Mode and canonical product prose. Live non-pipeline `Plans/**` documents own product and build truth. P6/deferred ledgers remain locked unless explicitly unlocked.
- **Owners.** Use the index's PM Bootstrap map and the applicable owner sections. Consult `Plans/Planning_Ledger_System.md` for state, lineage and compilation, `Plans/Plan_Document_System.md` for PlanUnits and conversion, `Plans/Plan_To_Node_Compilation.md` for readiness and `Plans/Bootstrap_Planning_Migration.md` for phase guidance. Resolve migration conflicts through current `Plans/Planning_Wizard.md`, `Plans/Planning_Ledger_System.md` and v2 state.
- **Registration.** Create or resume a v2 ledger in `Plans/ledgers/v2/<ledger_id>/`. Use `Plans/ledgers/v2/ledger_registry.json` to locate or register active, paused, compiled and sealed ledgers. Keep legacy `working_ledger.md` and `Plans/ledgers/work_items/**` as lineage only. Use legacy formats only for explicit migration or audit.
- **Compact state.** By default read only `state/handoff.json`, `state/current.json`, `state/open_items.json` and `state/operating_capsule.json` in the selected ledger. Open full `events.jsonl`, source shards or legacy records only when a state file points to a specific `source_ref` requiring inspection.

## Conversational design

After each substantive turn append an event, update affected records and rewrite current-state projections under the workflow, including the compile queue. Preserve exact tokens, negative constraints, examples, owner hints, compatibility-only notes, stale or retired concepts and user corrections. Do not write canonical Plans until Jared explicitly asks to compile the ledger.

Infer `gui_related: true|false` on every design atom and every PlanUnit. The user does not need to label GUI work. Set `gui_related=true` for GUI, UI, screens, pages, panels, forms, layout, styling, visual components, icons, SVGs, images, screenshots and user-visible visual presentation. Otherwise set it false. Split mixed work when safe or mark it true and note the split recommendation.

## Compilation

1. **Validate** ledger health, scope and accepted atoms. Keep blockers and unresolved product decisions visible. Use the workflow's bounded read-only assignments when thresholds apply. The controller owns canonical writes.
2. **Write owner prose first** as one task, with no schema, fixture or gate changes. Compile accepted design atoms to stable PlanUnits in the appropriate owner docs. Preserve source references and exact details. Record candidate owners and adjudication evidence for ambiguous placement. Ask only for real product decisions, never row by row. PlanUnits carry dependencies, risk, validation, GUI classification and node-readiness metadata. Keep work-node manifests out of Plan docs.
3. **Run the deterministic compile witness** between prose and companions, before compile review. Use `python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/<ledger_id> --base origin/main`. Every unit a finding claims to repair must be a compile target and actually differ from base. Every compiled atom's exact token must occur in an owner unit's prose and its `preserved_exact_tokens`. Every registered token must occur in its own unit's text.
4. **Complete schema, fixture and gate companions** as a second task. Apply the `author` regeneration and verification steps at commit. A compile requires passing deterministic checks and one blind form-driven review, capped at two cycles. Record anything still open after the second cycle as an open ledger question. Preserve failed checks and unresolved blockers.

## Other phases

- **Standardize** losslessly in controlled batches, starting with a pilot. Follow the workflow's hash, source-span, ContractRef, anchor, disposition and validation requirements.
- **Index or report readiness** only from stable source. Limit this phase to the PlanUnit index and node-readiness report. Preserve GUI routing. Do not create WorkNodes, NodeSeeds, executable queues or build tasks. Executable compilation requires a separate WorkNode compiler contract.
- **Audit** with the applicable workflow, scope and semantic closure registry rules. Use the owner-defined bounds for repair and follow-up. Audit permission alone grants no compile or seal authority.
- **Seal** only on Jared's explicit assignment once canonical docs and generated indexes are stable. Follow the `author` governance section, the current reseal record and applicable seal profile. Keep ordinary writing, drafting, conversion, indexing and readiness reporting separate from governance changes. A per-plan seal cannot claim repository qualification.
