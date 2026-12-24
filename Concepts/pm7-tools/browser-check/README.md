# PuppetMaster browser-check kit

This kit exercises the published PM7 concept in GPU Chrome. It covers onboarding, Home, Settings, activity, layout, input, accessibility, looks and motion. The [original kit reference and run history](README-HISTORY.md) keeps the per-check assertions, lane arguments, negative controls and prior evidence. Search it for a check filename or an issue ID before changing that check.

## Running the kit

The default is the committed `Concepts/PMConcept7.html`, which moves at milestones. For an edited concept, build a private copy and pass it to the kit.

```sh
K=Concepts/pm7-tools/browser-check
mkdir -p "$HOME/PM-Experiments"
OUT=$(mktemp -d "$HOME/PM-Experiments/pm7-kit.XXXXXX")
browser-check guide
browser-check slots
python3 Concepts/onboarding/opus-5.5/tools/build.py --out "$OUT/build.html"
git worktree add --no-checkout --detach "$OUT/pre-fo256" 07478bebd1
git -C "$OUT/pre-fo256" sparse-checkout set Concepts Plans && git -C "$OUT/pre-fo256" checkout --detach
python3 "$OUT/pre-fo256/Concepts/onboarding/opus-5.5/tools/build.py" --out "$OUT/main.html"
git worktree remove --force "$OUT/pre-fo256"

browser-check run "$K/checks" --set page="$OUT/build.html" --set main="$OUT/main.html" --set sandbox=0 --out "$OUT/normal"
browser-check run "$K/checks" --set page="$OUT/build.html" --set main="$OUT/main.html" --set sandbox=1 --out "$OUT/sandbox"
browser-check run "$K/checks/looks.check.mjs" --set page="$OUT/build.html" --set lookShots=1 --out "$OUT/looks"
browser-check run "$K/providers" --set page="$OUT/build.html" --out "$OUT/providers"
```

- Pass **`--set main=`** to every run of the checks folder. `settings-lsp-gate-boundaries` drives that page, built from 07478bebd1 (before FO-256), to save a project with the retired step boundary, then reopens the project in the build under test. Without it the two normal-surface reopen cases fail. The build takes about a minute and gives sha256 `223150d1…`. Keep one copy and reuse it across runs.
- Run **provider logins separately**. Run named diagnostics and negative controls explicitly when your patch touches them. The history lists the arguments, expected failure, and any prerequisite builds for each check.
- Use **one GPU browser per run**. A lane gets at most two browsers and one recording unless the lead gives it more. Check `browser-check slots` before long or parallel runs. Keep a separate output directory and an immutable page copy for each parallel run.
- Use **local `file://`** by default. For another machine, use its checkout and run the kit on that machine. `--host` needs an HTTP page reachable by the remote browser or a file already on that host with `--host-files`. Keep the page build and check source at the revisions you intend to test.
- Use **durable jobs** for runs longer than the agent's command window. Judge the completed exit code and `summary.json`. Keep native failure evidence, and remove working outputs you do not cite.
- The kit supplies a **cache-buster** on each load and uses `?o55=off` unless the check opens onboarding. Live sound is silent by default while sound checks still measure audio. `--set audible=1` sends audio to the speakers.

## Browser surfaces

`--set sandbox=0` selects the normal page. `--set sandbox=1` selects T3's preview conditions through `t.openInSandbox` with `allow-scripts allow-forms allow-popups allow-downloads`, an opaque origin with no storage or modals. Without the switch, a check uses its own default. Provider checks default to the sandbox, checks with both cases run both, and the dedicated `sandbox` check always runs in the sandbox.

Open the app with `t.app.open()` and use the frame it returns. `t.root`, `t.until` and `t.css` use that frame. Use this helper for both surfaces and leave iframe construction to the kit. The provider checks also recognize the older `surface=normal|sandbox` argument.

## Helpers for lane checks

```js
const LOADER = '<your surface selector>';    // the element your lane owns
export default async function (t) {
	await t.app.open();                      // fresh load: cache-buster, o55=off, default look, default viewport, waits for ready
	await t.app.look('nier-dark');           // one of the ten looks, not persisted; waits out NieR's switch-on, cover and input hold
	await t.app.resetLayout();               // block Home's localStorage writes and clear them
	await t.visible(LOADER, 'loader on top');
	await t.still(LOADER, 'NieR loader still');                         // compositor frames, not a rAF probe
	await t.app.look('friendly-dark');
	await t.moving(LOADER, 'loader breathes', { ms: 2400 });
	await t.crop('loader', LOADER, 'loader at 16 px: eyes read through the band');
}
```

`t.app.look()` returns once the requested look is painted **and** the page's own `PM_LOOK_COVERED()` is false. The NieR reboot paints the new look under a pointer-transparent plate and holds trusted presses until the plate's reveal, so a painted look can come before the page takes input back: a click in between is swallowed while a hit-test already lands on its control (KIT-LOOKCOVER). The wait is bounded at 20 s and adds no sleep; a cover that never clears fails the test with `look <name> cover clears`, naming the plate or the transition that still holds the pointer, instead of letting a later click vanish.

