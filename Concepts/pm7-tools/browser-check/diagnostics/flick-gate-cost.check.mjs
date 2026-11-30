// R150 P1 (diagnostic, asserts nothing about speed): what one wheel tick costs the Settings document's flick gate,
// counted in the page — subtree queries and box reads inside the dispatch of a wheel event, per tick, on a chapter whose
// gate refuses (the warm case the read measured as W1).
//   browser-check run diagnostics/flick-gate-cost.check.mjs --set page=<build> --set out=<file.json>
//   --set domain=code --set ticks=10 --set dy=120 --set settle=2500
// A synthetic WheelEvent is dispatched on the section under the view's centre: the product's listener runs (it does not
// check isTrusted), its guards pass, and the gate answers. preventDefault on an untrusted event scrolls nothing, so the
// document stands still and every tick meets the same position — that is the point: the gate's own decision, repeated.
// Counted only inside the dispatch, so the page's other work is not attributed to the tick.
import { writeFileSync } from 'node:fs';

const PROBE = () => {
	const C = window.__fgc = { armed: false, qs: 0, qsa: 0, rect: 0, gcs: 0 };
	const qs = Element.prototype.querySelector;
	Element.prototype.querySelector = function (s) { if (C.armed) C.qs++; return qs.call(this, s); };
	const qsa = Element.prototype.querySelectorAll;
	Element.prototype.querySelectorAll = function (s) { if (C.armed) C.qsa++; return qsa.call(this, s); };
	const rect = Element.prototype.getBoundingClientRect;
	Element.prototype.getBoundingClientRect = function () { if (C.armed) C.rect++; return rect.call(this); };
	const gcs = window.getComputedStyle;
	window.getComputedStyle = function (...a) { if (C.armed) C.gcs++; return gcs.apply(this, a); };
	window.__fgcTick = (dy) => {
		const sc = document.querySelector('#pm-settings-root #settings-document');
		if (!sc) return null;
		const box = sc.getBoundingClientRect();
		const sections = [...sc.querySelectorAll('.settings-section')];
		const at = sections.find((s) => { const b = s.getBoundingClientRect(); return b.top <= box.top + box.height / 2 && b.bottom >= box.top + box.height / 2 && !s.closest('details:not([open])'); }) || sc;
		const before = sc.scrollTop;
		C.qs = C.qsa = C.rect = C.gcs = 0; C.armed = true;
		const e = new WheelEvent('wheel', { deltaY: dy, deltaX: 0, deltaMode: 0, cancelable: true, bubbles: true });
		const sent = at.dispatchEvent(e);
		C.armed = false;
		return { qs: C.qs, qsa: C.qsa, rect: C.rect, gcs: C.gcs, prevented: e.defaultPrevented, cancelable: e.cancelable, top: before, after: sc.scrollTop, target: at.className || at.id || at.tagName };
	};
};

