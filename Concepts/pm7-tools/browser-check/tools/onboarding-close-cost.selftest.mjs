// The frames row (0) of checks/onboarding-close-cost.check.mjs reads, on constructed cycles (no browser):
// node tools/onboarding-close-cost.selftest.mjs
//
// VIBE-KITREAD K4 (FO252-254-KIT-READ): the row sampled eight frames from the open CALL (`fading(8)` right after
// `O.ui.open()`). The mount lands 250-450 ms after that call on a loaded host — the commit's own figure, 15-27 frames —
// so a held part whose opacity transition starts at the mount (NieR's Pod: "faded out after the mount and back in late")
// was outside the window, and on a loaded host the row could not be red for the fault it names. The watch now reads
// every frame from the call until eight after the window first settles, and eight after the close.
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';
import { fadeWindow, fadeRowVerdict } from '../helpers/fade-watch.mjs';
import { CYCLE } from '../checks/onboarding-close-cost.check.mjs';

/* the old rule, as the row sampled at f1d4b290e4: eight frames from the open call, and eight from the close */
const asJudged = ({ start, close, n = 8 }) => {
	const out = [];
	for (let f = start; f < start + n; f++) out.push(f);
	if (close != null) for (let f = close; f < close + n; f++) out.push(f);
	return out;
};

/* the page at 60 Hz: open() at frame 0, the window settles at frame 18 (300 ms, inside the 250-450 ms the commit
   measured for the mount on a loaded host), the close called at frame 90 */
const open = 0, settle = 18, close = 90;
const frames = Array.from({ length: 140 }, (_, i) => i);
const pod = [18, 19, 20, 21, 22, 23, 24, 25];   /* the Pod's opacity transition: it starts at the mount, eight frames */

/* 1. the fault the row names, at the mount: K4 */
const old = asJudged({ start: open, close });
assert.equal(pod.some((f) => old.includes(f)), false, 'K4: the row as it sampled reads NO frame of a fade that starts at the mount (frames 18-25)');
const now = fadeWindow({ frames, settle, close });
assert.equal(pod.every((f) => now.includes(f)), true, 'K4: every frame of the mount\'s fade is now read');
assert.equal(fadeWindow({ frames: [settle], settle, close }).length, 1, 'the frame the window settles in is read');

/* 2. and the close is still sampled, eight frames from the call to it, as before */
const after = [90, 91, 92, 93, 94, 95, 96, 97];
assert.equal(after.every((f) => now.includes(f)), true, 'the eight frames from the close are read, as the row always did');
assert.equal(fadeWindow({ frames: [98], settle, close }).length, 0, 'and the ninth is not');
assert.equal(fadeWindow({ frames: [26], settle, close }).length, 0, 'eight frames after the settle is the end of the open side');

/* 3. a window that never settles: the whole open is read, so nothing that starts late is missed */
assert.equal(fadeWindow({ frames: [500], settle: null, close: null }).length, 1, 'with no settle seen yet every frame is read');
assert.equal(fadeWindow({ frames: [500], settle: null, close: 90 }).length, 0, 'and past the close\'s own eight frames it stops');

/* 4. the first frames are still read (the hide's own switch), as they were */
assert.equal(fadeWindow({ frames: [0, 1, 2, 3, 4, 5, 6, 7], settle, close }).length, 8, 'the eight frames from the open call are still read');

/* 5. the frames the check hands it are read one at a time during the cycle: the page asks about one frame and scans when
   it is told to, so the rule and the loop agree */
let scanned = 0;
for (let f = 0; f <= 100; f++) if (fadeWindow({ frames: [f], settle: f >= settle ? settle : null, close: f >= close ? close : null }).length) scanned++;
assert.equal(scanned, 26 + 8, 'the loop scans every frame of the open to eight after the settle (0-25, 26 frames) and the eight from the close');
console.log('PASS row (0) reads the frames of the mount (eight frames from the settle) as well as the close, where the eight frames from the open call missed a fade that starts at the mount (VIBE-KITREAD K4)');

/* ---- VIBE-KIT3 B-2 (VIBE-DRAFTREAD B-2): the row's verdict, not `fades.length === 0` ----
   A cycle that read nothing is not a pass: no rule in the page (the install's only trace was a log line), a page-side
   throw that killed the rAF chain, or a window whose settle frame was never reported all left `fades` empty and the row
   said "none". fadeRowVerdict is the row's whole judgement now, and each of those fails it by name. */
