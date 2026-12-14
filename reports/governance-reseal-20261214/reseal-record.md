# Governance reseal RESEAL-FINAL (2026-12-14): record

## Status and authority
- **Assignment:** Jared assigned the program's governance reseals to stream P (`claude-projects-refresh`; card RESEAL-AFTER-WINDOW = B). RESEAL-FINAL is the final governance reseal of the program window, after R2 (`governance-reseal-20261208`: reseal commit `e04a219841` on base `376e4c4e17`).
- **Scope ruling:** synthesis D35 (`1213143644-2dc1`, relayed by pm7-build `1213143741-3c75`): A for both (pm7-build 1A and 2A), with P's corrected order. E-RECERT-5 and its follow-up are published and confirmed first and the resulting quiet main is pinned. The 9 migration rows were present at the merge and cleared by the follow-up, so they are neither counted nor repaired twice. Earlier artifact and report deltas are diagnostic only; counts reconcile to the full current exports. Both S12 claims are rechecked against all their exact authority at the resulting state after the gate report refresh. The reseal, the reviewed records and the append are separate commits in that order. Prior records and original dates are kept, the real closure checks run, an unsupported claim is shown as reopened, and distinct unrelated errors are preserved. No exceptions, no hand edits. The later owner retarget task stays visible.
- **GO:** pm7-build `1213173303-e0e6` (17:33Z) and synthesis D75 (`1213173247-53ea`): start from `6a4c59f4e6`; B4 is handed in and held out of the stack at `5083a17a26` (D39/D45); nothing else lands before this reseal's MAIN QUIET; no review waiver.
- **Base:** frozen main `6a4c59f4e6d760fcb969b77aa591a08f267f85f9`, the E-RECERT-5 follow-up (MAIN QUIET from erecert5-lander `1213173118-1d9b`). `origin/main`, the shared checkout's `HEAD` and the base were equal at the start (17:31Z), and the landing lock was free.
- **Readiness after E-RECERT-5:** R2's decision B left 2 receipt-owned `pnc019_source_hash_stale` rows for stream E. E-RECERT-4 (`3de4a0737f`) and E-RECERT-5 (`9b644d4102`) re-certified the receipt, so the post-step's readiness check is strict here: every after-summary exit must be 0, with no excused rows.
- **Driver:** `/mnt/Cursor/PuppetMaster-Evidence/reseal-final-20261214/reseal-final.py`, sha256 `c751814376d9151f1729ef9eda65107e1fbd2d394ac79ed60ffabaeb4d6217ac`. It is R2's reviewed driver (sha256 `927b7bfb…`) with one changed line, the decision rationale's label and base text; run with `R2_CENSUS=0`.
- **Run scripts:** `final-run.sh` (sha256 `9990026dba2db6f01c950402afc3fad800789f7d78e42a298baf11064b4be550`), R2's `r2-run-v2.sh` with the base, worktree, evidence, branch, label and decision id renamed. Then `final-post-summary.sh` (sha256 `4837063e69481f2acc8ba84291705fb2a36c73e621e4ee7c6371e4245aed0a6c`), R2's `r2-post-summary-v4.sh` with the same renames, and decision B's readiness tolerance replaced by the strict check above. `evidence-summary.py` is R2's `r2-evidence-summary-v2.py` byte for byte (sha256 `80714b12005c6fecc3eced5a151aa3822a31220e47dd984b32f191dd102a14e1`). The decision rationale is `decision-rationale-final.txt` (sha256 `c41760107a00bb2d30d967d5216532e45b7245d97610dd9813270c9a6a9e86ec`).
- **Runbook:** `streams/P-reseal/final-20261214/FINAL-RUNBOOK.md` in the program share.

