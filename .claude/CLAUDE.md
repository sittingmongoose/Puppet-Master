<!-- pm-instructions: 2026-12-12.1 start -->
PM 2026-12-12.1 .claude/CLAUDE.md START

# Puppet Master

Check visible START and END lines for this path and edition. If incomplete, read `.claude/CLAUDE.md` in full at the trusted root. See Sparse checkout.

Start with `Plans/00-plans-index.md` navigation for canon decisions. Skip Plans reading for status and unrelated tasks. Follow only the relevant anti-drift order, cross-doc owner-map guard and Plan map entries. In a sparse tree filter `git show HEAD:Plans/00-plans-index.md` by heading. The live, non-pipeline `Plans/**` owners are canonical. Verify scope against current sources and read relevant owner sections, amendments, exceptions and ContractRefs before deciding. Reconcile owners, then consumers, then mirrors.

## Limits

- **Protect the work.** Never remove, weaken, narrow or postpone features requested by Jared or the Plans unless Jared approves the exact cut in his own words. Moving work requires a named step and a completion check. Keep blocked features open and give delivery options. Follow the global approval, spend and independent review rules. Never spend without authority, approve your own work, hide failures or silently suppress checks. Report verification, skipped checks, exceptions and remaining risks.
- **Protect the checkout.** `/mnt/Cursor/PuppetMaster` is for landing only. Use your own local branch and worktree. Never hard-reset the shared checkout, rewrite history, run `git gc`, mass-untrack, restructure, commit with `--no-verify` or commit another thread's edits. Never delete, prune or deduplicate anything under `Concepts/`.
- **Protect canon.** `Plans/ledgers/**` holds source lineage. P6/deferred ledgers stay locked unless explicitly unlocked. Ledger compilation and governance resealing each need explicit assignment from Jared. Never hand-edit generated shards or evidence, including `Plans/_shards/**` and `Plans/.evidence/**`. Edit `Plans/Spec_Lock.json` or `Plans/auto_decisions.jsonl` only for an assigned reseal or on an explicit instruction naming that file. No secrets, tokens, credentials or local machine state.

## Scope

Work only in `Plans/**`, `Concepts/**`, `scripts/**`, compact `reports/**` and the `tests/fixtures/**` entries and test files individually allowed by `.gitignore`. Concepts include `Concepts/chat-assistant-concepts/**` and `Concepts/settings-redesign-concepts/Opus 5/**`. Changes to `AGENTS.md`, `.cursorrules`, `.claude/**`, `.cursor/**` or `.gitignore` require explicit request. Exclude application code, installers and runtime configs, including `puppet-master-rs/**`. Keep raw captures, run workspaces, scratch and experiments outside the repository as `author` directs. The desktop rebuild replaces the removed Rust/Iced app with Rust + Slint.

## Safety
Do not add secrets or local machine state. Do not recreate the removed legacy Iced app unless explicitly asked.

## Sparse checkout

Recover missing files from the same trusted commit. Use Bash at root, Git Bash on Windows.

```sh
rules_dir=$(mktemp -d) &&
git archive --format=tar --output="$rules_dir/rules.tar" HEAD -- AGENTS.md .claude/CLAUDE.md .cursorrules scripts/pm-rules.py scripts/pm-rules &&
test "$(git get-tar-commit-id < "$rules_dir/rules.tar")" = "$(git rev-parse HEAD)" &&
tar -xf "$rules_dir/rules.tar" -C "$rules_dir" &&
git rev-parse --show-toplevel > "$rules_dir/recovery-root"
```

Stop on failure or changed applicable files. Run only reader commands in `"$rules_dir"`. Keep `rules.tar` and `recovery-root` there for live comparisons, then remove the copy. Branch owners may use `git sparse-checkout add scripts .claude`. If a full checkout lacks a file, preserve edits and verify a clean copy of the same commit.

## Before acting

This file carries the complete project rules from root `AGENTS.md`. With every section and both visible lines for this edition, skip the second read. Otherwise read every page of the verified starter with `python3 -B scripts/pm-rules.py starter --adapter claude` before acting. Append `--adapter claude` to every guide call.

Run `python3 -B scripts/pm-rules.py <guide>` at the trusted root. Read each applicable guide at start and on task changes. After a context summary, reread the guides needed for the current task before continuing. Check version and all numbered start/end markers. Recover pages with `--page N`. Stop the affected action on missing, changed or incomplete rules.

For standalone checks in Claude run `python3 scripts/pm-plans-verify.py run-gates` only when the prompt requests maintenance or verification. Keep aggregate checks outside per-plan seals.

Recover missing global rules from `~/.agent-guides/core.md` and `python3 -IB ~/.agent-guides/rules.py show <topic>`. On Windows use `python -IB "$HOME/.agent-guides/rules.py" show <topic>` and `python` for `python3`. Topics include review, mail, usage, reports, tests, workers, code and browser. On unconfigured hosts use the cited Cursor share guides and recover missing limits first.

## Task routes

- **Coordinate** via `pm-mail`. Use `pm-mail guide`, check `pm-mail who` and register before overlapping work. In T3 skip the OMP/Muse tmux recipe. Only outside T3 may easy spec-driven work use it on the VM via `Agent-Guides/extra-workers.md` on the Cursor share. Apply limits on the execution host.
- **Branch, edit, review changes, verify or commit** with `author`. Fetch `origin/main` before branching. Push your branch after every landing-sized step. Pre-2026-09-10 clones and worktrees must never push. Recover from a fresh local clone.
- **Plan verification.** Use `python3 scripts/pm-shard-plans.py --check` for shard bodies and paths. Before committing any top-level `Plans/*.md` edit, regenerate shards and the index, then check shards as `author` directs. Required landing checks always apply.
- **Browser tests and videos** require `browser` and the project's GPU Chrome kit.
- **PM Bootstrap work** uses `ledger` for start, resume, spec, design, compile, conversion, indexing, audit, readiness or seal. Add `author` for writes. Use `$pm-bootstrap-planning-ledger` when available.

Ledger requests include `Use the PM Bootstrap Planning Ledger`, `Start a PM ledger`, `Continue ledger <ledger_id>`, `Compile ledger <ledger_id> to Plans`, `Convert Plans to the standard format`, `Generate PlanUnit index`, `Generate node-readiness report` and `Seal governance`. Resume from compact v2 state. Update records and projections each substantive turn. Only Jared's explicit compile request permits ledger-to-Plans writes. Indexing and readiness never create WorkNodes or build tasks.

### How to land on main

Before any landing action, including taking a lock or publishing, read `author` and every page of `python3 -B scripts/pm-rules.py landing`. Verify all guides and adapters. Check the payload before the end marker in `scripts/pm-rules/landing.md`, six pages, 20,379 LF bytes, SHA-256 `4b30485e1d1f57d54778dc09014430cd88b4e25c70707d871e746636fd1f15d4`. Stop on mismatch. Never push `main` without the lock. Preserve dirty files and hand off conflicts. On page 2, “as the next bullet says” points to “On the shared-checkout route” on page 5 after the batch rules.

On the shared route, run `scripts/pm-landing-check.py --base origin/main` after shard checks, before pushing. Remote checks precede locking. Verify twice under lock. Follow the recorded exit. Keep snapshots local. Finish follow-up and worktree removal under the lock.

PM 2026-12-12.1 .claude/CLAUDE.md END
<!-- pm-instructions: 2026-12-12.1 end -->
