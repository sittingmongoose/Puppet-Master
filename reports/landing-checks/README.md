# Landing checks: the recorded baseline

`baseline.json` is the list of failures the three repository-wide checks already produce on `main`.
`scripts/pm-landing-check.py` runs those checks at landing and reports only what is not in this list
or what names a path the landing branch touched.

The three checks are `pm-plans-verify.py run-gates`, `pm-plans-verify.py audit-governance` and
`pm-plan-migration.py validate` against the run named in `Plans/.plan_migration/current_run.json`.
They take about ten minutes, and on this repository they fail on thousands of findings that name no
file any landing branch touched: stale governance hashes, and a plan-migration snapshot taken on
2026-09-06 that every canon edit since has left further behind.

## Commands

From a clone with the rebased, pushed topic, run the check under `long-job`:

    long-job start pm-check-my-topic -- python3 -B scripts/pm-land.py check fix/my-topic --on nas1
    long-job wait pm-check-my-topic --timeout 1500

Wait again on exit 124. Nas1 is the default. Use `--on 1070ti` for the slower fallback. The
controller never takes the landing lock; while a hand lander holds it, Nas1 runs only that holder’s checks and other checks use 1070ti or wait. It reads
shared inputs and writes its evidence and its own remote checkout. It checks the
named topic at its exact published tip and uses a full, freshly fetched `origin/main` SHA as the
base. On repeated SSH failures it prints the remote job and evidence directory. Reconnect to
that job or retry on the other host.
The checker removes its temporary remote worktree only after a completed check run (`exit_code`
0, 1 or 2) whose job and process tree (the systemd unit cgroup, or every descendant proven ended
under `setsid`) have exited. Failed runs (including checker exit 3) and runs with live or
unverified processes preserve the remote copy and print and save to `cleanup-receipt.json` its
host, path, job, state and the command to remove it by hand once nothing uses it.

`check` returns 0 when the checker ran and the result was recorded, including a recorded checker
exit of 2 or 3. It prints the separate checker exit and the `record.json` receipt path on the
evidence share. Nonzero means the tool could not run or record the check; exit 3 also covers a
check host that stayed busy for the whole `--host-wait-minutes`.

**One landing check per host.** Two overlapping checks need about 24 GB on Nas1's 19 GB, so the
remote job holds an exclusive `flock` on a file on the check host's own disk for its whole life:
`$XDG_STATE_HOME/pm-land/landing-check.lock` (default `~/.local/state/pm-land/`, or the directory
in `PM_LAND_HOST_LOCK_DIR` when that is set), beside `landing-check.holder.json`, which names the
lander, topic, commit and job holding it. Before starting a job, `check` probes that lock over
ssh; while it is held it prints who holds it and waits, up to `--host-wait-minutes` (30 by
default), then exits 3 with "`<host>` stayed busy for N minutes". A job that loses the race at its
own start writes `host-busy.json` into its run folder, does nothing, and `check` retries under the
same deadline, so that exit names the host, not the topic, and the evidence names what held it.
The kernel drops the lock when the job's process ends, however it ends, so a killed check frees
the host with no cleanup, and the probe of a free lock takes it for microseconds only. The lock is
per host and on the check host's disk: two landers checking Nas1 wait behind each other, and a
check on 1070ti does not wait for one on Nas1. While anyone holds the landing lock, Nas1 runs only
that holder's checks. Use `--on 1070ti` or wait until the lock is free for any other Nas1 check.

Under the hand lander's lock, immediately before fast-forward and again before pushing, use:

    python3 -B "$PM_LAND_SCRIPT" verify --receipt "$PM_LAND_RECEIPT" \
        --commit "$PM_LAND_COMMIT" --base "$PM_LAND_BASE"

`PM_LAND_SCRIPT` is the absolute path to a trusted copy of the current script. The optional
commit and base default to the receipt's full SHAs. Fetch `origin/main` in the shared checkout
first. `verify` reads the receipt, report, shared checkout and current origin refs. It checks the
check host's independent receipt witness, which attests to a clean full remote checkout and
survives its removal. If the checkout was preserved, verification inspects it again. The shared
checkout is for landing only. Verification names and refuses any tracked change or hidden index
flag anywhere in the checkout. It also checks the full ignored inventory by path and SHA-256 and
ignored collisions at newly tracked paths. The closure registry's decision inputs are read with the validator's LF-only lines; a receipt written before that correction can omit an input first discovered inside a literal U+2028 or similar separator. That receipt is outside the compatibility boundary and is refused with a diagnostic naming the LF-only binding and requiring a new check; the input is never waived. File metadata changes during the
inventory trigger one re-scan. Verification exits 0 when the receipt matches and its result may
land, and reports the original checker exit. It names and refuses a mismatch, a red shard check,
checker exit 3, and checker exit 2 without a reader's word ("A ruling on a blocked check" below). Exit 1 is
still judged by the rules below. `publish` asks the same again before it pushes.

`verify` refuses to run at all unless the landing lock is held: `held/holder.txt` must exist and
read as a holder, in every mode (`--receipt`, `--batch-start`, `--batch-close` and
`--rollback-check`), and `publish` asks the same question before it pushes `main`. A lock directory
without `held/`, or a holder that is missing, empty or unreadable, is exit 3 naming the command
that takes the lock, never a `PUBLISH_LEASE` that invites a push with no holder. Every route refuses a hold at entry
when `holder.txt` is over 90 minutes old, because step 1 lets the next lander clear and retake it.
`--batch-close` can still close a batch past the two-hour batch limit under a live hold. After entry,
`verify` checks the hold again because the witness and the publication preflight take minutes.
It reads the same three questions — `held/` exists, `holder.txt` reads, and its latest time is inside the 90
minutes — immediately before it prints `PUBLISH_LEASE`, together with the route's
landing admission; `--rollback-check` reads them again immediately before it reports the
paths safe; and `publish` reads them again immediately before **each** push target. Each check
compares the hold's identity with the one captured at entry or recorded in the lease. The identity
includes the `held/` directory's device, inode and birth time where the filesystem supplies it, read
with the host's own `stat` (a Mac's, never a GNU `--printf`), and the holder's lines. A holder that
names its owner (`agent:` and/or `branch:`) is identified by its keyed lines alone: a renewal
preserves the identity when it updates a clock field (`time:`, `utc:`, `updated:`, `renewed:`,
`timestamp:`, or `heartbeat:`), the reseal holder's `phase:` milestone, or adds a batch landing or
first-push time, and free text beside those lines never counts. A holder with no owner line has only
its text to go on, so the whole text minus recognised clock values in common UTC formats such as
ISO 8601 and `date -u` output identifies it. A released or taken-over hold is refused when its
identity changes. On filesystems without birth time, an identical holder record and a reused
directory inode can appear as the same hold. A missing, unreadable or expired hold exits 3.
Batch members
and closing follow-ups also bind their lease to the hold present at entry. They use that
hold's record to validate `batch-start:` and the `batch-landing:` rows before issuing the lease.
A refusal issues no lease or push. A failing `publish` still reads back and reports any target it already pushed. The
fast-forward and the worktree removal are still the lander's own steps; the tool enforces the hold
where it can, and the rest of step 1 below is the procedure's rule.

### Concepts-only landings

