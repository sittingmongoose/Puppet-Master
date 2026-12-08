# Governance reseal R2 (2026-12-08): record

## Status and authority
- **Assignment:** Jared assigned the program's governance reseals to stream P (`claude-projects-refresh`). R2 is the governance reseal after S11 (`governance-reseal-20261201`: reseal commit `4fad0a00b1` on base `91263b819f`).
- **Order:** pm7-build gave P slot 15 for R2 ("Yes to the plan", pm-mail 1208004801-244a). DG5's PNC-019 receipt re-certification landed first (1208005340-d54a). The first order was R2, then the PMConcept7 demo merge, then S13 (1208050503-5132). R2 gave its slot to the demo merge when card P-R2-RECHECK3 was unanswered at the hour pm7-build set; pm7-build then fixed the order as the demo merge, R2, S13 (1208153814-f383) and held main until R2 lands (1208163124-400d).
- **Base:** frozen main `14c8593006f8f3c5909ca2c3d4d2eed5a35d7cf6`. R2 first ran on `363ffc93ef` (DG5's follow-up head). T406 then moved main to `29b05adb99`, and R2 reran from scratch there (record commit `cc9c4a8b41`, whose governed outputs passed both final review rounds). The PMConcept7 demo merge then moved main to `14c8593006` (23 first-parent commits touching only `Concepts/`), so R2 reran from scratch on that head, as the runbook requires. The `363ffc93ef` and `29b05adb99` runs are cross-checks that never land.
- **Driver:** `/mnt/Cursor/PuppetMaster-Evidence/governance-reseal-r2-20261208/reseal.py`, sha256 `927b7bfbccf89be1cfbeda2be06027289b0d0899d2658e9a9294790171343a7a` (`driver.sha256`). It is S11's driver (`reseal.py.s11`, identical sha256 to S11's) with census paths gated off unless `R2_CENSUS=1`; R2 ran with `R2_CENSUS=0`, where the driver keeps S11's allowlists and stops on any shard change.
- **Run scripts:** `r2-run-v2.sh` (sha256 `9185fe716cf8cc0da171fb0f867de385e1b44959ad871b31e068bc0d09b60333`), then the post-step `r2-post-summary-v2.sh` (sha256 `100badfc0ba5f4d94766d18fddfe0a58418dd8894850981353f3a8c06d38aca1`) with `r2-evidence-summary-v2.py` (sha256 `80714b12005c6fecc3eced5a151aa3822a31220e47dd984b32f191dd102a14e1`), all in the same folder.
- **Runbook:** `streams/P-reseal/r2-20261208/R2-RUNBOOK-v9.md` in the program share for the run; `R2-RUNBOOK-v12.md` for the landing (§D). v12 is v11 with only the base literals changed (`R2-RUNBOOK-v11-to-v12.diff`).

