# Governance reseal R2 (2026-12-08): record

## Status and authority
- **Assignment:** Jared assigned the program's governance reseals to stream P (`claude-projects-refresh`). R2 is the governance reseal after S11 (`governance-reseal-20261201`: reseal commit `4fad0a00b1` on base `91263b819f`).
- **Order:** pm7-build gave P slot 15 for R2 ("Yes to the plan", pm-mail 1208004801-244a) and later fixed the order as the PMConcept7 demo merge, R2, S13 (1208153814-f383). After the demo merge, the Rust build-speed rules landing changed two Event Authority live sources, so R2's run on `07478bebd1` stopped at its entry check (step 3a) and stream E's re-close 2 landed first. Main has been frozen for R2 since the re-close 2 follow-up, Concepts and reports included (pm7-build 1209191851-7fa3, choice A).
- **Base:** frozen main `376e4c4e178262a74171b2690a246adc277cfa78`. Earlier R2 attempts on `8373284b8e`, `363ffc93ef`, `29b05adb99`, `14c8593006` and `07478bebd1` (stopped at step 3a) never land, and the prepared base `bb99a97c6d` (an unmerged, superseded follow-up) never ran; the runbook requires a from-scratch rerun on every base change.
- **Readiness residual (decision B):** this run leaves 2 `pnc019_source_hash_stale` rows on `Plans/.implementation_readiness/pnc019_certification_receipt.json`. They are stream E's: the receipt still pins `Plans/Automated_Testing_System.md` at `c30a88ed…` and the old edition's `VALIDATOR_RECEIPT.json` at `0b8cab95…`; the live files are `5af86372…` and `f288689c…` (the re-close 2 edition). Both rows were present before the reseal and are in main's landing baseline recorded at `1e111ddebe` (fingerprints `dcb8f2e47788`, `56f35a26ef66`). pm-ea-lead (1210002201-707c) and pm7-build (1210002641-5f86) chose B: R2 lands with these 2 rows as E's residual and E re-certifies the receipt afterwards as **E-RECERT-4** (after the plans-fix batch and E-REFRESH-3, before S13; a684ad35c4 recipe; its commit touches only the receipt and `Plans/.plan_index`). The final reseal's readiness-zero post-step checks that E-RECERT-4 happened.
- **Buildability gate under B:** with the receipt stale, the refreshed `buildability_gate_report.json` reads `buildability_gate_passed=false`, status `blocked_runtime_certification_incomplete`, with 2 open blockers (`runtime_lifecycle`, `clean_room_harness`) and `hard_disabled.PNC-019`. That is the readiness validator's canonical report for an uncertified receipt. Main's report before R2 read `passed=true` but was itself flagged stale and not canonical; the Dec 8 runs read `passed` because the receipt was current then. It reads passed again after E-RECERT-4 and the final reseal's refresh. pm7-build and pm-ea-lead were told before the landing (1210004644-48e5); pm7-build: "B stands, proceed", and the report reads `blocked_runtime_certification_incomplete`, the true state, until E-RECERT-4 and the final reseal (1210004816-151e).
- **Driver:** `/mnt/Cursor/PuppetMaster-Evidence/governance-reseal-r2-20261208/reseal.py`, sha256 `927b7bfbccf89be1cfbeda2be06027289b0d0899d2658e9a9294790171343a7a` (`driver.sha256`), S11's driver with census paths gated off unless `R2_CENSUS=1`; R2 ran with `R2_CENSUS=0`.
- **Run scripts:** `r2-run-v2.sh` (sha256 `9185fe716cf8cc0da171fb0f867de385e1b44959ad871b31e068bc0d09b60333`), then the post-step `r2-post-summary-v4.sh` (sha256 `4e837465f7d8bc05acef3f960b9bc2ffeee9b8c1e954515cd681a23fcb2b1e21`) with `r2-evidence-summary-v2.py` (sha256 `80714b12005c6fecc3eced5a151aa3822a31220e47dd984b32f191dd102a14e1`), all in the same folder. v4 differs from the reviewed v2 in three ways: it reads the decision id from this run's setup header bound to the base (the driver dates the id, so this run's row is `dec-2026-12-09-governance-reseal-r2`); it measures `after-summary/` into a fresh directory; and its readiness-zero check excuses only rows that are receipt-owned `pnc019_source_hash_stale`, present before the reseal at least as often, and whose landing-check fingerprints are in main's baseline at `1e111ddebe` (decision B). Any other readiness row or nonzero exit still stops it.
- **Runbook:** `streams/P-reseal/r2-20261208/R2-RUNBOOK-v17.md` in the program share (sha256 `332fb843…`; v16 to v17 changes only the base literals and the baseline's recorded-at commit).
- **Standing rules named:** E19 (Jared, card E19 = B, 12:55 AM EST Dec 9: "allow Event Authority updates of this kind to merge past the failures that come only from comparing with the old installed version, for every such update, each only after the same three conditions pass") governed the re-close 2 install this run stands on; E20 = A (Jared, 12:44 PM EST Dec 9, via pm-ea-lead) let that install merge over exactly the 8 CHECK2-BLOCKING keys, that time only.

## The chain on main
`git merge-base --is-ancestor` holds for each of these, in this order:
1. `4fad0a00b1` (S11 reseal) and its follow-up;
2. `ba1752ee5a` (stream E's closing re-install chain) and `8373284b8e` (its follow-up);
3. `a684ad35c4` (DG5's PNC-019 receipt re-certification) and `363ffc93ef` (its follow-up);
4. `29b05adb99` (T406's datetime inventory gate fixes, `scripts/` only);
5. `14c8593006` (the PMConcept7 demo merge, `Concepts/` only);
6. `e43aab8bbf` (13 PMConcept7 demo follow-up commits: Sound fix rounds 9-11, Projects fix rounds 8-9, the `!important` cut; `Concepts/` only);
7. `83650a4d54` (the Rust workspace build-speed rules INV-028 / AI-070 / DL-2622, 10 commits) and `d7ce40eed5` (its snapshot `pds-20261209-008` and baseline follow-up);
8. `07478bebd1` (15 datetime tools fix commits, `scripts/` only);
9. `cdfb161da7` (48 PMConcept7 commits: the perf pass, Settings FO-255..FO-263 and the kit rows; `Concepts/` and the kit only);
10. `1e111ddebe` (stream E's census re-close 2, 7 commits from `86d6dc589f`, installed by P under E19 and E20 = A) and `376e4c4e17` (its snapshot `pds-20261209-009` and baseline follow-up).

95 first-parent commits lie between `14c8593006` and the base; 452 between `4fad0a00b1` and the base.

## The edition it stands on
- **Edition:** the CLOSED Event Authority currentness edition closed at `1e111ddebe` (`close/r2-1e111ddebe`, manifest sha256 `8af5f945…`) and installed by the re-close 2 landing. `VALIDATOR_RECEIPT.json` sha256 `f288689c580d44ee1106ce3406ff3f5c4e77814adf872c0c44b739a7a54a2e80`.
- **Not regenerated:** R2 does not regenerate the edition.
- **Event Authority validate:** `event_authority_closed=true` and `evidence_valid=true` at entry (step 3a), after R2's Spec Lock and evidence writes (step 10a), before commit (step 11), and after the evidence-summary post-step. Proof: `proof/ea-validate-entry.json`, `proof/ea-validate-post-writes.json`, `proof/ea-validate-precommit.json`, `proof/ea-validate-post-summary.json`.

## Scope
- **Refreshed:**
  - Spec Lock hashes (44 stale entries to 0; the three S1 anchors unchanged);
  - the sole live evidence bundle (`pm7-usage-recovery-plan-sharding-2026-08-29`) and its artifact inventory;
  - the readiness projections and the buildability gate report;
  - the plan index (regenerated with the closed edition present; only `node_readiness_report.json` changed);
  - one `Plans/auto_decisions.jsonl` row (`dec-2026-12-09-governance-reseal-r2`).
- **Evidence summary post-step:** the bundle's summary, its `Plans/_shards/**` note and the wording of its `implementation-readiness-boundary` check are rewritten from the counts this refresh recorded: 99 documents, 4,300 shards, 9,657 PlanUnits and 40,882 acceptance units. The boundary check keeps its recorded `FAIL` result, dates it, and names the PNC-019 receipt as the current certification. The decision row was then re-upserted (same id and timestamp, new `inputs_hash`) and the six reseal targets and Event Authority re-measured (`after-summary/`).
- **Run 002:** `pds-20260611-002-atomize-planunits` was validated first. It passed with 0 failures, so the refresh pair did not run.
- **Unchanged:** the Spec Lock schema version, locked decisions, plan graph, sharding config, owner prose, PNC-019 receipt, closure-registry hashes, audit status index and Event Authority rows; every shard body and path.
- **Not created:** no WorkNodes, NodeSeeds, queues, manifests or product code.

## Check movement (`after/summary.json` vs `before/summary.json`)
| Check | Before | After |
|---|---:|---:|
| spec-lock | 43 | 0 |
| evidence | 4,365 | 0 |
| plan-graph | 4,365 | 0 |
| readiness | 20 | 2 |
| migration-002 | 0 | 0 |
| migration-current | 0 | 0 |
| run-gates | 8,795 | 4 |
| audit-governance | 8,795 | 4 |
| datetime-inventory | 101 | 101 |

After the post-step, `after-summary/summary.json` shows spec-lock, evidence, plan-graph, migration-002 and migration-current at 0 and readiness at the 2 receipt-owned rows of decision B (exit 1). The v4 post-step excused exactly those 2 rows, whose fingerprints `dcb8f2e47788` and `56f35a26ef66` are in the baseline at `1e111ddebe`; Event Authority after it: closed and valid. Its first run (v3) measured into `after-summary.prev-20261210T005235Z/`, which v4 moved aside before measuring.

## Residuals (outside R2's reseal scope)
- **readiness, 2 (and the same 2 rows in run-gates and audit-governance):** the receipt-owned `pnc019_source_hash_stale` rows above. Stream E's; E-RECERT-4 clears them (decision B).
- **run-gates and audit-governance, 2 each besides those:** the 600-second subprocess timeouts of `validate-audit-closure` and `validate-audit-status-index`, as in every earlier R2 run. Their standalone reruns (`proof/rerun-audit-closure.*`, `proof/rerun-audit-status-index.*`, run with the seven governed files unchanged, `proof/rerun-governed-sha256-at-start.txt`) exit 1. Matched by the landing check's own fingerprints against the baseline at `1e111ddebe` (`proof/rerun-baseline-match.txt`): the status index gives the baseline's 2 rows; the closure validator gives the baseline's 546 errors (0 missing), the 64 reopened rows behind its 1 aggregate finding, and 8 added rows. The 8 are staleness on registry lines 1868 and 1869, stream C's S12 re-audit rows for PNC-019 (`closure-reaudit-20261104--…-pnc019-20260810` and `…-pnc019-currentness-20260810`, both reopened). They pin the buildability report's passed values at `/buildability_gate_passed`, `/open_blocker_count`, `/node_readiness` and `/buildability_pass_requirements`, and the true blocked report under decision B changes all four. They clear when the report reads passed again (E-RECERT-4 and the final reseal); pm-closure-lead, pm7-build and pm-ea-lead were told before the landing. Otherwise these are stream C's closure rows (S13 re-audit) and the audit status index, as the baseline records them.
- **datetime-inventory, 101:** the same multiset before and after; the datetime inventory owner's, outside the reseal.

## Review
Per Jared's rule: at most 3 cheap rounds, then exactly one Astra max; on big work, Wonder Full max and a fresh Neon read confirm Astra's fixes, and Sol 6.2 max with Neon xhigh finish. Reports in `streams/P-reseal/r2-20261208/` in the program share:
- the runbook and run scripts: `R2-LINT-neon.md`, `R2-RECHECK-r2-neon.md`, `R2-REVIEW-astra.md` (Astra 6.2 max), `R2-CONFIRM-wonder.md`, `R2-FRESH-neon.md`, `R2-FINAL-sol.md` + `R2-FINAL-neon.md`, `R2-FINAL2-sol.md` + `R2-FINAL2-neon.md`;
- round 3 (Jared A on card P-R2-RECHECK3): `R2-FINAL3-sol.md` FAIL 0/2/0 and `R2-FINAL3-neon.md` PASS; Jared A on card P-R2-FINAL3: recheck 4 `R2-RECHECK4-sol.md` FAIL 0/1/0, fixed in runbook v14; Jared A on card P-R2-RECHECK5: land with the v14 fix, no more review. v15 to v17 change only base literals and the snapshot and baseline names;
- this run's post-step and comparator (decision B, pm7-build's condition of one Sol 6.2 high recheck): `R2-POSTV3-RECHECK-sol.md` FAIL 0/3/0 on v3 (decision-id parse, a stale report could pass P4, the comparator replaced the id as a substring), fixed in `r2-post-summary-v4.sh` and `r2-compare-runs-v4.py`; then the one Sol 6.2 high recheck on the OpenAI API pool, `R2-POSTV4-RECHECK-sol.md` PASS (0 blocking; 2 notes that need constructed inputs and do not touch this run);
- this commit is the from-scratch rerun on `376e4c4e17`. Its seven governed files were compared with the reviewed Dec 8 run's commit `3d0372d730` (base `14c8593006`) by `r2-compare-runs-v4.py` (sha256 `db01d1d4538c0bc45189ce6ea32196999b31527d429218011643bb6e528a0c0b`; `proof/cross-check-diff.txt`). After normalizing the base, timestamps, the hashes of 1,633 files that moved between the bases, and the decision id field of the one matched row, `Plans/Spec_Lock.json` and `Plans/auto_decisions.jsonl` differ by 0 lines, and the decision row's `inputs_hash` recomputes from the files (`a8362922…`). The other 444 lines are what landed between the bases: 4,299 to 4,300 shards and 9,655 to 9,657 PlanUnits (the build-speed rules), the 11 census headings and shard paths E's re-close 2 renamed, and the buildability and node readiness projections for the stale receipt under decision B (gate blocked, 2 open blockers, the 2 `pnc019_source_hash_stale` rows, PNC-019 runtime not enabled).

## Landing
- Under the lock, per runbook v17 §D.
- The landing check must report only the residuals above, judged against its bound baseline. The reseal clears the staleness of its own targets (Spec Lock, evidence, plan graph, the buildability and node readiness projections, and both migration checks); the 2 receipt rows and the closure and status-index rows are outside its scope. All are pre-existing in the baseline except the 8 closure staleness rows on registry lines 1868 and 1869, which the true blocked report under decision B adds.
- Publish to GitHub and the NAS backup before releasing the lock.
- Then a snapshot-current (`pds-20261209-010-current-planunit-snapshot`, `--expected-doc-count` from `current_run.json`, `--supersedes-run-id pds-20261209-009-current-planunit-snapshot`) and baseline follow-up.
- `recorded-at` = the reseal commit; `landed-as` = the follow-up commit. Both are filled in by the landing mail.

## Evidence
`/mnt/Cursor/archive/PuppetMaster-Evidence/governance-reseal-r2-20261208/run-base-376e4c4e17/` holds `before/`, `after/`, `after-summary/`, `apply/` and `proof/`, including `tracked-before-after.json` (7 governed files changed; the main run's copy is `tracked-before-after.pre-summary.json`) and `spec-lock-stale-before/after.json` (44 to 0, the three anchors unchanged). The earlier runs' folders `run-base-8373284b8e/`, `stopped-census-3a-run-base-8373284b8e/`, `run-base-363ffc93ef/`, `run-base-29b05adb99/`, `run-base-14c8593006/` and `run-base-07478bebd1/` are cross-checks or stopped runs that never land. The audit reruns and their baseline match are `proof/rerun-audit-*`, `proof/rerun-governed-sha256-at-start.txt` and `proof/rerun-baseline-match.txt`.