`t.app.open()` resets the saved look and the viewport only at the boundary between checks: a test's **first** open starts from the default saved look and the config viewport, 1920×1080. The next document clears its own storage before any page script — which also removes the look the outgoing page saved on pagehide — so a look or a viewport left by the check before it does not change this one. **Later opens in the same test keep both** the storage and the viewport, so a reopen or reload stand-in still sees what the check saved (the product saves on pagehide). A size the test asks for — `t.viewport(...)`, `page.setViewportSize(...)`, or `t.newContext({ viewport })` — is kept. The previous check's media emulation (`t.emulate`) is cleared at the boundary too, so a leaked Reduced Motion does not remove the next check's transition hold. `t.app.look` still does not persist; `t.app.resetLayout()` clears the saved layout (and drops that page's hidden writes) for a check that wants a clean layout without opening again.

`helpers/press.mjs` exports `press(frame, locator)` for an already-present control whose bounds keep moving. It scrolls to the control, hit-tests its center and each enclosing iframe, and sends a real mouse click at that point. Check the returned `ok` and the action's effect. A rejected press reports the hit or the reason.

## Motion

The kit has no Reduced Motion default. Request it with `await t.emulate({ reducedMotion: 'reduce' })` before opening the app; browser-check preserves that request on navigation. `reduced-motion` checks both the media query and `O55.motion.reduced()` inside the returned app frame. A plain `t.app.open()` does not enable Reduced Motion.

`t.moving` and `t.still` compare real compositor frames. They are a quick gate, not the verification standard. The plan requires 60 fps recordings watched frame by frame, so for a motion claim:

```sh
browser-check run $K/checks/my-motion.check.mjs --record ~/pm-scratch/<lane>/loader.mp4
```

Record one check file, not the folder: `widths` changes the viewport, which a recording refuses, and so does opening a new window. Call `t.mark('drag start')` in the check. The summary prints the seconds of each mark into the recording, and `browser-check frames loader.mp4 --run <run folder>` writes native frames at the marks. Every-frame review is in `Agent-Guides/gpu-recording.md`. Keep working recordings on local disk, not the share, and copy to `PuppetMaster-Evidence/` only what the lane must keep.

## Comparing builds

```sh
# copy your base build to $OUT/base.html first
browser-check run $K/checks --set page=$OUT/base.html --set main=$OUT/main.html --out $OUT/base
browser-check run $K/checks --set page=$OUT/build.html --set main=$OUT/main.html --out $OUT/tip
browser-check diff $OUT/base $OUT/tip            # opens nothing; lists CHANGED frames with a diff image each
```

The concept demo is live: clocks, usage numbers and toasts move between runs. A changed frame whose box sits only on a live widget is expected. Look at the diff image before reporting it.

For a regression proof, compare the same check on the same surface, look, viewport and host. Revert just the fix for the negative run and verify that the intended assertion fails. Use the check's documented predecessor or negative-control inputs where required. For a staged rollout, keep the untouched main page separately so shared failures remain visible.

## GPU tool retirements (SW-43)

`tools/perf/perf.py`, `verify/home_workspace_matrix.mjs` and chat `tests/record-motion.mjs` are retired and exit unsuccessfully. Their full historical bodies remain in place behind unconditional refusal guards; legacy recording options in those unreachable bodies are historical only. Use this kit's `performance-stalls`, Home/width checks and GPU `--record` workflow. The old provenance launcher is also retired: `launchChromium()` refuses execution, so callers cannot issue new certification receipts using its CPU launch contract. Historical receipts are historical evidence, not current GPU verification. A replacement provenance contract requires separate ownership.

### Resize timing certification (SW-44)

`python3 Concepts/onboarding/opus-5.5/tools/perf/resize_perf.py <head.html> --reference <main.html> --metrics <receipt.json>` runs reference/head/head/reference. All four samples retain tracking, real edge travel, input-density and release-width checks. Timing compares each gesture's median target p95 to twice its median reference drag p95 plus 34ms, capped at 200ms; each individual target must also stay within 200ms. Idle p95 remains diagnostic only. The reference must be an independently frozen accepted page; using the candidate as its own reference cannot detect a shared regression. Without `--reference`, the CLI prints standalone measurements and explicitly gives no timing certification. The 200ms ceiling is a hard failure in both standalone and paired modes. `--single-measurement` is the paired runner’s internal diagnostic switch. Validated with three interleaved CLI sittings on the loaded VM, an exclusive quiet-host series, matching four-gesture A/B diagnostics on both hosts, and a real per-move delay control that fails the absolute cap. These are sampled-rAF timing checks; they make no painted-motion claim.

### Activity first-paint regression

`chat-sweep` measures Activity's first visible cover-title paint with a trusted click and native compositor frames. The 500 ms deadline uses the frame-swap clock. A capture gap spanning the deadline leaves the result unresolved. See [Activity first-paint regression in the history](README-HISTORY.md#activity-first-paint-regression) for the calibration and evidence format.

Review the [check catalog and history](README-HISTORY.md) for specific look, width, motion, input and timing thresholds. The kit checks are supplemental to the applicable owner and acceptance rules.

## Known limits

- `settings-min-text`, the cut test: a label that clips its own text inside a control passes, as it did before; only what runs past the control's own box is reported.
- `settings-min-text`, the cut test: what a stylesheet draws (`::before`, `::after`) or an input button's value is seen only where it makes the control scroll, so content pushed past the left or top edge alone is not seen.
- `settings-min-text`, retired rows: their recorded words are also read from the menus the check knows how to open (`aria-haspopup`, `-menu` and More buttons, and four named add buttons); a menu opened another way is not read.
- `settings-min-text`, retired rows: words the page's own code types short with a `…` are not matched.
