// FO-253 close cost (stream F, 2026-11-30). FO-253 hides the live app while the onboarding window is open (data-o55-solid,
// 60-ui-core.js), and the close gives it back. Given back with one synchronous setSolid(false) in close(), the close's
// first frame restyled the whole hidden app (about 23,900 nodes): close frame 0 took 71-166 ms on the RTX 3090 and
// 193-365 ms on the GTX 1070 Ti where main took 7-15 and 18-27 ms, past PM_START_ON_SHOWN's 40 ms hold, so the window's
// exit and Retro's 20 Hz Pip waited a further 150 ms (neon-recheck-chatrun F1; pm7-perf's films). The close must cost no
// more than main's in its first frames.
// Main's close is this page's close with the dimmed live app kept under the window: O55.solid.set(false), the page's
// own switch, is main's GPU path exactly (no cover, no hide, and close()'s give-back is a no-op). So each look is opened
// and closed --set closes (5) times each way, alternating, on the same page, browser and host, and the page's own close
// is judged against that control: no host's numbers are written in here.
// Per look (default Basic Dark, Glass Dark, Retro Dark and NieR Dark: Retro and Basic draw Pip on the main thread, so a
// held frame shows there; Glass and NieR move on the compositor; NieR's page effects sit over the window) and surface
// (--set sandbox=0|1, default the normal page):
// (1) the window opened with the app hidden in every judged close of the page's own arm (data-o55-solid) where the page
//     hides it (O55.solid.get() true), and never in the control's;
// (2) close frame 0: from the close (called at the start of an animation frame, as a press is answered) to the next
//     animation frame; (3) close frame 1: the frame after it; (4) close() -> html[data-o55-open] removed (the window
//     and its scrim have left and the app is awake). Judged as a distribution (pm-fo-lead 2026-11-30): the median of the
//     page's own closes at most the control's median plus two 60 Hz frames (33 ms, what separates a stall a person sees
//     from main's close), and every one of them at most the control's largest plus three (50 ms). The fix still lays out and
//     paints the app it did not draw while hidden in the close's first frame (about 10-20 ms on the RTX 3090, 25-60 ms
//     on the GTX 1070 Ti and the P1000: a known FO-253 cost on weak GPUs, logged by the lead); the row excuses no more.
// (0) no held part fades: from the open call to eight frames after the window first settles, and eight frames after the
//     close gives it back, none runs an
//     opacity transition (the hide is opacity 0 with content-visibility: hidden since FO-253 close; NieR's Pod has an
//     opacity transition of its own and, over the window, faded out after the mount and back in late; the page holds
//     transitions off while the hide is switched, data-o55-unhide). The window is read, not eight frames from the call:
//     the mount lands 250-450 ms after the call on a loaded host, so a fade that starts there was outside the old window
//     (VIBE-KITREAD K4, FO252-254-KIT-READ; the rule is helpers/fade-watch.mjs, one function for the page and the test).
//     VIBE-KIT3 B-2 (VIBE-DRAFTREAD B-2): the row judged `fades.length === 0`, so a cycle that read nothing — the rule not
//     installed in the page, a page-side throw that killed the rAF chain — passed and said "none". The install is its own
//     check now and the row judges with helpers/fade-watch.mjs's fadeRowVerdict: a cycle that read no frame, or that never
//     knew the frame the window settled at, fails the row by name instead of passing it.
// (5) while open (a 3 s trace of the settled window each way), the page's own hide keeps the app out of the page's layer
//     list: Chrome's whole-page layerization (PaintArtifactCompositor full updates, ms a second) at most two thirds of
//     the control's, where the page hides the app (own over control: opacity 0 alone 0.96-1.04, visibility 0.14-0.61,
//     the fix 0.13-0.56). What FO-253's hide is for; opacity 0 alone fails it (Chrome still paints
//     and layerizes the app), visibility and opacity 0 with content-visibility: hidden pass. --set open=0 leaves it out.
// --set looks=, closes= (5), reasons= (close: the close button's; close,done adds Done's close, which NieR folds into
// the Guided Tour's handoff, 66-nier-window.js). The cancel before the mount is onboarding-app-hidden's third cell.
// Logged: every close's first 6 frame gaps, both arms. Red on 4e74aef638 (page 5ffa1e41...: frame 0 holds the whole
// app's restyle) on the RTX 3090, the GTX 1070 Ti, the P1000 and the Mac M3; red on an opacity-only hide ((5), and (0)
// in NieR Dark); green on the fix and on main dd999be14f (00a9109b...: both arms are the same close there, (5) is not
// judged) on the 3090 and the Mac. On the 1070 Ti and the P1000 the fix is still red (the unpainted app's layout and
// paint, above); main hides the app there too where its slow-computer rule says so.
import { muteSound, parkPointer, refreshRate } from '../helpers/quiet-page.mjs';
import { fadeWindow, fadeRowVerdict } from '../helpers/fade-watch.mjs';
import { traceWindow } from '../helpers/frame-trace.mjs';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/* the slack over the control's largest: two 60 Hz frames, what separates a stall a person sees from main's close
   (pm-fo-lead, 2026-11-30). One frame of the display was tried first: the fix's close still paints the app it did not
   draw while hidden, about 10 ms on the RTX 3090 and 25-50 ms on the GTX 1070 Ti and the P1000, so one 120 Hz frame
   failed it on the 3090 with no stall to see. Fixed in milliseconds, not in the display's frames, so a 120 Hz display
   is not held to half of it. */
