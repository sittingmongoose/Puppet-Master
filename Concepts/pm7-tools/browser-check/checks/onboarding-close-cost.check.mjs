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
// Per look (default Basic Dark, Glass Dark and Retro Dark: Retro and Basic draw Pip on the main thread, so a held frame
// shows there; Glass and NieR move on the compositor) and surface (--set sandbox=0|1, default the normal page):
// (1) the window opened with the app hidden in every judged close of the page's own arm (data-o55-solid) where the page
//     hides it (O55.solid.get() true), and never in the control's;
// (2) close frame 0: from the close (called at the start of an animation frame, as a press is answered) to the next
//     animation frame; (3) close frame 1: the frame after it; (4) close() -> html[data-o55-open] removed (the window
//     and its scrim have left and the app is awake). Each is within the control's range plus two 60 Hz frames (33 ms,
//     what separates a stall a person sees from main's close; pm-fo-lead 2026-11-30): the median of the page's own
//     closes and all but at most one of them at or under the control's largest plus 33 ms. The fix still paints the
//     app it did not draw while hidden in the close's first frame (about 10 ms on the RTX 3090, 25-50 ms on the GTX
//     1070 Ti and the P1000: a known FO-253 cost on weak GPUs, logged by the lead); the row does not excuse more.
// (0) no body child the window can hold and that is drawn at rest (opacity over 0, visible) has an opacity transition or
//     animation (the hide is opacity 0 since FO-253 close: one would fade the app back in under a fading scrim instead
//     of giving it back at once; a HUD at opacity 0 at rest does not change when the hide applies).
// --set looks=, closes= (5), reasons= (close: the close button's; close,done adds Done's close, which NieR folds into
// the Guided Tour's handoff, 66-nier-window.js). The cancel before the mount is onboarding-app-hidden's third cell.
// Logged: every close's first 6 frame gaps, both arms. Red on 4e74aef638 (page 5ffa1e41...: frame 0 holds the whole
// app's restyle) on the RTX 3090, the GTX 1070 Ti, the P1000 and the Mac M3; green on the fix and on main dd999be14f
// (00a9109b...: both arms are the same close there) on the 3090 and the Mac. On the 1070 Ti and the P1000 the fix is
// still red (the unpainted app's paint, above); main hides the app there too where its slow-computer rule says so.
import { muteSound, parkPointer, refreshRate } from '../helpers/quiet-page.mjs';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/* the slack over the control's largest: two 60 Hz frames, what separates a stall a person sees from main's close
   (pm-fo-lead, 2026-11-30). One frame of the display was tried first: the fix's close still paints the app it did not
   draw while hidden, about 10 ms on the RTX 3090 and 25-50 ms on the GTX 1070 Ti and the P1000, so one 120 Hz frame
   failed it on the 3090 with no stall to see. Fixed in milliseconds, not in the display's frames, so a 120 Hz display
   is not held to half of it. */
const SLACK = 2000 / 60;
const median = (a) => { const s = [...a].sort((x, y) => x - y); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/* one open and close in the page; solid: the page's own setting (null) or the control (false); reason: close()'s
   (undefined: the close button's; 'done': Done, which NieR folds) */
const CYCLE = ({ solid, reason }) => new Promise((resolve, reject) => {
	const O = window.O55, html = document.documentElement;
	const raf = ((O.motion && O.motion.real && O.motion.real.raf) || window.requestAnimationFrame).bind(window);
	O.solid.set(solid);
	O.ui.open();
	const t0 = performance.now();
	const ready = () => { const r = document.getElementById('pm-o55-onboarding'); return !!r && html.hasAttribute('data-o55-open') && !r.classList.contains('o55-opening') && !!r.querySelector('.o55-pane > .o55-layer[data-screen]'); };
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
				resolve({ hidden, gaps, gone: gone == null ? null : Math.round(gone - at) });
			};
			raf(() => { at = performance.now(); if (reason) O.ui.close(reason); else O.ui.close(); raf(tick); });
		})), 1500);
	};
	wait();
});