A change that touches only `Concepts/` can be checked without the three repository checks:
`python3 -B scripts/pm-land.py check <branch> --concepts-only --on <host>` requires the branch to be
a fast-forward of the fetched `origin/main` and every changed path, both sides of a cross-directory
move included, to be under `Concepts/`; it refuses on either before it waits for a host, then runs
only the shard check, `pm-plans-verify.py lint-path-refs` and the four page checks in the remote
checkout: `pm-plans-verify.py validate-pm7-build`, `validate-pm7-canon`, `validate-pm7-demo-canon` and
`validate-pm7-onboarding-rulings`, all four at the same time and as `run-gates` runs them. One rule,
`page_answer` in `pm-land.py`, reads the answer here and in the full check: it passed with
`"status": "pass"` and an empty list of failures, and is red with `"status": "fail"` and a list that
holds its failures. Every exit code and total that came with the answer has to agree. Anything else
means it could not run: no answer, a kill, no end within the time limit (ten minutes here, the full
check's `--subcheck-timeout-seconds` there), or an answer that is incomplete, has the wrong form or
contradicts itself. The receipt
carries `kind: concepts-only` and `concepts_base` (the `origin/main` it was measured against), exits
0 when all passed, 2 when one failed and 3 when one could not run, and its `report` is the
light report (`concepts-check.json`): it records no landing-check report and no row report.
`--compare-full` runs the ordinary full check on the same checkout as well: the full check's exit
is then the receipt's exit and the light result is kept in `concepts_comparison`, with both report
paths printed. The short form has no baseline to compare with, so any red page stops it.

`verify` accepts a light receipt like any other (the landing lock, the `Concepts/` range, the
receipt bytes, the witness, the ignored inventory and the published topic) and prints the receipt
argument beside `PUBLISH_LEASE`. Publication is `publish --lease <sha> --commit <sha> --receipt
<record.json>`: it re-applies the light re-checks (scope, input inventory, witness, published topic
and batch admission) immediately before the push. It finds the receipt in the lease record, so it
does the same without `--receipt`, and refuses an argument that names another receipt.

**Rollout: the mode is not a rule yet.** The text goes into `.claude/CLAUDE.md` only after five real
Concepts-only landings, each checked with `--concepts-only --compare-full`, show the full check
finding nothing the light check missed; one of the five is recorded at 2026-11-30. Until they exist
a landing uses `--compare-full` and its full check's exit, and the light check alone decides
nothing: it never runs `run-gates`, `audit-governance` or the plan-migration check, which is exactly
what the comparison measures.

The full landing check stops, with exit 2, on every new or grown finding of `validate_pm7_build`,
`validate_pm7_canon`, `validate_pm7_demo_canon` and `validate_pm7_onboarding_rulings`, whatever it is
called and also when it names no file of the branch: these four read only the checked tree and rarely
name the file that broke them. Their findings are never governance staleness. A finding the baseline already holds stops nothing. One that reached `main` after the baseline
counts as new until the baseline is recorded again. If one of the four could not run (no answer, no
JSON, killed, timed out, an answer that contradicts itself, or nothing about it in the report of
`run-gates`), the check ends with exit 3 and no baseline is recorded: check again.

Any other check that is red without naming a finding, or whose status, findings and exit code contradict each
other, gets the finding `validator_failed_without_reported_failures`, whose `path` is the script that answered
(`scripts/pm-plans-verify.py` for a check inside that program) and whose `report_says` is the start of its
answer: run that script for the whole answer, and repair it, or a file under `reads`, if your branch touched it.

The November 21, 2026 trials checked the unchanged commits listed below.

| Host | Checked commit | Landing check | Shard check |
| --- | --- | --- | --- |
| Nas1 | `2b83b7143f` | 3,053 s (51 min), exit 0 | 39 s |
| 1070ti | `b19f171724` | 8,240 s (2 h 17 min), exit 1 | 96 s |

The remote check passes `--subcheck-timeout-seconds 1800` to the aggregates. See "Subchecks
that time out" below.

The remote runner passes `--keep-check-reports <dir>` to `pm-landing-check.py` with a directory
under `/mnt/Cursor/PuppetMaster-Evidence/`. It keeps each check's full report, every row it printed, as
`<dir>/<check>.json` beside the `--json` output, so the landing can later be replayed exactly. The
`--json` report keeps only the rows it reports, and a replay from it alone cannot see the rest of a
sampled subcheck's printed rows, which is what the readiness growth counter reads. It also keeps each
export the landing ran (see "Subchecks keyed from their export" below) as
`<dir>/exports/<command>.json`: the command line, how the run ended and the report it wrote. The
directory must be outside the repository: the check refuses one inside it with exit 3, before it runs
anything.

Exit codes: 0 nothing to report, and every subcheck finished; 1 nothing it reports stops the
landing, meaning governance staleness on files the branch edited, pre-existing or
`unknown-pre-existing` failures against a current baseline (see "Only
against a current baseline" and "Pre-existing and improved failures" below), failures
that are new but name none of the branch's files, or a subcheck that did not finish (it timed out, or
a validator was killed by a signal - an OOM kill or a watchdog), so that the run was
not fully verified, the four page checks excepted both times; 2 something it reports does stop the landing, meaning a failure on the branch's
files that is neither staleness, pre-existing, nor `unknown-pre-existing`, a new or grown finding of a page check, non-stale bucket growth, a rise in a subcheck
whose failures are truncated, other than the readiness growth
counter, PM7 pages not rebuilt from a changed settings inventory, or a follow-up whose snapshot pointer does not name one run; 3 the check could not run, a page check could not run, the current plan-migration run could not be read, readiness audit input identity could not be established or matched,
or a subcheck timed out or a validator was killed while recording a
baseline. Exit 2 always comes with a report that names every row that stops the landing (`blocking_rows` in `--json`). A subcheck
other than a page check that did not finish in a landing run lifts an exit 0 to 1 and changes no other exit code. A subcheck
keyed from its export is not truncated; one whose export falls back is, and the summary says why.

**It refuses a sparse worktree**, with exit 3, in both modes. The three checks read the whole
repository, so every file outside a sparse cone reads as missing: a dry run at `ecb77f4e6c` on a
worktree without `Concepts` and `tests` produced three blocking items and 76 new failures that were
all the absent cone, in two truncated subchecks, and none of them about the branch. The tool was
right to stop, but a lander would have read those as theirs. Run it in a full checkout on the idle
machine. `--allow-sparse` is for a deliberate partial run outside the landing flow.

The recorded `commit` is the commit the baseline was taken at, and it has to be a commit of `main`:
rule 2 applies only while that commit is an ancestor of the landing's base (see "Only against a
current baseline" below). The runbook below records at the newly pushed `main` before it commits the
snapshot, so the commit it names is `main`'s. The first baseline, of 2026-09-21, named its branch's
own first commit `b29eab7b99`, because the script that records a baseline had to exist in the tree
that recorded it; the rebase at landing left that commit off `main` (it landed as `2c527ce17f`), so
against that baseline rule 2 would be off. The baseline recorded at `main` `75bcda93bc` on
2026-09-23 replaced it.

## Parallel checks and one worker budget

On compatible targets, the three checks can overlap. `--jobs N` caps the aggregate subprocess
validators at N across both aggregates. Each validator or export holds a slot in one shared scratch
directory while it runs. The standalone plan-migration check and the in-process Spec Lock check run
outside this budget. `--jobs` is capped at 8. `--jobs 1` runs the checks and validators serially.

The memory floor limits concurrency. The first slot holder can always start. Each additional slot
holder needs `MemAvailable` of at least `--memory-floor-gb` (6 GiB by default) plus the memory reserved
for each occupied slot and for itself. `scripts/pm-validator-costs.json` holds the measured peak and time of
each validator. The peak is its reservation, and the validators that take longest start first. A
validator without a measured peak reserves `--memory-headroom-gb` (2 GiB), and the next start waits
`--start-settle-seconds` (10 s by default) after it so the reading includes that process. A validator
that outgrows its reservation by more than a tenth says so on stderr. When a full disk keeps a slot from
noting its reservation, stderr says so and the others count `--memory-headroom-gb` for it. `validator_costs` in the
`--json` report holds each validator's time, processor time and peak memory in that run, the numbers
to record there. The peak leaves out the memory of the program that started the validator, and counts a program
the validator starts with at least the validator's own memory at that moment, so it is never too low. A held-back start reports to stderr once a minute. The subcheck timeout starts when the validator
runs. When `MemAvailable` is unavailable, the slot count still applies.

The checker reads `--jobs`, `landing-budget-v1` and `landing-readiness-snapshot-v1` support from the
target verifier's help. A target with snapshot support reads one private, read-only readiness
snapshot for the whole run. A target without it (a historical verifier) runs its aggregates and
exports serially against the live edition, with the end-of-run check below, and the report says
`historical target: serial with end-of-run check`. With snapshot support, missing worker options or a
host that cannot set up the shared slots also cause the aggregates to run serially. A verifier that
accepts `--jobs` receives `--jobs 1` in that case.

In a comparison against the baseline, with any `--jobs`, one run of a validator serves `run-gates`,
`audit-governance` and the exports when the repository, its command line, its environment and every file it can
read are the same. Those files are the checked tree, the readiness snapshot, whatever the command line names
outside the tree, and everything behind a link to a folder. File identity is device, inode, mode, size,
modification time and change time, and the content hash for a file that changed within two seconds of the
reading. A link that leads nowhere differs from a link to an empty folder. HEAD, the revision behind `--base`,
the index and the list of stored git objects count as inputs, borrowed object stores included, because
validators ask git for objects by id. So do git's settings as git itself lists them in the validator's
environment, personal, included and per-worktree settings among them, and the excludes and attributes files
that they name. Other branches do not
count: other worktrees move theirs all day. A commit, file or folder that arrives in the store while the check
runs therefore starts the validators again that are used after it. So does any other difference, and a run that
timed out, was killed or wrote no report. A run that cannot be written down, for instance on a full temporary
disk, still counts: stderr says `not kept`, and the next use runs again. `reused_run` in `validator_costs` marks a copy that was served by
another copy's run. The pairing rule below still judges both copies by what they report.

One link is not followed at every use, because too much is behind it: `tests/agent_packet_restrictions`, the
raw captures. The landing check compares them itself, once before the first validator starts and once after
the last export: every name, size and time. When a capture was added, removed or written in between, the
check stops with exit 3 and names it, since one run may have answered for two different sets of captures.
That says nothing about the branch. When the writer is done, run the check again; there is nothing to restore
and no baseline to record.

Every copy runs on its own in four cases. A baseline recording does, because every later landing is judged
against it, and a wrong answer must not be written down twice from one run. A historical target does, because
it reads the live readiness edition and not a snapshot. A host without file locks does, because two copies
could not wait for each other. A tree other than the checked one does, such as the fixture of a self-test,
because nobody compares the captures behind its link. `run-gates` and `audit-governance` outside the landing
check share nothing.

## Readiness audit input identity

The tracked checkout alone does not determine `implementation_readiness`. Its PNC-019 helper reads
`Plans/.audits/event-authority-2026-08-13-currentness/`, an ignored directory present in the shared
checkout. Without it the same commit reports an unavailable audit instead of the source, registry
and artifact failures that the evidence exposes. These different inputs must not be compared as
though their failure counts describe a regression or an improvement.

Both modes use one `--readiness-audit-root DIR` option, naming that currentness directory. By default
they select `/mnt/Cursor/PuppetMaster/Plans/.audits/event-authority-2026-08-13-currentness` when it is
present, otherwise the checked tree's directory. A clean worktree temporarily links its missing
ignored directory to the selected source and removes its own link on success or failure.
The aggregates, validators and exports read the selected edition from one private, read-only copy
under the run's temporary directory, including files examined by the Plan scans. Canonical sources
are read from the checked worktree. An existing local directory is never replaced: select it
explicitly with `--readiness-audit-root`, or use a clean worktree. An explicit nonexistent source is
an error; default local absence is recorded as absence and the validator still reports its failures.

The baseline's `readiness_audit_inputs` records relative file paths and each file's actual SHA-256,
or `null` when missing. It covers these five direct inputs plus every artifact named by the receipt's
`artifact_hashes`:

- `VALIDATOR_RECEIPT.json`
- `EVENT_FAMILY_DENOMINATOR_STATUS.json`
- `CURRENT_EVENT_SOURCE_INVENTORY.json`
- `adjudication/GROUP_ARTIFACT_MANIFEST.json`
- `adjudication/QUARANTINED_EVENT_DISPOSITIONS.jsonl`

For a snapshot-capable target the report and baseline use SHA-256s computed from the snapshot's own
bytes; for a historical target they use the live edition's bytes, re-verified at the end of the run. Receipt hashes
are expectations to validate. The receipt's artifact paths must belong to the currentness edition.
Canonical sources listed in the inventory and the validator script are deliberately outside this
binding: edits to those remain readiness findings. Unreferenced audit outputs are outside it too.
The source's absolute location is printed in the run report, but is not part of the baseline identity,
so moving the same evidence does not change the comparison.

Comparison refuses with exit 3 before running the checks if the binding is absent or invalid, or
the path set, file presence or bytes differ. The checker verifies the snapshot against the live
edition at capture and rehashes the snapshot after the readers finish (snapshot-capable targets). It rehashes the bound live
inputs after each aggregate and after exports. It also checks live file and directory identities
and change times for a publication or rewrite that was reverted before the final hash.
A changed edition or unreadable input stops the run before it issues a comparison or writes a
baseline. Malformed audit JSON remains a validator finding while its bytes are bound.
There is no staleness exception or pre-existing classification for an input mismatch. Restore the
recorded input edition; never re-record a baseline to make a pending landing pass.

### A certificate that lapsed, and one that comes with the landing

That edition is the event certificate: it records the checksum of every source it was made from. A
landing that edits one of those sources makes it lapse. That is staleness ("What counts as governance
staleness" below), so the landing goes on, and it leaves **an open debt**. Every full check, with or
without the edit, compares the certificate with the checked tree. While a source differs, the check
prints `OPEN DEBT: the event certificate ... has lapsed for N days`, with the first commit on `main`'s own line
that changed a source and the documents that differ, and writes the same into the report as
`lapsed_certificate`. `publish` says it too and keeps it in the lease record. The renewal is the next
work of the certificate's lane; nobody has to remember it. The short form of a Concepts-only check
reads no certificate and doesn't show the debt.

A branch can bring its renewed certificate along. Put the new edition in a folder on the share and
check the branch with `pm-land.py check --renewed-certificate DIR`:

- The checks read the edition from `DIR`. The baseline stays bound to the installed one, so the
  comparison is with the same recorded `main` as always.
- Every row in which the readiness checks say something about the certificate stops the landing, whether the
  baseline has it or not. So does every new readiness row that isn't staleness. A renewed certificate
  has to be right, not only no worse. If no readiness check gave all its rows, the check could not run (exit 3).
- The report names the folder and the checksum of every file as `renewed_certificate`. `verify` and
  `publish` refuse a folder that isn't exactly that any more.
- `publish` installs exactly those files in the shared checkout right before its first push. It keeps
  the certificate that was there in `scratch/landing-lease/certificate-before-<commit>` of the evidence
  store. If no push target took the commit, it puts that one back. If it can't read a target, it leaves the
  renewed certificate in place, because the commit may be there: run the same `publish` again.
- If `publish` died between the two steps, run it again with the same arguments. If the landing is
  given up instead, or is rolled back later, move `certificate-before-<commit>` back to its place under
  the same lock. Until then every check of another branch ends with exit 3, because the installed
  certificate isn't the one the baseline names.
- The follow-up of that landing records the baseline again with the new certificate. A batch takes no
  landing with a renewed certificate, and neither does the Concepts-only check.

Older baselines without this field cannot establish input equivalence and the new checker refuses
them. Adopt the recorder during a scheduled refresh between landings, using a full worktree on the idle machine
at the pushed `main`; the old checker accepts the additive field. The adoption order is documented
in [the readiness drift notes](readiness-drift-20261011/NOTES.md). This fix does not refresh the
repository baseline or authorize a governance reseal.

## What a key is

Each failure becomes `check | subcheck | error kind | path | fingerprint`. The fingerprint is a
digest of the failure's remaining fields after the parts that move on their own are taken out:
timestamps, hash values, the absolute path of the checkout it ran in, and the measured
`actual`/`expected` values. What is left is what makes one failure distinct from another: which
document, which span, which field. So the stale hash of one document keeps one key however often
that document is edited, and a line that shifted is still the same finding.

Failures are grouped into buckets of `check | subcheck | error | path`. A bucket up to
`max_fingerprints_per_bucket` entries lists every fingerprint, so a genuinely new failure inside it
is named. A larger bucket in `buckets` lists none and is matched by its count instead, because the three largest
plan-migration buckets hold 27,700 of the 28,128 plan-migration findings and writing them all out would make a file
that is refreshed after Plans landings megabytes long. `fingerprints: null` in a bucket means count-only.
Complete-export buckets in `export_buckets` record fingerprints for every row regardless of
`max_fingerprints_per_bucket`, so exported subchecks over 200 rows (such as audit closure) stay keyed row by row.
Every bucket also lists in `findings` what each of its failures that is not staleness says, whatever its
size, because the rule on pre-existing failures below compares with them.

## What the match can and cannot see

The two aggregate checks print at most 50 (run-gates) or 100 (audit-governance) failures per subcheck
but report the true total, so the baseline stores both. In the first recorded baseline, of
2026-09-21, that meant **only 1,007 of the 9,807 failures those two checks report were ever keyed**:
12 subchecks were truncated and 8,800 failures were never seen one by one. The worst were
`validate_evidence` and `validate_plan_graph`, which reported 1,552 each against a 50-row sample, a 97
percent blind spot. `plan-migration-validate` prints all of its failures, so those are keyed in full.
Most of that hole is now closed by keying a truncated subcheck from its export, below.

The match against the branch's paths therefore runs over the printed sample, not over every failure.
A failure that names a file the branch touched but lands above its subcheck's cap is not matched.
This is inherited, not introduced: the old rule, read the three checks and stop if a failure names
your file, had the same hole and did not record it. What is new is that the totals are written down
and compared, so a rise in a truncated subcheck is reported and stops the landing, because nothing
can say whether what was added belongs to the branch. The summary prints which subchecks are
truncated and how many failures that leaves unkeyed, and `--json` carries each check's
`failure_total`, the baseline's, and every subcheck's `reported` and `sampled`.

Excused items are counted by error kind, not just totalled, so a new failure kind arriving under a
prefix that already excuses thousands shows up by name rather than as a slightly larger number.

A truncated subcheck is compared **by its total only**. Which rows land inside a 50- or 100-row
sample can change with no failure added or removed, and a fingerprint first seen there would
otherwise read as a new failure at every landing. Its rows are still read for the branch match,
which does not depend on the baseline. Where a subcheck prints every failure, a row that was not
there before really is new, and is reported as such.

### A validator both aggregates run

`run-gates` and `audit-governance` run the same validators. `pm-plans-verify.py` re-invokes every
subcheck of either aggregate as `pm-plans-verify.py <command> --report <tmp> <arguments>`, and for
`validate_implementation_readiness` in one and `implementation_readiness` in the other it builds the
same command line. The two copies differ only in what they print: 50 rows and 100. Where the
run-gates copy prints only a sample, in this run or when the baseline was recorded, and the
audit-governance copy prints every failure, the audit-governance rows are the complete list, and the
run-gates copy is judged by them (review L-07, as the brief owner answered it). The run-gates copy's
rows are then not keyed, not matched against the branch's paths and not counted, its total is not
used for growth, and its baseline buckets are not reported gone. The audit-governance copy's rows are
judged by every rule in this file, and a rise in its total is not a truncated rise, because every row
it adds is printed and judged.

A run-gates copy is paired with its audit-governance copy only when all of these hold. Otherwise it
keeps the truncated rule, and the summary says which condition failed:

- both run the same command with the same arguments, as `scripts/pm-plans-verify.py` itself builds
  them from the subcheck's name with `_aggregate_subcheck_command_id` and
  `_aggregate_subcheck_cli_args`, read from the checked tree; `verify_spec_lock`, which run-gates
  runs in-process, calls the function its `verify-spec-lock` command runs;
- at the same version: `HEAD` and a digest of every file under `scripts/` are the same before the
  run-gates run and after the audit-governance run of the one landing check;
- neither copy timed out;
- their totals agree;
- the audit-governance copy printed every failure, in this run and when the baseline was recorded;
- every row the run-gates copy printed is among the audit-governance copy's rows.

Most validator inputs are not bound separately, since each validator reads its own set of files.
The ignored readiness audit inputs are bound as described above. For other inputs, the equal
totals and the rows found in both copies are the evidence that both saw the same inputs. The summary
prints one line for each run-gates subcheck whose failures are a sample, saying which copy was judged
and why, and `--json` carries the same as `validator_pairs`, so a replay shows which copy was judged.
The baseline still records both copies, for a landing where they do not pair.

Replayed over the retained reports of 2026-09-21 and 2026-09-24, this pairs only the readiness
validator, and only where its total was 100 or less: 33 at the storage registry repairs landing and
39 at the terminal.workgroup_moved and landing-check rules landings. The other truncated validators
do not pair, because their audit-governance copies print only 100 rows: evidence and plan-graph (876
at those landings, 1,552 on 2026-09-21), audit-closure (201), the PRD contracts (1,240), and on
2026-09-21 readiness itself (218 and 124) and plan-migration (181). A rise in them still stops the
landing, unless the subcheck is keyed from its export, below. A run-gates copy keyed from its export,
or compared with the rows the baseline recorded from one, is no sample and is not paired.

### Subchecks keyed from their export

A subcheck's printed rows are a sample, but its command writes all of them. Both aggregates re-invoke
every subcheck as `pm-plans-verify.py <command> --report <tmp> <arguments>` (`_run_subprocess_check`),
take its total as the number of rows in that report (`compact_gate_report`) and print the first 50
(`cmd_run_gates`) or 100 (`cmd_audit_governance`) of them. `run-gates` runs `verify_spec_lock`
in-process, but through `cmd_verify_spec_lock`, the function its `verify-spec-lock` command runs.
So when the landing check runs a subcheck's command line again, with the arguments
`pm-plans-verify.py` itself builds for it (`_aggregate_subcheck_command_id` and
`_aggregate_subcheck_cli_args`), the report that run writes is the complete list of what the subcheck
counted: its export (the exports brief of 2026-09-24).

**Which subchecks have one.** It was read in `scripts/pm-plans-verify.py` (originally at `bc1d99c11e`,
and updated as new commands landed), and in every validator it calls. None of the aggregate commands
drops rows before it reports them on capable targets (verifiers advertising `landing_closure_export_v1`
in `run-gates`/`audit-governance` `--help`): `cmd_validate_audit_closure` no longer truncates
`pm-audit-closure.py`'s errors at 200, so `validate-audit-closure` (`validate_audit_closure` and
`audit_closure`) now writes a complete export and is keyed from it. Historical targets without
`landing_closure_export_v1` still slice at 200 errors, keep `validate-audit-closure` in
`no_complete_export`, and fall back to the truncated total-only rule. Two commands keep 50 entries of a
list nested inside one row (`gui_asset_policy_failed.failures` and `audit_closure_reopened_rows_present.rows`).
That changes what the row says, not how many rows there are. The list is `EXPORT_COMMANDS` in the
script, and the run header prints it. A command added to the aggregates later has no export until
someone reads it, and `test_the_real_map_reads_every_aggregate_command_as_a_complete_export`
fails until then.

| Command | `run-gates` subcheck | `audit-governance` subcheck |
|---|---|---|
| `check-project-artifacts` | `check_project_artifact_requirements` | `project_artifacts` |
| `check-shards` | `check_shards` | `shards` |
| `json-syntax` | `json_syntax` | (not run) |
| `lint-banned-phrases` | `lint_banned_phrases` | (not run) |
| `lint-contractrefs` | `lint_contractrefs` | `support_refs` |
| `lint-path-refs` | `lint_path_refs` | `path_refs` |
| `validate-audit-closure` (complete export on capable targets; total-only on historical targets without `landing_closure_export_v1`) | `validate_audit_closure` | `audit_closure` |
| `validate-audit-status-index` | `validate_audit_status_index` | `audit_status_index` |
| `validate-auto-decisions` | `validate_auto_decisions` | `auto_decisions` |
| `validate-browser-event-admission` | `validate_browser_event_admission` | `browser_event_admission` |
| `validate-case-l-non-event-materialization` | `validate_case_l_non_event_materialization` | `case_l_non_event_materialization` |
| `validate-evidence` | `validate_evidence` | `evidence` |
| `validate-filesafe-security-policy` | `validate_filesafe_security_policy` | `filesafe_security_policy` |
| `validate-forge-backup-acceptance` | `validate_forge_backup_acceptance` | `forge_backup_acceptance` |
| `validate-github-project-integration` | `validate_github_project_integration` | `github_project_integration` |
| `validate-goal-runtime-event-fixtures` | `validate_goal_runtime_event_fixtures` | `goal_runtime_event_fixtures` |
| `validate-gui-asset-policy` | `validate_gui_asset_policy` | `gui_asset_policy` |
| `validate-implementation-readiness` | `validate_implementation_readiness` | `implementation_readiness` |
| `validate-new-contracts` | `validate_new_contracts` | (not run) |
| `validate-plan-graph` | `validate_plan_graph` | `plan_graph` |
| `validate-plan-migration` | `validate_plan_migration` | `plan_migration` |
| `validate-plans-to-code-handoff-schema` | `validate_plans_to_code_handoff_schema` | `plans_to_code_handoff_schema` |
| `validate-pm7-build` | `validate_pm7_build` | (not run) |
| `validate-pm7-canon` | `validate_pm7_canon` | (not run) |
| `validate-pm7-demo-canon` | `validate_pm7_demo_canon` | (not run) |
| `validate-pm7-gui-fixtures` | `validate_pm7_gui_fixtures` | `pm7_gui_fixtures` |
| `validate-pm7-onboarding-rulings` | `validate_pm7_onboarding_rulings` | (not run) |
| `validate-prd-planning-runtime-contracts` | `validate_prd_planning_runtime_contracts` | `prd_planning_runtime_contracts` |
| `validate-project-output-fixtures` | `validate_project_output_fixtures` | `project_output_fixtures` |
| `validate-runtime-artifact-schemas` | `validate_runtime_artifact_schemas` | `runtime_artifact_schemas` |
| `validate-server-command-gap` | `validate_server_command_gap` | `server_command_gap` |
| `validate-testing-session-event-admission` | `validate_testing_session_event_admission` | `testing_session_event_admission` |
| `validate-touch-closure` | `validate_touch_closure` | `touch_closure` |
| `validate-ui-command-response` | `validate_ui_command_response` | `ui_command_response` |
| `validate-usage-contract-drift` | `validate_usage_contract_drift` | `usage_contract_drift` |
| `validate-usage-gui-fixtures` | `validate_usage_gui_fixtures` | `usage_gui_fixtures` |
| `validate-web-capability-contracts` | `validate_web_capability_contracts` | `web_capability_contracts` |
| `validate-wiring-matrix` | `validate_wiring_matrix` | `wiring_matrix` |
| `validate-working-notebook-contracts` | `validate_working_notebook_contracts` | `working_notebook_contracts` |
| `verify-spec-lock` | `verify_spec_lock` | `spec_lock` |

**When a subcheck is keyed.** A subcheck that prints only a sample in a landing run is keyed from its
export when all of these hold:

- its command writes a complete export, as above;
- the baseline holds its rows in full, because it printed all of them or recorded them from an
  export;
- the export finished within `--subcheck-timeout-seconds` and could be read;
- the export's total equals the printed total, and every row the aggregate printed is among its rows.

Then every row is keyed from the export and the subcheck is not truncated. The kind rules judge every
row, as for a subcheck that prints everything: staleness is excused, a pre-existing or improved count
never blocks, and a failure that is not staleness on a file the branch touched blocks, whether or not
it falls inside the printed sample. A rise in the total stops nothing by itself, because every row it
adds is keyed and judged. One run serves both copies of a validator and its export. The summary prints a line
for each keyed subcheck, with how its rows came out, for example
`[keyed    ] run-gates/validate_plan_graph (50 of 133 printed): its export (validate-plan-graph) holds
all 133 rows, the printed total: 132 staleness, 1 pre-existing`.

**When it falls back.** Otherwise the truncated rule applies as before, and the summary says which case
and why, ending "the truncated rule applies":

- *no complete export*: a command in `no_complete_export` (such as `validate-audit-closure` on a
  historical target without `landing_closure_export_v1`), a command the list does not name, or a
  `pm-plans-verify.py` whose map of subchecks to commands cannot be read;
- *baseline sample*: the baseline printed only part of the subcheck's rows and recorded no export.
  Complete rows now against a sample then cannot be judged by the kind rules: a pre-existing failure
  outside the baseline's sample, on a file the branch touched, would read as new and block, and a rise
  elsewhere would go unjudged, so the export is not run;
- *total mismatch*: the export holds a different number of rows than the printed total, for example
  because the tree changed between the two runs: "its export (validate-plan-graph) holds 132 rows, but
  the printed total is 133";
- *rows mismatch*: the export holds the printed total, but a row the aggregate printed is not among its
  rows, so the second run did not see what the aggregate saw, for example because the tree changed between
  the two runs;
- *export timeout* or *unreadable*: the export did not finish within the bound, or its report is not
  JSON or holds no list of failures. This is not an infrastructure result: the subcheck itself
  finished, so its total and its printed rows are known, and only the keying falls back.

A page check never falls back from an export that ran. A mismatch, a timeout, a kill, a report that cannot be
read or one that contradicts itself means that the page check could not run: exit 3, and no baseline is recorded.

**How the export runs.** `python3 scripts/pm-plans-verify.py <command> --report <file> <arguments>`
from the root, in a process group of its own and marked `PM_PLANS_VERIFY_AGGREGATE_CHILD=1` as the
aggregates mark their children, so that a validator it starts stays in that group. It is killed with
the whole group at `--subcheck-timeout-seconds`. The file is in a scratch directory outside the
repository and is deleted again. Only subchecks that print a sample are exported, so a landing without
one runs nothing more. On local disk `validate-plan-graph` took 13 seconds, `validate-evidence` 12
and `validate-prd-planning-runtime-contracts` under one.

**The baseline.** `--record-baseline` keys from exports too. For every subcheck it keys, the baseline
records `exported` beside `reported` and `sampled`, and the complete rows as `export_buckets`, next to
`buckets`, which still holds the printed rows of every subcheck. A landing that keys the subcheck from
its own export, or in which it prints every failure, compares with `export_buckets`. A landing whose
export falls back compares its printed sample with the printed `buckets`, sample with sample, exactly
as before. The baseline recorded at `792d2fb8b1` has no exports. Until a refresh after a Plans landing,
any subcheck the baseline holds only as a sample keeps the truncated rule as a baseline sample; on
capable targets (`landing_closure_export_v1`), `validate-audit-closure` now writes a complete export and
a refresh records all of its rows in `export_buckets` with full fingerprints, while historical targets
without `landing_closure_export_v1` keep `validate-audit-closure` total-only. The refresh also records
the PRD contracts from their export.
Evidence and plan-graph are complete in that baseline (0 each), so a landing keys them already.

In `--json`, `exports` carries `complete_export_commands` and `no_complete_export`, and under
`subchecks` one row per sampled subcheck. Each row has its `case` (`keyed`, `no_export`,
`baseline_sample`, `total_mismatch`, `rows_mismatch`, `export_timeout` or `export_unreadable`), the `reason`, the
number of rows `exported`, and for a keyed subcheck its `classes`. `compared_with_baseline_exports`
names the subchecks compared with the baseline's export rows without being exported themselves. A
keyed subcheck's count carries `exported`, and its row in `grown_subchecks` carries
`keyed_from_export`.

The motivating case: `plans/ea-certified-anchors-20260924`, rebased on `b3169c48d9`, edits
`Goal_Runtime_System.md` and `storage-plan.md`. `validate_plan_graph` rises from 1 to 133, with 132
`artifact_hash_stale` rows for the two documents and their 130 shards in the live plan-sharding
evidence bundle, plus `main`'s one `missing_ref`. That was a truncated rise past both print caps,
so the check exited 2 on staleness the rule says never stops a landing. Keyed from its export, the
same run exits 1: the 132 rows are staleness and the `missing_ref` is pre-existing.

What this leaves open: historical targets without `landing_closure_export_v1` keep the 200-error cap and
total-only rule for audit-closure. On capable targets, the export is a second run of the same validator.
The equal total and every printed row being among its rows are the evidence that it saw what the
aggregate saw.

## What counts as governance staleness

AGENTS.md names four things as governance staleness: Spec Lock `stale_hash`, stale owner or artifact
evidence hashes, a stale readiness report, and the stale plan-migration snapshot. Editing canon
produces them until the next reseal, which Jared assigns to an agent as its own task, so they never stop a landing: on a file the
branch edited they are reported with a reseal request and the check exits 1. The script recognises
them by error kind.

| What AGENTS.md names | Error kinds |
|---|---|
| Spec Lock `stale_hash` | `stale_hash`, and every kind ending `_spec_lock_hash_stale`: the readiness validator's Spec Lock check for each family it certifies, today `event_record_`, `execution_unit_context_`, `non_executable_closure_` and `storage_value_registry_spec_lock_hash_stale` |
| stale owner or artifact evidence hashes | `artifact_hash_stale`, `stale_audit_status_index`, `event_authority_currentness_source_drift` (the Event Authority currentness inventory's stored hash of an edited source), `event_authority_currentness_validator_drift` (the currentness receipt's stored hash of `scripts/pm-event-authority-currentness.py`: a canon edit cannot cause it, an edit of that script does, and its reseal is a currentness edition that refreshes the gitignored receipt), and an `audit_closure_validator_error` whose detail ends with ` is stale (stored <64-hex>, current <64-hex>)` |
| a stale readiness report | `pnc019_source_hash_stale`, `buildability_gate_report_stale_or_not_canonical`, `buildability_passed_with_stale_source_hashes`, the `_spec_lock_hash_stale` kinds above, and the readiness growth counter below |
| the stale plan-migration snapshot | every `current_snapshot_*` kind, `stale_batch_report_sha256_after`, `complete_final_summary_live_plan_unit_count_stale`, `doc_count_mismatch`, `inventory_doc_set_mismatch`, `superseded_run_final_summary_missing` |

A bucket of one of these kinds that grew is staleness too, so it does not stop the landing either.

**Stale pins of the Event Authority certificate.** One `event_authority_closure_token_ledger_stale` row
stands for every token whose pin no longer matches its document. It prints 20 of them and lists all of them
by document in `stale_pins`. The row is staleness only when the branch edited every document listed there.
A pin on a document the branch did not edit is old when the baseline's row lists the same token under that
document. Any other one stops the landing, if the branch edited a listed document or the ledger itself
(`ledger`). A pin that is wrong rather than stale is in `broken_pins` and is never staleness. A row without
these lists, from an older validator, is not staleness either.

`event_authority_closure_frozen_pin_stale` is the same for one document as a whole: the certificate's
checksum of it is no longer the checksum of the file. It is staleness when the row's `path` is a
document directly under `Plans/` that the branch edited and that still exists. For any other path, and
for a document the branch deleted, it stops the landing. What such a landing leaves behind is under "A
certificate that lapsed, and one that comes with the landing" above.

Audit closure reports stale hashes and other findings under `audit_closure_validator_error`.
On capable targets (`landing_closure_export_v1`), `validate-audit-closure` writes a complete export and
is keyed from it; baseline recording stores all export fingerprints plus `nonstale_count` and
`nonstale_fingerprints` on closure buckets. When both sides of the subcheck are complete and the
bucket's baseline fingerprints are available, its growth is staleness if no new non-stale row was
introduced and each current non-stale row matches a distinct recorded non-stale fingerprint (falling
back to `fingerprints` on older baselines). Each recorded fingerprint proves one occurrence. A new
non-stale fingerprint, an unaccounted repeat of one, a stale-for-non-stale swap that raises
`nonstale_count`, or a count-only baseline bucket leaves the growth blocking. The bucket key and
fingerprints stay as recorded. Historical targets without `landing_closure_export_v1` and sampled
audit-closure subchecks still use total-only growth.

**A renamed line-range shard (T32).** A `missing_ref` is a stale artifact evidence hash in another form,
and counts as staleness, when all of these hold, read from the checkout: the reference comes from sealed
evidence (its `path` is under `Plans/.evidence/`); its target is a line-range shard directly under
`Plans/_shards/<document>/` (`NNN-lines-A-B.md`) that no longer exists; and that document's current
`manifest.json` still holds a shard with the same `shard_id` under another line-range name, and that shard
exists. Documents sharded by line count (JSON documents among them) rename a shard whenever an edit adds or
removes lines, so the sealed evidence names the old range until the reseal refreshes it (the Q5 landing,
2026-11-05: `002-lines-201-235.md` became `002-lines-201-237.md`). A `missing_ref` bucket that grew is
staleness only when its rows that are not renamed shards are no more than the baseline held. Every other
`missing_ref` keeps its class: a deleted unit (the manifest holds no shard with that id), a missing path that
is not a line-range shard, and a reference from a file that is not sealed evidence. Three more conditions
come from git (T53): both paths must be relative and in their normal form (`Plans/.evidence/../x` is not
evidence), the branch must not have changed the evidence file itself (it is not in
`git diff --name-only <base>..HEAD`: generated evidence changes only in a reseal, so a reference the branch
wrote into it is the branch's own; T63: that list is read with `-z` and `core.quotePath=false`, so a non-ASCII
path is compared as itself, the working tree must hold no change to the file either (`git status`: not
modified, staged, deleted or untracked), and neither the file nor a folder above it may be a symbolic link),
and the old target must have existed at the base
(`git cat-file -e <base>:<target>`: a range name that never existed is not a rename). With no base, as when
recording the baseline, the rule never applies. `renamed_shard_ref` and `RenameContext` in the script are
the rule; `tests/test_pm_landing_check.py` `RenamedShardStaleness` reproduces the Q5 case against a git base
and the negatives, P6 and P8 among them.

The working-tree check includes ignored files and rejects skip-worktree or assume-unchanged index
flags. It also compares the on-disk file's blob ID after Git applies the path's clean filters with the
blob ID at HEAD (T137). A clean CRLF checkout can keep the rename classification, and a content edit
that changes the filtered blob still loses it. The ignored-file regression (T195) checks that the
refusal names the `!!` status entry. With ignored-file reporting disabled, the HEAD-blob check
still refuses the same file because it has no blob at HEAD.

Deliberately not on the list: the shard and index kinds such as `shard_hash_stale` and
`stale_generated_index_artifact`, because a branch that edits canon regenerates those and a stale one
is the branch's to fix; `event_authority_currentness_audit_unavailable`, which says the ignored audit
inputs are absent from the tree, not that a hash is stale;
`event_authority_currentness_artifact_drift`, because the audit artifacts are gitignored and no
branch can change them, so drift there means the ignored inputs changed;
`pnc019_source_hash_path_missing` and `implementation_readiness_self_tests_failed`.

### The readiness growth counter

The readiness validator, `validate_implementation_readiness` in run-gates and
`implementation_readiness` in audit-governance, prints 50 or 100 rows of its total. Where the
gitignored Event Authority currentness audit inputs are present, as in the shared checkout, it
compares every inventoried source with its stored hash, and every edited source adds a source-drift
row; without them it reports one `event_authority_currentness_audit_unavailable` row instead. Both
shared-checkout landings of 2026-09-21 saw the total rise from 124 to 218 in each aggregate, while a
clean worktree at the same commit, without those inputs, stayed at 124; the retained reports cannot
say row by row what the other 94 were. A rise in a truncated subcheck otherwise stops the landing,
because nothing can match what was added against the branch's paths. For the readiness subcheck the
rise is instead the growth counter of the stale readiness rows, and counts as staleness, when the
rows it printed say so:

- at least one printed row is a staleness kind whose bucket is new or holds more rows than the
  baseline's, and that row names a file this branch touched, so the stale growth is visible and is
  the branch's; and
- no printed row that is not staleness is new or in a bucket that grew, so nothing else is visibly
  growing.

Otherwise it is judged like any other truncated rise and stops the landing. Stale growth that names
only files the branch did not touch, such as `main`'s own drift since the baseline, does not count.
The rows above the print cap stay unseen: a readiness failure that is not staleness and lands above
the cap during a rise the sample explains is not caught. Every truncated subcheck has that hole; here
it is accepted because the rule names the counter as staleness. The evidence and plan-graph subchecks
get no such exception, and a rise in them still stops the landing. In `--json`, each row of
`grown_subchecks` carries `stale`, true for the readiness growth counter.

## Pre-existing and improved failures

A failure that is not staleness is pre-existing when the baseline holds its bucket, the bucket's count
has not risen, and the baseline recorded a failure in it that says the same or more, as often. It never
stops a landing. It is reported as `pre-existing` when the count is the same and `improved` when it fell,
with both counts, whenever it would have been reported at all: when it names a file the branch
touched, or when its content changed so that its fingerprint is not in the baseline. One with
unchanged content that names no branch file is not reported, as before.

The count is the bucket's, `check | subcheck | error | path`. What each failure says is the `findings`
list of that bucket in `baseline.json`: every field of the row, with hashes, times, measured numbers and
positions (line numbers, offsets, indexes) taken out. So:

- **A swapped failure is new.** A branch that fixes one missing reference in a document and adds another
  keeps the count, but no recorded failure says what the new one says. It is judged as a new failure.
- **A failure that only moved is old.** Its line number is not part of what it says. Neither is the
  `closure_id` of a finding that has a `finding_key`: the registry appends a record with a new id each time
  a finding is judged again, and the finding keeps its key.
- **Each recorded failure accounts for one.** The same failure twice where it was once raises the count.
  Two that say the same, where the baseline recorded one of them and another, are one old and one new.
  Rows that say less are matched so that as many as possible have a recorded row of their own.
- **A row that says less is old.** The storage registry repairs landing of 2026-09-24 stopped on an
  `implementation_readiness_self_tests_failed` row that listed seven failing self-test checks on `main`
  and three on the branch. Those three are among the recorded seven. A row that lists one check more, or
  counts one more, is new. So is a row that lost a field: without it, nobody can say it is the same failure.
  Two fields list faults by name and may name fewer: `stale_pins`, where a document without stale pins is no
  longer listed, and the `checks` of a self-test, where a check that came out true is no fault.
- **A summary row that lists only some of what it counts** cannot settle a failure it did not list. When
  the recorded count of a list (`row_count` of `rows`, `missing_count` of `missing_sample`) is higher than
  the list is long, and the difference covers the failures that are new to that list, the row is
  `unknown-pre-existing`. The rest of one list never excuses another, and a list without its own count
  excuses nothing.

A baseline recorded before `findings` existed has only fingerprints. Against it, a failure is old when its
fingerprint is recorded, so a row that says less or moved reads as new until the baseline is recorded
again. The summary says so, and `--json` carries it as `baseline_records_findings`.

In a subcheck that prints only a sample, both counts are the rows inside the sample, since the baseline
was recorded from the printed rows too.

A bucket whose count rose is not pre-existing. Its non-stale rows on a touched file stop the landing,
and its growth is judged by the rules in "What counts as governance staleness" above. In `--json`,
`pre_existing` lists every reported pre-existing failure, and those rows and the matching `on_branch` rows carry `standing`,
`baseline_count` and `count`.

What this cannot prove: a failure that sat above its subcheck's print cap when the baseline was
recorded is not in `baseline.json`, so when it later falls inside the sample on a touched file, the
run cannot tell it from an old one. It is reported as `unknown-pre-existing`, in one line naming the
row and the baseline's reported total, and it never stops the landing, as long as the subcheck
reports no more failures than the baseline did and its unmatched rows do not exceed the baseline's
unprinted allowance (`unmatched_rows <= unprinted_rows`; when more rows are unmatched than the
baseline left unprinted, at least one must be new and the tag is declined, T287). That is T272, the audit-closure row appended after
the validator's 200 capped errors: the baseline printed 100 of 201, main had the reopened-rows row,
and a branch that cut the total to 68 printed it for the first time and blocked on it. The tradeoff
is the other direction: a real new failure in such a subcheck, on a landing whose own cuts keep the
total at or below the baseline's, is indistinguishable from an old one, and is reported as unknown
rather than excused silently. A subcheck that reports more than the baseline did still keeps the
truncated rule and stops the landing. The run-gates copy of the storage registry repairs self-test
row, mentioned above, is now judged by its audit-governance copy (see "A validator both aggregates
run"), so the brief's motivating case replays as exit 1 with 0 blocking items instead of 2 with 1.
`--json` keeps these rows in `unknown_pre_existing`, with `baseline_total`, `baseline_sampled`,
`unprinted_rows` and `unmatched_rows`.

It cannot tell two failures apart that differ only in a hash, a time, a measured number or a position.
The summary counts the pre-existing rows on a file the branch touched whose content changed, so that the
lander compares them with the baseline's. It compares with the baseline, not with `main`. A failure that `main` fixed after the baseline's commit, and that a branch
brings back on a file it edits, reads as pre-existing, so the older the baseline, the more such
regressions it excuses; that is why rule 2 applies only against a current baseline, below. A count
that fell because the subcheck stopped part-way reads as improved. The stop itself stops the landing
only if it names a file of the branch's; otherwise it is reported as new.

### Only against a current baseline

Rule 2 applies only while the baseline is current: the commit `baseline.json` names is an ancestor
of the base, the branch's rebase target (`--base`, `origin/main` at landing), and no more than seven
days older than it by committer time (`git show -s --format=%ct` of each commit). Refreshing after
each Plans landing keeps the baseline tied to canon changes; the seven-day limit still applies
between refreshes. When it is current, the summary's second line says so and gives the age; `--json`
carries the finding as `baseline_currency`: both commits, `ancestor`, `age_days`, `max_age_days`,
`rule_two_applies` and the reason.

When the baseline is not current, because its commit is more than seven days older than the base, is
not on the base's history, is unknown to the repository or is missing, rule 2 is off for that
landing. A failure in a baseline bucket whose count has not risen is then judged as it was before
rule 2: on a file the branch touched it stops the landing with exit 2, and one whose content changed
is new. The report says so in its first lines, before anything else (`--json` prints the same lines
to stderr): the baseline is stale and must be re-recorded before the next landing. Never re-record
it to make the landing at hand pass; that excuses exactly the failure it was meant to show. Rule 1,
staleness, and rule 3, timeouts, do not depend on it.

The base is what `--base` names, so the age is measured against the rebase target the lander passes;
at landing that is `origin/main` just fetched.

## Subchecks that time out

`pm-plans-verify.py` kills an aggregate subcheck that is still running at
`--subcheck-timeout-seconds` and reports one `subprocess_timeout` row in its place, or
`subcheck_timeout` for `verify_spec_lock`, the one subcheck it runs in-process. Such a subcheck has
no result. Its row is an infrastructure result: printed on its own line under "Infrastructure
results" with the subcheck, the command, how long it ran before it was killed and the limit, which
are the same number because the subcheck is killed when the limit runs out, and never counted as a
new failure, as growth of its subcheck's total, or as a blocker. The run it happened in was not
fully verified, so the timeout lifts an exit 0 to 1: exit 1 means reported, nothing stops the
landing, which is exactly that (review L-08, as the brief owner answered it). It changes no other
exit code: a 1 stays 1 and a 2 stays 2, and exit 0 is left for a complete run with nothing to
report. The four page checks are the exception: one that timed out ends the check with exit 3. The timed-out subcheck is left out of every comparison, so what the baseline recorded for it
is not reported as gone either, and the summary ends by naming the subchecks that did not finish,
with how long each ran and the limit: rerun each on its own to see what it reports. A timeout hides
everything the subcheck would have reported, including failures on the branch's own files, and the
exit code shows only that the run was not fully verified. Before pushing `main`, the lander reruns
each timed-out subcheck on its own and judges what it reports by the rules above. The summary never
calls such a run clean. In `--json` the timed-out subchecks are listed under `infrastructure` with
`elapsed_seconds` and `limit_seconds`, beside the `subcheck_timeout_seconds` the run used.

The landing check passes a default limit of 1800 seconds to the aggregates. After the November
2026 stage 1 re-audit expanded the closure registry, the previous 600-second limit killed
`validate_audit_closure` and `validate_audit_status_index` in `run-gates`. Baseline recording
completed on retry with `--subcheck-timeout-seconds 1800` (T271).
Since 2026-11-04 `pm-plans-verify.py` uses 600 seconds when `run-gates` or
`audit-governance` runs without `--subcheck-timeout-seconds`, and for the standalone commands that run
their validator as a subprocess and accept that flag (such as `validate-plan-migration`). Commands
that run in-process have no such bound, and `validate-bootstrap-ledgers` keeps its own 180-second
`--timeout-seconds` per ledger. The measured case: `lint-contractrefs` takes about 199 seconds in the shared checkout on the
network mount, and finds nothing when run on its own (0 failures at `e44b9186fb`). At the
terminal.workgroup_moved landing of 2026-09-24 the 180-second bound killed it in both aggregates, and
the two timeout rows read as new failures and lifted two subcheck totals from 0 to 1.

A baseline is never recorded from a run in which a subcheck timed out: `--record-baseline` exits 3
and writes nothing, because a baseline that says a subcheck passed, or failed once, when it never
finished would mislead every landing after it. Rerun with a larger `--subcheck-timeout-seconds`. For
the refresh after a Plans landing, complete that retry before committing the follow-up and releasing
the landing lock. The older baseline remains in place; rule 2 applies only while it is no more than seven days older than the base.

## Which paths count as the branch's

`Plans/_shards/**` and `Plans/.plan_index/**` are regenerated whole whenever any owner document
changes, so every branch that edits canon rewrites the index row of every unit in the repository.
They are kept out of the touched set: matching on them made a failure about a unit the branch never
opened stop its landing, and the second trial here matched 14 such failures on `plan_units.jsonl`.

A failure recorded against a generated index is matched on **unit identity** instead: the check
reads `owner_doc` from `Plans/.plan_index/plan_units.jsonl`, collects the units owned by the
documents the branch actually changed, and matches the failure only when the `plan_unit_id` in its
record is one of those. Everything else is matched on paths exactly as before, and a derived-file
failure that names a touched path in its own text still matches on that path.

`baseline.json` is itself one of the files `run-gates` parses, because its `json_syntax` gate reads
every `.json` and `.jsonl` file git knows about. It only has to stay valid JSON, which it is by
construction, and it is not part of any hash census.

## What a full checkout has to contain

A baseline must be recorded in a tree that has everything the checks read. The readiness audit
directory is selected and exposed automatically as described above. The tracked tree is not
enough: these inputs are gitignored and exist only in the shared checkout
`/mnt/Cursor/PuppetMaster`, and without them `json_syntax` and `pm7_gui_fixtures` fail with
missing-file errors that a real landing never sees.

    tests/fixtures/governance/
    tests/fixtures/pm7_shared/
    tests/fixtures/usage_gui/cases/
    tests/fixtures/usage_gui/presentation/
    tests/test_pm_evidence_artifact_binding_modes.py
    tests/test_pm_plan_migration.py
    tests/agent_packet_restrictions          (symlink into /mnt/Cursor/PuppetMaster-Evidence)

Six of those seven are now tracked, each file named individually in `.gitignore` by the
tests-tracking convention, **including
`tests/fixtures/governance/raw_evidence_capture_modes.schema.json`** at line 103 alongside its
manifest: without that schema `json_syntax` reports `raw_capture_manifest_schema_unavailable`, so
`run-gates` could not be clean in any fresh clone until this branch tracked it. Each directory is
opened only far enough to name its files, 29 in all, so a fixture added later stays ignored until
someone names it. The seventh, the
`tests/agent_packet_restrictions` symlink, stays ignored on purpose and has to be recreated in any
tree that records a baseline; the runbook below does that. The baseline records what it was taken
with, in `untracked_inputs`.

Both aggregate checks walk files on disk. The contract-reference linter reads every eligible
Markdown and JSON file under `Plans/`, including ignored files in `Plans/.audits/`. The usage,
web and migration checks also select JSONL, YAML and schema inputs. Discover these inputs in
both checkouts with the same Git inventory:

```sh
git ls-files --others --ignored --exclude-standard -z -- \
    Plans reports scripts Concepts tests .puppet-master/project
```

Apply the checks' file selection to that list. Keep the Plan text and reference types
(`.md`, `.json`, `.jsonl`, `.yaml`, `.yml`, `.schema`, `.py`, `.txt`, `.tsv`, and files
whose name contains `.schema.`), the readiness audit directory, and the validator tree under
`scripts/` outside Python caches. Keep fixture text and source files under the other listed
roots and assets read by the PM7 concept. For GUI assets, use the checked GUI asset policy's full
selection: every one of its `SOURCE_ROOTS` (not only `tests/`), its source extensions and its
exclusions; `pm-land.py` reads them from the checked validator. Include explicitly declared evidence and readiness
hash targets from the Spec Lock, evidence records, audit closure registry, legacy audit
inventory and readiness receipt even if their extensions differ. The raw-capture manifest supplies the exact
files to hash behind `tests/agent_packet_restrictions`.

Copy the selected files from the shared checkout and preserve their relative paths. Compare
the set of paths and each SHA-256 before checking. Repeat both comparisons before fast-forward
and before push. A file visible on only one side invalidates the receipt. A full audit-folder
copy can include tens of gigabytes of unrelated capture data.

`python3 -B scripts/pm-land.py copy-inputs` does this for a local worktree: run from it (or pass
`--worktree DIR`), it copies every selected input the worktree lacks, links the raw-evidence
symlink, keeps the ones that already hold the shared checkout's bytes, refuses without copying
anything when one differs, and then re-hashes each against the shared checkout. It checks every
destination's folders before the first write and refuses a symlinked one, creates each file
exclusively, writes the raw-evidence link as an absolute link (replacing one that dangles, such as a
verbatim copy of the shared checkout's relative link), and resolves it again afterwards.
`--worktree` must name a worktree's root. It is the same
selection `pm-land.py check` copies into its remote checkout (`copy_inputs`), so there is one list.
On 2026-11-27 it was 3,428 entries, about 1.8 GB, and took 50 seconds on the VM.

Two writers refuse with exit 2 when that list names files the tree lacks, and name each missing path
(a directory once, when every input in it is missing) and the `copy-inputs` command:

- `pm-plan-index.py generate`, for the inputs under `Plans/`. Without the audit `FINAL_REPORT.md`
  files, or without the currentness edition, the index it writes differs from the one the shared
  checkout writes: the edition's drift rows collapse into one `pnc019_source_hash_path_missing` row.
- `pm-landing-check.py --record-baseline`, for the whole list less the currentness edition, which
  `--readiness-audit-root` binds on its own. `copy-inputs` copies the edition too, so record with
  `--readiness-audit-root Plans/.audits/event-authority-2026-08-13-currentness` afterwards, as
  above.

Every other input counts as present only as a regular file reached through real folders: a link,
or a linked folder above it, counts as missing, because a validator that resolves it lands outside
the tree (on 2026-09-21 the widget audit report linked to its archived copy made the web validator
emit no output in both aggregates). `copy-inputs` replaces a linked file with a regular copy; it
removes only the link and never writes its target. A linked folder is refused; move it aside first.

The raw-evidence link counts as present only when it resolves from the tree to the evidence share,
and a capture only when `json_syntax` itself would read it: the guard calls the verifier's own
`raw_capture_link_admitted` and `admitted_raw_captures` (`scripts/pm-plans-verify.py`), so a capture
behind a nested link below the evidence link is named as missing, exactly as the verifier skips it. A sparse tree still
gets the recorder's own exit-3 sparse refusal first.

`--allow-missing-inputs` lets either go on anyway and prints a warning that names what is missing;
what it writes is not what the shared checkout writes and is never landed or committed as a
baseline. In the shared checkout itself nothing can be missing, and the guard passes at once. Where
the shared checkout is not mounted, the list is unknown and both refuse unless overridden.

Anyone who writes a checker input in the shared checkout, including readiness receipts, currentness editions and other ignored inputs the check reads, must hold the landing lock.

## Landing by hand

1. Take the landing lock before the landing fetch: run
   `python3 -c 'import os; os.mkdir("/mnt/Cursor/PuppetMaster-Evidence/scratch/landing-lock/held")'`,
   never the shell's `mkdir`, which on Ubuntu 26.04 can tell two callers at once that both made the
   directory. Success means you hold the lock; write `agent:`, `branch:` and a UTC time to
   `held/holder.txt`, because the keyed `agent:` and `branch:` lines are what identify your hold.
   If the command fails, read `holder.txt` and clear the directory only if its latest time is more than 90 minutes
   old, otherwise wait five minutes and retry. While you hold it, rewrite the time in
   `holder.txt` at least every 25 minutes, including before each long-job wait; the 90 minutes
   count from the latest time written. Rewrite it atomically: write a temp file in `held/` and
   rename it over `holder.txt` (`python3 -c` with `os.replace`), never with `>` or
   `open(..., 'w')` on `holder.txt` itself, because a truncate-then-write leaves it empty for an
   instant and `verify` and `batch-check` refuse a holder that is missing, empty or unreadable
   ("the holder is being written or is broken; wait and rerun"). On the remote-host route the
   check itself runs BEFORE you take the lock; take it for `verify`, the fast-forward, the push,
   the Plans follow-up and the worktree removal. This is the one lock procedure for every
   lander, whichever route its checks take; there is no other guard, flock or token. Inspect the
   shared HEAD, fetched primary and any interrupted landing before proceeding. Before each
   publication step, confirm `holder.txt` still names your agent and branch; if it does not,
   stop and hand off to the current holder.
   Release the lock with `rm -r` of the `held` directory only after finishing, and only your
   own holder.
2. In the topic worktree, fetch and rebase on `origin/main`, then push the rebased topic. For
   Plans edits, re-read cited passages against the current text. Regenerate `_shards` and
   `.plan_index` where required.
3. Run `pm-land.py check` for that branch before taking the lock; the controller never needs
   it. Use the **recorded checker exit**. Stop on 2 or 3; `verify` refuses both, and lets exit 2
   through only with an independent reader's word ("A ruling on a blocked check" below).
   For exit 1, compare changed pre-existing rows with the baseline and rerun any timed-out
   subchecks on their own in a full checkout at the checked SHA with the same inputs. Resolve
   what the report names using the baseline and staleness rules above. A red remote shard check
   always stops: the remote copy holds no other thread's work, so repair the shards on the branch.
4. In the shared checkout, set `PM_LAND_RECEIPT` to the receipt and `PM_LAND_COMMIT` and
   `PM_LAND_BASE` to its full `head` and `base` SHAs. Fetch and run `verify` under the lock.
   Inside a batch, pass `--batch-start <batch-start>` instead of `--base`: the batch-start is the
   receipt's base, and `verify` refuses unless holder.txt still opens that batch and lists every
   landing since it. A pushed landing missing from holder.txt refuses: repair the holder, then rerun.
   A plain `verify --base <the current main>` is refused once an open batch's batch-start is behind
   `origin/main`: only a member (`--batch-start`) or the batch's closing follow-up (`--batch-close`,
   step 9) lands inside a batch.
   The shared checkout is for landing only. Verification refuses any staged or unstaged tracked
   change, including deletions, any skip-worktree or assume-unchanged flag, and visible
   untracked checker inputs anywhere in the checkout. It names the affected paths.
   If the base or the branch moved, repeat the rebase, push and check.
5. With the lock held, fast-forward only after `verify` passes immediately beforehand.
   Run `git merge --ff-only --no-overwrite-ignore "$PM_LAND_COMMIT"`.
   Confirm that shared HEAD and its tree match the receipt. If Git refuses because an ignored
   file is in the way, stop and hand the branch over with that path; never delete or move the
   file to make room. If the fast-forward is incomplete, retain the lock and inspect HEAD,
   index and working files before any repair. Preserve any other writer's changes.
6. Run `python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json` in the
   shared checkout. A failure on the topic's paths stops publication. If all failures name other
   paths, confirm the shard exists in HEAD and its HEAD manifest references it. Report those
   paths to Jared.
7. Fetch and run `verify` again under the lock. Publish only after it passes immediately beforehand.
8. Publish the exact checked commit with `python3 -B scripts/pm-land.py publish --lease
   "$PUBLISH_LEASE" --commit "$PM_LAND_COMMIT"` (for a Concepts-only landing, add `--receipt
   "$PM_LAND_RECEIPT"`). `publish` reads the push URLs of every remote in the shared checkout
   (`git remote get-url --push --all`), pushes the commit to **each** of them with that lease,
   and reads `main` back at each one, printing one `Published <sha> to remote <names> (<url>):
   main verified` line per target; it refuses a target it cannot verify or one whose `main` is
   not the commit. A hand `git push` reaches only the first push URL and leaves the NAS behind,
   and it verifies nothing (Jared, 2026-11-26). The lease is the `PUBLISH_LEASE` the
   verification just printed (in a batch too: it is the `origin/main` the batch's previous
   landings left), never a reread of `origin/main`. The **commit** must be the shared checkout's
   current `main` — `publish` refuses a `--commit` that is not `refs/heads/main` — and the lease
   is the `origin/main` the verification pinned, which must be an ancestor of that commit so the
   push is a fast-forward; the checkout's `main` is the landed commit by then, never the lease.
   After a completed fast-forward, a publication that fails is retried with the same arguments
   under the same hold: the original `PUBLISH_LEASE`, `$PM_LAND_COMMIT` and, for a Concepts-only
   landing, the same `--receipt`. `publish` first reads the receipt that `verify` accepted, its
   reports and the readers' words again and refuses what may not land as they stand then, on every
   retry too. The hold is part of the check: `verify` records who held the
   lock when it printed the lease — the holder's own `agent:`, `branch:` and `commit:` lines and
   the `held/` directory the hold was created as — and the receipt with its SHA-256 in
   `/mnt/Cursor/PuppetMaster-Evidence/scratch/landing-lease/<lease>-<commit>.json`, beside the
   lock and never inside it, and `publish` refuses a `held/` that names anyone else, was released
   and retaken, or is a new directory, even when it is fresh. That record is not a second lock:
   nothing is admitted by it, and a `publish` whose lease has no record, or one from an older
   `pm-land.py` that names no receipt, refuses and says to run `verify` immediately before it. Never retry it with a fresh fetch and `verify`: once one target
   has accepted the commit, fetched `origin/main` is that commit, and a fresh `verify` of this
   receipt refuses because it differs from the receipt's base. Never retry it with a stronger
   push: a target that already took the commit reports up to date on the rerun, and `publish`
   prints a one-time catch-up command only for a target it proved is behind the lease. When
   `publish` reports a target that failed while others verified, it prints that some targets are
   already published and the exact command to rerun with the lease it was given: fix the failing
   target and run it. A fresh fetch and `verify` belong to a candidate the primary has not
   accepted yet (step 5), never to a retry after it has.
   For an unpublished candidate, run `rollback_unpublished` below under the lock. It confirms
   the index still matches HEAD, refuses any tracked deletion, tracked modification or hidden
   index flag anywhere in the shared checkout, and checks the reverse transition for ignored
   or untracked files, including parent-file and directory collisions. Run
   `reset --keep` only immediately after both checks pass. If either refuses, keep the lock and
   hand off the candidate,
   fetched target, HEAD, `git status --porcelain` and the refusal paths without resetting. If
   you no longer hold the lock, hand off to the current holder. Never use `--hard` in the shared checkout.
9. Complete the Plans follow-up below under the same lock. Reseals follow the assigned
   reseal record. A batch member defers this to the batch's close: its own follow-up runs once,
   at the final `main`, by whoever holds the lock then. That closing follow-up is verified with
   `verify --batch-close` (its receipt is checked against the current `origin/main`, which must be
   the batch's last `batch-landing` row), because a plain `verify` is refused while the batch is
   open. The commit must include the refreshed `reports/landing-checks/baseline.json` and may
   change only `Plans/.plan_migration/**` and that baseline; anything else is its own landing
   outside the batch. When any landing in the batch changed a `Plans/` path, the commit must also
   change `Plans/.plan_migration/current_run.json` (the close ran `snapshot-current`), or
   `verify --batch-close` refuses it.
10. Confirm every push target `publish` read back contains the exact topic tip, then check the
    original worktree and
    branch before removal. Inspect porcelain, `git ls-files -v` and
    `git ls-files --others --ignored --exclude-standard`. Hand off a switched, changed or
    uncertain worktree, including hidden tracked edits or authored ignored files. Remove the
    clean worktree from its original clone with `git worktree remove "$PM_LAND_TOPIC_WORKTREE"`.
    Then confirm the branch still names the verified tip,
    `test "$(git rev-parse --verify "refs/heads/$PM_LAND_TOPIC_BRANCH")" = "$PM_LAND_COMMIT"`,
    and delete it with `git branch -d "$PM_LAND_TOPIC_BRANCH"`. `git branch -d` also refuses a
    branch that another worktree has checked out (such as one that attached at the same tip
    after the removal) and a tip `main` doesn't contain. If either step refuses, leave the branch
    and hand it off. Never use `git branch -D` or `git update-ref -d` here.
    Confirm `holder.txt` still names you, then release the lock with `rm -r` of the `held`
    directory.

### A ruling on a blocked check

A stop has three ways out. None of them waits for a person.

1. **Repair.** The branch is changed and checked again.
2. **The program proves it.** The landing check itself sees that a row is old, that it is staleness, or that a
   renewed certificate is right, and reports it without stopping.
3. **An independent reader's word** on each row that is left.

Without one of them the change stays out, and its lane repairs it. If a check itself is wrong, it gets its own
repair with its own test, and that lands first.

**What only a repair lets land.** `verify` prints no lease for a receipt with checker exit 3 or a red
shard check, and `publish` pushes none. The same goes for a Concepts-only landing and a batch member with checker
exit 2. A reader's word is never read for these rows either:

- a page check, or a check that gave no answer;
- a row of the shard check or of the Spec Lock check;
- a row that names `Plans/Spec_Lock.json`, a file under `Plans/ledgers/p6/`, or a deferred ledger. The
  audit's own `LEDGER.jsonl` and the other ledgers are not locked, so a reader can judge a row about them;
- a changed settings inventory or a snapshot pointer nobody can read: the report names them in `blocking_rows`, but
  they are no row of a check.

**How a reader gives the word.** The review of the change is a run in `agent-report`, with the build as
the run it reviewed. The reader writes one JSON file on the share:

- `schema_id` is `pm.landing_readers_word.v1`; `commit` and `base` are the receipt's `head` and `base`;
- `receipt` is the path of `record.json`, `receipt_sha256` its checksum and `report_sha256` the one the
  receipt records;
- `rows` lists `{"key": ..., "reason": ..., "place": ...}` for each row the reader lets land: the name as
  the report's `blocking_rows` gives it, why it is right, and the file and line where that can be seen.

The filed run names that file in its `evidence`, with the label `reader's word on the blocking rows,
SHA-256 <checksum of the file>`. The lander passes the filed run: `pm-land.py verify ... --readers-word
/mnt/Cursor/agent-reports/v1/writers/<writer>/runs/<day>/<run>.json`, once for each review.

**What makes it count.** The run is a finished review (`outcome` is `done`, the verdict is `pass` or
`fail`). It is not void, and no later run of its writer corrects it. The run it reviewed is filed and
belongs to another task. The word fits its receipt and its report, and names no row that didn't block there. The
verdict on the whole change doesn't matter here: a reader who fails it for another reason has still
judged the row. That the change itself passed its review is the lead's to see to, as before.

**After a rebase.** The report says for each blocking row what it says and which files it names, with
their checksums (`blocking_evidence`). A word on a row holds for a later check as long as the name of the
row, what it says and every one of those files are the same as in the report the reader read. A row that names no file is
covered for the same commit and base only.

`verify` stores the filed runs in the lease record. `publish` reads them again, prints each row with its
reason and place, and writes them with the checksums into the lease record before its first push. So
what let a blocked change through can be read later. Each use of way 2 with a certificate and of way 3 also
gets a line in the lead's report.

### Locked fast-forward, publish and rollback commands

Set `PM_LAND_SCRIPT` to the absolute trusted script path and `PM_LAND_VERIFY_LOG` to a scratch
path: `verify_checked` writes the `verify` output there on both routes, and `publish_checked` reads
the `PUBLISH_LEASE` back from it. Hold the landing lock (step 1) and run these functions from the
shared checkout. Renew `holder.txt` atomically (a temp file renamed over it) before each long
wait, and confirm it still names you before each publication; if it does not, stop and hand off.
Apply the report and shard judgments in the numbered steps.

```sh
verify_checked() {
    git fetch origin || return
    if test -n "${PM_LAND_BATCH_CLOSE:-}"; then
        python3 -B "$PM_LAND_SCRIPT" verify --receipt "$PM_LAND_RECEIPT" \
            --commit "$PM_LAND_COMMIT" --batch-close \
            > "$PM_LAND_VERIFY_LOG" || return
    elif test -n "${PM_LAND_BATCH_START:-}"; then
        python3 -B "$PM_LAND_SCRIPT" verify --receipt "$PM_LAND_RECEIPT" \
            --commit "$PM_LAND_COMMIT" --batch-start "$PM_LAND_BATCH_START" \
            > "$PM_LAND_VERIFY_LOG" || return
    else
        python3 -B "$PM_LAND_SCRIPT" verify --receipt "$PM_LAND_RECEIPT" \
            --commit "$PM_LAND_COMMIT" --base "$PM_LAND_BASE" \
            > "$PM_LAND_VERIFY_LOG" || return
    fi
    cat "$PM_LAND_VERIFY_LOG"
    PM_LAND_PUBLISH_LEASE=$(sed -n 's/^PUBLISH_LEASE=//p' "$PM_LAND_VERIFY_LOG")
    test -n "$PM_LAND_PUBLISH_LEASE"
}

fast_forward_checked() {
    verify_checked || return
    git merge --ff-only --no-overwrite-ignore "$PM_LAND_COMMIT"
}

publish_checked() {
    test "$(git rev-parse HEAD)" = "$PM_LAND_COMMIT" || return
    # The lease this publishes on is the one the verification immediately before this push prints: the
    # fast-forward and the shard check come between step 4's verify and here, and a lease taken before them
    # describes a tree nothing has read since (review SOL62HIGH r2, B4). Never reuse one: verify again.
    verify_checked || return
    lease=$PM_LAND_PUBLISH_LEASE
    test -n "$lease" || return
    if test -n "${PM_LAND_CONCEPTS_ONLY:-}"; then
        python3 -B "$PM_LAND_SCRIPT" publish --lease "$lease" \
            --commit "$PM_LAND_COMMIT" --receipt "$PM_LAND_RECEIPT"
    else
        python3 -B "$PM_LAND_SCRIPT" publish --lease "$lease" --commit "$PM_LAND_COMMIT"
    fi
}

rollback_unpublished() {
    git fetch origin || return
    PM_LAND_ROLLBACK_BASE=$(git rev-parse --verify 'origin/main^{commit}') || return
    git diff --cached --quiet --no-ext-diff --ignore-submodules=none --ita-visible-in-index HEAD -- || return
    python3 -B "$PM_LAND_SCRIPT" verify --rollback-check \
        --from "$PM_LAND_COMMIT" --to "$PM_LAND_ROLLBACK_BASE" || return
    git reset --keep "$PM_LAND_ROLLBACK_BASE"
}
```

Inside a batch, set `PM_LAND_BATCH_START` to the batch-start and leave `PM_LAND_BASE` unset: `verify_checked` then
passes `--batch-start`. For the batch's closing follow-up, set `PM_LAND_BATCH_CLOSE=1` instead (and leave both
`PM_LAND_BATCH_START` and `PM_LAND_BASE` unset): `verify_checked` then passes `--batch-close`, which requires the
batch to still be open, `origin/main` to be its last `batch-landing` row, and this commit to change only the
snapshot and the baseline. In every route, `verify` reads `origin/main` once and prints `PUBLISH_LEASE=<that tip>`;
`publish_checked` verifies again immediately before it pushes, as step 7 says, and hands the `PUBLISH_LEASE` that
verification printed to `pm-land.py publish`, which leases every push target on it, never on a reread of
`origin/main`, and refuses when the ref or the candidate moved after verification. The lease also binds to the hold
that started verification. `publish` compares its identity before pushing each target. A retry after a partial publication is
the command `publish` printed — the original lease, `$PM_LAND_COMMIT` and, for a Concepts-only landing, the same
`--receipt` — because a fresh `verify` refuses once a target has taken the commit; `publish_checked` is not the
retry. For a Concepts-only landing, set `PM_LAND_CONCEPTS_ONLY=1`: `publish_checked` then passes `--receipt`, which
re-runs the light check's own re-checks (`verify_concepts_publication`) immediately before the push.

Run `fast_forward_checked` after judging the remote result. After the shared shard
check, run `publish_checked`. If it fails, follow step 8 immediately. It publishes every push
target the shared checkout's remotes name, so a push mirror is one more push URL, not a separate
push after the primary accepts the commit.

## Refreshing it after a Plans landing

After a landing that changes any `Plans/` path passes its landing check and pushes `main`, the
landing agent keeps the same landing lock and refreshes the migration snapshot and baseline as one
separate follow-up commit. A landing with no `Plans/` paths refreshes neither artifact. Never
refresh the baseline to make a landing pass: that excuses exactly the failure it was meant to show.

Working directory: `~/pm-worktrees/snapshot-$(date -u +%Y%m%d)`, a full worktree on the VM's local
disk at the newly pushed `main`, never the shared checkout. The snapshot writes a new tracked run
directory and removes snapshot runs older than the one it replaces, which is why it cannot run where
branches land. The replaced run stays because the new run declares it and validation reads its
summary. `git add Plans/.plan_migration` below stages both changes. Git history keeps the removed bytes.

    cd ~/pm-worktrees/snapshot-$(date -u +%Y%m%d)
    git fetch origin
    git checkout -B plans/snapshot-$(date -u +%Y%m%d) origin/main
    git sparse-checkout disable
    python3 -B scripts/pm-land.py copy-inputs
    python3 scripts/pm-plan-migration.py snapshot-current \
        --run-id pds-$(date -u +%Y%m%d)-001-current-planunit-snapshot \
        --expected-doc-count "$(ls Plans/*.md | wc -l)" \
        --supersedes-run-id "$(python3 -c "import json;print(json.load(open('Plans/.plan_migration/current_run.json'))['run_id'])")"
    python3 scripts/pm-landing-check.py --record-baseline \
        --readiness-audit-root Plans/.audits/event-authority-2026-08-13-currentness
    git add Plans/.plan_migration reports/landing-checks/baseline.json
    git commit -m "plans: refresh the plan-migration snapshot and the landing-check baseline"
    git push -u origin HEAD

Land that separate commit through the ordinary fast-forward, shard-check, landing-check, main-push
and worktree-removal procedure while holding the same landing lock; release it afterward.

Six things that make the difference between a good baseline and a misleading one:

- `git sparse-checkout disable`, because a sparse tree is missing inputs the checks read and records
  failures no landing ever sees.
- `copy-inputs`, for the ignored inputs, among them the raw-evidence symlink, because `json_syntax`
  reads 16 raw captures underneath it. It is the one check input under `tests/` that stays
  untracked: it points at raw evidence, which is never committed here. The shared checkout's link
  is relative, so a verbatim copy dangles in a tree at another depth and hides all 16;
  `copy-inputs` writes an absolute link and replaces a dangling one, and `--record-baseline`
  refuses until the link resolves to the evidence share and every capture is a file behind it.
- The readiness audit source: both modes select it mechanically and the baseline binds its actual
  ignored inputs. Use `--readiness-audit-root DIR` for another evidence location; no manual audit copy
  is needed. A later comparison must use the same input bytes.
- `--record-baseline` after the snapshot, not before, so the baseline describes the snapshot the
  later landings will be checked against; and before the commit, so the commit it names is
  `origin/main` itself, which rule 2 needs on the history of every later base.
- Both files in one commit, so the baseline and the run it describes never disagree.
- Run 002 in the new run's `supersedes_run_ids`. `snapshot-current` adds
  `pds-20260611-002-atomize-planunits` by itself whenever that run is present and complete, so the
  recipe passes only the previous current run. The aggregate checks validate run 002
  (`DEFAULT_PLAN_MIGRATION_RUN`), whose frozen inventory holds the 72 documents of 2026-07-03. Its
  validator turns `doc_count_mismatch` and `inventory_doc_set_mismatch` into historical-scope warnings
  only while a complete in-repo run declares that it supersedes run 002 and the snapshot
  `current_run.json` names passes full live validation. Run 003 made that declaration on 2026-08-28
  and left the repository with runs 004-016 on 2026-09-10, which stranded run 002. Every snapshot
  inventories every live document, so it can truthfully repeat the declaration. When older snapshots
  move out, move them oldest first, and never move out a run that a remaining snapshot names in its
  own `supersedes_run_ids`: the snapshot `current_run.json` names must keep its direct predecessor's
  summary (`superseded_run_final_summary_missing` otherwise), and a gap leaves an older snapshot that
  declares run 002 as a dead end, which fails as `historical_successor_lineage_divergent`. The
  declaration makes run 002's validation fully validate the current snapshot as well, about 150 to
  180 seconds on local disk instead of about 32.

Takes about ten minutes, plus the exports of the subchecks that print only a sample (see "Subchecks
keyed from their export"), which the baseline records so that later landings can key those
subchecks. The run also ends at a new `current_run.json`, so the next landing check validates the new
snapshot rather than the one it replaced.

If `--record-baseline` refuses with exit 3 because a subcheck timed out, rerun it with a larger
`--subcheck-timeout-seconds` before committing the
follow-up and releasing the landing lock.

### Recording a baseline between landings

A baseline is also re-recorded with no landing of its own, when the recorder or the readiness
edition it binds was adopted, and the old checker accepts the additive `readiness_audit_inputs`
field until a landing uses the new one (see "Readiness audit input identity"). Such a refresh is
never a way to make a pending landing pass, and never during an open batch: the refreshed
baseline's commit is not an ancestor of the batch-start. Whoever records it takes the landing lock
for the recording and the commit, works in a full worktree at the pushed `main` (never the shared
checkout) with `copy-inputs` run and sparse checkout disabled, and records at that `main`, so the
commit the baseline names is one every later base descends from. `--record-baseline` rewrites
`checks` and `buckets` wholesale and has no adoption-only mode, so compare the new
`readiness_audit_inputs` and the readiness and closure rows it prints with the previous baseline
before committing: a difference beyond the adopted edition's own files and rows is a validation
result to explain, not a refresh to bless. The commit message names the edition adopted, the
holder, and what moved in `readiness_audit_inputs`, because that commit is the only bound the
rewrite has.

## A batch of landings shares one follow-up

The rule is "Land in batches" in `AGENTS.md` and `.claude/CLAUDE.md`: one continuous hold of the landing
lock, up to four landings, two hours from the first push, one follow-up at the final `main`.
`holder.txt` is its record. `python3 -B "$PM_LAND_SCRIPT" batch-status` prints what it holds, writing
nothing: the open batch's `batch-start`, its `batch-landing: <branch> <main SHA it pushed> <the
record.json its check printed>` rows with each receipt path (a row that is not that shape is named,
never dropped, and a row whose receipt cannot be read says so), and one `[ok]` or `[stop]` line for
each of the rule's four limits — four landings; two hours from `batch-first-push:` (the first row's
commit time stands in for a missing `batch-first-push:`, so a branch committed long before it was
pushed reads as past the two hours at once; two `batch-first-push:` lines are a stop, never the
first taken silently); a holder whose latest time is under 90 minutes old; and
a baseline less than two hours short of rule 2's seven days when measured from `batch-start`
("within 2 h of its seven-day edge"), or past them ("past its seven-day edge"). It also says whether
main is past the last row, whether any member touched `Plans/` (so a follow-up is owed), and whether
a dead holder's batch landed something, which means it is closed, not cleared. `batch-check` and
`verify --batch-start` refuse a landing the same rows stop, with the same sentence, so what status
shows as a `[stop]` never lands inside the batch. Both check the chain from the batch-start to
current `main` before they number or judge a member: a landing on `main` that the holder does not
list refuses with "repair the holder, then rerun". It takes no lock, fetches nothing and writes
nothing.

Nothing else lands while a batch is open: once its `batch-start` is behind `origin/main`, a plain
`verify --base <the current main>` is refused, so a member is verified with `--batch-start` and the
batch's closing follow-up with `--batch-close`. `--batch-close` requires `holder.txt` to still open
the batch, `origin/main` to be its last `batch-landing` row, and the follow-up commit to include the
refreshed `reports/landing-checks/baseline.json` and change nothing else but
`Plans/.plan_migration/**` and that baseline. When `git diff --name-only <batch-start>..<origin/main>`
names any `Plans/` path, the follow-up must also change `Plans/.plan_migration/current_run.json`:
"a batch that changed Plans/ closes with snapshot-current", and a baseline-only close of such a batch
is refused. A batch that changed no `Plans/` path needs no follow-up, and a baseline-only close of it
is still accepted. It prints `PUBLISH_LEASE` like any other verification, so the follow-up is pushed
on the same leased value.

### The strict batch rule

A batch compares reports only when a later landing's check can be read the same way as the one before
it. That needs the landing check's comparison lines: gone bucket ids, every subcheck's total,
per-bucket counts, and `--row-report`. Without them there is no batch: `pm-land.py batch-check` says to
land alone, or to close an open batch, on a landing check that does not print them, and a hand lander
on such a check lands alone too. `pm-land.py check --base <batch-start>` asks the remote check for the
row report, and the receipt records its path and SHA-256. A batch compares the JSON report `check`
writes, never the text report: text names a row by its clipped display fields and JSON by its key, and
the two are not one identity.

`python3 -B "$PM_LAND_SCRIPT" batch-check --receipt <the record.json the check printed>` prints the
comparison lines it read and then the verdict. The receipt names this member's commit, the batch-start
it was measured against, its report, its row report and the landing check's own exit, so none of them
is read from another checkout's `HEAD`; run it in this member's worktree, or pass `--repo <checkout>`.
The previous member comes from the holder's last `batch-landing` row: its receipt, and the report and
row report it binds, are re-hashed against the digests the receipt records, so a swapped, edited or
wrong-member file is a difference, never a comparison. Its exit codes are its own, not the landing
check's: 0 means judged, no difference, the landing may stay; 1 means a difference or a judgement owed
first (it says which); 3 means it was refused (an unreadable receipt or report, a receipt base that is
not the open batch's full `batch-start`, a row the holder cannot read, a landing missing from the
holder, or no open batch at all). `--check-source` overrides the landing check read at the receipt's
commit in `--repo`.

**The first landing of a batch is judged exactly as a single landing is today.** There is no earlier
report to compare with, and its own report and row report must still print what the next member reads.

**Every later landing may stay only when its report is the previous member's.** The two JSON reports
must agree in all of these:

1. every subcheck total;
2. every bucket count (a bucket a report holds gone counts as zero);
3. every row key, wherever both row reports print every row of their subcheck, with multiplicity;
4. every subcheck's known or sampled status: a subcheck printed in full in one report and only
   sampled in the other is a difference, and so is a subcheck one report does not have at all.

The full evidence for each allowed difference is in the corresponding bound row report, and
`batch-check` and `verify --batch-start` print each with the rule that excuses it (`own-file
staleness`, `lapsed-certificate`, `reopened closure-row`, `snapshot-lag`; what they print is under
"What the judgment prints" below). One is governance
staleness in buckets that name a file this member's own branch touched (the `own-file staleness`
rule): the rows added, changed or gone between the two reports must all be stale rows (`stale`
with `kind_stale`, the landing check's classification by error kind, or `grown_stale`, its
whole-bucket classification) whose `names` are all paths in this member's own range. A row stale
only by its detail text is not enough, and a row naming another member's file is not this member's
to excuse.

Rows of `event_authority_closure_token_ledger_stale` and `event_authority_closure_frozen_pin_stale` may
differ between batch members when the landing check called them staleness (`stale` in the row report):
each member may edit other documents of the same certificate (the `lapsed-certificate` rule). One such row that is
not stale is a difference. There is no separate bucket-count allowance: every complete bucket, these two
included, must equal the predecessor's count moved by exactly the rows added to and gone from that
bucket, and every subcheck total by exactly the rows added and gone, so two of these buckets that trade
counts with the same row keys are a difference.

`batch-check` and `verify --batch-start` read the receipt of every `batch-landing` row in the batch, not
only the predecessor's. An older row's receipt that cannot be read, or that names another commit than its
row, is a difference and the landing is judged alone. They read every receipt before either judgment runs,
also when this member or a row is a Concepts-only landing.

`pm-land.py check` also binds every complete keyed subcheck export (`subchecks/exports/*.json`) by
path and SHA-256 in `record.json`, and `batch-check` and `verify --batch-start` read exports only
through those bound digests; a receipt without bound exports gets no export-based excuse. Each
bound export is read through its receipt's own folder: its recorded path must be
`<receipt folder>/subchecks/exports/<name>.json`, none of `subchecks`, `exports` and the file may be a
symlink (each is opened without following one), and the resolved file must sit under the resolved
receipt folder; anything else refuses with exit 3, for this member and for the predecessor alike. The
bytes hashed are the bytes parsed. A single-landing `verify --base` and `verify --batch-close` read
no exports: an export that is missing or changed gives exactly the verdict it gave before exports
were bound. Using those
bound exports and git objects at the bound commits, a later member may stay with two further classes
of its own staleness, printed as excused with their rule.

An `audit_closure_reopened_rows_present` difference (the `reopened closure-row` rule) may be excused
only for a changed row key of the closure validator (`audit-governance/audit_closure` or
`run-gates/validate_audit_closure`) that is exactly the normalized key of the one
`audit_closure_reopened_rows_present` aggregate in that side's bound `validate-audit-closure`
export: this member's export for an added key, the predecessor's for a gone one. Two exports without
a reopened aggregate excuse nothing. Before anything is compared, each side's aggregate must be the
registry's: exactly one such aggregate, with `path` `Plans/.audits/_semantic_closure_registry.jsonl`,
no fields but `error`, `path`, `rows` and `row_count`, a `row_count` (when present) equal to the rows
listed, at least one row, no `(closure_id, finding_key)` twice, and every row, kept, gone or new, at
the `line` where the registry committed at that side's commit (the member commit for this member's
export, the predecessor's commit for the predecessor's) holds the one row with that identity. An
aggregate that fails any of these excuses nothing and its reason is printed as a difference. The
reopened rows compared are the rows of those two aggregates: a row the predecessor's aggregate lists
that this member's does not is a difference, and the excuse holds only when every reopened row added
since the predecessor's bound export either traces to a PNC-019 `source_hashes` pin on a file
this member changed whose recorded hash in
`Plans/.implementation_readiness/pnc019_certification_receipt.json` at the member commit differs
from that file's blob at the member commit (the member changed a pinned file without re-pinning
it), or was already `closure_status: reopened` in the registry at the batch-start
and is stale on a path this member changed, tracing its closing successor leaf when it has a verified one and itself only when it does not. A closing
successor counts only through supersession edges that verify, in the registry committed at the
member commit, by the rules `pm-audit-closure.py` applies to a `supersedes` link: the successor
comes after the row it supersedes; `supersedes.line` is that row's line as an exact integer and
`supersedes.closure_id` its `closure_id`; both rows share the `finding_key`; `supersedes.row_sha256`
is the SHA-256 of that row's raw LF-delimited line; `closed_by_audit_id` is `reaudit.reaudit_id`;
`hashes.hash_scope` is the validator's anchored scope; `reaudit.record` is a regular file under
`Plans/.audits/` at the member commit, added by exactly one ordinary commit in the member commit's
history with unchanged bytes strictly after the 40-hex `recheck_commit` it claims (`ReceiptLedger`
provenance, read from pinned git objects at the member commit), holding exactly one record for that
`closure_id` (parsed with strict JSON rejecting duplicate keys and non-finite constants), whose digest
is `reaudit.record_sha256`; the record passes the validator's shape check, its `schema_id` and `reaudit_id` are the validator's schema and the row's re-audit, its `line` and `row_sha256` are the superseded row's, its 40-hex `recheck_commit` equals the row's and names a commit in the repository, and its verdict equals `reaudit.outcome`; and the record's verdict fits the new status (`supported` keeps the old
status, `resolved_differently` moves to the record's `status_now`, a status the validator allows,
not open and not the old one, and `not_supported` reopens; any other verdict does not verify). Its
`dependency_hashes_at_recheck` must cover exactly its non-empty distinct `dependencies` with
lowercase SHA-256 values, the successor's owner- and closure-evidence hash-group entries must each
equal the snapshot entry they name while together covering exactly that snapshot, every dependency
must pass the validator's anchor policy, and resolving each dependency from pinned git objects at
that recheck commit must reproduce the recorded hash. The chain follows a row only while it has exactly one verified successor, and an open leaf counts as no
successor. The digests and status sets come from the `pm-audit-closure.py` beside `pm-land.py`,
loaded without running its command line. A standalone `pm-land.py` carries the same audited
edge-record constants, canonical digests, shape checks, strict JSON parser, pinned
receipt-provenance check and pinned whole-file, unit, section, JSON, JSONL and JSONL-set anchor
resolution, so the reviewed runner layout is the script whether or not the helper was copied beside
it; a `pydef` dependency fails closed without the helper. Even with the helper, fallback staleness never reconstructs a registry
self-anchor or batch: a row carrying `registry_self_anchor` or `registry_batch_anchor` gets no
fallback staleness; a re-audit row (`reaudit` or `supersedes`) gets fallback staleness only when its
bound committed records file is proven from pinned git objects at the member commit to be once-added
with unchanged bytes, strictly parsed with distinct `closure_id`s, bound to the row's `record_sha256`,
and free of closure-registry references, committed symlinks and non-`owner_decision` split packets
across every record it holds; and any reference whose file is the closure registry itself (whole-file
or anchored, in legacy or `anchor.v1` scope) or a committed symlink gets no fallback staleness and
relies on the bound validator export. Every other whole-file or anchored reference is resolved only
from git objects at the member commit, never from `HEAD`, a branch name or the working tree. The registry is read at the member commit with LF-only line numbers, as `pm-plans-verify.py` and
`pm-audit-closure.py` read it, so a U+2028 or other separator inside a JSON string never splits a
record. The row report must agree with those exports, not merely cite one side of them: when an aggregate key changes, the predecessor's complete closure keys must be exactly its export's one aggregate key (or none), this member's exactly its own, and the two export keys must differ. An unchanged export aggregate cannot excuse a dropped, kept or doubled row-report key. An exported reopened row whose `line` is not its registry row's line is not excused, and a
stale-evidence failure in this member's export counts for a traced row only when its registry line
is that row's line and the group and reference it names are pinned in that row's `hashes`.

Snapshot-lag rows (`historical_successor_terminal_current_snapshot_invalid` and
`plan-migration-validate`'s `current_snapshot_<artifact>_exact_mismatch`) may be excused only when
the row names the current run at the member commit (`run_id` in
`Plans/.plan_migration/current_run.json` there, whose `run_path` must be
`Plans/.plan_migration/<run_id>`; a pointer whose `run_path` disagrees, or that names no usable
`run_id`, names no current run, and nothing is excused) and the member changed a `Plans/` path listed in that
run's `inventory.json`, and never when the member changed `current_run.json` itself (the
`snapshot-lag` rule). Both kinds read the bound `validate-plan-migration` export (the predecessor's
bound export for a row gone since the predecessor): the historical-successor row must appear there
exactly once as the same failure, its normalized key (`terminal_run_id` and every other field
included) equal to the row's key, with the current run as its terminal run; an exact-mismatch row
must name its own kind's artifact in the directory derived from the current run's `run_id`
(`current_snapshot_inventory_json_exact_mismatch` names `Plans/.plan_migration/<run_id>/inventory.json`,
and likewise for the nine artifacts `pm-plan-migration.py` compares exactly). Its kind is counted in
the bound export in both forms: the direct failures of that kind, and its occurrences across every
`terminal_failure_errors` list of a historical-successor row whose terminal run is the current run
(the bound export being the historical run's validation, in which the current run's exact failures
are listed by kind). More than one occurrence in either form excuses nothing. A direct failure is the
producer's exact `path`/`error` row, so it excuses only the row key whose fingerprint is `-`, its
normalized key equal to the row key; a key with another fingerprint is ambiguous, as is any direct row
of that kind that carries another field or another path. An occurrence in a terminal list carries no
fields, so it excuses only a key whose fingerprint is `-`.
Once in each form counts as one export failure, and one export failure of a kind at a path excuses at
most one row key on each side. This member's receipt must bind that export for either kind (an addition
or a drop); whenever the opposite side carries a `validate-plan-migration` export, the lookup
distinguishes `present`, `absent` and `ambiguous` (including multiple occurrences in either form, or an
unreadable export), and an excuse is allowed only when absence on the opposite side is established — a
key that is present or ambiguous there excuses neither an addition nor a drop. An opposite export
proves absence only when `strict_migration_export_failures` accepts the whole bound document as the
migration producer's shape: `argv` is the five-string `validate-plan-migration --run-dir <run>
--subcheck-timeout-seconds <seconds>` command, `error` is present and null, `timed_out` is false,
`elapsed_seconds` is a number, `report` is a `pm.plan_migration.validation_report.v1` object whose
`status` is `pass` exactly when its `failures` list is empty, the full-report `run_id` and `checks`
pair is either present (the former whatever JSON value the inventory carried, the latter an object)
or absent together on the missing-artifact report, every failure is an object with a non-empty string `path` and `error`, every
`current_snapshot_<artifact>_exact_mismatch` row has exactly those two fields, and every
`historical_successor_terminal_current_snapshot_invalid` row carries non-empty string
`historical_run_id` and `terminal_run_id`, a non-negative integer `terminal_failure_count`, and a
sorted, duplicate-free `terminal_failure_errors` list of non-empty strings; unknown extra keys are
allowed in the envelope, the report and non-exact failure rows because the export binder ignores envelope and
report extras while the row normalizer fingerprints failure extras. A well-formed export with no
occurrence is valid absence proof; anything else is ambiguous. They are safe to excuse
inside a batch because the batch closes with `snapshot-current` (`verify --batch-close` refuses a close of a batch
that changed `Plans/` unless it changes `current_run.json`): on any landing that touches a
`Plans/.plan_migration/` path or `reports/landing-checks/baseline.json`, which is every follow-up's
shape, a baseline-only one included, a `current_snapshot_<artifact>_exact_mismatch` row naming a file
under the current run's directory, or a `historical_successor_terminal_current_snapshot_invalid` row
whose `terminal_run_id` is the current run (the run read from `run_id` in
`Plans/.plan_migration/current_run.json` at the checked commit with `git show`, its directory
`Plans/.plan_migration/<run_id>`, never from the working tree and never from `--run-dir`, which
names only the run the validator checks), is neither governance staleness nor pre-existing, whichever snapshot artifact the branch rewrote and
whatever the baseline it carries says, so that landing's own check exits 2 while any such row
survives. On such a landing a committed pointer that names no usable `run_id`,
or names a `run_path` other than exactly `Plans/.plan_migration/<run_id>` (a trailing slash is not canonical) also exits 2, with a message to
rewrite the pointer with `snapshot-current` (written to stderr under `--json`, like the ordinary pointer verdict), because the backstop cannot tell which run is current.
A pointer that is absent, is not a JSON object or names no `run_path` ends with that message too, but with exit 3 and
before any check runs, because then there is no run to validate; with `--run-dir` there is one, and it exits 2.

The one exception is a subcheck that is a permanent sample, and only when all of these hold: the
producer positively identifies it (`no_export` with the validator's command named, so no complete
export exists for it anywhere); it is sampled the same way in both reports; and its total is unchanged.
An ambiguous `no_export` (no command named) or a missing export row is unknown, never a permanent
sample (review ASTRA A2-1), and a `baseline_sample` is not one either: the follow-up baseline can key
it, so its counts are unknown.

**Anything else means this landing is judged alone:** a rise, a fall, a gone or new row, a changed
key, a count not fully known (a timeout, an export that failed or could not be read, or a sample that
is not the permanent one above), a status change, or a mapping the tool cannot read (two reports that
pair different validators). `batch-check` names the first difference last and exits 1; under the batch rule
you close the batch with its follow-up at the current `main`, rebase the landing on the new
`origin/main`, rerun its check alone and judge it as usual. A false pass is the danger here: a false
stop only means one landing goes alone.

One further check is not a comparison of reports: a path in this member's own range that the batch's
diff lacks is a put-back of what an earlier member changed, so the check, measuring from `batch-start`,
does not read it as touched, and the landing is judged alone.

#### What the judgment prints

`batch-check` and `verify --batch-start` print one line `excused by the <rule> rule: <row key>` for
every excused occurrence of the `lapsed-certificate`, `reopened closure-row` and `snapshot-lag` rules,
so a key counted twice prints twice; a reopened closure-row line carries the counts of each trace in
parentheses, as in `excused by the reopened closure-row rule (5 PNC-019, 7 own-edit staleness):
<row key>`. The `own-file staleness` rule prints one line per bucket, `excused by the own-file
staleness rule: <subcheck> bucket <bucket>: <count> rows naming <the member's files it names,
comma-separated>`. Added rows are authoritative in this member's bound row report and gone rows in the predecessor's; the bucket line is the member's summary, not a claim that the member's report carries rows already gone from it.

On a pass, the verdict `no trigger: ...` follows the excused lines and names every rule it used, or
none when the two reports agree outright; only the `judge first: ...` lines a landing still owes
print after it. On a difference, `batch-check` prints after the excused lines `<n> differences; the
first decides` and the others (at most 49 more `TRIGGER` lines, then `<k> more differences`), then
the counts line `excused rows: <n> own-file staleness in <b> buckets, <n> lapsed-certificate, <n>
reopened closure-row, <n> snapshot-lag` (only the rules used; `excused rows: none` when none), then
the first difference `TRIGGER <code>: <reason>.` and the verdict `this landing is judged alone: ...`
as its last two lines.

`verify --batch-start` judges twice, once before the witness and again against the predecessor it
pins just before the lease, and prints only from the second: its excused lines, `no trigger` line and
owed `judge first:` lines print once, followed by `Verified ...` and `PUBLISH_LEASE=...`. Its refusal
carries the counts and the first difference only: `<n> differences; the first decides` when there is
more than one, the `excused rows:` line, and last `this landing cannot stay in the batch: <the first
difference>`, with the instruction to close the batch; it never lists excused rows or the other
differences.

One known, safe stop: a run-gates copy the check pairs with a complete audit-governance twin is
judged by the twin and left out of its own bucket counts. That pairing starts at the run-gates print
cap (50 rows), so a later member whose own fully printed staleness pushes the copy's total from 50 to
51 changes the pairing between the two reports; `batch-check` sees a mapping it cannot read and
stops with `batch_mapping_unreadable`. That landing simply goes alone, and no fix is owed.

**`verify --batch-start` runs the judgment itself, under the lock.** It judges this member's existing
receipt against the same pinned predecessor it publishes on, reading the previous member's receipt
from the `batch-landing` rows `holder.txt` was validated to hold (one read, never a second that could
see a cleared holder), immediately before the fast-forward and again immediately before the push. An
earlier `batch-check` result is never enough: the handoff between two landers can change which member a
receipt is, and a candidate admitted as the first member may be the second member's report by the time
it is verified (review ASTRA A2-4). A difference here refuses the landing exactly as `batch-check`
would, with the same sentence.

The member's own range is the last `batch-landing` row's SHA to this member's commit; there is no
override.

## Related branch

`plans/acceptance-and-landing-baseline-20260917` records the decisions behind this rule, DL-059 and
DL-060, and lands after this one.

## Tool batch 4: findings and responses

REVIEW-etools-tb3-opus findings 7 and 8 (TOOLBATCH4 T63) are fixed; nothing is disputed. Base:
`9647530869`. Fix: `c07818c2f0` on `fix/landing-check-renamed-shard-20261106`, which stays unlanded.
Both findings are HYPOTHETICAL: the repository has no non-ASCII path, and no symbolic link under
`Plans/.evidence/` or `Plans/_shards/` on `main`.

| Finding | Location, cause and fix | Test (fails on the base, passes now) |
|---|---|---|
| 7: a non-ASCII evidence path the branch edited kept the rename excuse | `branch_paths`. `git diff --name-only` ran with git's default `core.quotePath`, so `touched` held `"Plans/.evidence/\303\251.json"` and the raw path of the evidence file was not found in it. The list is now read with `git -c core.quotePath=false diff --name-only -z` and split on NUL, so every path the branch names, and the on-branch match in general, is compared raw. | `test_a_non_ascii_evidence_path_the_branch_edited_keeps_its_class` |
| 8: "the branch left the evidence file alone" was judged on commits only | `RenameContext.left_alone`. It now also requires that `git status --porcelain -z --untracked-files=all -- <file>` is empty (no uncommitted, staged, deleted or untracked change) and that neither the file nor a folder above it in the repository is a symbolic link. | `test_an_uncommitted_edit_of_the_evidence_keeps_its_class`, `test_an_untracked_evidence_file_keeps_its_class`, `test_an_evidence_symlink_keeps_its_class` |

Soundness: nothing widens. Both changes can only take the rename excuse away (the failure is then
classed by the other rules, as before T53).

| Check | `9647530869` | Now |
|---|---|---|
| `python3 -B -m unittest tests.test_pm_landing_check` | 171/171 (4 failures with the 4 new tests) | **175/175** |

Evidence: `/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/drafts/TOOLS-BATCH4/landing/`:
`tests-on-base-9647530869.txt` (the fix's test file run against the base script) and `tests-on-fix.txt`.

## Tool batch 5: findings and responses

**TOOLBATCH4 pre-check findings 5 to 7 (TOOLBATCH5 T88) are fixed; nothing is disputed. This branch stays unlanded** (a landing-policy change for pm7-build). Base: `e7b77247a7`. Fix: `35f92ff241` on `fix/landing-check-renamed-shard-20261106`. `grown_buckets` is unchanged, so T63's rebase note for `write_row_report` still applies as written when this branch is rebased onto `fix/landing-check-report-ids-20261106`.

| Finding | Location, cause and fix | Evidence |
|---|---|---|
| **5: a committed rename's old path was not one of the branch's paths — fixed (pre-existing on main)** | `branch_paths`: `git diff --name-only` uses git's default rename detection, which names only a renamed file's new path. Now `--no-renames --no-ext-diff`, with `--no-optional-locks`. On main's `9ddfa95b51` the old command lists 66,989 paths and the new one 66,990, the renamed file's old path the one added. | Test `test_a_committed_rename_names_its_old_path_among_the_branch_paths`. |
| **6: files `git status` does not report kept the renamed-shard excuse — fixed** | `RenameContext._alone`. Status now runs with `--ignored=matching` (an untracked evidence file under a `.gitignore`d or `info/exclude`d folder), the index's own flags are read (`git ls-files -v`: `S` skip-worktree, a lowercase tag assume-unchanged), and the file's bytes are compared with HEAD's blob (`git cat-file blob HEAD:<path>`), which catches every hidden edit whatever git reports. | Tests `test_an_ignored_untracked_evidence_file_keeps_its_class`, `test_an_excluded_untracked_evidence_file_keeps_its_class`, `test_a_skip_worktree_edit_of_the_evidence_keeps_its_class`, `test_an_assume_unchanged_edit_of_the_evidence_keeps_its_class`. |
| **7: `git status` rewrote the shared checkout's index, and a lost excuse named no cause — fixed** | Every git call of the rule passes `--no-optional-locks` (no index refresh, no `index.lock`), and the report names each evidence file that lost the excuse and why (`rename_excuse_lost` in the JSON; a list under the branch paths in the text, for example `evidence has working-tree changes: <status line>`), so the landing agent can tell whose work stopped the landing. | Test `test_the_untouched_evidence_still_keeps_the_excuse_and_the_index_is_not_written` (stale stat data, which a plain status refreshes: the index is byte- and mtime-identical after the rule runs). |

**Tests:** 181/181 (`tests-fix.txt`). The fix's tests against `e7b77247a7`'s script: 6 failures, exactly the six new tests (`tests-on-base-e7b77247a7.txt`). **Soundness:** nothing widens: the branch's path list can only grow, and the excuse can only be lost in more cases.

Evidence: `/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/drafts/TOOLS-BATCH5/landing/` (`SHA256SUMS`).

## Fix round 1 after the gates (Jared, 2026-11-09)

Jared chose **"Small fix, recheck + Sol max (Recommended)"** after the Sol max and Astra max gates at
`a960ec98df105054cd45c1bfd478998382e7852f`. This round implements the small fix; the one Sol 6.1 high
recheck and one Sol max gate remain the lead's next steps. No Astra recheck is requested.

| Where | Cause and fix |
|---|---|
| `scripts/pm-landing-check.py:1595`, `:1680`, `:1929` | Complete-export normalization dropped `RenameContext`, then replaced the correctly classified aggregate rows. `key_from_exports` now accepts the same context, passes it to every exported row's `normalize`, and receives it from `check_main`. Baseline recording retains `context=None`. |
| `scripts/pm-landing-check.py:548`, `:575` | A cached clean result survived a later evidence edit. `left_alone` now checks evidence afresh on every application, including the current committed diff with `--no-renames --no-ext-diff`, status, index flags and bytes against HEAD. It also clears an obsolete refusal diagnostic when the file is clean again. Only old-target existence at the base remains cached. |
| `tests/test_pm_landing_check.py:486`, `:2392` | Eleven new tests compare the printed and complete-export paths for both aggregates, independently witness the explicit file/ancestor symlink diagnostic, and exercise `main`'s export replacement with both renamed rows beyond both print caps. |

| Test | Result |
|---|---|
| **Real Q5 export, before → after**, Sol input `4db776c0896c0b17196c3f1a3fe501571501aa42` / base `dd6580cd11debab88d65f7b65e2abf0cf27b3b72` (1,904 rows), and Astra input `90ef72139473f316428cbc2a651e49a47de6ddee` / base `ae06ffd113334ce64d76a75af0c19abec6463869` (1,822 rows) | **PASS**, both aggregates. The real missing-ref bucket remains **1 → 3**. Before: exported stale flags `[false, false, false]`, one blocker, focused exit **2**. After: `[true, true, false]`, zero blockers, focused exit **1**, matching direct/printed normalization. The unrelated storage-registry reference remains non-stale. |
| **Fresh production exports** on both full real Q5 trees | **PASS**. Unmodified `run_export` reruns the real `validate-evidence`; totals match the reviewers' captures, every printed row matches, both aggregates key the complete exports, and the missing-ref decision remains exit **1** with zero blockers. |
| **Old target absent at the base**, with unchanged real evidence and existing replacements | **PASS**, printed and export paths, both aggregates and both Q5 trees: renamed references remain non-stale and bucket growth blocks. |
| **Evidence changed in commits**, including a new commit after the first clean check | **PASS**, printed and export paths. Both real Q5 probes and the regression refuse the excuse with `the branch's commits changed it`. |
| **Rename detection must not hide an old evidence path** | **PASS**, scratch regression with `diff.renames=true` and a committed evidence rename. `branch_paths` still names the old path; the fresh evidence diff explicitly uses `--no-renames --no-ext-diff`; both printed and export paths block. The existing committed-rename regression also passes. |
| **Cached-result reproduction**, working-tree and staged edits after the first clean check | **PASS**, both real Q5 trees and both paths. Reusing the same context refuses the excuse after an edit, including a staged change with original bytes restored on disk. |
| **Evidence symlink and symlinked ancestor**, after the first clean check | **PASS**, both real Q5 trees and both paths. Separate regression tests require the exact explicit-symlink refusal diagnostic, witnessing the predicate identified by Astra P3 even though Git also refuses those inputs. |
| **No context during baseline recording; current commit lookup fails** | **PASS**, regression coverage on both paths. No rename excuse is granted. |
| **Complete landing-check suite** | **192/192 PASS**, exit **0**: the original 181 plus 11 new tests. The runner redirects only the default readiness audit source to an absent local path so the suite never selects the shared checkout. |
| **Diff whitespace check** | **PASS**, `git diff --check`. |

**Policy remains exactly bounded.** A missing reference must still come from unchanged, plain sealed
evidence, name a line-range shard that existed at the base and is now absent, and have an existing
replacement with the same document and ordinal in the current manifest. Committed paths are read with
rename detection off; evidence changes, hidden index flags, symlinks, Git failures, absent replacements
and missing context still refuse the excuse. Bucket growth beyond the recognized renames still blocks.

Evidence: `/mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/drafts/LANDING-T32/fix1/`, bound by
`SHA256SUMS`. `real-results.json` SHA-256
`a3e5cc6041c3691043a942f1578965d08dc24cf476e2f7bb53ff93403dc0002b`;
`suite-result.json` SHA-256 `cd19de77990347c4b431e85116e86edf8939ace75c8910569bec4a62906edafe`.
These are production export/normalization/bucket replays, not a complete top-level repository-wide landing
run. No baseline or audit input was refreshed. Heavy runs were sequential, started above 13.5 GiB
available, and stayed above 10 GiB (minimum observed 13.78 GiB). No shared-checkout access, landing lock,
main push, landing, pm-mail, subagent or browser was used.