## The chain on main
`git merge-base --is-ancestor` holds for each of these, in this order:
1. `4fad0a00b1` (S11 reseal) and its follow-up;
2. `ba1752ee5a` (stream E's closing re-install chain, installed by P) and `8373284b8e` (its snapshot and baseline follow-up);
3. `a684ad35c4` (DG5's PNC-019 receipt re-certification at `8373284b8e`) and `363ffc93ef` (its snapshot `pds-20261208-007` and baseline follow-up);
4. `29b05adb99` (the last of T406's 17 commits, which touch only five `scripts/pm_event_datetime_*` files);
5. `14c8593006` (the last of the PMConcept7 demo merge's 23 first-parent commits, which touch only 151 files under `Concepts/`).

357 first-parent commits lie between `4fad0a00b1` and the base.

## The edition it stands on
- **Edition:** the CLOSED 18-file Event Authority currentness edition P installed at `ba1752ee5a`. `VALIDATOR_RECEIPT.json` sha256 `0b8cab95c2ecd36a338f712b60f94d9736830c8ef6f3a87f315d23aff204e1b1`.
- **Not regenerated:** R2 does not regenerate the edition.
- **Event Authority validate:** `event_authority_closed=true` and `evidence_valid=true` at entry (step 3a), after R2's Spec Lock and evidence writes (step 10a), before commit (step 11), and after the evidence-summary post-step. Proof: `proof/ea-validate-entry.json`, `proof/ea-validate-post-writes.json`, `proof/ea-validate-precommit.json`, `proof/ea-validate-post-summary.json`.

## What landed since S11's reseal
- **Stream E:** the closing re-install chain (S6 coverage rows, the final event-authority re-anchor at `ee0c3ad99a`, the hash cascades on hand-offs 1 and 2, step R token-ledger re-pins, admission-record re-pins, DL-2375 amended in place under DL-2620), ending at `ba1752ee5a`.
- **DG5:** the PNC-019 receipt re-certification `a684ad35c4`.
- **Plans landings:** the execution_path web-tool records (DL-2620, DL-2375, DL-2425, DL-2428), the LSP diagnostics gate (DL-2621) and the con-answers coverage rows.
- **Landing tools:** `pm-land.py` and `pm-landing-check.py` batch-class, staleness and snapshot rules, and the landing-checks README.
- **T406:** the datetime inventory gate fixes ending at `29b05adb99`.
- **PMConcept7 demo merge:** the Settings, Projects and Sound fix rounds and their republished pages, ending at `14c8593006`; `Concepts/` only.
- **Follow-ups:** the snapshot and baseline follow-ups after each Plans landing.

## Scope
- **Refreshed:**
  - Spec Lock hashes;
  - the sole live evidence bundle (`pm7-usage-recovery-plan-sharding-2026-08-29`) and its artifact inventory;
  - the readiness projections and the buildability gate report;
  - the plan index (regenerated with the closed edition present; only `node_readiness_report.json` changed);
  - one `Plans/auto_decisions.jsonl` row (`dec-2026-12-08-governance-reseal-r2`).
- **Evidence summary post-step:** the bundle's summary, its `Plans/_shards/**` note and the wording of its `implementation-readiness-boundary` check had been carried unchanged since the 2026-09-07 refresh (`2cd6f0f4fc`): 98 documents, 2,138 shards, 6,395 PlanUnits, 24,239 acceptance units, "PNC-019 remains blocked". The post-step rewrites them from the counts this refresh recorded: 99 documents, 4,299 shards, 9,655 PlanUnits and 40,873 acceptance units. The boundary check keeps its recorded `FAIL` result, dates it (bundle created 2026-08-29, first committed in `3e1842da40`, reworded in `2cd6f0f4fc`), and names the PNC-019 receipt as the current certification. The decision row was then re-upserted (same id and timestamp, new `inputs_hash`) and the six reseal targets and Event Authority re-measured (`after-summary/`).
- **Run 002:** `pds-20260611-002-atomize-planunits` was validated first. It passed with 0 failures, so the refresh pair did not run.
- **Unchanged:** the Spec Lock schema version, locked decisions, plan graph, sharding config, owner prose, PNC-019 receipt, closure-registry hashes, audit status index and Event Authority rows; the three S1 Spec Lock anchors; every shard body and path.
- **Not carried:** the census heading rewording `8e5d7acec4`. Its five documents are live Event Authority sources, so it lands with E's re-close 2.
- **Not created:** no WorkNodes, NodeSeeds, queues, manifests or product code.

## Check movement (`after/summary.json` vs `before/summary.json`)
| Check | Before | After |
|---|---:|---:|
| spec-lock (validator failures; 44 stale entries refreshed, `proof/spec-lock-stale-before/after.json`) | 43 | 0 |
| evidence | 4,365 | 0 |
| plan-graph | 4,365 | 0 |
| readiness | 3 | 0 |
| migration-002 | 0 | 0 |
| migration-current | 0 | 0 |
| run-gates | 8,778 | 2 |
| audit-governance | 8,778 | 2 |
| datetime-inventory | 101 | 101 |

After the post-step, `after-summary/summary.json` shows spec-lock, evidence, plan-graph, readiness, migration-002 and migration-current at 0.

## Residuals (outside R2's reseal scope)
Most of these rows are staleness of the audit closure registry and the audit status index, which stream C owns and S13 re-audits: the landing check's own classifier reads 545 of the 546 closure rows and 1 of the 2 status-index rows as stale. They are outside the seven governed paths a reseal refreshes, so R2 leaves them as the landing baseline records them (recorded at `a684ad35c4`, committed in `363ffc93ef`; T406 and the demo merge did not change it).
- **run-gates and audit-governance, 2 each:** the 600-second subprocess timeouts of `validate-audit-closure` and `validate-audit-status-index`. They time out inside the aggregate checks even with the machine to themselves: this run had no other run beside it, so the reviewed run's reading that two runs sharing the machine caused them was wrong. Their standalone reruns (`proof/rerun-audit-closure.*`, `proof/rerun-audit-status-index.*`) exit 1 with 545 closure validator errors plus 1 aggregate finding for 64 reopened rows (546), and 2 status-index findings (`stale_audit_status_index`, `stale_current_audit_status_markdown`): the baseline's 546 + 2. They equal the reviewed run's reruns at `29b05adb99` row for row once the hashes of R2's rewritten files are mapped (0 differing lines, `proof/rerun-compare.txt`). The reviewed run's reruns equal the cross-check run's row for row, except the current hash in 4 stale-evidence rows (registry lines 471 and 735) that name the buildability report and the node readiness report, which R2 rewrote. These are stream C's closure rows (S13 re-audit) and the audit status index; on the cross-check run, the Astra review matched all 548 rerun rows to the landing baseline at `29b05adb99`, 0 added and 0 missing.
- **datetime-inventory, 101:** 11 `inventory_node_changed`, 45 `stale_scan_exclusion`, 45 `unclassified_mentioning_container`, the same multiset before and after. They belong to the datetime inventory owner, outside the reseal.

## Review
Per Jared's rule: at most 3 cheap rounds, then exactly one Astra max on codex_party; on big work, Wonder Full max and a fresh Neon read confirm Astra's fixes, and Sol 6.2 max with Neon xhigh finish. Reports in `streams/P-reseal/r2-20261208/` in the program share:
- `R2-LINT-neon.md` (Neon xhigh, 2/14/5) and `R2-RECHECK-r2-neon.md` (Neon xhigh, 0/6/5), on the runbook and run scripts;
- `R2-REVIEW-astra.md` (Astra 6.2 max, 2/2/3, on the cross-check commit `8a9006a892`), fixed in runbook v8 and the post-step;
- `R2-CONFIRM-wonder.md` (Wonder Full max, PASS, 0/0/4 new) and `R2-FRESH-neon.md` (Neon xhigh, 0/2/6), fixed in runbook v9 and the v2 post-step;
- the final round on the first record commit `46031c3644`: Sol 6.2 max (`R2-FINAL-sol.md`, 1/1/3) and Neon xhigh (`R2-FINAL-neon.md`, 0/2/2). Their findings were in the landing steps and this record's residual wording; the governed outputs passed. Fixed in runbook v10 and this record;
- the second final round on the reviewed record commit `cc9c4a8b41`: Neon xhigh PASS (`R2-FINAL2-neon.md`, 0/0/3) and Sol 6.2 max FAIL (`R2-FINAL2-sol.md`, 1/2/0), all three in the landing steps (ownership not rechecked after the fetch and before publish; the follow-up scope judged by names only; a resumed recovery able to roll back a candidate already published to the NAS). Fixed in runbook v11 with `r2-follow-scope-v1.py`; v12 changes only the base literals;
- a third and last final round, Sol 6.2 max with Neon xhigh on the v10-to-v11 fixes only, is Jared's call (card P-R2-RECHECK3). The landing mail records his answer and, if he chose the round, its outcome; a failed round goes back to him and nothing lands;
- this commit is the from-scratch rerun on `14c8593006`. Its seven governed files equal `cc9c4a8b41`'s once the base, timestamps and the hashes of changed files are normalized: 0 differing lines, and the decision row's `inputs_hash` recomputes from the files (`proof/cross-check-diff.txt`, by `r2-compare-runs-v2.py`, sha256 `e4f4e47241b279b9c74b9c6259de82bdcd1193f9b37bfbe2ecc87c44e67b85ac`).

## Landing
- Under the lock, per runbook v12 §D.
- The landing check must report only the residuals above, judged against its bound baseline. The reseal clears the staleness of its own targets (Spec Lock, evidence, plan graph, readiness and both migration checks); the residual staleness rows above are outside its scope.
- Publish to GitHub and the NAS backup before releasing the lock.
- Then a snapshot-current (`pds-20261208-008-current-planunit-snapshot`, `--expected-doc-count` from `current_run.json`, `--supersedes-run-id pds-20261208-007-current-planunit-snapshot`) and baseline follow-up.
- `recorded-at` = the reseal commit; `landed-as` = the follow-up commit. Both are filled in by the landing mail.

## Evidence
`/mnt/Cursor/archive/PuppetMaster-Evidence/governance-reseal-r2-20261208/run-base-14c8593006/` holds `before/`, `after/`, `after-summary/`, `apply/` and `proof/`, including `tracked-before-after.json` (7 governed files changed; the main run's copy is `tracked-before-after.pre-summary.json`) and `spec-lock-stale-before/after.json` (44 to 0, the three anchors unchanged). The cross-check runs are `run-base-29b05adb99/` (the reviewed run, branch `plans/governance-reseal-r2-29b05adb99`, tip `cc9c4a8b41`) and `run-base-363ffc93ef/` (branch `plans/governance-reseal-r2-363ffc93ef`, tip `2bb62eca29`). This run's governed output differs from the reviewed run's only in base strings, timestamps and dependent hashes (`proof/cross-check-diff.txt`), as the reviewed run's did from `363ffc93ef`'s.