export default async function (t) {
	const looks = String(t.args.looks || 'basic-dark,glass-dark,retro-dark').split(',').filter(Boolean);
	/* --set reasons=close,done: also Done's close (NieR folds the window on it, 66-nier-window.js) */
	const reasons = String(t.args.reasons || 'close').split(',').filter(Boolean);
	const n = Math.max(1, Number(t.args.closes || 5));
	const W = 1920, H = 1080;
	await t.viewport(W, H);
	await muteSound(t.page);
	const f = await t.app.open();
	const ok = await f.waitForFunction(() => !!(window.O55 && O55.ui && O55.ui.open && O55.solid && window.PM_PAGES), null, { timeout: 60000 }).then(() => true, () => false);
	await t.check('page ready', ok, ok ? 'ok' : 'O55 never came up', { hard: true });
	await sleep(4000);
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
		/* the parts the window holds take no opacity transition or animation: the hide is opacity 0 since FO-253 close, so
		   one would fade the app in under a fading scrim instead of giving it back at once */
		const moving = await f.evaluate(() => [...document.body.children].filter((n) => n.id !== 'pm-o55-onboarding' && n.tagName !== 'SCRIPT').map((n) => {
			const cs = getComputedStyle(n);
			/* (one at opacity 0 or hidden at rest, a HUD shown only while it works, does not change when the hide applies) */
			if (Number(cs.opacity) === 0 || cs.visibility !== 'visible') return null;
			const props = cs.transitionProperty.split(',').map((x) => x.trim()), durs = cs.transitionDuration.split(',').map((x) => parseFloat(x) || 0);
			const tr = props.some((p, i) => (p === 'opacity' || p === 'all') && (durs[i % durs.length] || 0) > 0);
			const an = n.getAnimations().some((a) => a.effect && a.effect.getKeyframes().some((k) => 'opacity' in k));
			return tr || an ? (n.id || String(n.className || '') || n.tagName) + (tr ? ' transition ' + cs.transition : ' animation') : null;
		}).filter(Boolean));
		await t.check(`${look}: (0) no part the window holds that is drawn at rest fades its opacity (a transition or animation on it)`, moving.length === 0, moving.join('; ') || 'none');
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
					t.log(`${lk} ${arm} #${(arm === 'own' ? own : ctl).length}: ${r.error ? 'ERROR ' + r.error : `app hidden ${r.hidden}; frame gaps ${JSON.stringify(r.gaps.slice(0, 6))} ms; close() -> data-o55-open removed ${r.gone} ms`}`);
				}
			}
			const good = (a) => a.filter((r) => !r.error && r.gaps.length >= 2 && r.gone != null);
			const o = good(own), c = good(ctl);
			await t.check(`${lk}: every close measured (${n} each way)`, o.length === n && c.length === n, `own ${o.length}/${n}, control ${c.length}/${n}`);
			if (!o.length || !c.length) continue;
			await t.check(`${lk}: (1) the page's own closes start with the app hidden where the page hides it, the control's never`,
				o.every((r) => r.hidden === pageHides) && c.every((r) => !r.hidden), `O55.solid.get() ${pageHides}; own ${o.map((r) => r.hidden).join(',')}; control ${c.map((r) => r.hidden).join(',')}`);
			const judge = async (row, pick) => {
				const ov = o.map(pick), cv = c.map(pick);
				const bound = Math.max(...cv) + SLACK;
				const over = ov.filter((v) => v > bound);
				const pass = median(ov) <= bound && over.length <= 1;
				t.log(`${lk}: ${row}: own ${JSON.stringify(ov)} (median ${median(ov)}), control ${JSON.stringify(cv)} (${Math.min(...cv)}-${Math.max(...cv)}), bound ${bound.toFixed(1)} ms`);
				await t.check(`${lk}: ${row} within the dimmed-app close's range plus two 60 Hz frames (33 ms)`, pass,
					`own ${Math.min(...ov)}-${Math.max(...ov)} ms (median ${median(ov)}), control ${Math.min(...cv)}-${Math.max(...cv)} ms, bound ${bound.toFixed(1)} ms; ${over.length} of ${ov.length} over`);
			};
			await judge('(2) close frame 0', (r) => r.gaps[0]);
			await judge('(3) close frame 1', (r) => r.gaps[1]);
			await judge('(4) close() -> data-o55-open removed', (r) => r.gone);
		}
	}
}