const SLACK = 2000 / 60;
/* and no single close past the control's largest by more than three 60 Hz frames (pm-fo-lead: timing is judged as a
   distribution, its median, with a cap on any one close) */
const CAP = 3000 / 60;
const median = (a) => { const s = [...a].sort((x, y) => x - y); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/* one open and close in the page; solid: the page's own setting (null) or the control (false); reason: close()'s
   (undefined: the close button's; 'done': Done, which NieR folds) */
export const CYCLE = ({ solid, reason }) => new Promise((resolve, reject) => {   /* exported for tools/onboarding-close-cost.selftest.mjs */
	const O = window.O55, html = document.documentElement;
	const raf = ((O.motion && O.motion.real && O.motion.real.raf) || window.requestAnimationFrame).bind(window);
	O.solid.set(solid);
	const ready = () => { const r = document.getElementById('pm-o55-onboarding'); return !!r && html.hasAttribute('data-o55-open') && !r.classList.contains('o55-opening') && !!r.querySelector('.o55-pane > .o55-layer[data-screen]'); };
	/* (0) a held part that runs an opacity transition in the frames after the hide is switched (it fades instead of
	   going or coming back at once). VIBE-KITREAD K4 (FO252-254-KIT-READ): the mount lands 250-450 ms after the open call
	   on a loaded host, 15-27 frames, so eight frames from the call missed a fade that starts at the mount (NieR's Pod
	   "faded out after the mount and back in late"). The watch reads every frame from the call until eight after the
	   window first settles, and eight after the close; window.__fo253fade is helpers/fade-watch.mjs's own rule, installed
	   by the cell before the cycles. */
	const fades = new Set();
	const scan = () => { for (const n of document.querySelectorAll('body > [data-o55-held], [data-o55-box]')) if (n.getAnimations().some((a) => a.transitionProperty === 'opacity' && a.playState === 'running')) fades.add(n.id || String(n.className || '') || n.tagName); };
	let frame = 0, settle = null, closeAt = null, watched = 0;
	const watch = () => {
		if (settle == null && ready()) settle = frame;
		/* VIBE-KIT3 B-2: a missing rule is reported, not thrown — an unguarded call killed this chain on its first frame,
		   `fades` stayed empty and the row passed on a cycle that read nothing */
		if (typeof window.__fo253fade !== 'function') return;
		if (window.__fo253fade({ frames: [frame], settle, close: closeAt, n: 8 }).length) { scan(); watched++; }
		if (closeAt != null && frame >= closeAt + 7) return;
		frame++; raf(watch);
	};
	const t0 = performance.now();
	O.ui.open();
	raf(watch);
	const wait = () => {
		if (performance.now() - t0 > 20000) { reject(new Error('the window never settled')); return; }
		if (!ready()) { setTimeout(wait, 50); return; }
		/* settled, then 1.5 s more for the opening's own late work (Pip's first scenes, the frost) */
		setTimeout(() => raf(() => raf(() => {
			const hidden = html.hasAttribute('data-o55-solid');
			const st = []; let gone = null, at = 0;
			const mo = new MutationObserver(() => { if (gone == null && !html.hasAttribute('data-o55-open')) gone = performance.now(); });
			mo.observe(html, { attributes: true, attributeFilter: ['data-o55-open'] });
			const tick = () => {
				st.push(performance.now());
				if (st.length < 8 || gone == null) { if (performance.now() - at < 5000) raf(tick); else done(); } else done();
			};
			const done = () => {
				mo.disconnect();
				O.solid.set(null);
				const gaps = st.map((x, k) => Math.round((x - (k ? st[k - 1] : at)) * 10) / 10);
				/* VIBE-KIT3 B-2: what the watch was able to read, and whether the page still had the rule at the end, so the
				   row can fail by name on a cycle that read nothing instead of reporting "none" about frames it never saw */
				resolve({ hidden, gaps, gone: gone == null ? null : Math.round(gone - at), fades: [...fades], watched, settle, byRule: typeof window.__fo253fade === 'function' });
			};
			raf(() => { at = performance.now(); closeAt = frame; if (reason) O.ui.close(reason); else O.ui.close(); raf(tick); });
		})), 1500);
	};
	wait();
});

export default async function (t) {
	const looks = String(t.args.looks || 'basic-dark,glass-dark,retro-dark,nier-dark').split(',').filter(Boolean);
	/* --set reasons=close,done: also Done's close (NieR folds the window on it, 66-nier-window.js) */
	const reasons = String(t.args.reasons || 'close').split(',').filter(Boolean);
	/* --set open=0 leaves out row (5)'s traces */
	const traceOpen = String(t.args.open ?? '1') !== '0';
	const n = Math.max(1, Number(t.args.closes || 5));
	const W = 1920, H = 1080;
	await t.viewport(W, H);
	await muteSound(t.page);
	const f = await t.app.open();
	const ok = await f.waitForFunction(() => !!(window.O55 && O55.ui && O55.ui.open && O55.solid && window.PM_PAGES), null, { timeout: 60000 }).then(() => true, () => false);
	await t.check('page ready', ok, ok ? 'ok' : 'O55 never came up', { hard: true });
	/* the fade watch's own rule (helpers/fade-watch.mjs) in the page, before any cycle: the window has never settled when a
	   cycle starts, so the rule reads every frame until it has */
	/* its source, assigned in the page: an arrow function's source is an expression. VIBE-KIT3 B-2 (VIBE-DRAFTREAD B-2):
	   the install's failure used to be one log line, and row (0) then passed on cycles that read nothing, so the install is
	   a check of its own now, by name, and the row below judges with the rule's presence as a precondition. */
	await f.evaluate('window.__fo253fade = ' + fadeWindow.toString()).catch((e) => t.log(`could not install the fade watch: ${e.message}`));
	const ruleInPage = await f.evaluate(() => typeof window.__fo253fade === 'function').catch(() => false);
	await t.check('the fade watch\'s rule (helpers/fade-watch.mjs) is installed in the page before the first cycle', ruleInPage,
		ruleInPage ? 'installed' : 'the page has no window.__fo253fade: row (0) would read no frame and cannot pass');
	await sleep(4000);
	const cdp = await t.page.context().newCDPSession(t.page);
	const hz = await refreshRate(f);
	const frame = 1000 / hz;
	t.log(`display: ${hz.toFixed(1)} Hz, one frame ${frame.toFixed(1)} ms; slack over the control ${SLACK.toFixed(1)} ms`);
	await sleep(1000);
	for (const look of looks) {
		await t.app.look(look);
		await f.evaluate(() => PM_PAGES.go('dashboard'));
		await parkPointer(t.page, W, H);
		await sleep(2500);
		const pageHides = await f.evaluate(() => O55.solid.get() === true);
		/* (5) while open, the hidden app is out of the page's layer list: what FO-253's hide is for (every redraw of Pip
		   re-sorted the whole page's layers, three quarters of them the dimmed app's). A 3 s trace of the settled window
		   each way: Chrome's whole-page layerization (PaintArtifactCompositor full updates, ms a second) with the page's
		   own hide at most two thirds of the control's. Measured as own over control: opacity 0 alone 0.96-1.04 (Chrome
		   still painted and layerized the app); visibility (4e74aef638) 0.14-0.61 and the fix 0.13-0.56, the most in NieR
		   Dark, whose dimmed app has the fewest layers (35-40 ms a second). Judged where the page hides the app
		   (O55.solid.get() true), logged elsewhere (main). */
		if (traceOpen) {
			const open = {};
			for (const arm of ['own', 'control']) {
				await f.evaluate((s) => { O55.solid.set(s); O55.ui.open(); }, arm === 'own' ? null : false);
				await f.waitForFunction(() => { const r = document.getElementById('pm-o55-onboarding'); return !!r && !r.classList.contains('o55-opening') && !!r.querySelector('.o55-pane > .o55-layer[data-screen]'); }, null, { timeout: 20000 });
				await sleep(2000);
				const tr = await traceWindow(cdp, { ms: 3000 });
				open[arm] = { pac: tr.pac ? tr.pac.full : null, main: tr.cost ? tr.cost.main : null, hidden: await f.evaluate(() => document.documentElement.hasAttribute('data-o55-solid')), loss: tr.dataLoss };
				await f.evaluate(() => O55.ui.close());
				await f.waitForFunction(() => !document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 10000 }).catch(() => {});
				await f.evaluate(() => O55.solid.set(null));
				await sleep(800);
			}
			const line = `own: app hidden ${open.own.hidden}, layerization ${open.own.pac} ms/s, main thread ${open.own.main} ms/s; control: ${open.control.pac} ms/s, ${open.control.main} ms/s`;
			t.log(`${look}: (5) the settled open window, 3 s: ${line}`);
			if (pageHides) await t.check(`${look}: (5) while open, the hidden app is out of the layer list (whole-page layerization at most two thirds of the dimmed-app control's)`,
				open.own.hidden && open.own.pac != null && open.control.pac != null && !open.own.loss && !open.control.loss && open.own.pac <= open.control.pac * 2 / 3, line);
		}
		for (const reason of reasons) {
			const lk = reason === 'close' ? look : `${look} ${reason}`;
			const own = [], ctl = [];
			for (let i = 0; i < n; i++) {
				for (const arm of i % 2 ? ['control', 'own'] : ['own', 'control']) {
					await f.waitForFunction(() => !document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 10000 }).catch(() => {});
					await parkPointer(t.page, W, H);
					await sleep(700);
					const r = await f.evaluate(CYCLE, { solid: arm === 'own' ? null : false, reason: reason === 'close' ? undefined : reason }).catch((e) => ({ error: String(e && e.message || e) }));
					(arm === 'own' ? own : ctl).push(r);
					t.log(`${lk} ${arm} #${(arm === 'own' ? own : ctl).length}: ${r.error ? 'ERROR ' + r.error : `app hidden ${r.hidden}; frame gaps ${JSON.stringify(r.gaps.slice(0, 6))} ms; close() -> data-o55-open removed ${r.gone} ms; the fade watch read ${r.watched} frames (the window settled at frame ${r.settle}), the rule ${r.byRule ? 'installed' : 'MISSING'}`}`);
				}
			}
			const good = (a) => a.filter((r) => !r.error && r.gaps.length >= 2 && r.gone != null);
			const o = good(own), c = good(ctl);
			await t.check(`${lk}: every close measured (${n} each way)`, o.length === n && c.length === n, `own ${o.length}/${n}, control ${c.length}/${n}`);
			if (!o.length || !c.length) continue;
			/* VIBE-KIT3 B-2/B-3: the row is judged by helpers/fade-watch.mjs's fadeRowVerdict, which also fails when a cycle
			   read no frame or never knew the settle (the rule missing, an install that threw) instead of passing on "no
			   fades" about frames it never saw. */
			const fade = fadeRowVerdict({ reads: o, rule: ruleInPage });
			await t.check(`${lk}: (0) no part the window holds fades (runs an opacity transition) in the frames from the open call to eight after the window settles and eight after the close gives it back`, fade.pass, fade.message);
			await t.check(`${lk}: (1) the page's own closes start with the app hidden where the page hides it, the control's never`,
				o.every((r) => r.hidden === pageHides) && c.every((r) => !r.hidden), `O55.solid.get() ${pageHides}; own ${o.map((r) => r.hidden).join(',')}; control ${c.map((r) => r.hidden).join(',')}`);
			const judge = async (row, pick) => {
				const ov = o.map(pick), cv = c.map(pick);
				const medBound = median(cv) + SLACK, capBound = Math.max(...cv) + CAP;
				const over = ov.filter((v) => v > capBound);
				const pass = median(ov) <= medBound && over.length === 0;
				t.log(`${lk}: ${row}: own ${JSON.stringify(ov)} (median ${median(ov)}), control ${JSON.stringify(cv)} (median ${median(cv)}, ${Math.min(...cv)}-${Math.max(...cv)}); median bound ${medBound.toFixed(1)}, cap ${capBound.toFixed(1)} ms`);
				await t.check(`${lk}: ${row}: median within the control's median plus two 60 Hz frames (33 ms), every close within the control's largest plus three (50 ms)`, pass,
					`own median ${median(ov)} ms (bound ${medBound.toFixed(1)}), largest ${Math.max(...ov)} ms (cap ${capBound.toFixed(1)}; ${over.length} of ${ov.length} over); control ${Math.min(...cv)}-${Math.max(...cv)} ms, median ${median(cv)}`);
			};
			await judge('(2) close frame 0', (r) => r.gaps[0]);
			await judge('(3) close frame 1', (r) => r.gaps[1]);
			await judge('(4) close() -> data-o55-open removed', (r) => r.gone);
		}
	}
}
