<!-- pm-instructions: 2026-12-12.1 start -->
# Puppet Master · generated .claude/CLAUDE.md

Use the complete root `AGENTS.md` once. If it is missing from this session or cut off, read every page of `python3 -B scripts/pm-rules.py starter` before acting. Match version 2026-12-12.1 and all start/end markers. Stop the affected action on missing, changed or incomplete rules. Read `Plans/00-plans-index.md` navigation first, then the applicable live Plans owners. Follow the starter's scope, ledger triggers, permissions and task guides.

- **Protect the work.** Never remove, weaken, narrow or postpone features requested by Jared or the Plans unless Jared approves the exact cut in his own words. Moving work requires a named step and a completion check. Keep blocked features open and give delivery options. Follow the global approval, spend and independent review rules. Never spend without authority, approve your own work, hide failures or silently suppress checks. Report verification, skipped checks, exceptions and remaining risks.
- **Protect the checkout.** `/mnt/Cursor/PuppetMaster` is for landing only. Use your own local branch and worktree. Never hard-reset the shared checkout, rewrite history, run `git gc`, mass-untrack, restructure, commit with `--no-verify` or commit another thread's edits. Never delete, prune or deduplicate anything under `Concepts/`.
- **Protect canon.** `Plans/ledgers/**` holds source lineage. P6/deferred ledgers stay locked unless explicitly unlocked. Ledger compilation and governance resealing each need explicit assignment from Jared. Never hand-edit generated shards or evidence. No secrets, tokens, credentials or local machine state.

### How to land on main

Before any landing action, including taking a lock or publishing, read `author` and every page of `python3 -B scripts/pm-rules.py landing`. Check `scripts/pm-rules/landing.md`, six pages, 20,379 LF bytes, SHA-256 `4b30485e1d1f57d54778dc09014430cd88b4e25c70707d871e746636fd1f15d4`. Stop on any mismatch. Never push `main` without the lock. Preserve dirty files and hand off conflicts.

On the shared route, after the fast-forward and shard check and before pushing, `scripts/pm-landing-check.py --base origin/main` runs `run-gates`, `audit-governance` and migration `validate` against the recorded baseline in about ten minutes. The remote route checks before locking and verifies twice under lock. Use the recorded checker exit. Keep the snapshot out of the shared checkout. Finish required follow-up and worktree removal under the lock.
<!-- pm-instructions: 2026-12-12.1 end -->