export default async function (t) {
	const domain = t.args.domain || 'code', ticks = Number(t.args.ticks || 10), dy = Number(t.args.dy || 120), settle = Number(t.args.settle || 2500);
	const f = await t.app.open();
	await t.page.waitForTimeout(800);
	await f.locator('#tab-settings').click();
	await t.settle();
	await f.locator(`#pm-settings-root .domain-link[data-domain="${domain}"]`).first().click();
	await f.waitForFunction((d) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === d, domain);
	await t.page.waitForTimeout(settle);
	await f.evaluate(PROBE);
	/* a warm chapter: wheel down until no page is left unmounted, so the gate has nothing cold to find. A wheel over a
	   fresh Code & Tools is cold (7 placeholders below the first view), so the first position cannot measure the
	   refused gate the read measured as W1. */
	const readState = () => f.evaluate(() => {
		const sc = document.querySelector('#pm-settings-root #settings-document');
		const gate = typeof window.PM_O55FS_FLICK === 'function' ? window.PM_O55FS_FLICK() : null;
		return sc ? { view: Math.round(sc.clientHeight), top: Math.round(sc.scrollTop), range: Math.round(sc.scrollHeight - sc.clientHeight), cold: sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length, sections: sc.querySelectorAll('.settings-section').length, gate } : null;
	});
	let state = await readState();
	await t.check('R150 P1 cost: a Settings chapter is in view with rows to wheel over', !!state && state.view > 0 && state.range > state.view, state ? `${JSON.stringify(state)}` : 'no document');
	if (!state) return;
	for (let pass = 0; pass < 4 && state.cold > 0; pass++) {
		const to = Math.min(state.range, Math.round(state.range * (0.25 + 0.2 * pass)));
		await f.evaluate((top) => { const sc = document.querySelector('#pm-settings-root #settings-document'); sc.scrollTo({ top, behavior: 'instant' }); }, to);
		await t.page.waitForTimeout(settle);
		state = await readState();
		t.log(`R150 P1 cost: after a scroll to ${to} px, ${state.cold} unmounted page(s) left`);
	}
	/* the last placeholders mount only behind a wheel (FO-245 r6): real wheel input down the chapter, then the end, where
	   no skipped section is within a view of the view any more — a chapter with nothing cold in reach, the read's W1 */
	if (t.args.warm !== 'scroll') {
		for (let i = 0; i < 14; i++) { await t.page.mouse.wheel(0, 900); await t.page.waitForTimeout(110); }
		await t.page.waitForTimeout(settle);
		await f.evaluate(() => { const sc = document.querySelector('#pm-settings-root #settings-document'); sc.scrollTo({ top: sc.scrollHeight - sc.clientHeight, behavior: 'instant' }); });
		await t.page.waitForTimeout(settle);
		state = await readState();
		t.log(`R150 P1 cost: after real wheels to the end, ${state.cold} unmounted page(s) left`);
	}
	t.log(`R150 P1 cost: the chapter is read at scrollTop ${state.top} of ${state.range} px, with ${state.cold} unmounted page(s) and the gate ${JSON.stringify(state.gate)}`);
	const rows = [];
	for (let i = 0; i < ticks; i++) {
		const r = await f.evaluate((d) => window.__fgcTick(d), dy);
		if (!r) break;
		rows.push({ i: i + 1, ...r });
	}
	for (const r of rows) t.log(`R150 P1 cost tick ${r.i}: qs ${r.qs}, qsa ${r.qsa}, rect ${r.rect}, getComputedStyle ${r.gcs}; prevented ${r.prevented}; scrollTop ${r.top} -> ${r.after} (${r.target})`);
	/* the read's W1 case: the gate refuses, so no tick is the page's; report the per-tick cost after the first */
	const warm = rows.length > 1 && rows.every((r) => r.prevented === false);
	const after = rows.slice(1);
	const mean = (k) => after.length ? Math.round(after.reduce((n, r) => n + r[k], 0) / after.length * 10) / 10 : -1;
	const sum = (k) => rows.reduce((n, r) => n + r[k], 0);
	const out = { page: t.args.page || null, domain, dy, ticks: rows.length, warm, first: rows[0] || null, perTickMeanAfterFirst: { qs: mean('qs'), qsa: mean('qsa'), rect: mean('rect'), gcs: mean('gcs') }, total: { qs: sum('qs'), qsa: sum('qsa'), rect: sum('rect'), gcs: sum('gcs') }, rows, state };
	if (t.args.out) { writeFileSync(t.args.out, JSON.stringify(out, null, 2)); t.log(`R150 P1 cost: written to ${t.args.out}`); }
	await t.check('R150 P1 cost: the chapter was warm, so every tick was the browser\'s (the case the read measured)', warm, `${rows.filter((r) => r.prevented).length} of ${rows.length} tick(s) cancelled`);
	await t.check('R150 P1 cost: the table is in the log', rows.length >= 2, `${rows.length} tick(s), mean after the first: qs ${mean('qs')}, qsa ${mean('qsa')}, rect ${mean('rect')}, getComputedStyle ${mean('gcs')}`);
}