## The chain on main
`git merge-base --is-ancestor <commit> 6a4c59f4e6` holds for each of these, in this order:
1. `e04a219841` (R2 reseal) and `ee9d2d52fd` (its snapshot and baseline follow-up);
2. `a8dde8c143`, `3a4b5e62eb` and `a89d2d90b4` (stream C's S13 closure re-audit: records, the 254-row append and the status index) and `addee3f7fb` (its follow-up);
3. `3de4a0737f` (E-RECERT-4) and `4b20984208` (its follow-up);
4. `e0efedd614` (the Dec 13 stack: FORM4OWN, build practices Part A and E-REFRESH-5 R1-R4, by merge) and `228526b046` (its follow-up);
5. `9b644d4102` (E-RECERT-5) and `6a4c59f4e6` (its follow-up, the base).

151 first-parent commits (163 in all) lie between `e04a219841` and the base. The closure registry gained only S13's 254 rows in that range.

## The edition it stands on
- **Edition:** the CLOSED Event Authority currentness edition installed by E-REFRESH-5 (manifest sha256 `6eb1b8af9739316c4b2dd57cef165a04b9dc40352671e2846d0542cb605da948` over the 18 files, `LC_ALL=C` order; identical in the shared checkout and the reseal worktree). `VALIDATOR_RECEIPT.json` sha256 `2254de5f0c79aaa6db2bf2d0e52e915c4d618c6d03f7b2223a87fea77c7c784f`. The landing-check baseline at `9b644d4102` (sha256 `cadf1c61…`) binds the same 18 files (`proof/currentness-baseline-binding.json`, `matches_baseline=true`).
- **Not regenerated:** this reseal does not regenerate the edition.
- **Event Authority validate:** `event_authority_closed=true` and `evidence_valid=true` at entry (step 3a), after the Spec Lock and evidence writes (step 10a), before commit (step 11) and after the evidence-summary post-step. Proof: `proof/ea-validate-entry.json`, `proof/ea-validate-post-writes.json`, `proof/ea-validate-precommit.json`, `proof/ea-validate-post-summary.json`.
- **D46 pin:** the S13-PNC rows 1868 and 1869 depend on `reports/landing-checks/baseline.json#json=/readiness_audit_inputs/files/Plans~1.audits~1event-authority-2026-08-13-currentness~1VALIDATOR_RECEIPT.json`. Through the real resolver it anchors `1b77184e…` (the scalar `2254de5f…`) at the E-quiet base; rows 1868 and 1869 still pin `ad28df0d…`, so the pointer does not match yet (`pin-checks.jsonl`, stage `e-quiet-6a4c59f4e6…`). It is checked again at this commit, immediately before publication and on the follow-up; each stage is a row of `pin-checks.jsonl`. A delta at any stage means no automatic re-pin and no current-closure claim: it is named and handed to pm-closure-lead under REGISTRY-RETARGET.

## Scope
- **Refreshed:**
  - Spec Lock hashes (20 stale entries to 0; the three S1 anchors unchanged);
  - the sole live evidence bundle (`pm7-usage-recovery-plan-sharding-2026-08-29`): `evidence.json`, `shard-check-report.json` and `shard_report.json`;
  - the buildability gate report and the node readiness report;
  - one `Plans/auto_decisions.jsonl` row (`dec-2026-12-13-governance-reseal-final`).
- **Ledger:** 7 governed files changed, none outside the allowlist (`proof/tracked-before-after.json`).
- **Run 002:** `pds-20260611-002-atomize-planunits` was validated first. It passed with 0 failures, so the refresh pair did not run (`proof/run002-pair.json`).
- **Plan index:** regenerated twice with the closed edition present; both validations pass, and only `node_readiness_report.json` changed. The buildability probe found a timestamp-only difference and restored the first generation.
- **Evidence summary post-step:** the bundle's summary is rewritten from the counts this refresh recorded: 99 documents, 4,316 shards, 9,702 PlanUnits and 41,030 acceptance units (R2 recorded 4,300, 9,657 and 40,882). The `Plans/_shards/**` note and the `implementation-readiness-boundary` check already read the current certification and are unchanged. The decision row was then re-upserted (same id and timestamp, `inputs_hash` `76596f8c4f85cf7a…`) and the six reseal targets and Event Authority re-measured (`after-summary/`).
- **Unchanged:** the Spec Lock schema version, locked decisions, plan graph, sharding config, owner prose, PNC-019 receipt, closure registry, audit status index and Event Authority rows; every shard body and path.
- **Not created:** no WorkNodes, NodeSeeds, queues, manifests or product code.

## Check movement (`after/summary.json` vs `before/summary.json`)
| Check | Before | After |
|---|---:|---:|
| spec-lock | 19 | 0 |
| evidence | 2,904 | 0 |
| plan-graph | 2,904 | 0 |
| readiness | 9 | 0 |
| migration-002 | 0 | 0 |
| migration-current | 0 | 0 |
| run-gates | 5,838 | 2 |
| audit-governance | 5,838 | 2 |
| datetime-inventory | 135 | 135 |

After the post-step, `after-summary/summary.json` shows spec-lock, evidence, plan-graph, readiness, migration-002 and migration-current all at 0. Its strict check requires every one of the six to exit 0 and excuses no row. Event Authority after it: closed and valid. The 2 left in run-gates and audit-governance are the 600-second subprocess timeouts of `validate-audit-closure` and `validate-audit-status-index`, as at every earlier reseal; their direct measurements are under Residuals. The datetime inventory's 135 rows are the same multiset before and after. The buildability gate report reads `buildability_gate_passed=true` with 0 open blockers, as R2's record expected after E-RECERT-4 and this reseal.

## Residuals (outside this reseal commit)
- **Closure registry, measured directly at the base** (`validate-6a4c59f4e6.out` in the evidence folder; every 600-second wrapper times this validator out). 30 errors and 36 reopened warnings. The per-line counts match those at `228526b046`; the text differs only in current hashes.
  - **S13-PNC, 26:** line 471: 4, line 735: 10, line 1868: 6, line 1869: 6. These are the S12 PNC-019 rows and their successors. The S13-PNC re-audit follows this commit as separate commits (records, then the append, then the status index), per D35 and ruling A (pm7-build `1204163636`): 471 and 735 are superseded only if 1868 and 1869 re-audit as closed.
  - **S13-LATE-4, 4:** lines 1113, 1398, 1584 and 1938, one stale owner-evidence hash each. These are pm-closure-lead's, run after this reseal's MAIN QUIET.
  - **36 reopened warnings:** the aggregate, a distinct item.
- **Audit status index:** passes when run directly (11m31s; 36 open findings, all reopened; 2,213 registry rows). In run-gates and audit-governance it is a 600-second subprocess timeout, as is the closure validator.
- **datetime-inventory, 135:** 15 inventory and 120 scan failures, the date-time inventory owner's, outside the reseal.
- **REGISTRY-RETARGET:** the later owner retarget task stays open on the board (D35, D46).

## S13-PNC (separate commits after this one)
Per D35, three commits follow this one, each its own commit with its own date:
1. The reviewed re-audit records for registry rows 471, 735, 1868 and 1869 with their receipts (`Plans/.audits/closure-reaudit-20261104/reviews/s13pnc/` and `reaudit_records-s13pnc.jsonl`). Three independent readings take them from this commit: a Sol 6.2 high worker and a blind Neon xhigh second, both starting at R, then a fresh Sol 6.2 max final (synthesis D44, D44b, D69, D71, D79 and D110). Each reader recomputes all four rows from this commit. A row is included only when all three agree; otherwise it stays open.
2. `pm-audit-closure.py reaudit-append` of those records.
3. The regenerated audit status index.

The registry is append-only, so the prior rows keep their text and dates. A claim the readings do not support is appended as reopened.

## Review
- **Run scripts:** the driver and run scripts are R2's reviewed copies (R2 record, Review), changed only by the renames and the strict post-step check named under Status and authority.
- **Review pair (synthesis D44b):** this commit and the S13-PNC records are reviewed at 03:00Z Dec 14 by Astra 6.3 xhigh and Neon xhigh, as separate fresh agents. Each recomputes the four S13-PNC rows from this commit before it sees the ratings. Their reports go to `streams/P-reseal/final-20261214/` in the program share, and P files the review runs.

## Landing
- **Order:** under the lock, per FINAL-RUNBOOK §5:
  1. the landing check on Nas1, before the lock;
  2. `verify`;
  3. the fast-forward, or a merge if main moved (never a rebase past this commit);
  4. the shard check;
  5. the D46 pin check before publication;
  6. publish to GitHub and the NAS backup;
  7. the snapshot-current and baseline follow-up, then its D46 pin check;
  8. release the lock, and mail the reseal's MAIN QUIET to synthesis and pm-closure-lead (S13-LATE-4 starts then).
- **Landing check:** it must report only the residuals above, judged against its bound baseline.
- **Recorded commits:** `recorded-at` is this commit and `landed-as` is the follow-up commit. The landing mail fills in both.

## Owed by Jared's RESEAL-AFTER-WINDOW = B
Jared's answer B on card RESEAL-AFTER-WINDOW (signed 2026-12-02 13:06Z; relayed by pm7-build `1202131441`) asked the reseal after the following S9/S10 round to carry two things. R2's record carried neither, so this record carries both.
- **The S11 note, verbatim** (sentence 1: pm-ea-lead `1202071052`, ruled A via DG5 `1202091441`; sentence 2b: DG5 `1202123810`; sentence 3: pm-ea-lead ruling A `1202132748`):
  1. 'S11 receipt scope note (pm-ea-lead 1202071052): this receipt is produced under the pre-rule closure depth-cell check, which passes a PASS cell on any resolving Plans/ path without reading it (TOOL-ISSUES EA-CLOSURE-DEPTH-CELL-UNREAD). The post-S11 reseal round lands the names-the-family rule (branch fix/ea-depth-cell-names-family-20261202) with its replacement citations, re-runs the closing check and the PNC019 harness, and its receipt supersedes this one for that gap.'
  2. 'The rule's fix rounds also found 51 more depth citations whose evidence is not the row's own contract (50 in the S8 declared assessment, one in a sealed Wizard assessment): 33 cite a sibling family's unit and the rule refuses them; 18 cite a different contract or text outside their declared unit, which the rule as reviewed still passes. The post-S11 round re-cites all 51 and adds the enclosure check to the rule.'
  3. 'About 8,000 citations in the sealed closed-edition depth assessments verify at their file pins but point at stale line windows in the current Plans; a round after S11 re-anchors them.'

  The sentences are recorded as written on 2026-12-02. The PNC-019 receipt has since been re-certified twice: E-RECERT-4 (`3de4a0737f`) and E-RECERT-5 (`9b644d4102`). This record makes no further claim about the rounds the sentences name.
- **The audit-pointer fix** (pin the snapshot itself, not `current_run.json`):
  - **`current_run.json`:** no chain end in the registry pins its `run_id`, the value every snapshot refresh moves. Rows 1797–1800 pinned it. S13's re-audit ends row 1797's chain at line 2168, and lines 1957–1959 end the chains of rows 1798–1800. Row 1796 is the one chain end that still cites the file, and it pins only stable fields (`schema_id`, `snapshot_mode`, `status`, `conversion_performed`, `doc_count`). The closure validator reports no error on these lines at the base or at this branch's head, only the warning that the reopened findings on lines 1957–1959 and 2168 stay open (`validate-6a4c59f4e6.out`, `validate-94d4ed9d94.out`).
  - **Rows 1868 and 1869** pin the `VALIDATOR_RECEIPT.json` scalar in `reports/landing-checks/baseline.json`. All three S13-PNC readers kept that pointer. It read the same value at E-quiet, at R and after the append (D46).
  - **Owner re-target:** the stable re-target of that pointer to an owner the snapshot refresh cannot move is routed to pm-closure-lead (stream C) under board row REGISTRY-RETARGET (synthesis D35 and D46). It stays open on the board.

## Evidence
`/mnt/Cursor/archive/PuppetMaster-Evidence/reseal-final-20261214/run-base-6a4c59f4e6/` holds `before/`, `after/`, `after-summary/`, `apply/`, `backup/` and `proof/`. It includes `tracked-before-after.json` (the main run's copy is `tracked-before-after.pre-summary.json`) and `spec-lock-stale-before.json`/`spec-lock-stale-after.json` (20 to 0, the three anchors unchanged). The start counts mailed to pm7-build and synthesis are `start-counts-6a4c59f4e6.txt`. The direct closure and status-index runs at the base are `validate-6a4c59f4e6.out` and `status-index-direct-6a4c59f4e6.out`, and the D46 pin checks are `pin-checks.jsonl`.
