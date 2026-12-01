# Governance reseal S11 (2026-12-01): record

## Status and authority
- **Assignment:** Jared assigned the program's governance reseals to stream P (`claude-projects-refresh`). This is S11: the one full reseal after the Event Authority seal (S8), P's closed-edition install (S9) and its re-install, and stream E's PNC-019 certification (S10).
- **Order:** fallback C (pm-ea-lead 1201005430, pm7-build 1201005650). No Plans landing window and no step R before S11. The window branches land after S11.
- **Base:** frozen main `91263b819f82d4442a56952c22e8010bcb695610`. The GO came from dg5-s10-lander 1201051321.
- **Driver:** `/mnt/Cursor/PuppetMaster-Evidence/governance-reseal-s11-20261201/reseal.py`, the S9 driver with three patches: setup accepts CLOSED; `ensure_edition` includes `closure/*`; currentness may re-close a CLOSED edition. Its sha256 is in `driver.sha256` in the same folder.
- **Runbook:** `streams/P-reseal/vibe-20261130/S11-RUNBOOK-v4.md` in the program share, adapted to fallback C.

## The chain on main
`git merge-base --is-ancestor` holds for each of these, in this order, with no other commit between them:
1. `efdd38ca7c` (helper fix: Spec_Lock.json and the pm7-usage-recovery evidence.json excluded from the EA inventory);
2. `f07021c474` (P's S9 re-install baseline);
3. `19aec94094` (S10 PNC-019 receipt);
4. `91263b819f` (S10 follow-up: snapshot pds-20261201-001 and baseline).

## The edition it stands on
- **Edition:** the CLOSED 18-file Event Authority currentness edition P re-installed at `f07021c474`.
  - Sources: 516.
  - `VALIDATOR_RECEIPT.json` sha256 `45f165a0e378b04f40dc25ca1d69ba411bf3837dd921b4c9db8976d169f97611`.
  - Record: `governance-reseal-s9r-20261130/S9R-RECORD.md` in the evidence share.
- **Not regenerated:** S11 does not regenerate the edition.
- **Event Authority validate:** `event_authority_closed=true` and `evidence_valid=true` at entry (step 3a), after S11's Spec Lock and evidence writes (step 10a), and before the commit. Proof: `proof/ea-validate-entry.json`, `proof/ea-validate-post-writes.json`, `proof/ea-validate-precommit.json`.

## What landed since the last landed reseal (R0, governance-reseal-20261114, landed 2026-11-15; the 2026-11-20 final reseal was a dry run and did not land)
- **Stream C:** closure fixes, including fix79, T273/SD1, T308, SD2 and T331-T335.
- **Stream E:** goal-five merge, admission merges, the S8 seal, the S9 installs (P), the helper fix and the S10 receipt.
- **Tools and E scripts:** Spec Lock pins for `pm-audit-closure.py`, `pm-plans-verify.py`, `pm-pnc019-certification-harness.py`, `pm_pnc019_currentness.py` and the other script entries the Spec Lock lineage lists.
- **Wizard:** spec-check rounds.
- **DL-696.**
- **Follow-ups:** the snapshot and baseline follow-ups after each landing.

Per-entry lineage is in `streams/P-reseal/vibe-20261130/SPECLOCK-LINEAGE.md` in the program share.

## Scope
- **Refreshed:**
  - Spec Lock hashes;
  - the sole live evidence bundle (`pm7-usage-recovery-plan-sharding-2026-08-29`) and its artifact inventory;
  - the readiness projections and the buildability gate report;
  - the plan index (regenerated with the closed edition present);
  - one `Plans/auto_decisions.jsonl` row.
- **Run 002:** `pds-20260611-002-atomize-planunits` was validated first. It passed with 0 failures, so the refresh pair did not run.
- **Unchanged:** the Spec Lock schema version, locked decisions, plan graph, sharding config, owner prose, PNC-019 receipt, closure-registry hashes, audit status index and Event Authority rows; the three S1 Spec Lock anchors; every shard body and path.
- **Not created:** no WorkNodes, NodeSeeds, queues, manifests or product code.

## Check movement (`after/summary.json` vs `before/summary.json`)
| Check | Before | After |
|---|---:|---:|
| spec-lock (validator failures; 31 stale entries refreshed, `proof/spec-lock-stale-before/after.json`) | 30 | 0 |
| evidence | 3,457 | 0 |
| plan-graph | 3,457 | 0 |
| readiness | 13 | 0 |
| migration-002 | 0 | 0 |
| migration-current | 0 | 0 |
| run-gates | 7,140 | 183 |
| audit-governance | 7,140 | 183 |
| datetime-inventory | 525 | 525 |

## Residuals (not governance staleness; not S11's)
- **run-gates and audit-governance, 183 each:** 182 `audit_closure_validator_error` rows plus 1 `audit_closure_reopened_rows_present` (42 reopened closure-registry rows), per `validate-audit-closure` and the baseline; no reseal rewrites them. This matches the expected ~183-185 left for DL-039's closure rows. They are stream C's closure re-audit (S12), planned on this receipt SHA. The 8 rows pm-ea-lead named are among them.
- **datetime-inventory, 525:** unchanged before and after. These are pre-existing storage and other-owner nodes, outside the reseal.

## Review
Per Jared's rule: at most 3 cheap rounds (Neon xhigh or Sol on codex_party), then exactly one Astra max on codex_party. Results: `streams/P-reseal/S11-REVIEWS.md` in the program share.

## Landing
- Under the lock.
- The landing check must report only the residuals above. The reseal itself clears every governance staleness.
- Publish to GitHub and the NAS backup before releasing the lock.
- Then a snapshot-current (`--run-id pds-20261201-002-current-planunit-snapshot --expected-doc-count` from `current_run.json`, `--supersedes-run-id pds-20261201-001-current-planunit-snapshot`) and baseline follow-up.
- `recorded-at` = the reseal commit; `landed-as` = the follow-up commit. Both are filled in by the landing mail.

## Evidence
`/mnt/Cursor/archive/PuppetMaster-Evidence/governance-reseal-s11-20261201/run-base-91263b819f/` holds `before/`, `after/`, `apply/` and `proof/`, including `tracked-before-after.json` (7 governed files changed) and `spec-lock-stale-before/after.json` (31 to 0, the three anchors unchanged).

## Review round 1 fixes (Neon xhigh, `streams/P-reseal/S11-REVIEW-r1-neon.md`)
- **F1:** the evidence check detail no longer says "UNKNOWN_OPEN ... authority false", and the plan-index detail no longer says `runtime_enabled=false`. The driver strings were corrected and the evidence-to-ledger tail rerun (`s11-r1fix.sh` in the evidence folder; the driver sha256 changed, see `driver.sha256`, previous copy `reseal.py.r1-pre`).
- **F2:** the rationale and this record now cite R0 (landed 2026-11-15) as the last landed reseal.
- **F3:** the residual split is now 182 + 1.
