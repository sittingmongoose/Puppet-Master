# Changes, checks and handoff

## Where things go

- **Product canon.** Keep owner documents, registries, schemas, fixtures, ledgers, `_shards`, `.plan_index` and `.evidence` under `Plans/`. In `Plans/.plan_migration/` keep only runs 001, 002, the current run and the snapshot it declares it supersedes. Follow the landing procedure for snapshot retention.
- **Concepts.** Keep every HTML concept, including `Concepts/chat-assistant-concepts/**` and `Concepts/settings-redesign-concepts/Opus 5/**`. Keep tools in `scripts/**`, compact result bundles under `reports/**` and only the named tests and `tests/fixtures/**` entries allowed by `.gitignore`.
- **Evidence.** Use `/mnt/Cursor/PuppetMaster-Evidence/` for raw evidence, scratch and superseded migration runs. Experiment captures go under its `tests/`. `tests/agent_packet_restrictions` is an ignored symlink into that store. Cite evidence by path and SHA-256. Never commit raw captures, run workspaces, scratch or nested repositories.
- **Experiments.** Put experiment code and campaign runtime in `/mnt/Cursor/PM-Experiments/`, `/mnt/Cursor/PuppetMaster-AssuranceLab/` or `~/PM-Experiments/`. Follow the global code, document and cleanup rules. No comments in code outside the allowed kinds. No unrequested documents.

## Where to work

Use a fresh local worktree and branch from current `origin/main`. Fetch before branching. Open the thread, IDE or agent session there. The shared checkout is reserved for landing. Never push from a clone or worktree created before the 2026-09-10 history rewrite. Preserve existing work and recover in a fresh local clone with a new worktree. Never use a destructive reset for recovery.

**T3 Code** creates the thread branch and worktree in the host's full local clone. The VM and Mac use `~/src/PuppetMaster` and Windows uses `C:/Users/sitti/src/PuppetMaster`. Skip the VM setup below. Use the shared checkout for landing under the complete landing procedure.

**Outside T3** create the worktree on the VM's local disk under `~/pm-worktrees/`. Only existing worktrees in `/mnt/Cursor/PuppetMaster-research/` may finish their current branch there. Create none on the mount. Its network scans slow other agents. The shared clone owns the Git directory, object store and index, so the specific `safe.directory` entry remains required.

```sh
git config --global --add safe.directory ~/pm-worktrees/<name>-<date>
git -C /mnt/Cursor/PuppetMaster fetch origin
git -C /mnt/Cursor/PuppetMaster worktree add --no-checkout -b <kind>/<name>-<date> ~/pm-worktrees/<name>-<date> origin/main
cd ~/pm-worktrees/<name>-<date> && git sparse-checkout set Plans scripts reports Concepts .claude && git checkout <kind>/<name>-<date>
```

Use `research/`, `audit/`, `concept/`, `plans/` or `fix/`. Substitute the placeholders. Keep `scripts` and `.claude` for the reader and adapters. Drop other directories only when unneeded. Landing checks require a full tree.

## Verification and commits

1. **During design, drafting or conversion**, keep governance frozen. Do not regenerate shards during a ledger conversation, prose drafting, a conversion pass or a standalone index run. Follow `ledger` on ledger tasks. Finish drafting or conversion before preparing the commit.
2. **Before committing.** After every top-level `Plans/*.md` edit, including retired and lineage-only documents, regenerate derived files in this order and verify shard bodies and paths. Include the results with the edit, even for a finished draft or conversion. The first command rebuilds `Plans/_shards/`. Preserve unrelated work before running it. The second produces `Plans/.plan_index/` including `node_readiness_report.json`. These are ordinary derived files. Never hand-edit or hand-merge them. If regeneration changes files for documents you did not edit, stop and report.

```sh
python3 scripts/pm-shard-plans.py --generate --config Plans/sharding_config.json
python3 scripts/pm-plan-index.py generate
python3 scripts/pm-shard-plans.py --check
```

3. **Verification.** Without an active adapter, Codex and other agents run `python3 scripts/pm-plans-verify.py run-gates` when performing the standard plan-governance check. For shard body and path verification use `python3 scripts/pm-shard-plans.py --check`, including step 2 before committing any top-level edit. Claude and Cursor use their own adapter's trigger for standalone gates. Keep aggregate checks outside per-plan seals. Required landing checks apply to every agent under the full landing procedure. Report the actual results, any checks skipped and why. Never refresh a baseline to pass a check.
4. **Review** under the global review guide. On unconfigured hosts read `Agent-Guides/review-rounds.md` on the Cursor share. Apply project-specific review rules where given, including the ledger compile review. Respect budget, account restrictions and reservations before starting a model. Follow `Agent-Guides/test-tool-bar.md` for test tools. Record review outcomes with `agent-report` under `Agent-Guides/agent-reports.md` and disclose every new check-silencing switch and affected check.
5. **Commit only your changes** by explicit path, including applicable regenerated files, with a message naming the changes. Never use `git add -A` or `git add .`. Never include another thread's work or bypass hooks. Push your branch after every landing-sized step. A branch push needs no landing lock. Follow explicit handoff limits, including any worker instruction to leave the push to the lead.

## Project instructions

For explicitly requested changes, keep the starter in `AGENTS.md` and each procedure in `scripts/pm-rules/`. Update the machine markers, visible START and END lines, reader version and SHA-256 pins using LF bytes. Use `python3 -B scripts/pm-rules.py --emit-adapter <path>` for `.claude/CLAUDE.md` and `.cursorrules`. Compare before replacing either file. Run `python3 -B scripts/pm-rules.py --check` in the full checkout. For a sparse checkout use the same-commit recovery in the starter. Preserve local edits and coordinate deletions with the branch owner. `AGENTS.append.md` is the old ledger section retained for lineage. Follow the live starter and `ledger` guide.

## Governance

Ordinary regeneration does not authorize a reseal. Edit `Plans/Spec_Lock.json` or `Plans/auto_decisions.jsonl` only for an assigned reseal or on an explicit instruction naming that file. A file edit alone does not authorize a reseal. Reserve `Plans/.evidence/**`, `Plans/plan_graph.json`, governance locks and sealed readiness artifacts such as `Plans/.implementation_readiness/readiness_matrix.json` for an explicit seal assignment after canonical docs and indexes stabilize. Never hand-edit derived artifacts. Report governance staleness from landing to Jared with a reseal request.

Only an agent Jared assigns to that reseal may perform it. There is no standing Plans agent. Read the latest `reports/governance-reseal-*/reseal-record.md`. Include the one required auto-decisions row, `refresh-batch-hashes` then `refresh-final-summary` on `pds-20260611-002-atomize-planunits` (the aggregate checks' `pm-plans-verify.py` `DEFAULT_PLAN_MIGRATION_RUN`), and the currentness edition written in place after backup.

**Landing is separate.** Read every page of `python3 -B scripts/pm-rules.py landing` before any landing work. Read the applicable sections of `reports/landing-checks/README.md` as well, including the trusted script, full inputs, hold identity, locked commands, rollback and cleanup checks. Use the global long-job procedure for checks. Stop and hand off if shared changes touch the branch. Remote verification also refuses unrelated tracked changes, hidden flags and untracked checker inputs. Preserve ignored collisions. After partial publication retry under the same hold with the original lease and arguments. For an unpublished candidate, use the guide's rollback checks before `reset --keep`. Hand off any refusal and preserve all edits. A Plans landing's separate follow-up uses `snapshot-current` for the run in `current_run.json` in a full local worktree at the newly published `main`. Follow the batch rules when applicable.