const clear = { watched: 21, settle: 5, fades: [], byRule: true };
const passed = fadeRowVerdict({ reads: [clear, clear], rule: true });
assert.equal(passed.pass, true, 'B-2: cycles that read frames and knew the settle clear the row');
assert.equal(passed.message, 'none', 'B-2: and it says none');
assert.equal(passed.fades.length, 0, 'B-2: with no part named');

/* the fault the row exists for, unchanged */
const faded = fadeRowVerdict({ reads: [clear, { ...clear, fades: ['pod'] }], rule: true });
assert.equal(faded.pass, false, 'B-2: a part that faded still fails the row');
assert.deepEqual(faded.fades, ['pod'], 'B-2: and is named');
assert.equal(faded.message, 'pod', 'B-2: in the row\'s evidence');

/* the rule missing from the page: the install failed, or was never asked for */
const noRule = fadeRowVerdict({ reads: [{ watched: 0, settle: 5, fades: [], byRule: false }], rule: false });
assert.equal(noRule.pass, false, 'B-2: a page without the rule FAILS the row instead of passing on no fades');
assert.match(noRule.message, /the fade watch's rule was not installed in the page \(helpers\/fade-watch\.mjs\)/, 'B-2: and the failure names the missing rule');
assert.equal(fadeRowVerdict({ reads: [clear], rule: false }).pass, false, 'B-2: the install probe alone is enough to fail it, whatever a cycle reported');

/* a cycle that read no frame, with the rule installed: the chain died, so it cannot say nothing faded */
const died = fadeRowVerdict({ reads: [clear, { watched: 0, settle: 5, fades: [], byRule: true }], rule: true });
assert.equal(died.pass, false, 'B-2: a cycle that read 0 frames is not a pass');
assert.match(died.message, /1 of 2 closes read no frame of the watch \(read 0 frames\)/, 'B-2: the failure names how many closes read nothing');
const noSettle = fadeRowVerdict({ reads: [{ watched: 12, settle: null, fades: [], byRule: true }], rule: true });
assert.equal(noSettle.pass, false, 'B-2: a cycle that never knew the settle frame is not a pass either');
assert.match(noSettle.message, /the window never reported settled/, 'B-2: and says so');
assert.equal(fadeRowVerdict({ reads: [], rule: true }).pass, false, 'B-2: no close measured is not a pass');
assert.equal(fadeRowVerdict({ reads: [], rule: true }).message, 'no close was measured on the page\'s own arm, so the row has no frames to judge', 'B-2: and says that too');

/* 6. VIBE-KIT3 B-3: the wiring that feeds the verdict, run for real. The check's own CYCLE on a fake page — the mount lands
   18 frames after the open call, the held part's opacity transition starts there and runs eight frames, the close comes
   after — is what the old row could not see: it read eight frames from the CALL, was told nothing ran a transition, and
   passed. Run with the rule installed the cycle names the part; run without it the cycle reads nothing and the verdict
   fails by name, which is the revert that used to stay green. */
const fake = ({ mountAt = 18, rule = true, podAt = mountAt, podFor = 8, closeDelay = 1500 } = {}) => {
	const rafs = [], timers = [], observers = new Set(), attrs = new Set();
	let now = 0, steps = 0;
	const timersDue = (upto) => { for (let i = 0; i < timers.length; i++) if (timers[i].at <= upto) { const t = timers.splice(i, 1)[0]; i--; t.fn(); } };
	const raf = (fn) => { rafs.push(fn); return rafs.length; };
	const notify = () => { for (const cb of observers) cb(); };
	const html = {
		hasAttribute: (n) => attrs.has(n),
		set(n, on) { if (on) attrs.add(n); else attrs.delete(n); if (n === 'data-o55-open') notify(); },
	};
	const layer = { tagName: 'DIV' };
	const root = { classList: { contains: () => false }, querySelector: (sel) => (sel === '.o55-pane > .o55-layer[data-screen]' ? layer : null) };
	/* the part the page holds: its own opacity transition, running for the eight frames the mount owns */
	const pod = { id: 'pod', className: 'o55-pod', getAnimations: () => (steps >= podAt && steps < podAt + podFor ? [{ transitionProperty: 'opacity', playState: 'running' }] : []) };
	const ctx = vm.createContext({
		document: {
			documentElement: html,
			getElementById: (id) => (id === 'pm-o55-onboarding' && steps >= mountAt ? root : null),
			querySelectorAll: (sel) => (sel === 'body > [data-o55-held], [data-o55-box]' ? [pod] : []),
		},
		performance: { now: () => now },
		requestAnimationFrame: raf,
		setTimeout: (fn, ms) => { timers.push({ at: now + (ms || 0), fn }); return timers.length; },
		MutationObserver: class { constructor(cb) { this.cb = cb; } observe() {} disconnect() { observers.delete(this.cb); } },
	});
	ctx.window = ctx;
	ctx.window.O55 = {
		motion: { real: { raf } },
		solid: { set: (v) => html.set('data-o55-solid', v !== false) },
		ui: { open: () => html.set('data-o55-open', true), close: () => html.set('data-o55-open', false) },
	};
	observers.add(() => {});
	if (rule) vm.runInContext('window.__fo253fade = ' + fadeWindow.toString(), ctx);
	/* the fake page's own clock: one step is one animation frame, its due timers fire as the frame comes */
	const step = () => {
		steps++; now += 1000 / 60;
		const q = rafs.splice(0);
		for (const fn of q) fn();
		timersDue(now);
	};
	return { ctx, step, closeDelay };
};
const runCycle = async (opts = {}) => {
	const p = fake(opts);
	const cycle = vm.runInContext('(' + String(CYCLE) + ')', p.ctx)({ solid: null, reason: undefined });
	for (let i = 0; i < 1200; i++) { p.step(); await new Promise((r) => setImmediate(r)); }
	return cycle;
};
const withRule = await runCycle({});
assert.equal(withRule.byRule, true, 'B-3: the cycle reports the rule it read with');
assert.ok(withRule.settle != null && withRule.settle > 1, `B-3: the window settled at frame ${withRule.settle}, not at the open call`);
assert.ok(withRule.watched >= withRule.settle + 8, `B-3: the watch read every frame from the call to eight after the settle (${withRule.watched} frames)`);
assert.deepEqual([...withRule.fades], ['pod'], 'B-3: the fade that starts at the mount is seen (the old eight frames from the call missed it)');
assert.equal(fadeRowVerdict({ reads: [withRule], rule: true }).pass, false, 'B-3: and the row fails on it');
assert.equal(fadeRowVerdict({ reads: [withRule], rule: true }).message, 'pod', 'B-3: naming the part');

/* the same page with the rule gone: the cycle reads nothing, and the row fails by name rather than passing as "none" */
const noRuleCycle = await runCycle({ rule: false });
assert.equal(noRuleCycle.byRule, false, 'B-3: the cycle says the page had no rule');
assert.equal(noRuleCycle.watched, 0, 'B-3: and read no frame');
const noRuleRow = fadeRowVerdict({ reads: [noRuleCycle], rule: noRuleCycle.byRule });
assert.equal(noRuleRow.pass, false, 'B-3: the row is RED on a page without the rule');
assert.match(noRuleRow.message, /the fade watch's rule was not installed in the page/, 'B-3: and names it');

/* and the check itself: the install, the cycle it runs, and the verdict it judges with, as written */
const check = readFileSync(new URL('../checks/onboarding-close-cost.check.mjs', import.meta.url), 'utf8');
assert.match(check, /window\.__fo253fade = ' \+ fadeWindow\.toString\(\)/, 'B-2: the check installs the rule in the page from fade-watch.mjs');
assert.match(check, /is installed in the page before the first cycle/, 'B-2: and fails by a named check when it did not land');
assert.match(check, /const fade = fadeRowVerdict\(\{ reads: o, rule: ruleInPage \}\)/, 'B-3: row (0) judges with fadeRowVerdict');
assert.match(check, /window\.__fo253fade\(\{ frames: \[frame\], settle, close: closeAt, n: 8 \}\)/, 'B-3: the cycle asks the rule about each frame it runs');
assert.doesNotMatch(check, /fadeAll\.length === 0/, 'B-3: the row no longer passes on "no fades" alone');
console.log('PASS row (0) cannot pass on frames it never read: the row\'s verdict names a missing rule, a cycle that read no frame or never knew the settle, and the real CYCLE reads the mount\'s eight frames where the old eight from the call read none (VIBE-KIT3 B-2/B-3)');
