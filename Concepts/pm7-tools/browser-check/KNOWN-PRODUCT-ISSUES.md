# PM7 kit: known product issues

<!-- Generated from KNOWN-PRODUCT-ISSUES.json by tools/known-product-issues-md.mjs. Edit the JSON, then regenerate this file. -->

PMConcept7 is frozen (Jared, 2026-11-28: polish is redone in the real build). A kit row that fails because the product really has the defect it names stays red: it is never masked, skipped or loosened, so a later regression still shows. The rows below are known product issues. Each is logged on the real-build list (`/mnt/Cursor/share/puppet-master/2026-11-04-program/PM7-REAL-BUILD-LIST.md`). When one of these rows fails with the numbers given here, the kit prints it as "known product issue, real-build list <entry>", still as a failure. When it fails with different numbers the kit prints it as a new failure; when it passes, look again.

| Check | Row | Expected result on the stock page | Real-build list entry |
|---|---|---|---|
| `chat-sweep` | SW01 "leaves a Theme row that already holds Basic Dark unmarked" (dark system preference, Light or dark > Match my computer) | fails: the unchanged Basic Dark Theme shows Changed, edit flags [true,true], after reload too | RB-TL-1 |
| `settings-base-words` | Models naming (every exposed value control) | fails on exactly four buttons named "Set a number": Randomness, Word-choice focus, Longest answer, Largest request (both surfaces) | RB-TL-2 |
| `glass-pin-steady` | Glass Dark rail steadiness (0 px) | fails: Glass Dark about 6189 px changed, maxD about 185, both surfaces; Glass Light about 1701 px changed, maxD about 237 in sandbox | RB-TL-3 |

The first two rows read this way once `fix/pm7-kit-day2-20261130` and `fix/pm7-kit-basewords-20261130` land; before that, main's copies of those checks do not yet reach these defects.
