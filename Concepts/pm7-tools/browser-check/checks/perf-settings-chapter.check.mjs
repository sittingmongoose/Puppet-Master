// A Settings chapter switch builds and shows the new chapter without work that can wait (FO-196, the cost part; lane U,
// 2026-11-14). On main 9bfa159274 the old chapter stayed on screen 90-830 ms after the release (median 143 ms on an
// RTX 3080) while one task built the new chapter and the next frame styled and laid it out. Two parts of that are
// work the first frame does not need, and each is judged here by what runs when, not by a time (times differ by host):
//   unlock   a chapter is drawn new on every visit, so content-visibility's remembered sizes never helped: every far
//            section was a 460 px placeholder, Code & Tools' Terminal look (49 rows, 3,494 px) landed inside Chrome's
//            margin of the screen and was styled and laid out in the first frame, then skipped again in the next. Judged:
//            no section of an arrival turns relevant and is skipped again within a second ("one-frame unlocks").
//   release  the hover tags of the removed chapter (about 2,000 nodes) were walked in the build task's microtasks.
//            Judged: the controller's cleanupRemoved does not run before that frame, and the old chapter's tagged nodes
//            have let go of their tags by that collection (after the initial 2.5 s settle and the wait for the fill's own
//            completion, R97 #6).
// "First painted frame": a message posted from the first animation frame that has the new chapter arrives once that
// frame's style, layout, paint and commit are over on the main thread. Each switch is a real held press on the chapter
// list (down, 90 ms, up); Settings acts on the click. Logged per switch, not judged: release -> painted, the build task
// ("finish" in the long animation frames), elements built.
//
// Navigation saves immediately, as on main (C3 retired by the owner, 2026-11-18). Save counts are logged, and the
// Project-switch/restore-all guards retain the correctness checks.
// Looks: Basic Dark, Friendly Light, Retro Dark, Glass Dark, NieR Light by default (`--set looks=a,b`, or `all` for ten), each
// set through Settings' Theme rows and guarded as painted (helpers/settings-look.mjs). Switches: General, AI & Providers
// and Code & Tools, both ways (`--set seq=a:b,...`). Both surfaces (`--set sandbox=0` and `1`). `--set motion=reduce`
// runs under Reduced Motion. `--set appReduce=1` exercises the app preference; combine with `motion=reduce` to cover both sources in More options.
// `--set settle=<ms>` waits after each look change (default 4000).
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { mkdirSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { pageHref, sourcePage } from '../helpers/page-path.mjs';
import { press as pointerPress } from '../helpers/press.mjs';
import { setLookBySetting, guardPaintedLook } from '../helpers/settings-look.mjs';
import { muteSound } from '../helpers/quiet-page.mjs';
import { lookFilter } from '../helpers/look-filter.mjs';
import { endTraceRecorder, endTraceReport } from '../helpers/end-trace.mjs';
import { decodePng } from '../../../onboarding/opus-5.5/tools/pm7_parity_png.mjs';

const ALL = ['basic-light', 'basic-dark', 'friendly-light', 'friendly-dark', 'glass-light', 'glass-dark', 'retro-light', 'retro-dark', 'nier-light', 'nier-dark'];
const LOOKS = ['basic-dark', 'friendly-light', 'retro-dark', 'glass-dark', 'nier-light'];
const SEQ = 'general:code,code:ai,ai:general,general:ai,ai:code,code:general';

/* the page-side probe, installed once per page */
const PROBE = () => {
	if (window.__psc) return true;
	const root = document.getElementById('pm-settings-root');
	const sig = () => { const b = root.querySelector('#workspace-stage [data-workspace-block]'); return b ? b.getAttribute('data-workspace-block') : ''; };
	const rows = () => root.querySelectorAll('#workspace-stage .setting-row').length;
	const P = window.__psc = { on: false, sig, cv: [], saves: [], cleanups: [], loaf: [], frame: 0 };
	/* SETCHAPTER-ROWCOUNT-FIRST-RAF: the first frame's row count is read after every callback that can still change that
	   frame, not in this probe's own animation-frame callback, where a page callback queued after it in the same frame
	   (the chapter is committed in the click task, so anything it asks a frame for runs after this tick) would add rows
	   that are painted but not counted. A ResizeObserver callback runs after every animation-frame callback of the frame
	   and after its layout, just before paint, and observers report in the order they were made: so the probe makes a
	   fresh observer in the first frame's tick (later than any the page made in the commit) on a 1 px mark of its own,
	   whose first observation reports in that same frame, reads the count there and again in a microtask after it. The
	   tick's own read is logged only; a frame whose end read is missing is not judged as a first screen. */
	const mark = document.createElement('div');
	mark.setAttribute('aria-hidden', 'true');
	mark.style.cssText = 'position:fixed;left:-4px;top:0;width:1px;height:1px;visibility:hidden;pointer-events:none;contain:strict';
	document.documentElement.appendChild(mark);
	const tick = () => {
		P.frame++;
		if (P.on && !P.first && sig() !== P.old) {
			P.first = performance.now();
			P.rowsRaf = rows();
			const frame = P.frame, ro = new ResizeObserver(() => {
				ro.disconnect();
				if (!P.on || P.frame !== frame) return;
				P.rows1 = rows(); P.rows1At = 'frame end';
				queueMicrotask(() => { if (P.frame === frame) P.rows1 = rows(); });
			});
			ro.observe(mark);
			const mc = new MessageChannel(); mc.port1.onmessage = () => { P.painted = performance.now(); }; mc.port2.postMessage(0);
		}
		requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
	window.addEventListener('click', (e) => { if (P.on && !P.click) P.click = e.timeStamp; }, true);
	new MutationObserver(() => { if (P.on && !P.commit && sig() !== P.old) P.commit = performance.now(); }).observe(root, { childList: true, subtree: true });
	document.addEventListener('contentvisibilityautostatechange', (e) => {
		if (!P.on) return;
		const s = e.target; P.cv.push({ t: performance.now(), id: s.getAttribute('data-section-id') || String(s.className).split(' ')[0], skipped: e.skipped });
	}, true);
	const tome = window.PM7_SETTINGS_TOME;
	if (tome && typeof tome.save === 'function') {
		const save = tome.save;
		tome.save = function (snap) { if (P.on) P.saves.push({ t: performance.now(), domain: snap && snap.domain }); return save.apply(this, arguments); };
	}
	const hover = window.PM_HOVER_TAG_CONTROLLER;
	if (hover && typeof hover.cleanupRemoved === 'function') {
		const cleanup = hover.cleanupRemoved;
		/* only a walk of the leaving chapter counts (a part removed at the press, a popout or a tag of the pressed link, may
		   be walked in idle time during the hold). R97 #4: a walk is the leaving chapter's when the chapter has changed and
		   its root was a node of the old stage (ARM keeps them all) or holds the old block, not only when it holds one of
		   the six sampled tagged nodes: a walk of another part of the old chapter counts too. */
		hover.cleanupRemoved = function (r) {
			if (P.on && r && r.nodeType === 1 && P.leaving && sig() !== P.old
				&& (P.leaving.has(r) || (P.oldBlock && r.contains(P.oldBlock)) || (P.tagged || []).some((n) => r.contains(n)))) P.cleanups.push(performance.now());
			return cleanup.apply(this, arguments);
		};
	}
	try { new PerformanceObserver((l) => { if (P.on) for (const e of l.getEntries()) for (const s of e.scripts || []) if (s.sourceFunctionName === 'finish') P.loaf.push(s.duration); }).observe({ type: 'long-animation-frame' }); } catch (e) { /* none */ }
	return true;
};
/* before a press: forget the last switch, remember a few tagged nodes of the chapter that is about to leave */
const ARM = () => {
	const P = window.__psc;
	Object.assign(P, { on: true, cv: [], saves: [], cleanups: [], loaf: [], click: 0, commit: 0, first: 0, painted: 0, rows1: 0, rowsRaf: 0, rows1At: '', old: P.sig() });
	const stage = document.querySelector('#workspace-stage');
	P.leaving = new WeakSet(stage ? [...stage.querySelectorAll('*')] : []);
	P.oldBlock = stage ? stage.querySelector('[data-workspace-block]') : null;
	const bound = stage ? [...stage.querySelectorAll('[data-pm-hover-bound="true"]')] : [];
	P.tagged = bound.slice(0, 6); P.taggedAll = bound.length;
	return { old: P.old, tagged: P.tagged.length };
};
const COLLECT = () => {
	const P = window.__psc; P.on = false;
	const rel = (x) => (x && P.click ? Math.round(x - P.click) : null);
	/* a section that turned relevant and was skipped again within a second */
	const unlocks = [];
	for (const a of P.cv) {
		if (a.skipped) continue;
		const back = P.cv.find((b) => b.id === a.id && b.skipped && b.t > a.t && b.t - a.t < 1000);
		if (back && !unlocks.includes(a.id)) unlocks.push(a.id);
	}
	const stage = document.querySelector('#workspace-stage');
	const domain = (document.querySelector('#pm-settings-root .domain-link.active') || {}).dataset?.domain || '';
	return {
		to: domain, clickToPainted: rel(P.painted), commit: rel(P.commit), build: P.loaf.length ? Math.round(P.loaf[0]) : null,
		elements: stage ? stage.getElementsByTagName('*').length : 0, unlocks,
		savesBeforePaint: P.saves.filter((s) => P.painted && s.t < P.painted).length,
		savedPlace: P.saves.filter((s) => s.domain === domain).length,
		cleanupsBeforePaint: P.cleanups.filter((c) => P.painted && c < P.painted).length, walks: P.cleanups.length,
		/* null when the first frame's end read did not happen (SETCHAPTER-ROWCOUNT-FIRST-RAF): not judged as a first screen */
		rowsFirst: P.rows1At === 'frame end' ? P.rows1 : null, rowsRaf: P.rowsRaf || 0, rowsEnd: stage ? stage.querySelectorAll('.setting-row').length : 0,
		pendingLeft: document.querySelectorAll('#workspace-stage [data-o55-fill="pending"]').length,
		/* The rendered workspace model includes both placement and hand-authored rows (R97 check 2). */
		missing: (() => {
			const body = document.querySelector('#workspace-stage [data-continuous-workspace-body][data-workspace-mounted="true"]');
			const ws = body && body.dataset.continuousWorkspaceBody;
			const model = (window.PM12_DATA?.domains || []).flatMap(d => d.workspaces || []).find(w => w.id === ws);
			/* Managers compose their own bound controls; only plain workspaces render these setting-row IDs. */
			const sections = model?.type === 'settings' && !model.virtualAllSettings ? model.sections || [] : [];
			const want = [...new Set(sections.flatMap(s => Array.isArray(s.settings) ? s.settings.map(st => st.id) : []))];
			return { ws, want: want.length, gone: want.filter((id) => !body.querySelector(`[id="setting-${CSS.escape(id)}"]`)).slice(0, 6) };
		})(),
		dupIds: (() => { const ids = [...document.querySelectorAll('#workspace-stage [id^="setting-"]')].map((n) => n.id); return ids.length - new Set(ids).size; })(),
		taggedStill: (P.tagged || []).filter((n) => !n.isConnected && n.getAttribute('data-pm-hover-bound') === 'true').length,
		tagged: (P.tagged || []).length, taggedAll: P.taggedAll || 0
	};
};
/* C1's first-screen row over the Code & Tools arrivals (exported for tools/settings-chapter.selftest.mjs). A row whose
   first-frame count was not read at that frame's end cannot show a first screen (SETCHAPTER-ROWCOUNT-FIRST-RAF). */
export function firstScreenVerdict(code) {
	const unread = code.filter((r) => typeof r.rowsFirst !== 'number');
	const whole = code.filter((r) => typeof r.rowsFirst === 'number' && r.rowsEnd > 0 && r.rowsFirst >= r.rowsEnd);
	const detail = [
		...unread.map((r) => `${r.pair}: the first frame's row count was not read at that frame's end (${r.rowsRaf ?? '?'} at its first animation-frame callback)`),
		...whole.map((r) => `${r.pair}: all ${r.rowsEnd} rows were built for the first frame`)
	].join('; ');
	return { ok: code.length > 0 && !unread.length && !whole.length, detail: detail || (code.length ? '' : 'no arrival at Code & Tools'), unread: unread.length, whole: whole.length };
}
const ACTIVE = () => (document.querySelector('#pm-settings-root .domain-link.active') || {}).dataset?.domain || '';

export async function press(t, f, domain, { waitForHoverTags = false } = {}) {
	const qualify = async () => {
		// PM7PERF-SETCHAPTER-HOVER-SAMPLE-UNQUALIFIED: tags bind on real hover intent. The stock walk never hovered
		// the leaving chapter's controls, so the AI chapter reached the press with zero bound tags and the sample
		// abstained (astra-max-15: an ordinary mouse hover opened a real outgoing control tip before the same chapter
		// presses and both pages passed 17/17). Hover a real control of the current chapter first; the bounded wait
		// and the explicit missing-witness row stay.
		const control = f.locator('#workspace-stage .setting-row :is(button, input, select, textarea, [role="switch"], [role="slider"], [role="checkbox"])').first();
		if (await control.count()) {
			const cb = await control.boundingBox();
			if (cb) {
				await t.page.mouse.move(Math.round(cb.x + cb.width / 2), Math.round(cb.y + cb.height / 2), { steps: 4 });
				await t.page.waitForTimeout(350);
			}
		}
		// The page binds tags in idle batches. Give the chapter a chance to bind a real tag before sampling it.
		try {
			await f.locator('#workspace-stage [data-pm-hover-bound="true"]').first().waitFor({ state: 'attached', timeout: 10000 });
		} catch (error) {
			if (error.name !== 'TimeoutError') throw error;
			// ARM may still find tags that appear as the pointer moves to the chapter link.
		}
	};
	const aim = async () => {
		const box = await f.locator(`#pm-settings-root .domain-link[data-domain="${domain}"]`).first().boundingBox();
		if (!box) throw new Error(`no chapter link for ${domain}`);
		await t.page.mouse.move(Math.round(box.x + Math.min(box.width / 2, 60)), Math.round(box.y + box.height / 2));
		await t.page.waitForTimeout(300);
		return f.evaluate(ARM);
	};
	if (waitForHoverTags) await qualify();
	let armed = await aim();
	if (waitForHoverTags && !armed.tagged) {
		// The first tag can arrive late or disappear as the pointer leaves the control. Qualify and sample once more
		// before pressing. A second miss remains an explicit missing witness.
		await qualify();
		armed = await aim();
	}
	await t.page.mouse.down(); await t.page.waitForTimeout(90); await t.page.mouse.up();
	return armed;
}

/* R89 P1: a chapter chosen right before a Project change is kept by the Project it was chosen in. The other Project is
   picked from the title bar's own menu row in the moment the new chapter is committed, before any frame or idle time,
   while the place's save (deferred to after the first frame) still waits. */
const PROJECT_NOW = () => window.PM_ACTIVE_PROJECT_ID || (document.querySelector('#projectMenu .pm6-tb-menu-item.is-selected[data-project]') || {}).dataset?.project || '';
const ARM_SWITCH = (to) => {
	const root = document.getElementById('pm-settings-root');
	const mo = new MutationObserver(() => {
		const link = root.querySelector('.domain-link.active');
		if (!link || link.dataset.domain !== 'code') return;
		mo.disconnect();
		const row = document.querySelector(`#projectMenu .pm6-tb-menu-item[data-project="${to}"]`);
		window.__pscSwitched = row ? (row.click(), performance.now()) : -1;
	});
	mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
	window.__pscSwitched = 0;
};
const STORED = (project) => { try { const v = localStorage.getItem('pm7:settings:tome-tabs:v1:' + encodeURIComponent(project)); return v ? (JSON.parse(v).domain || '') : null; } catch (e) { return undefined; } };
async function projectRow(t, f, surface) {
	const a = await f.evaluate(PROJECT_NOW);
	const b = await f.evaluate((a0) => { const rows = [...document.querySelectorAll('#projectMenu .pm6-tb-menu-item[data-project]')].map((r) => r.dataset.project).filter((p) => p && p !== a0); return rows.includes('harbor') ? 'harbor' : rows[0] || ''; }, a);
	if (!a || !b) { await t.check(`${surface}: could judge: two Projects in the title bar (${a || '-'}, ${b || '-'})`, false, 'no second Project'); return; }
	await f.evaluate(PROBE);
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(2500);
	await f.evaluate(ARM_SWITCH, b);
	await press(t, f, 'code');
	await f.waitForFunction(() => window.__pscSwitched !== 0, null, { timeout: 5000 }).catch(() => {});
	await t.page.waitForTimeout(300);
	const now = await f.evaluate(PROJECT_NOW), stored = await f.evaluate(STORED, a);
	t.log(`${surface}: chose Code & Tools in ${a}, then ${b} in the same moment: now in ${now}; ${a}'s stored chapter: ${stored}`);
	await t.check(`${surface}: the Project changed to ${b} right after the chapter was chosen`, now === b, `still in ${now}`);
	if (stored !== undefined) await t.check(`${surface}: ${a}'s stored record names Code & Tools at once after the switch away`, stored === 'code', `${a} stores ${stored}`);
	await t.page.waitForTimeout(1500);
	await f.evaluate((p) => { const r = document.querySelector(`#projectMenu .pm6-tb-menu-item[data-project="${p}"]`); if (r) r.click(); }, a);
	await t.page.waitForTimeout(2500);
	/* a Project reload opens Settings on its Home (the saved record keeps no "home"); the chapter it keeps is its place */
	const back = await f.evaluate(() => (window.PM12_KIMI && PM12_KIMI.getState ? PM12_KIMI.getState().domain : '') || '');
	await t.check(`${surface}: back in ${a}, Settings' place is Code & Tools`, back === 'code', `its place is ${back || 'none'}`);
}

/* R90 P1: accept the existing Reset all confirmation at chapter commit, then verify the accepted values,
   history/rollback maps and reading place survive reload. Navigation must already be saved eagerly, as on main
   (owner decision: C3 retired). The old deferred-save pages remain useful negative fixtures for this guard. */
const ARM_RESTORE = (id) => {
	const tome = window.PM7_SETTINGS_TOME, root = document.getElementById('pm-settings-root');
	const R = window.__pscRestore = { accepted: false, result: null, saves: [] };
	const save = tome.save, restore = tome.restoreProjectDefaults;
	tome.save = function (snap) { R.saves.push(snap && snap.domain); return save.apply(this, arguments); };
	tome.restoreProjectDefaults = function () {
		/* SETCHAPTER-RESTORE-PENDING-AT-TRANSACTION: acceptance reaches the transaction through o55AfterPaint (a frame,
		   then a timer), so what the row needs is judged here, at the transaction's start, not only at acceptance: Code
		   is still the chapter, its rows are still pending (the switch has not finished), and its place is saved. */
		R.atTransaction = {
			domain: root.querySelector('.domain-link.active')?.dataset.domain || '',
			pending: root.querySelectorAll('#workspace-stage [data-o55-fill="pending"]').length,
			saved: R.saves.includes('code')
		};
		R.before = tome.projectSnapshot(tome.project().id);
		R.result = restore.apply(this, arguments);
		R.restored = tome.projectSnapshot(tome.project().id);
		return R.result;
	};
	const mo = new MutationObserver(() => {
		if (root.querySelector('.domain-link.active')?.dataset.domain !== 'code') return;
		mo.disconnect();
		window.PM12_KIMI.dispatchAction('pm51-all-reset');
		const button = document.querySelector('.overlay [role="dialog"][aria-label="Reset every setting to its default?"] button[type="submit"]');
		R.eagerAtAccept = R.saves.includes('code');
		const s = window.PM12_KIMI.getState();
		R.place = { domain: s.domain, workspace: s.workspace, activeSection: s.activeSection };
		R.changedAtAccept = !!s.changed[id] && s.settings[id] === 20;
		if (button) { R.accepted = true; button.click(); }
	});
	mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
	R.stop = () => { mo.disconnect(); tome.save = save; tome.restoreProjectDefaults = restore; };
};
/* R97 #6: after the switch's settle, wait for the fill's own completion, not a fixed cap on the whole sequence. The
   product starts its idle fill 450 ms after the commit, gives each section its own 1 s timeout and parks the job while a
   drag is held, so a correct fill on a busy host or behind a long stall can still be pending at any fixed deadline. The
   wait ends when no row list is pending ('done'); when the pending count has not fallen for `quiet` ms ('stalled': the fill
   stopped, with `dragged` when a drag class was on the body at any step); or at `cap` ms while still falling ('deadline':
   the host was too slow to finish, which says nothing about a missing row). Polled on a 100 ms timer, not every frame. */
const FILL_LIMITS = { quiet: 15000, cap: 90000 };
const FILL_WAIT = ({ quiet, cap }) => new Promise((done) => {
	const pending = () => document.querySelectorAll('#workspace-stage [data-o55-fill="pending"]').length;
	const drag = () => ['pm-resizing', 'pm-ab-dragging', 'pmw-dragging', 'pmu-pointer-op', 'pm7u-pointer-op'].some((c) => document.body && document.body.classList.contains(c));
	const t0 = performance.now();
	let n = pending(), last = t0, dragged = drag();
	const end = (state, now, m) => done({ state, pending: m, waited: Math.round(now - t0), lastProgress: Math.round(last - t0), dragged });
	const step = () => {
		const now = performance.now(), m = pending();
		if (drag()) dragged = true;
		if (m !== n) { n = m; last = now; }
		if (m === 0) return end('done', now, m);
		if (now - last >= quiet) return end('stalled', now, m);
		if (now - t0 >= cap) return end('deadline', now, m);
		setTimeout(step, 100);
	};
	step();
});
/* The completeness rows (exported for tools/settings-chapter.selftest.mjs). R97 #6: an arrival whose fill did not finish
   is reported as such (stopped, or still filling at the cap), apart from the rows a finished fill left out; row ids drawn
   twice are wrong either way. */
export function arrivalVerdict(rows) {
	const unfinished = rows.filter((r) => r.fill && r.fill.state !== 'done');
	const finished = rows.filter((r) => !r.fill || r.fill.state === 'done');
	const left = finished.filter((r) => r.pendingLeft > 0 || (r.missing && r.missing.gone.length) || (r.to === 'code' && !(r.missing && r.missing.want)));
	const doubled = rows.filter((r) => r.dupIds > 0);
	const why = (f) => f.state === 'stalled'
		? `the fill stopped: no list filled for ${Math.round((f.waited - f.lastProgress) / 1000)} s with ${f.pending} still pending${f.dragged ? ' (a drag was held)' : ''}`
		: `still filling at the ${Math.round(f.waited / 1000)} s cap with ${f.pending} lists pending (a deadline, not a missing row)`;
	return [
		{ name: 'each arrival\'s fill finished (no row list left pending)', ok: !unfinished.length, detail: unfinished.map((r) => `${r.pair}: ${why(r.fill)}`).join('; ') },
		{ name: 'after each arrival every row in the rendered workspace model is drawn, once', ok: !left.length && !doubled.length,
			detail: [...left.map((r) => `${r.pair}: ${r.pendingLeft} row lists still pending, missing ${r.missing ? r.missing.gone.join(', ') || 'none' : '?'} of ${r.missing ? r.missing.want : '?'} modeled on ${r.missing ? r.missing.ws : '?'}`),
				...doubled.map((r) => `${r.pair}: ${r.dupIds} duplicate row ids`)].join('; ') + (unfinished.length ? ` (not judged for missing rows: ${unfinished.map((r) => r.pair).join(', ')}, whose fill did not finish)` : '') }
	];
}
/* The release rows (exported for tools/settings-chapter.selftest.mjs). R97 #4: both rows pass vacuously when nothing of
   the leaving chapter was sampled or no walk of it was seen, so each switch must have sampled tagged nodes of the leaving
   chapter and seen at least one walk of that chapter by collection; then no such walk may come before the new chapter's
   first frame, and the sampled nodes must have let go of their tags. */
export function hoverVerdict(rows) {
	const unsampled = rows.filter((r) => !(r.tagged > 0));
	const unwalked = rows.filter((r) => r.tagged > 0 && !(r.walks > 0));
	const walked = rows.filter((r) => r.cleanupsBeforePaint > 0);
	const kept = rows.filter((r) => r.taggedStill > 0);
	return [
		{ name: 'could judge the old chapter\'s hover tags: every switch sampled tagged nodes of the leaving chapter and saw a walk of it by collection', ok: rows.length > 0 && !unsampled.length && !unwalked.length,
			detail: [...unsampled.map((r) => `${r.pair}: no tagged node of the leaving chapter was sampled`), ...unwalked.map((r) => `${r.pair}: no walk of the leaving chapter was seen`)].join('; ') || (rows.length ? '' : 'no switch') },
		{ name: 'the old chapter\'s hover tags are not walked before the new chapter\'s first frame', ok: !walked.length, detail: walked.map((r) => `${r.pair}: ${r.cleanupsBeforePaint} walk(s)`).join('; ') },
		{ name: 'the old chapter\'s tagged nodes let go of their tags by collection after the fill\'s completion wait', ok: !kept.length, detail: kept.map((r) => `${r.pair}: ${r.taggedStill} of ${r.tagged}`).join('; ') }
	];
}
/* FO-245: judge the compositor's CDP screencast. The DOM can be filled while the compositor still shows only the
   background. Read edge detail (text, rules, controls) so that even a bright Glass gradient cannot stand in for rows.
   The settled view identifies the occupied destination bands. Each quarter must retain 30% of its reference detail.
   Sixteen narrower bands catch local blanks with a background-level cutoff that tolerates ordinary shifts in detail.
   Compare the chapter's pre-input frames with the source view, then compare against the destination from input time.
   FO-248P: a frame after the input still identical to the source view (under FLING_FILM.held of its pixels changed) is
   the view held while the page works, not a blank (flingFilm). */
export const FLING_FILM = { bands: 16, inset: 24, edge: 24, floor: 0.01, blank: 0.008, keep: 0.3, held: 0.002, endTolerance: 3, rim: 4, width: 960, height: 540, entrance: { ms: 220, shift: 4, fade: 0.1, resample: 0.5, empty: 0.001, line: 0.6 } };
export async function filmFling(client) {
	const frames = [];
	const on = (ev) => {
		client.send('Page.screencastFrameAck', { sessionId: ev.sessionId }).catch(() => {});
		frames.push({ wall: ev.metadata.timestamp * 1000, png: Buffer.from(ev.data, 'base64') });
	};
	client.on('Page.screencastFrame', on);
	await client.send('Page.startScreencast', { format: 'png', everyNthFrame: 1, maxWidth: FLING_FILM.width, maxHeight: FLING_FILM.height });
	return { frames, async stop() { await client.send('Page.stopScreencast').catch(() => {}); client.off('Page.screencastFrame', on); return frames.slice().sort((a, b) => a.wall - b.wall); } };
}
/* each band's detail: the share of its pixels with a luminance step of FLING_FILM.edge or more to the right or below */
export function filmBands(img, rect, bands = FLING_FILM.bands, T = FLING_FILM.edge, pad = 0) {
	const h = (rect.y1 - rect.y0) / bands, out = [], w = img.width, d = img.data;
	const lum = (x, y) => { const i = (y * w + x) * 4; return 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; };
	for (let k = 0; k < bands; k++) {
		const y0 = Math.max(rect.y0, rect.y0 + Math.round(k * h) - pad), y1 = Math.min(rect.y1, rect.y0 + Math.round((k + 1) * h) + pad);
		let n = 0, edges = 0;
		for (let y = y0; y < y1 - 1; y++) for (let x = rect.x0; x < rect.x1 - 1; x++) {
			const l = lum(x, y);
			n++; if (Math.abs(l - lum(x + 1, y)) >= T || Math.abs(l - lum(x, y + 1)) >= T) edges++;
		}
		out.push(n ? +(edges / n).toFixed(4) : 0);
	}
	return out;
}
export function rimDetail(img, box, sx, sy, card, T = FLING_FILM.edge) {
	const w = img.width, d = img.data, lum = (x, y) => { const i = (y * w + x) * 4; return 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; };
	const x0 = Math.round((box.x + card.x0) * sx), x1 = Math.round((box.x + card.x1) * sx), y0 = Math.round((box.y + card.y0) * sy), y1 = Math.round((box.y + card.y1) * sy), h = Math.round(FLING_FILM.rim * sx);
	const left = Math.max(0, Math.round(box.x * sx)), top = Math.max(0, Math.round(box.y * sy)), right = Math.min(w, Math.round((box.x + box.width) * sx)) - 1, bottom = Math.min(img.height, Math.round((box.y + box.height) * sy)) - 1;
	let n = 0, edges = 0;
	for (const [a, b, c, e] of [[x0 - h, x1 + h, y0 - h, y0 + h], [x0 - h, x1 + h, y1 - h, y1 + h], [x0 - h, x0 + h, y0 + h, y1 - h], [x1 - h, x1 + h, y0 + h, y1 - h]])
		for (let y = Math.max(top, c); y < Math.min(bottom, e); y++) for (let x = Math.max(left, a); x < Math.min(right, b); x++) {
			const l = lum(x, y);
			n++; if (Math.abs(l - lum(x + 1, y)) >= T || Math.abs(l - lum(x, y + 1)) >= T) edges++;
		}
	return n ? edges / n : 0;
}
export function domBands({ bands, inset, line, sourceTop }) {
	const sc = document.querySelector('#pm-settings-root #settings-document');
	if (!sc) return Promise.resolve(null);
	const read = () => {
		const v = sc.getBoundingClientRect(), top = v.top + inset, h = (v.height - 2 * inset) / bands, x0 = v.left + inset, x1 = v.right - inset, bottom = top + bands * h;
		const out = Array(bands).fill(0), who = Array(bands).fill('');
		const label = (el) => (el.id ? '#' + el.id : el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '')).slice(0, 28);
		const mark = (r, el, text) => { if (r.width < 1 || r.height < 1 || r.right <= x0 || r.left >= x1) return; for (let k = 0; k < bands; k++) { const a = top + k * h, o = Math.min(a + h, r.bottom) - Math.max(a, r.top); if (o >= Math.min(r.height, h) * line) { out[k] = 1; if (!who[k]) who[k] = `${label(el)}${text ? ` "${text.slice(0, 16)}"` : ''} ${Math.round(r.top - top - k * h)}+${Math.round(r.height)}`; } } };
		const walk = (el) => {
			const cs = getComputedStyle(el);
			if (cs.display === 'none' || cs.visibility !== 'visible' || +cs.opacity === 0) return;
			const r = el.getBoundingClientRect();
			if (cs.display !== 'contents' && (r.bottom <= top || r.top >= bottom || r.right <= x0 || r.left >= x1)) return;
			if (/^(input|select|textarea|img|svg|canvas|video)$/i.test(el.tagName)) { mark(r, el); return; }
			for (const n of el.childNodes) {
				if (n.nodeType === 3 && n.textContent.trim()) { const g = document.createRange(); g.selectNodeContents(n); for (const q of g.getClientRects()) mark(q, el, n.textContent.trim()); }
				else if (n.nodeType === 1) walk(n);
			}
		};
		walk(sc);
		out.who = who;
		return out;
	};
	const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
	const seen = () => { const v = sc.getBoundingClientRect(); return [...sc.querySelectorAll('.o55-group')].flatMap((n) => { const r = n.getBoundingClientRect(), name = n.querySelector('h1, h2, h3, h4')?.textContent.trim(); return name && n.checkVisibility() && r.bottom > v.top && r.top < v.bottom ? [{ name, x0: r.left - v.left, y0: r.top - v.top, x1: r.right - v.left, y1: r.bottom - v.top }] : []; }); };
	const cards = seen(), settled = read(), was = sc.scrollTop, max = sc.scrollHeight - sc.clientHeight, goal = Math.max(0, Math.min(sourceTop, max));
	sc.scrollTo({ top: goal, behavior: 'instant' });
	return frame().then(() => { const at = sc.scrollTop, source = Math.abs(at - goal) <= 1 ? read() : null; sc.scrollTo({ top: was, behavior: 'instant' }); return frame().then(() => ({ source: source && [...source], settled: [...settled], sourceWho: source && source.who, settledWho: settled.who, sourceTop: goal, readAt: at, settledAt: was, max, cards })); });
}
/* Frames are sorted {wall, png} pairs. The box and viewport are in top-page CSS pixels. Wheel and commit
   are the input and Code chapter commit times on the capture clock (epoch ms). */
export const FLING_JUMP = 0.5;
export function flingJump(r) {
	const tops = r && Array.isArray(r.tops) ? r.tops : [];
	if (!tops.length || !(r.height > 0)) return false;
	const end = tops.at(-1);
	return tops.every((top) => Math.abs(top - end) <= r.height * FLING_JUMP);
}
export function flingFilm(frames, { box, view, wheel, commit = wheel, enter = 0, dom = null, jump = false }) {
	if (!frames || !frames.length || !box || !view || !(wheel > 0)) return { frames: frames ? frames.length : 0 };
	const imgs = frames.map((f) => decodePng(f.png)), sx = imgs[0].width / view.width, sy = imgs[0].height / view.height, i = FLING_FILM.inset;
	const rect = { x0: Math.max(0, Math.round((box.x + i) * sx)), y0: Math.max(0, Math.round((box.y + i) * sy)), x1: Math.min(imgs[0].width, Math.round((box.x + box.width - i) * sx)), y1: Math.min(imgs[0].height, Math.round((box.y + box.height - i) * sy)) };
	const rows = frames.map((f, k) => ({ i: k, dt: +(f.wall - wheel).toFixed(1), bands: filmBands(imgs[k], rect), quarters: filmBands(imgs[k], rect, 4) }));
	const lastRow = rows.at(-1), settled = lastRow.bands, judged = settled.filter((v) => v >= FLING_FILM.floor).length;
	const finished = dom && dom.settled, quarterSize = FLING_FILM.bands / lastRow.quarters.length;
	const quarterDetail = (r, q, content) => {
		const held = r.bands.slice(q * quarterSize, (q + 1) * quarterSize).filter((v, k) => !content || content[q * quarterSize + k]);
		return held.length && held.length < quarterSize ? held.reduce((n, v) => n + v, 0) / held.length : r.quarters[q];
	};
	const judgedQuarters = lastRow.quarters.filter((v, q) => quarterDetail(lastRow, q, finished) >= FLING_FILM.floor).length;
	const atEnd = !!finished && dom.max > 0 && dom.settledAt >= dom.max - FLING_FILM.endTolerance;
	const textStrips = finished ? settled.filter((v, k) => finished[k] && v >= FLING_FILM.floor).length : 0;
	const judgeable = atEnd ? textStrips >= 1 : judgedQuarters >= 2;
	const before = rows.findLast((r) => frames[r.i].wall < wheel && r.bands.some((v) => v >= FLING_FILM.floor));
	const after = rows.filter((r) => frames[r.i].wall >= wheel);
	const watched = rows.filter((r) => frames[r.i].wall >= Math.min(commit, wheel));
	/* moved: the frame differs from the last frame before the wheel in at least half as many pixels as the settled frame
	   does (a hover or a caret changes a few rows, the scroll changes the view) */
	const src = before ? imgs[before.i] : null, last = imgs.at(-1);
	const differs = (img, ref) => { let n = 0, d = 0; for (let y = rect.y0; y < rect.y1; y += 2) for (let x = rect.x0; x < rect.x1; x += 2) { const p = (y * img.width + x) * 4; n++; if (Math.max(Math.abs(img.data[p] - ref.data[p]), Math.abs(img.data[p + 1] - ref.data[p + 1]), Math.abs(img.data[p + 2] - ref.data[p + 2])) > 24) d++; } return n ? d / n : 0; };
	const diff = (img) => differs(img, src);
	/* FO-248P: a frame after the input that is still the source view (under FLING_FILM.held of its pixels changed) is the
	   view held while the page works, not a blank: Home from the end of a page holds the end view, whose foot is empty,
	   and that view reads as unfilled against the settled top view. A blank never matches a source view with rows. */
	const entranceEnd = enter > 0 ? enter + FLING_FILM.entrance.ms : -Infinity;
	const shift = Math.ceil(FLING_FILM.entrance.shift * sy), keep = 1 - FLING_FILM.entrance.fade, lift = FLING_FILM.entrance.fade * 255, bandH = (rect.y1 - rect.y0) / FLING_FILM.bands;
	const outside = (a, p, b, rowA, rowB, x) => {
		for (let c = 0; c < 3; c++) {
			let mn = 255, mx = 0;
			for (const r of [rowA, rowB]) for (let xx = Math.max(rect.x0, x - 1); xx <= Math.min(rect.x1 - 1, x + 1); xx++) { const v = b[(r + xx) * 4 + c]; if (v < mn) mn = v; if (v > mx) mx = v; }
			const slack = FLING_FILM.entrance.resample * (mx - mn);
			if (a[p + c] < Math.floor(keep * mn) - slack || a[p + c] > Math.max(mx, Math.ceil(keep * mx + lift)) + slack) return true;
		}
		return false;
	};
	const entering = (img, ref) => {
		if (!ref) return false;
		const a = img.data, b = ref.data, w = img.width, rowAt = (y) => Math.max(0, Math.min(img.height - 1, y));
		for (let d = -shift; d <= shift; d++) {
			let fits = true;
			for (let k = 0; k < FLING_FILM.bands && fits; k++) {
				const y0 = rect.y0 + Math.round(k * bandH), y1 = rect.y0 + Math.round((k + 1) * bandH);
				const n = Math.ceil((y1 - y0) / 2) * Math.ceil((rect.x1 - rect.x0) / 2), limit = n * FLING_FILM.held;
				let offImg = 0, offRef = 0;
				for (let y = y0; y < y1 && Math.min(offImg, offRef) < limit; y += 2) {
					const r0 = rowAt(y - d) * w, r1 = rowAt(y - d - 1) * w, row = y * w, above = rowAt(y - 1) * w;
					for (let x = rect.x0; x < rect.x1; x += 2) {
						if (outside(a, (row + x) * 4, b, r0, r1, x)) offImg++;
						if (outside(b, (r0 + x) * 4, a, row, above, x)) offRef++;
					}
				}
				if (!n || Math.min(offImg, offRef) >= limit) fits = false;
			}
			if (fits) return true;
		}
		return false;
	};
	const change = src ? diff(last) : 0;
	const marks = new Map();
	const edgeMarks = (img) => {
		if (!marks.has(img)) {
			const d = img.data, w = img.width, lum = (p) => 0.299 * d[p] + 0.587 * d[p + 1] + 0.114 * d[p + 2], out = [];
			for (let y = rect.y0; y < rect.y1 - 1; y++) for (let x = rect.x0; x < rect.x1 - 1; x++) {
				const p = (y * w + x) * 4, l = lum(p);
				out.push(Math.abs(l - lum(p + 4)) >= FLING_FILM.edge || Math.abs(l - lum(p + w * 4)) >= FLING_FILM.edge ? 1 : 0);
			}
			marks.set(img, out);
		}
		return marks.get(img);
	};
	const alike = (a, b) => { const x = edgeMarks(a), y = edgeMarks(b); let both = 0, any = 0; for (let k = 0; k < x.length; k++) { both += x[k] & y[k]; any += x[k] | y[k]; } return any ? both / any : 0; };
	for (const r of watched) {
		const wall = frames[r.i].wall, reference = wall < wheel ? before || lastRow : lastRow;
		const stillSource = reference !== before && jump && change > 0 && differs(imgs[r.i], last) >= change / 2 && (!src || alike(imgs[r.i], src) > alike(imgs[r.i], last));
		const content = dom && dom[reference === before || stillSource ? 'source' : 'settled'];
		const short = (v, k) => reference.bands[k] >= FLING_FILM.floor && v < reference.bands[k] * FLING_FILM.keep;
		const heldSource = !!src && wall >= wheel && diff(imgs[r.i]) < FLING_FILM.held;
		r.bad = (r.quarters.some((v, q) => { const want = quarterDetail(reference, q, content), got = quarterDetail(r, q, content); return want >= FLING_FILM.floor && got < want * FLING_FILM.keep; })
			|| r.bands.some((v, k) => (!content || content[k]) && short(v, k) && v < FLING_FILM.blank))
			&& !heldSource;
		r.late = content && !heldSource && !stillSource && reference === lastRow ? r.bands.flatMap((v, k) => (!content[k] && short(v, k) ? [k] : [])) : [];
	}
	const moved = src ? diff(last) : 0;
	const viewOf = (ref) => ref === src ? 'source' : ref === last ? 'settled' : moved > 0 && diff(ref) >= moved / 2 ? 'settled' : 'source';
	const faint = new Map();
	const emptied = (img, ref) => {
		const content = dom && dom[viewOf(ref)];
		if (!faint.has(img)) faint.set(img, filmBands(img, rect, FLING_FILM.bands, FLING_FILM.edge * keep, shift));
		return faint.get(img).some((v, k) => (!content || content[k]) && v < FLING_FILM.entrance.empty);
	};
	const holds = (img, refs) => refs.some((ref) => ref && entering(img, ref) && !emptied(img, ref));
	const sourceEntering = !!before && frames[before.i].wall >= enter && frames[before.i].wall <= entranceEnd;
	const inEntrance = (r) => frames[r.i].wall >= enter && frames[r.i].wall <= entranceEnd;
	const painted = watched.filter((r) => !r.bad && inEntrance(r));
	const nearest = (list, wall) => list.slice().sort((p, q) => Math.abs(frames[p.i].wall - wall) - Math.abs(frames[q.i].wall - wall)).map((p) => imgs[p.i]);
	for (const r of watched) {
		if (!r.bad || !inEntrance(r)) continue;
		if (holds(imgs[r.i], [src, last, ...nearest(painted, frames[r.i].wall)])) { r.bad = false; r.entering = true; }
	}
	const entranceViews = watched.filter((r) => !r.bad && inEntrance(r));
	for (const r of watched) {
		const wall = frames[r.i].wall;
		if (!r.bad || wall <= entranceEnd || wall < wheel) continue;
		if (holds(imgs[r.i], [sourceEntering ? src : null, ...nearest(entranceViews, wall)])) { r.bad = false; r.entering = true; }
	}
	const dest = src && moved > 0 ? after.find((r) => r.bad || diff(imgs[r.i]) >= moved / 2) || null : null;
	const landed = (img) => diff(img) >= moved / 2 && differs(img, last) < moved / 2;
	const shown = src && moved > 0 ? after.find((r) => !r.bad && landed(imgs[r.i])) || null : null;
	const waited = src && moved > 0 ? after[(shown ? after.indexOf(shown) : after.length) - 1]?.dt ?? null : null;
	const arrived = dest ? after.filter((r) => r.i >= dest.i) : [], late = { ms: 0, strips: {} };
	for (let k = 0; k < FLING_FILM.bands; k++) {
		const missing = arrived.findLastIndex((r) => r.late.includes(k));
		if (missing < 0) continue;
		const ms = +(arrived[Math.min(arrived.length - 1, missing + 1)].dt - dest.dt).toFixed(1);
		late.strips[k] = ms; late.ms = Math.max(late.ms, ms);
	}
	const cards = {};
	for (const card of (arrived.length && dom && dom.cards) || []) {
		const want = rimDetail(last, box, sx, sy, card);
		if (want < FLING_FILM.floor) continue;
		const missing = arrived.findLastIndex((r) => rimDetail(imgs[r.i], box, sx, sy, card) < want * FLING_FILM.keep);
		cards[card.name] = missing < 0 ? 0 : +(arrived[Math.min(arrived.length - 1, missing + 1)].dt - dest.dt).toFixed(1);
	}
	/* The marker prompts frames at vsync, but CDP can omit display frames. Keep the three-capture-median
	   gate around arrival. Even in an accepted gap, a blank shorter than about two capture intervals can
	   go unwitnessed. The shortest real blank was one display frame (batch-21 RTX, frame 892). */
	const gaps = after.slice(1).map((r, k) => +(r.dt - after[k].dt).toFixed(1));
	const sortedGaps = gaps.slice().sort((x, y) => x - y), median = sortedGaps.length ? sortedGaps[sortedGaps.length >> 1] : null;
	const span = dest && before ? rows.slice(before.i, Math.min(rows.length, dest.i + 2)) : [];
	const spanGaps = span.slice(1).map((r, k) => r.dt - span[k].dt);
	const spanGap = spanGaps.length ? Math.max(...spanGaps) : null;
	const resolved = median > 0 && spanGap != null && spanGap <= 3 * median;
	const estimate = (gap) => Math.max(0, Math.round(gap / median) - 1);
	const unwitnessed = median > 0 ? watched.reduce((n, r) => n + (r.i ? estimate(r.dt - rows[r.i - 1].dt) : 0), 0) : null;
	return { frames: frames.length, scale: +sx.toFixed(3), rect, settled, moved: +moved.toFixed(4), judged, judgedQuarters, atEnd, scroll: finished ? { at: dom.settledAt, max: dom.max } : null, textStrips, judgeable, late, cards: dest && dom && dom.cards ? cards : null, source: before ? before.bands : null,
		after: after.length, dest, shown: shown && { i: shown.i, dt: shown.dt }, waited, median, spanGap: spanGap == null ? null : +spanGap.toFixed(1), resolved, unwitnessed,
		timeline: rows.filter((r) => r.dt > -250 && r.dt < 500).map((r) => `${r.dt}:${r.bands.map((v) => Math.round(v * 1000)).join('/')}${r.bad ? '!' : r.entering ? '~' : ''}`).join(' '),
		bad: watched.filter((r) => r.bad).map(({ i, dt, bands }) => ({ i, dt, bands })), entering: watched.filter((r) => r.entering).length, maxGap: gaps.length ? Math.max(...gaps) : null };
}
/* R93 #4's fling rows (exported for tools/settings-chapter.selftest.mjs). R97 #3: Terminal look must still be pending
   when the wheel is delivered (the commit's sample is logged only), and the scroll frame's sample must have Terminal look
   in view, so the empty-list row has the pending target in front of it. FO-245: the frames on screen are judged by
   flingFilm; a missing film, a settled view without two banded rows or no destination frame cannot pass.
   FO-245 round 3 (A245 high finding 1): two more routes land on the chapter's last page, Containers (code-reference),
   while it is still an unmounted placeholder: a single long wheel to the bottom of a fresh Code & Tools, and End from
   it. Their target is that page: unmounted when the input is delivered (r.wheelTargetPending; r.wheelPending counts the
   chapter's unmounted pages), in view in the sampled scroll frame, and no visible list or unmounted page in that frame.
   The input's delivery time and position keep the names wheel, wheelEpoch and wheelTop for the End key too. */
export const FLING_ROUTES = {
	terminal: { input: 'wheel', target: 'Terminal look', pending: 'the wheel was delivered with Terminal look pending',
		travel: 'a real wheel crossed at least one viewport and brought Terminal look into view', empty: 'no visible list is empty at the scroll frame' },
	'wheel-bottom': { input: 'wheel', target: 'the last page (Containers)', pending: 'a single long wheel to the bottom was delivered with the last page (Containers) unmounted',
		travel: 'the long wheel crossed at least one viewport and brought the last page into view', empty: 'no visible list or unmounted page is empty at the scroll frame' },
	end: { input: 'End', target: 'the last page (Containers)', pending: 'End was delivered with the last page (Containers) unmounted',
		travel: 'End crossed at least one viewport and brought the last page into view', empty: 'no visible list or unmounted page is empty at the scroll frame' },
	/* FO-245 round 4 (R143 high): End after a click on the document's plain text. Focus is then on the page's body, so
	   only Chrome's last-clicked scroller ties the key to the document; the route needs that focus at the key.
	   FO-245 round 5: 'end' and 'end-text' were kept for FO-248 but not registered as tests; FO-248P registers both again
	   (see the test list). */
	'end-text': { input: 'End', focus: 'body', target: 'the last page (Containers)', pending: 'End after a click on the document\'s plain text was delivered with focus on the page body and the last page (Containers) unmounted',
		travel: 'End crossed at least one viewport and brought the last page into view', empty: 'no visible list or unmounted page is empty at the scroll frame' },
	/* FO-248P: Home back up a fresh Code & Tools. A trusted End first (it leaves the pages between unmounted: the fix mounts
	   only the end pages, main's smooth End only those its observer reached), then, once the document has held still, a
	   trusted click on plain text of that view (focus on the body) and a trusted Home. The target is the chapter's first
	   page; the precondition is unmounted pages between the view and it when Home is delivered. Upward: the travel is
	   measured up from the key's position. */
	home: { input: 'Home', up: true, focus: 'body', target: 'the first page', pending: 'Home after End and a text click was delivered with focus on the page body and unmounted pages between the view and the first page',
		travel: 'Home crossed at least one viewport and brought the first page into view', empty: 'no visible list or unmounted page is empty at the scroll frame' }
};
export const FLING_PRESENT_MS = 100;
export function flingVerdict(r, film, route = 'terminal') {
	const R = FLING_ROUTES[route] || FLING_ROUTES.terminal, input = R.input === 'wheel' ? 'wheel' : `${R.input} key`;
	const f = film && film.settled ? film : { frames: film ? film.frames : 0, bad: [], unread: true };
	const shown = (x) => x ? `frame ${x.i} at ${x.dt} ms [${x.bands.join(', ')}]` : 'none';
	return [
		{ name: R.pending, ok: !!r.wheel && r.wheelPending > 0 && r.wheelTargetPending === true && (!R.focus || r.wheelFocus === R.focus),
			detail: r.wheel ? `at ${input} delivery ${r.wheelPending} ${route === 'terminal' ? 'lists' : 'pages'} pending, ${R.target} pending ${r.wheelTargetPending}${R.focus ? `, focus on ${r.wheelFocus || 'unknown'}` : ''} (at commit ${r.pending}, ${r.targetPending})` : `no ${input} event was seen after the commit` },
		{ name: R.travel, ok: !!r.sampled && (R.up ? -r.moved : r.moved) >= r.height && r.targetInView === true,
			detail: r.sampled ? `moved ${r.moved} px of a ${r.height} px view; ${R.target} in view ${!!r.targetInView}` : `no scroll-frame sample with ${R.target} in view (${r.framesBefore || 0} scroll frames past one viewport without it)` },
		{ name: R.empty, ok: !!r.sampled && Array.isArray(r.empty) && r.empty.length === 0, detail: (r.empty || []).join(',') || 'no scroll-frame sample' },
		{ name: `no blank or unfilled frames from the Code chapter commit through the ${input} and settle (screencast pixels)`,
			ok: f.frames > 0 && f.judgeable === true && f.moved > 0 && !!f.dest && f.resolved === true && !f.dest.bad && f.bad.length === 0,
			detail: !f.frames ? 'no screencast frames' : f.unread ? `${f.frames} screencast frames, not read (no ${input} time, view or document box)` : `${f.frames} frames (${f.after} after the ${input}, largest gap ${f.maxGap} ms, median ${f.median} ms; largest gap from the last source frame to the frame after the first destination frame ${f.spanGap} ms${f.resolved ? '' : ', over three medians or unmeasured: a blank frame could be missing, not judged'}); settled view differs from the source in ${f.moved} of its pixels; settled detail [${(f.settled || []).join(', ')}], ${f.judged} bands in ${f.judgedQuarters} occupied quarters${f.scroll ? `; at rest the page is scrolled to ${f.scroll.at} of ${f.scroll.max} px` : ''}${f.atEnd ? `; the page is at its real end, so its ${f.textStrips} strips with text or a control are judged in place of the quarter count` : ''}; first destination ${shown(f.dest)}${f.dest && f.dest.bad ? ' BLANK' : ''}; ${f.bad.length} blank or unfilled frame(s) from commit${f.bad.length ? ': ' + f.bad.slice(0, 8).map(shown).join('; ') : ''}; estimated unwitnessed capture intervals ${f.unwitnessed ?? 'unknown'}. An accepted gap can hide a blank shorter than about two capture intervals. The shortest observed real blank was one display frame.` }
	].concat(R.input === 'wheel' ? [{ each: true, name: `FO-265 the wheel's move is on screen within ${FLING_PRESENT_MS} ms of its delivery (screencast: the first frame that shows it)`,
		ok: !!f.shown && !f.unread && f.shown.dt <= FLING_PRESENT_MS,
		detail: (!f.frames ? 'no screencast frames' : f.unread ? 'not read' : f.shown ? `first frame that shows the landed view at ${f.shown.dt} ms after the wheel (frame ${f.shown.i}, capture median ${f.median} ms)` : 'no frame shows the move') + (r.handler != null ? `; the page handled the first scroll event after it in ${r.handler} ms` : '') }] : []);
}
/* A blank in any attempt fails. Retry a clean unresolved capture or a Terminal look fill that finished
   between the commit and a real wheel, within the same five-attempt budget. All attempts must witness travel
   and filled rows. At least one must actually exercise the pending target. */
export const FLING_RETRY = { attempts: 5 };
export const LATE_FILMS = 4;
export function lateCards(attempts) {
	const read = attempts.filter((a) => a.px && a.px.cards), cards = {};
	for (const a of read) for (const [name, ms] of Object.entries(a.px.cards)) cards[name] = Math.max(cards[name] ?? 0, ms);
	return { read: read.length > 0, cards, strips: read.reduce((n, a) => Math.max(n, a.px.late ? a.px.late.ms : 0), 0) };
}
export function lateCardReading(ours, mains, label) {
	const films = (list) => list.filter((x) => x && x.read), mine = films(ours), main = films(mains);
	const times = (list, name) => list.flatMap((x) => (name in x.cards ? [x.cards[name]] : []));
	const names = (list) => [...new Set(list.flatMap((x) => Object.keys(x.cards)))];
	const late = names(mine).filter((name) => Math.max(...times(mine, name)) > 0), spread = [], both = [], alone = [];
	for (const name of names(main)) spread.push(`${name}: ${Math.min(...times(main, name))} to ${Math.max(...times(main, name))} ms`);
	for (const name of names(mine)) {
		const here = Math.max(...times(mine, name)), there = times(main, name);
		if (!there.length) { if (here > 0 || main.length) alone.push(`${name} only on this page (${here} ms)`); continue; }
		const most = Math.max(...there);
		if (here > 0 || most > 0) both.push(`${name}: ${here} ms, main ${most} ms, main's spread ${+(most - Math.min(...there)).toFixed(1)} ms`);
	}
	for (const name of names(main)) if (!names(mine).includes(name)) alone.push(`${name} only on main (${Math.max(...times(main, name))} ms)`);
	const strips = Math.max(0, ...mine.map((x) => x.strips));
	const why = !mine.length ? 'no film of this page could be read' : late.length && !main.length ? 'the main page to compare with was not given, did not paint the look or its films could not be read (--set main=)' : '';
	return { name: `${label}: reading only, no verdict: when each card's rim (a late glass edge) is painted after the landing, this page and main`,
		spread: spread.join('; '),
		detail: why || `${late.length ? `${mine.length} film(s) of this page, ${main.length} of main; ${[...both, ...alone].join('; ')}` : 'no card rim was late after the landing'}; longest late strip without text on this page ${strips} ms` };
}
const CAPTURE_GAPS = 'capture gaps (host load or renderer stall)';
const execFileAsync = promisify(execFile);

async function readBrowserSlots(host) {
	const { stdout } = await execFileAsync('browser-check', ['slots', '--host', host, '--json'], { windowsHide: true, timeout: 8000, maxBuffer: 256 * 1024 });
	return JSON.parse(stdout);
}

export async function captureCpuDetail(host, readSlots = readBrowserSlots) {
	if (!host) return '';
	try {
		const { rows } = await readSlots(host);
		const state = rows?.find(({ machine }) => machine.name === host || machine.fleet === host)?.state;
		if (!state || state.snapshot) return '';
		const sample = [state.fleet_queue?.cpu, state.cpu].find((cpu) => Number.isFinite(cpu?.busy_pct));
		if (!sample) return '';
		const sampledFor = sample.covered_s ?? sample.sample_s;
		return `browser host ${host} CPU ${sample.busy_pct}% busy${Number.isFinite(sampledFor) ? ` over ${sampledFor} s` : ''} (sampled after retries)`;
	} catch {
		return '';
	}
}
export function flingAttempt(r, px, kind = 'terminal') {
	const rows = flingVerdict(r, px, kind), bad = px && Array.isArray(px.bad) ? px.bad.length : 0;
	const resolved = !!px && px.resolved === true, route = rows.slice(0, 3).every((x) => x.ok);
	const idleFilled = kind === 'terminal' && r.committed && r.targetPending === true && r.wheel > 0 &&
		r.wheelTargetPending === false && rows[1].ok && rows[2].ok;
	return { rows, bad, resolved, route, idleFilled, retry: bad === 0 && (idleFilled || (route && !resolved)),
		waited: px && px.waited != null ? px.waited : null, gap: px && px.spanGap != null ? px.spanGap : null, median: px && px.median != null ? px.median : null, frames: px ? px.frames || 0 : 0 };
}
export function flingAttemptLine(a) {
	return `${a.resolved ? 'resolved' : 'not resolved'}, span gap ${a.gap} ms / median ${a.median} ms (${a.frames} frames), ${a.bad} bad frame(s)${a.idleFilled ? ', Terminal look filled before the wheel' : a.route ? '' : ', a wheel, travel or target row failed'}${a.retry ? ' -> retry' : ' -> decides'}`;
}
/* attempt(k) drives the route once and returns { r, px } (the page recorder's state and flingFilm's reading) */
export async function retryFling(attempt, max = FLING_RETRY.attempts, route = 'terminal') {
	const out = [];
	for (let k = 1; k <= max; k++) {
		const { r, px } = await attempt(k);
		const a = { k, r, px, ...flingAttempt(r, px, route) };
		out.push(a);
		if (!a.retry) break;
	}
	return out;
}
export function flingRetryVerdict(list, route = 'terminal') {
	if (!list || !list.length) return flingVerdict({}, null, route).map((row) => ({ ...row, ok: false, detail: 'no fling attempt ran' }));
	const used = list.at(-1), log = list.map((a) => `attempt ${a.k}: ${flingAttemptLine(a)}`).join('; ');
	const anyBad = list.some((a) => a.bad > 0);
	const captureGaps = list.length === FLING_RETRY.attempts && list.every((a) => a.route && !a.resolved && a.bad === 0);
	const waiting = list.find((a) => a.waited > FLING_PRESENT_MS);
	return used.rows.map((row, i) => {
		if (row.each) return { ...row, ok: row.ok && used.resolved && !waiting, detail: `${row.detail} (attempt ${used.k} of ${list.length}${used.resolved ? '' : ', capture not resolved'})${waiting ? `; attempt ${waiting.k} filmed a frame without the landed view ${waiting.waited} ms after the wheel` : ''}` };
		if (i < 3) {
			const ok = row.ok && list.every((a) => a.rows[i].ok || (i === 0 && a.idleFilled));
			return { ...row, ok, detail: `${row.detail} (attempt ${used.k} of ${list.length})` };
		}
		const detail = `${row.detail}; ${list.length} attempt(s), at most ${FLING_RETRY.attempts}: ${log}`;
		if (captureGaps) {
			const kind = CAPTURE_GAPS;
			const gaps = list.map((a) => `${a.gap ?? 'unmeasured'} / ${a.median ?? 'unmeasured'}`).join(', ');
			return { kind, name: `${kind}: ${row.name}`, ok: false, detail: `${kind}: ${list.length} attempts unresolved, 0 bad frames, gaps ${gaps} ms (span / median); ${detail}` };
		}
		return { ...row, ok: row.ok && used.route && used.resolved && !anyBad, detail };
	});
}
/* R132-FOLLOWUPS 3 (exported for tools/settings-chapter.selftest.mjs): the fling scroll gate. Only a scroll after the
   delivered wheel arms the sample, and the travel credited to the wheel is measured from its delivery position
   (wheelTop), not from the commit's start: a programmatic pre-wheel scroll is not the wheel's travel. The R93 #4
   page recorder mirrors this gate inline (it is serialized into the page). */
export function flingScrollGate(R, top) {
	return { arms: !!R.committed && !!R.wheel && !R.sampled && !R.armed && Math.abs(top - R.start) >= R.height,
		moved: R.wheelTop == null ? null : top - R.wheelTop };
}
/* SETCHAPTER-RESTORE-PENDING-AT-TRANSACTION (exported for tools/settings-chapter.selftest.mjs): the restore-all row
   judges a transaction across a chapter change only if, when the transaction starts, Code & Tools is the chapter, still
   has pending row lists (its switch is in flight) and has its place saved. A transaction that runs after the fill has
   finished would pass the row without crossing the change. */
export function restoreJudgeable(r) {
	const a = r && r.atTransaction;
	if (!a) return { ok: false, detail: 'the restore transaction never started', log: 'no transaction' };
	const ok = a.domain === 'code' && a.pending > 0 && a.saved === true;
	const log = `chapter ${a.domain || 'none'}, ${a.pending} row lists pending, Code saved ${a.saved}`;
	return { ok, log, detail: ok ? log : [a.domain !== 'code' && `the chapter was ${a.domain || 'none'}, not Code & Tools`, !(a.pending > 0) && 'no row list was pending: the switch had finished before the transaction', a.saved !== true && 'Code was not saved yet'].filter(Boolean).join('; ') };
}
const RESTORE_RECORD = () => {
	const tome = window.PM7_SETTINGS_TOME;
	try { return { source: 'stored', record: JSON.parse(localStorage.getItem('pm7:settings:tome-tabs:v1:' + encodeURIComponent(tome.project().id)) || 'null') }; }
	catch (_) { return { source: 'in-memory (opaque sandbox)', record: window.PM12_KIMI.getState() }; }
};
async function restoreAllRow(t, f, surface) {
	const id = 'general.visual.font-size';
	await f.evaluate((key) => window.PM12_KIMI.setSettingFromHost(key, 20), id);
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();
	await t.page.waitForTimeout(2500);
	await f.evaluate(PROBE);
	await f.evaluate(ARM_RESTORE, id);
	try {
		await press(t, f, 'code');
		await f.waitForFunction(() => window.__pscRestore.result !== null, null, { timeout: 5000 }).catch(() => {});
		const r = await f.evaluate(() => { const { stop, ...r0 } = window.__pscRestore; return r0; });
		t.log(`${surface} R90 P1: Code already saved eagerly at acceptance ${!!r.eagerAtAccept}; place ${JSON.stringify(r.place)}`);
		await t.check(`${surface}: could judge restore-all: changed Text Size and accepted the existing confirmation`, r.accepted && r.changedAtAccept, JSON.stringify(r));
		await t.check(`${surface}: could judge restore-all: Code was already saved eagerly at acceptance, as on main`, r.eagerAtAccept === true, JSON.stringify(r));
		const judge = restoreJudgeable(r);
		t.log(`${surface} R90 P1 at the transaction's start: ${judge.log}`);
		await t.check(`${surface}: could judge restore-all: the transaction started while Code & Tools was still arriving (row lists pending) and saved`, judge.ok, judge.detail);
		await t.check(`${surface}: restore-all returned an accepted rollback receipt`, r.result?.ok === true && !!r.result.rollback_ref, JSON.stringify(r.result));
		await t.page.waitForTimeout(2500);
		const { source, record: s } = await f.evaluate(RESTORE_RECORD);
		const def = await f.evaluate((key) => Object.values(window.PM12_REFERENCE.byCat).flatMap((c) => c.settings).find((x) => x.id === key).default, id);
		const h = s?.settingsTransferHistory?.find((x) => x.receipt_id === r.result?.receipt_id), rollback = s?.settingsTransferRollbacks?.[r.result?.rollback_ref];
		t.log(`${surface} R90 P1 ${source}: Text Size ${s?.settings?.[id] ?? '(default)'}, changed ${!!s?.changed?.[id]}, history ${!!h}, rollback ${!!rollback}; place ${s?.domain}/${s?.workspace}`);
		await t.check(`${surface}: restore-all keeps Text Size at its default and removes its changed mark (${source})`, !!s && (s.settings?.[id] === undefined || s.settings[id] === def) && !s.changed?.[id], JSON.stringify({ value: s?.settings?.[id], changed: s?.changed?.[id], def }));
		await t.check(`${surface}: restore-all retains its history and exact prior settings/changed rollback (${source})`, !!h && h.action === 'Restored project defaults' && h.rollback_available === true && h.rollback_ref === r.result?.rollback_ref && !!rollback && JSON.stringify(rollback.settings) === JSON.stringify(r.before?.settings || {}) && JSON.stringify(rollback.changed) === JSON.stringify(r.before?.changed || {}), JSON.stringify({ history: h, rollback, before: r.before }));
		await t.check(`${surface}: restore-all keeps the transaction's complete history and rollback maps (${source})`, !!s && !!r.restored && JSON.stringify(s.settingsTransferHistory) === JSON.stringify(r.restored.settingsTransferHistory) && JSON.stringify(s.settingsTransferRollbacks) === JSON.stringify(r.restored.settingsTransferRollbacks), 'the final history or rollback map differs from the accepted restore transaction');
		if (source === 'stored') await t.check(`${surface}: restore-all stored settings and changed maps are empty, as on main`, Object.keys(s?.settings || {}).length === 0 && Object.keys(s?.changed || {}).length === 0, JSON.stringify({ settings: s?.settings, changed: s?.changed }));
		await f.evaluate(() => window.__pscRestore.stop());
		/* A full reload on normal; the adapter's memory store survives only reloadProject in the opaque sandbox. */
		if (surface === 'normal') {
			await t.reloadApp();
			f = t.root === t.page ? t.page.mainFrame() : t.root;
			await f.waitForFunction(() => !!window.PM12_KIMI, null, { timeout: 60000 });
		} else await f.evaluate(() => window.PM12_KIMI.reloadProject());
		const back = await f.evaluate(() => { const s0 = window.PM12_KIMI.getState(); return { domain: s0.domain, workspace: s0.workspace, activeSection: s0.activeSection }; });
		await t.check(`${surface}: reloaded Settings retains main's chosen Code & Tools reading place`, r.place?.domain === 'code' && JSON.stringify(back) === JSON.stringify(r.place), `${JSON.stringify(back)}; expected ${JSON.stringify(r.place)}`);
	} finally { await f.evaluate(() => window.__pscRestore?.stop()); }
}

const BOUNDARY = 'editor-terminal';
const ARM_FOCUS = ([dir, boundary]) => {
	const root = document.getElementById('pm-settings-root');
	const F = window.__pscFocus = { dir, boundary, set: false, at: 0, key: 0, moved: 0, filled: 0, boundaryPending: false, pendingAtFocus: 0, fromSection: '', fromLabel: '' };
	if (!window.__pscKeyOn) {
		window.__pscKeyOn = true;
		window.addEventListener('keydown', (e) => { const G = window.__pscFocus; if (G && e.key === 'Tab' && !G.key) G.key = e.timeStamp; }, true);
		window.addEventListener('focusin', () => { const G = window.__pscFocus; if (G && G.key && !G.moved) G.moved = performance.now(); }, true);
	}
	const tabbable = (s) => (s ? [...s.querySelectorAll('a[href], button, input, select, textarea, [tabindex]')].filter((x) => x.tabIndex >= 0 && !x.disabled && !x.closest('[inert]') && x.getClientRects().length) : []);
	const listOf = (s) => s && s.querySelector(':scope > .setting-list');
	const mo = new MutationObserver(() => {
		const link = root.querySelector('.domain-link.active');
		if (!link || link.dataset.domain !== 'code') return;
		const secs = [...root.querySelectorAll('#settings-document [data-section-id]')];
		const waiting = secs.findIndex((s, k) => k > 0 && !!listOf(s) && listOf(s).getAttribute('data-o55-fill') === 'pending' && tabbable(secs[dir === 'forward' ? k - 1 : k + 1]).length > 0);
		const i = waiting > 0 ? waiting : secs.findIndex((s) => s.dataset.sectionId === boundary);
		if (i < 1 || i + 1 >= secs.length) return;
		F.boundary = secs[i].dataset.sectionId;
		mo.disconnect();
		const from = dir === 'forward' ? tabbable(secs[i - 1]).at(-1) : tabbable(secs[i + 1])[0];
		const list = listOf(secs[i]);
		F.pendingAtFocus = root.querySelectorAll('#settings-document [data-o55-fill="pending"]').length;
		F.boundaryPending = !!(list && list.getAttribute('data-o55-fill') === 'pending');
		F.fromSection = from ? from.closest('[data-section-id]').dataset.sectionId : '';
		F.fromLabel = from ? (from.getAttribute('aria-label') || from.textContent || '').trim().slice(0, 50) : '';
		if (from) from.focus({ preventScroll: true });
		F.set = !!from && document.activeElement === from;
		F.at = performance.now();
		if (F.boundaryPending) {
			const m2 = new MutationObserver(() => { if (list.getAttribute('data-o55-fill') !== 'pending') { F.filled = performance.now(); m2.disconnect(); } });
			m2.observe(list, { attributes: true, attributeFilter: ['data-o55-fill'] });
		}
	});
	mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
};
const COLLECT_FOCUS = () => {
	const F = window.__pscFocus || {}, a = document.activeElement, sec = a && a.closest ? a.closest('[data-section-id]') : null;
	return { ...F, toSection: sec ? sec.dataset.sectionId : '', toLabel: a ? (a.getAttribute('aria-label') || a.textContent || '').trim().slice(0, 50) : '' };
};
async function restoredFocusRow(t, f, surface, dir) {
	const key = dir === 'forward' ? 'Tab' : 'Shift+Tab';
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();
	await t.page.waitForTimeout(2500);
	await f.waitForFunction(() => !document.querySelector('#workspace-stage [data-o55-fill="pending"]'), null, { timeout: 10000 }).catch(() => {});
	await f.evaluate(ARM_FOCUS, [dir, BOUNDARY]);
	await press(t, f, 'code');
	/* the chapter is committed a few tens of ms after the release: the key comes once focus is back (checked each frame) */
	await f.waitForFunction(() => (window.__pscFocus || {}).at > 0, null, { timeout: 5000 }).catch(() => {});
	await t.page.keyboard.press(key);
	await t.page.waitForTimeout(150);
	const r = await f.evaluate(COLLECT_FOCUS);
	const ms = (x) => (x && r.key ? Math.round(x - r.key) : null);
	const boundary = r.boundary || BOUNDARY;
	t.log(`${surface} ${key}: focus put back on "${r.fromLabel}" (${r.fromSection || '-'}) at the commit, ${r.pendingAtFocus} row lists pending, ${boundary} ${r.boundaryPending ? 'pending' : 'drawn'}; the key landed on "${r.toLabel}" (${r.toSection || '-'}); key -> focus moved ${ms(r.moved) ?? '-'} ms; ${boundary} filled ${r.filled ? `${ms(r.filled)} ms after the key` : r.boundaryPending ? 'not yet' : '(drawn at once)'}`);
	await t.check(`${surface} ${key}: could judge: focus was put back next to ${boundary} at the commit, before the key`, r.set && r.at > 0 && r.key > r.at,
		r.set ? `the key came ${Math.round(r.at - r.key)} ms before the focus` : `no control next to ${boundary} (from "${r.fromSection || 'none'}")`);
	if (r.boundaryPending) await t.check(`${surface} ${key}: could judge: ${boundary} was still unfilled when the key came`, !(r.filled && r.filled < r.key), `filled ${Math.round(r.key - r.filled)} ms before the key`);
	await t.check(`${surface} ${key} from restored focus lands in ${boundary}, the section next to it`, r.toSection === boundary, `landed on "${r.toLabel}" in ${r.toSection || 'no section'}`);
}

/* R92 P1: search lands at Spelling with the later More options groups still pending. Observe the real opening
   animation without delaying any callback and judge the box it paints: the box its final keyframe gives the body
   must be the box the body rests at once the opening has ended, within 1 px (PM7PERF-R92-ENDPOINT-BOX). A box's
   scrollable overflow, which this row compared before, counts the translateY(10px) the reveal puts on a section it
   has not shown yet, so it moved by 10 px with the reveal's timing and the row flipped between pass and fail.
   Glass adds PM7PERF-R92-GLASS-ADOPTION: a section keeps its 1 px border until glass.js adopts it, the opening
   measured the body while it still had them, and the panel snapped 2 px a section at its end. So the row reads the
   sections in the opening's first frame, requires every one of them borderless there whether or not it is adopted,
   and in Glass requires the opening to have been taken while at least one was still unadopted: a page that let every
   section adopt first (d567723d68, Glass-only order) opened 4 px too tall and passed as though it were fixed.
   Main is the eager control; a page with the first-screen wrapper must prove pending groups at the click.
   PM7KIT-R92P1-SCALE-COORDS: the rows are viewport rects while the clip box -- the opening's final keyframe, or a
   native opening's computed height -- is a number in the body's own CSS pixels. The app's UI Scale zooms the body
   (120% draws a 751 px body 902 px tall, 80% draws the 460 px cap 368 px), so the two are the same box in different
   units: comparing them directly flagged two rows that fit at 120% on the unchanged page, and passed 63 px of
   clipping under the review's 460 px cap at 80%. The box is converted into the rows' rects with the body's own
   scale, and the clipping test is on rects at both ends. */
/* The clip box in the rows' rect pixels. The opening's endpoint, or a native opening's computed height, is a number in
   the body's own CSS pixels; the rows are viewport rects; the body's own scale (its rect height over that computed
   height, read in the page as `A.scale`: UI Scale sets `zoom` on the body) converts one into the other. Both are
   exported for tools/settings-chapter.selftest.mjs. */
export const clipEndInRects = (cssEnd, scale) => cssEnd * (Number.isFinite(scale) && scale > 0 ? scale : 1);
/* Rows whose offsets from the box's own top leave the clip box: both are rect pixels. The box's top is inclusive. */
export const clippedRows = (rows, end) => rows.filter((r) => r.top < -1 || r.bottom > end + 1);
/* The page's scale is a ratio of two reads (544.578125 / 544.578), so at 100% it is 1.0000002: print it only when it is
   visibly off 1, or every unchanged cell says "app scale 1" and a real UI Scale looks like the normal case. Nothing is
   judged on it. Exported for tools/settings-chapter.selftest.mjs. */
export const scaleNote = (scale) => (Number.isFinite(scale) && scale > 0 && Math.abs(scale - 1) > 1e-3 ? `app scale ${Math.round(scale * 1000) / 1000}` : '');
const ARM_MORE = () => {
	const root = document.getElementById('pm-settings-root'), animate = Element.prototype.animate;
	const R = window.__pscMore = { deferred: /o55fs\.pending/.test(String(window.PM51.revealSetting)), attempts: [] };
	/* A box at a given height: put the height on the element for one read and take it off again in the same task, so
	   no frame is painted with it. The rect, not scrollHeight: a section the reveal has not shown yet is translated
	   10 px down, which is inside a box's scrollable overflow but outside its painted box. */
	const boxOf = (n) => { const b = n.getBoundingClientRect(); return { width: b.width, height: b.height }; };
	const boxAt = (n, height) => {
		const prev = n.style.height;
		n.style.height = height + 'px';
		const b = boxOf(n);
		n.style.height = prev;
		return b;
	};
	/* How far down an element is drawn by the reveal: the section it belongs to carries translateY(10px) while it
	   waits (`will-reveal`) and animates it away over 260 ms (`is-revealed`), so the current matrix is the offset,
	   whether a class or the running animation put it there. */
	const revealShift = (n) => {
		const blk = n.closest('.section-block'), t = blk && getComputedStyle(blk).transform;
		if (!t || t === 'none') return 0;
		const v = t.slice(t.indexOf('(') + 1, t.lastIndexOf(')')).split(',').map(Number);
		return (v.length === 16 ? v[13] : v[5]) || 0;
	};
	/* What the opening's body holds of Glass: glass.js adopts a section a frame or more after the frame the
	   disclosure opens in and leaves data-lg-kind on it, and a section carries no border from its adoption on (on a
	   page with the Glass fix, from the first frame at all). Read in the opening's first frame. */
	const readSections = (body) => {
		const cards = [...body.querySelectorAll('section.settings-section')].map(s => {
			const cs = getComputedStyle(s);
			return {
				id: s.getAttribute('data-section-id') || s.id || '(no id)',
				adopted: s.hasAttribute('data-lg-kind'),
				borders: ['Top', 'Right', 'Bottom', 'Left'].map(k => parseFloat(cs.getPropertyValue('border-' + k.toLowerCase() + '-width')) || 0)
			};
		});
		return { cards, widest: cards.reduce((w, c) => Math.max(w, ...c.borders), 0), unadopted: cards.filter(c => !c.adopted).length };
	};
	const collect = (body, A) => {
		A.natural = body.scrollHeight;
		A.pendingEnd = body.querySelectorAll('[data-o55-fill="pending"]').length;
		/* The box the opening paints. An animated opening's last keyframe is the box it keeps (A.endpoint). A native one
		   (Reduced Motion) has no keyframe: the box it paints is the body's own computed height, which is what the product
		   sets for an opening (20-motion.js). scrollHeight is not that box -- it counts every row whether or not the box is
		   tall enough to draw them, so a native opening that cut rows read as clipped [] (FKITREAD: body 120 px tall with
		   545 px of rows passed "no row is clipped"). */
		A.nativeEnd = A.reduced && !(A.animations && Number.isFinite(A.endpoint)) ? parseFloat(getComputedStyle(body).height) : null;
		const b = body.getBoundingClientRect(), ch = parseFloat(getComputedStyle(body).height);
		/* How much bigger the body is drawn than its own CSS pixels: UI Scale sets `zoom` on it, so at 120% a 751 px
		   body's rect is 902 px and at 80% the 460 px cap's is 368 px (PM7KIT-R92P1-SCALE-COORDS). Read off the two
		   reads, so a page that scales with a transform measures the same. */
		A.scale = b.height > 0 && ch > 0 ? b.height / ch : 1;
		A.bodyHeight = b.height;
		const rows = [...body.querySelectorAll('.setting-row')].filter(n => n.getBoundingClientRect().height > 0);
		A.rows = rows.length;
		/* The endpoint is the opening's final clip box, so a row past it is clipped even if the box later grows; but a
		   section the reveal has not finished showing is drawn that much lower, and the opening's end (245-255 ms) can
		   come before the reveal's 260 ms, so the shift is taken off before a row is called clipped. Both the shift and
		   the offsets are in the rows' rect pixels; the box is brought into them by the driver (clipEndInRects). */
		A.rowOffsets = rows.map(n => { const r = n.getBoundingClientRect(), ty = revealShift(n) * A.scale; return {id:n.id, top:r.top-ty-b.top, bottom:r.bottom-ty-b.top}; });
		/* What the opening's last frame paints: its final keyframe applied to the body, which keeps that height once the
		   animation has finished (a running animation overrides the element's own height). */
		if (A.animations && Number.isFinite(A.endpoint)) A.endBox = boxAt(body, A.endpoint);
		/* The box the body rests at, read two frames after the opening ended, when the animation no longer applies. */
		requestAnimationFrame(() => requestAnimationFrame(() => { A.rest = boxOf(body); A.done = true; }));
	};
	const click = e => {
		const sum = e.target.closest && e.target.closest('details.pm51-advanced > summary');
		if (!sum || !root.contains(sum) || sum.parentElement.open) return;
		const d = sum.parentElement, body = d.querySelector(':scope > .pm51-advanced-body');
		/* every opening is its own attempt, so a retry inherits nothing from the opening before it */
		const A = { n: R.attempts.length + 1, deferred: R.deferred, closedClick: !d.open, animations: 0 };
		A.pendingClick = d.querySelectorAll('[data-o55-fill="pending"]').length;
		A.reduced = document.documentElement.dataset.motion === 'reduced' || matchMedia('(prefers-reduced-motion: reduce)').matches;
		R.attempts.push(A); R.pending = A;
		/* The click's first frame, scheduled here so it is the same frame whichever way the product opens: with its own
		   animation (the hook below records it) or natively under Reduced Motion. The sections are read as that frame is
		   painted, and a native opening is collected from there. Reading them after the async `toggle` task instead let
		   glass.js adopt in half the Reduced Motion cells, and the Glass rows then had nothing to measure. */
		requestAnimationFrame(() => { A.sections = readSections(body); if (!A.animations) collect(body, A); });
	};
	window.addEventListener('click', click, true);
	const beforeDefault = e => {
		const sum = e.target.closest && e.target.closest('details.pm51-advanced > summary'), A = R.pending;
		if (A && sum && root.contains(sum) && A.pendingBeforeDefault === undefined) A.pendingBeforeDefault = sum.parentElement.querySelectorAll('[data-o55-fill="pending"]').length;
	};
	document.addEventListener('click', beforeDefault);
	Element.prototype.animate = function () {
		const a = animate.apply(this, arguments), A = R.pending;
		if (A && !A.animations && this.matches('.pm51-advanced-body')) {
			const body = this;
			A.animations = 1; A.endpoint = parseFloat(a.effect.getKeyframes().at(-1).height);
			/* the opening's first animation frame: the frame the body's sections are first painted in */
			requestAnimationFrame(() => { A.sections = readSections(body); });
			a.finished.then(() => queueMicrotask(() => collect(body, A)), () => { A.cancelled = true; A.done = true; });
		}
		return a;
	};
	R.stop = () => { window.removeEventListener('click', click, true); document.removeEventListener('click', beforeDefault); Element.prototype.animate = animate; };
};
async function moreOptionsRow(t, f, label, expectedReduced, glass) {
	await f.evaluate(ARM_MORE);
	/* One landing: Code & Tools, the Spelling row through the search, then the summary's native click that opens More
	   options. From the second try on the chapter is rebuilt by a trip through General first, so the sections the
	   opening gets carry no adoption from an opening before it. */
	const opening = async (n) => {
		if (n > 1) {
			await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();
			await t.page.waitForTimeout(1500);
		}
		await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
		await t.page.waitForTimeout(700);
		await f.locator('#pm-settings-root [data-global-search]').fill('general.interaction.spellcheck-words');
		const result = f.locator('[data-search-result="setting"][data-search-payload*="general.interaction.spellcheck-words"]').first();
		await result.waitFor({ state: 'visible', timeout: 5000 });
		await result.click();
		/* Deliver the summary's native click promptly, without a mouse focus scroll changing which sections reveal.
		   This invokes the existing disclosure/default action; it does not call a fill or animation implementation. */
		await f.locator('#workspace-stage details.pm51-advanced > summary').first().evaluate(node => node.click());
		await f.waitForFunction(n => { const a = window.__pscMore.attempts; return a.length >= n && !!a[n - 1].done; }, n, { timeout: 20000 }).catch(() => {});
		return f.evaluate(n => window.__pscMore.attempts[n - 1] || null, n);
	};
	try {
		/* An opening is only worth judging if it was measured at all (the product's own opening animation ran and the
		   body's sections were read in its first frame) and, in Glass, if Glass had not adopted them all before it was
		   measured. A try that gives neither is not a pass: the opening is taken again from a rebuilt chapter, up to 3
		   times, and never measuring one before adoption is a fail, never a pass. */
		const tried = [];
		let r = null;
		const measured = (x) => !!(x && x.done && !x.cancelled && x.sections && (x.reduced || x.animations === 1));
		for (let n = 1; n <= 3; n++) {
			r = (await opening(n)) || {};
			tried.push(`#${n} ${r.sections ? `${r.sections.unadopted} of ${r.sections.cards.length} unadopted, widest border ${r.sections.widest}px` : 'no sections read'}${r.animations ? '' : ', no opening animation'}`);
			if (measured(r) && (!glass || r.sections.unadopted > 0)) break;
			t.log(`${label}: opening ${n} was not usable (${r.sections ? `every section already adopted by Glass (${r.sections.unadopted} unadopted)` : `no sections were read${r.animations ? '' : ' and the product opened without an animation'}`}); taking the opening again from a rebuilt chapter`);
		}
		const couldMeasure = !glass || !!(measured(r) && r.sections && r.sections.unadopted > 0);
		const sections = (r.sections && r.sections.cards) || [];
		const tall = (b) => b ? `${Math.round(b.width * 100) / 100} x ${Math.round(b.height * 100) / 100}` : 'none';
		/* One coordinate system for the clip box and the rows (PM7KIT-R92P1-SCALE-COORDS): the box the opening judges
		   is a CSS-px number and the rows are the rects read in the page, so the driver converts the box into those
		   rects with the scale the page read off the body, then filters. */
		const end = clipEndInRects(r.nativeEnd ?? r.endpoint ?? r.natural, r.scale);
		const clipped = clippedRows(r.rowOffsets || [], end);
		t.log(`${label}: opening ${r.n ?? '-'} of ${tried.length} tried (${tried.join('; ')}), deferred ${r.deferred}, pending at click ${r.pendingClick}, animations ${r.animations}, endpoint ${r.endpoint ?? 'native'}, natural ${r.natural}, body height ${r.bodyHeight}${scaleNote(r.scale) ? ` (${scaleNote(r.scale)})` : ''}, rows ${r.rows}, pending end ${r.pendingEnd}, sections ${sections.map(c => `${c.id}${c.adopted ? '' : ' unadopted'} ${c.borders.join('/')}px`).join('; ') || 'none'}, the opening's last frame paints the body ${tall(r.endBox)}${r.nativeEnd != null ? ` (native: ${Math.round(r.nativeEnd * 100) / 100} px tall)` : ''}, at rest ${tall(r.rest)}, the box judged ${Math.round(end * 100) / 100} px in the rows' rects, clipped ${JSON.stringify(clipped)}`);
		await t.check(`${label}: More options was closed and ${r.deferred ? 'held pending sections' : 'was fully drawn on eager main'} at the click`, !!r.closedClick && (r.deferred ? r.pendingClick > 0 : r.pendingClick === 0), JSON.stringify({ opening: r.n, tried, pendingClick: r.pendingClick, closedClick: r.closedClick }));
		await t.check(`${label}: all rows are filled before the summary's native default`, r.pendingBeforeDefault === 0, JSON.stringify({ opening: r.n, pendingBeforeDefault: r.pendingBeforeDefault }));
		await t.check(`${label}: the opening finished with all rows filled`, r.done && !r.cancelled && r.pendingEnd === 0 && r.rows > 0, JSON.stringify({ opening: r.n, done: r.done, cancelled: r.cancelled, pendingEnd: r.pendingEnd, rows: r.rows }));
		await t.check(`${label}: disclosure uses the requested motion state`, r.reduced === expectedReduced, `requested ${expectedReduced}, observed ${r.reduced}`);
		if (glass) {
			/* A section's 1 px border is what the opening measured before the Glass fix: it must be gone in the first
			   frame the opening is painted in, adopted or not, and the reading must have been taken before adoption. */
			const bordered = sections.filter(c => c.borders.some(w => w > 0));
			await t.check(`${label}: no Glass section in the More options body has a border in the opening's first frame`, couldMeasure && sections.length > 0 && bordered.length === 0,
				!sections.length ? 'no section.settings-section was found in the More options body' : !couldMeasure ? `could not measure before adoption: every opening (${tried.join('; ')}) met all sections adopted` : bordered.map(c => `${c.id} ${c.borders.join('/')}px${c.adopted ? ' (adopted)' : ''}`).join('; '));
			await t.check(`${label}: the opening was measured before Glass adopted a section`, couldMeasure,
				couldMeasure ? `${sections.filter(c => !c.adopted).length} of ${sections.length} sections were still unadopted in the opening's first frame (${tried.join('; ')})` : `could not measure before adoption after ${tried.length} openings: ${tried.join('; ')}`);
		}
		/* Judged on the box the last frame paints against the box the body rests at, both read as rects: an un-revealed
		   section's translateY(10px) is in scrollHeight but not in either box, so the row no longer follows the reveal's
		   timing. On main and this branch the opening ends 10 px taller than the body ever is, so it fails every run. */
		await t.check(`${label}: ${r.reduced ? 'Reduced Motion uses native opening' : 'the animation ends at the filled body\'s natural height'}`, r.reduced ? r.animations === 0 : r.animations === 1 && !!r.endBox && !!r.rest && Math.abs(r.endBox.height - r.rest.height) <= 1, r.reduced ? `animations ${r.animations}` : `the opening's last frame paints the body ${r.endBox ? Math.round(r.endBox.height * 100) / 100 : 'never'} px tall, and it rests at ${r.rest ? Math.round(r.rest.height * 100) / 100 : 'never'} px; endpoint ${r.endpoint ?? 'native'}, scrollHeight at rest ${r.natural}, animations ${r.animations}`);
		await t.check(`${label}: no row is clipped by the opening's final height`, r.done && r.rows > 0 && clipped.length === 0,
			JSON.stringify(clipped) + (r.done ? '' : '; opening did not finish') + `; the box judged ${r.nativeEnd != null ? `the body's native height, ${Math.round(r.nativeEnd * 100) / 100} px` : `the opening's endpoint ${r.endpoint ?? 'none'}`} (natural ${r.natural} px)${scaleNote(r.scale) ? `, drawn at ${scaleNote(r.scale)}: ${Math.round(end * 100) / 100} px in the rows' rects` : ''}`);
	} finally { await f.evaluate(() => window.__pscMore.stop()); }
}
// PM7PERF-SETCHAPTER-SELECTALL-MAC-KEY-REMOTE: Playwright resolves ControlOrMeta on the DRIVER's platform, so a
// Linux driver sent Control+A to Mac Chrome and the five native selection rows failed (astra-max-15: Command+A
// selected Terminal colors and the editing words in all four native editor controls on both pages). Choose the
// modifier from the BROWSER's platform (navigator.platform), not the driver's. Exported for
// tools/settings-chapter.selftest.mjs.
export const selectAllModifier = (platform) => /Mac|iPhone|iPad|iPod/.test(platform || '') ? 'Meta' : 'Control';

export const tests = {};
export { FILL_WAIT };

/* R97 check 2: the collector must notice a missing hand-authored Spelling row on the real rendered model. */
for (const surface of ['normal', 'sandbox']) {
	tests[`R97 completeness includes hand-authored Settings rows (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();
		await f.waitForFunction(() => {
			const body = document.querySelector('#workspace-stage [data-continuous-workspace-body="app-input"][data-workspace-mounted="true"]');
			return body && body.querySelector('[id="setting-general.interaction.spellcheck-words"]') && !body.querySelector('[data-o55-fill="pending"]');
		}, null, { timeout: 15000 });
		await f.evaluate(PROBE); await f.evaluate(ARM);
		const id = 'general.interaction.spellcheck-words';
		const removed = await f.evaluate(id => { const n = document.getElementById('setting-' + id); if (!n) return false; n.remove(); return true; }, id);
		const r = await f.evaluate(COLLECT);
		t.log(`${surface} missing hand row: expected ${r.missing.want}, absent ${r.missing.gone.join(',') || 'none'}`);
		await t.check(`${surface}: omission control removed the real hand-authored Spelling row`, removed);
		await t.check(`${surface}: collector rejects the missing hand-authored row`, r.missing.gone.includes(id), JSON.stringify(r.missing));
	};
}

/* R97 product 1: capture counts on the key's own dispatch, around the product listeners. Resume uses the existing
   public action at Code commit, so the real onboarding window holds the still-pending Settings chapter inert. */
for (const surface of ['normal', 'sandbox']) {
	tests[`R97 keys under Resume setup and in Usage build no hidden Settings (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		await t.page.addInitScript(() => {
			window.addEventListener('keydown', e => {
				const R = window.__pscCovered;
				if (!R || !['Tab', 'F3', 'f', 'F', 'a', 'A'].includes(e.key)) return;
				R.seen = true; R.before = document.querySelectorAll('#pm-settings-root [data-o55-fill="pending"]').length;
				const panel = document.getElementById('panel-settings');
				R.active = panel.classList.contains('active'); R.inert = !!panel.closest('[inert]');
				R.modal = document.documentElement.hasAttribute('data-o55-open');
			}, true);
		});
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		/* Warm Usage before the pending-page setup; its normal first entry may otherwise consume the idle interval. */
		await f.locator('#tab-usage').click(); await t.settle(); await f.locator('#tab-settings').click(); await t.settle();
		for (const [cover, key] of [['resume', 'Tab'], ['resume', 'Shift+Tab'], ['usage', 'F3'], ['usage', 'Shift+F3'], ['usage', 'Control+f'], ['usage', 'Meta+f'], ['resume', 'Control+a'], ['resume', 'Meta+a'], ['usage', 'Control+a'], ['usage', 'Meta+a']]) {
			await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
			await f.evaluate(cover => {
				const root = document.getElementById('pm-settings-root');
				const R = window.__pscCovered = { ready: false, seen: false };
				const mo = new MutationObserver(() => {
					if (root.querySelector('.domain-link.active')?.dataset.domain !== 'code') return;
					mo.disconnect();
					if (cover === 'resume') window.PM7_ONBOARDING_CINEMATIC.resume();
					else document.getElementById('tab-usage').click();
					R.ready = true;
				});
				const after = e => {
					if (!R.seen || !['Tab', 'F3', 'f', 'F', 'a', 'A'].includes(e.key)) return;
					R.after = root.querySelectorAll('[data-o55-fill="pending"]').length; R.done = true;
				};
				mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
				document.addEventListener('keydown', after, true);
				R.stop = () => { mo.disconnect(); document.removeEventListener('keydown', after, true); };
			}, cover);
			try {
				await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
				await f.waitForFunction(() => window.__pscCovered.ready, null, { timeout: 5000 });
				if (cover === 'resume') await f.waitForFunction(() => document.documentElement.hasAttribute('data-o55-open') && !!document.getElementById('panel-settings').closest('[inert]'), null, { timeout: 5000 });
				await t.page.keyboard.press(key);
				const r = await f.evaluate(() => { const { stop, ...r } = window.__pscCovered; return r; });
				t.log(`${surface} ${cover} ${key}: active ${r.active}, inert ${r.inert}, modal ${r.modal}; pending ${r.before} -> ${r.after}`);
				await t.check(`${surface} ${cover} ${key}: key reached pending Settings behind the other view`, r.seen && r.before > 0 && (cover === 'resume' ? r.active && r.inert && r.modal : !r.active), JSON.stringify(r));
				await t.check(`${surface} ${cover} ${key}: key constructs no hidden Settings list`, r.done && r.after === r.before, JSON.stringify(r));
			} finally {
				await f.evaluate(() => window.__pscCovered.stop());
				if (cover === 'resume') {
					await f.evaluate(() => window.PM7_ONBOARDING_CINEMATIC.close());
					await f.waitForFunction(() => !document.documentElement.hasAttribute('data-o55-open'), null, { timeout: 5000 });
				} else { await f.locator('#tab-settings').click(); await t.settle(); }
			}
		}
	};
}
for(const surface of ['normal','sandbox']){
	tests[`R93 #8 Tab in Usage does not fill hidden Settings (${surface})`]=async(t)=>{
		if(!t.app.surfaces().includes(surface)){await t.check(`${surface} surface not asked for`,true);return;}
		await t.viewport(1920,1080);await muteSound(t.page);if(t.args.motion==='reduce')await t.emulate({reducedMotion:'reduce'});
		await t.page.addInitScript(()=>{
			const early=e=>{const R=window.__pscHidden;if(!R||e.key!=='Tab')return;R.seen=true;R.hidden=!document.getElementById('panel-settings').classList.contains('active');R.before=document.querySelectorAll('#pm-settings-root [data-o55-fill="pending"]').length;};
			window.__pscHiddenEarly=early;window.addEventListener('keydown',early,true);
		});
		const f=await t.app.open({sandbox:surface==='sandbox'});await t.app.resetLayout().catch(()=>{});await f.locator('#tab-settings').click();await t.settle();
		await f.locator('#tab-usage').click();await t.settle();await f.locator('#tab-settings').click();await t.settle();
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();await t.page.waitForTimeout(700);
		await f.evaluate(()=>{
			const root=document.getElementById('pm-settings-root'),pending=()=>root.querySelectorAll('[data-o55-fill="pending"]').length;
			const R=window.__pscHidden={ready:false,seen:false};
			const mo=new MutationObserver(()=>{
				if(root.querySelector('.domain-link.active')?.dataset.domain!=='code')return;mo.disconnect();R.atCommit=pending();
				document.getElementById('tab-usage').click();R.ready=true;
			});
			const key=e=>{if(e.key==='Tab'){R.after=pending();R.done=true;}};
			mo.observe(root,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});window.addEventListener('keydown',key,true);
			R.stop=()=>{mo.disconnect();window.removeEventListener('keydown',key,true);window.removeEventListener('keydown',window.__pscHiddenEarly,true);};
		});
		try{
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();await f.waitForFunction(()=>window.__pscHidden.ready,null,{timeout:5000});
			await t.page.keyboard.press('Tab');await f.waitForFunction(()=>window.__pscHidden.done,null,{timeout:3000}).catch(()=>{});
			const r=await f.evaluate(()=>{const{stop,...r}=window.__pscHidden;return r;});t.log(`${surface} Usage Tab: hidden ${r.hidden}; pending ${r.before} -> ${r.after}`);
			await t.check(`${surface}: Tab reached Usage while hidden Settings had pending lists`,r.seen&&r.hidden&&r.before>0,JSON.stringify(r));
			await t.check(`${surface}: Tab constructs no hidden Settings list`,r.done&&r.after===r.before,JSON.stringify(r));
		}finally{await f.evaluate(()=>window.__pscHidden.stop());}
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R106 P1 Select All includes pending chapter rows (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		await t.emulate({ reducedMotion: t.args.motion === 'reduce' ? 'reduce' : 'no-preference' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		const platform = await f.evaluate(() => navigator.platform);
		const selectAllKey = selectAllModifier(platform) + '+A';
		t.log(`${surface} Select All key: ${selectAllKey} (browser platform ${platform})`);
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
		await f.evaluate(() => {
			const root = document.getElementById('pm-settings-root'), pending = () => root.querySelectorAll('[data-o55-fill="pending"]').length;
			const R = window.__pscSelectAll = { ready: false, seen: false };
			const mo = new MutationObserver(() => { if (root.querySelector('.domain-link.active')?.dataset.domain === 'code') { mo.disconnect(); R.ready = true; } });
			const selectAll = e => (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'a';
			const before = e => {
				if (!selectAll(e)) return;
				R.seen = true; R.before = pending();
				R.targetPending = !!root.querySelector('#section-editor-terminal-look [data-o55-fill="pending"]');
				R.chapterFocus = e.target.matches('.domain-link[data-domain="code"]') && document.activeElement === e.target;
			};
			const after = e => { if (selectAll(e)) { R.after = pending(); R.done = true; } };
			mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
			window.addEventListener('keydown', before, true); document.addEventListener('keydown', after, true);
			R.stop = () => { mo.disconnect(); window.removeEventListener('keydown', before, true); document.removeEventListener('keydown', after, true); getSelection().removeAllRanges(); };
		});
		try {
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
			await f.waitForFunction(() => window.__pscSelectAll.ready, null, { timeout: 5000 });
			await t.page.keyboard.press(selectAllKey);
			const r = await f.evaluate(() => { const { stop, ...r } = window.__pscSelectAll; return { ...r, selectedTerminal: getSelection().toString().includes('Terminal colors') }; });
			t.log(`${surface} Select All: pending ${r.before} -> ${r.after}, Terminal look pending ${r.targetPending}, chapter focus ${r.chapterFocus}, selected Terminal colors ${r.selectedTerminal}`);
			await t.check(`${surface}: Select All reached the chapter button while Terminal look was pending`, r.seen && r.chapterFocus && r.before > 0 && r.targetPending, JSON.stringify(r));
			await t.check(`${surface}: Select All filled every pending list during key dispatch`, r.done && r.after === 0, JSON.stringify(r));
			await t.check(`${surface}: native selection includes Terminal colors before Copy`, r.selectedTerminal, JSON.stringify(r));
		} finally { await f.evaluate(() => window.__pscSelectAll.stop()); }
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R106 P1 Select All inside editing controls leaves pending Settings alone (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		await t.emulate({ reducedMotion: t.args.motion === 'reduce' ? 'reduce' : 'no-preference' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		const platform = await f.evaluate(() => navigator.platform);
		const selectAllKey = selectAllModifier(platform) + '+A';
		t.log(`${surface} Select All key: ${selectAllKey} (browser platform ${platform})`);
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		for (const kind of ['input', 'textarea', 'contenteditable', 'plaintext-only', 'code-editor']) {
			await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
			await f.evaluate(kind => {
				const root = document.getElementById('pm-settings-root'), pending = () => root.querySelectorAll('[data-o55-fill="pending"]').length;
				const R = window.__pscEditing = { ready: false, seen: false };
				let fixture, control;
				const mo = new MutationObserver(() => {
					if (root.querySelector('.domain-link.active')?.dataset.domain !== 'code') return;
					mo.disconnect();
					fixture = document.createElement('div'); fixture.style.cssText = 'position:fixed;left:400px;top:30px;z-index:99999';
					control = document.createElement(kind === 'input' || kind === 'textarea' ? kind : 'span');
					if (kind === 'input' || kind === 'textarea') control.value = 'editing words';
					else { control.textContent = 'editing words'; control.tabIndex = 0; }
					if (kind === 'contenteditable') fixture.contentEditable = 'true';
					if (kind === 'plaintext-only') control.contentEditable = 'plaintext-only';
					if (kind === 'code-editor') fixture.className = 'cm-editor';
					fixture.append(control); root.append(fixture); control.focus({ preventScroll: true });
					if (kind === 'contenteditable' || kind === 'plaintext-only') {
						const caret = document.createRange(); caret.selectNodeContents(control); caret.collapse(false);
						getSelection().removeAllRanges(); getSelection().addRange(caret);
					}
					R.ready = true;
				});
				const key = e => (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'a';
				const before = e => { if (key(e)) { R.seen = true; R.before = pending(); R.focused = fixture.contains(e.target) && fixture.contains(document.activeElement); } };
				const after = e => { if (key(e)) { R.after = pending(); R.prevented = e.defaultPrevented; R.done = true; } };
				mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
				window.addEventListener('keydown', before, true); document.addEventListener('keydown', after, true);
				R.selection = () => kind === 'input' || kind === 'textarea' ? control.value.slice(control.selectionStart, control.selectionEnd) : getSelection().toString();
				R.stop = () => { mo.disconnect(); window.removeEventListener('keydown', before, true); document.removeEventListener('keydown', after, true); fixture?.remove(); getSelection().removeAllRanges(); };
			}, kind);
			try {
				await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
				await f.waitForFunction(() => window.__pscEditing.ready, null, { timeout: 5000 });
				await t.page.keyboard.press(selectAllKey);
				const r = await f.evaluate(() => { const { stop, selection, ...r } = window.__pscEditing; return { ...r, selected: selection() }; });
				t.log(`${surface} ${kind} Select All: pending ${r.before} -> ${r.after}, focused ${r.focused}, default prevented ${r.prevented}`);
				await t.check(`${surface} ${kind}: Select All reached the editor with pending lists`, r.seen && r.focused && r.before > 0, JSON.stringify(r));
				await t.check(`${surface} ${kind}: Select All fills no Settings list and keeps its native default`, r.done && r.after === r.before && !r.prevented, JSON.stringify(r));
				if (kind !== 'code-editor') await t.check(`${surface} ${kind}: native Select All selects only its editing text`, r.selected === 'editing words', JSON.stringify(r));
			} finally { await f.evaluate(() => window.__pscEditing.stop()); }
		}
	};
}
for (const surface of ['normal','sandbox']) {
	tests[`R93 #5 F3 and Shift+F3 fill pending text synchronously (${surface})`] = async(t)=>{
		if(!t.app.surfaces().includes(surface)){await t.check(`${surface} surface not asked for`,true);return;}
		await t.viewport(1920,1080);await muteSound(t.page);
		if(t.args.motion==='reduce')await t.emulate({reducedMotion:'reduce'});
		const f=await t.app.open({sandbox:surface==='sandbox'});await t.app.resetLayout().catch(()=>{});await f.locator('#tab-settings').click();await t.settle();
		for(const key of ['F3','Shift+F3']){
			await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();await t.page.waitForTimeout(700);
			await f.evaluate(()=>{
				const root=document.getElementById('pm-settings-root'),pending=()=>root.querySelectorAll('[data-o55-fill="pending"]').length;
				const R=window.__pscFind={ready:false,seen:false};
				const mo=new MutationObserver(()=>{if(root.querySelector('.domain-link.active')?.dataset.domain==='code'){mo.disconnect();R.ready=true;}});
				const key=e=>{if(e.key==='F3'){R.seen=true;R.before=pending();}};
				const after=e=>{if(e.key!=='F3')return;R.after=pending();R.text=!!root.querySelector('#section-editor-terminal-look')?.textContent.includes('Terminal colors');R.done=true;};
				mo.observe(root,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});window.addEventListener('keydown',key,true);document.addEventListener('keydown',after,true);
				R.stop=()=>{mo.disconnect();window.removeEventListener('keydown',key,true);document.removeEventListener('keydown',after,true);};
			});
			try{
				await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();await f.waitForFunction(()=>window.__pscFind.ready,null,{timeout:5000});
				await t.page.keyboard.press(key);await f.waitForFunction(()=>window.__pscFind.done,null,{timeout:3000}).catch(()=>{});
				const r=await f.evaluate(()=>{const{stop,...r}=window.__pscFind;return r;});t.log(`${surface} ${key}: pending ${r.before} -> ${r.after}, Terminal colors present ${r.text}`);
				await t.check(`${surface} ${key}: the key reached pending Code content`,r.seen&&r.before>0,JSON.stringify(r));
				await t.check(`${surface} ${key}: pending text is filled within the key dispatch`,r.done&&r.after===0&&r.text,JSON.stringify(r));
			}finally{await f.evaluate(()=>window.__pscFind.stop());}
		}
	};
}
/* FO-245 round 3: the looks every fling route runs in. Glass Dark and Glass Light are in by default (A245 high finding 2:
   their wallpaper passed the round 1 reading with no row on screen); `--set looks=all` runs all ten looks, `--set looks=a,b` any of them;
   the old `--set flingLooks=` name still works. */
export const FLING_LOOKS = ['basic-dark', 'nier-light', 'glass-dark', 'glass-light'];
export const flingLooks = (arg) => lookFilter(arg && typeof arg === 'object' ? arg : { flingLooks: arg }, { fallback: FLING_LOOKS, legacy: ['flingLooks'], all: ALL });
/* PM7KIT-LOOK-KNOB-NAMES: R92 P1's More options row ran its own list, so `--set looks=` never bounded it: it ran all
   four looks whatever was asked, and an unknown name was never refused. Its own four are Basic Dark, NieR Light and
   both Glass looks (Glass is in them because a 4 px snap from the Glass card border adopting a frame late is only
   visible there, KIT-1); the row now takes the shared filter, with its old `--set moreLooks=` name, so a name no look
   has is refused instead of filtering to nothing. */
export const MORE_LOOKS = ['basic-dark', 'nier-light', 'glass-dark', 'glass-light'];
export const moreLooks = (args) => lookFilter(args, { fallback: MORE_LOOKS, legacy: ['moreLooks'], all: ALL });
/* FO-245 round 4 (R143 medium 2, exported for tools/settings-chapter.selftest.mjs): End on a focused tab of a fresh
   AI & Providers belongs to the tab list, as on main: the last tab is selected and focused, still in view, and the
   document does not move. Round 3's End/Home listener ran in the capture phase before the tab list and jumped the
   document 2,023 px to the chapter's end. The precondition is the chapter still having unmounted pages at the key, which
   is when that listener acts. */
export const TAB_END_TRAVEL = 2;
export function tabEndVerdict(r) {
	const ok0 = !!r && !!r.key && r.focusTab === true && r.coldAtKey > 0 && r.tabs > 1 && r.startIndex >= 0 && r.startIndex < r.tabs - 1;
	return [
		{ name: 'End reached a focused tab, not the last, while the chapter still had unmounted pages', ok: ok0,
			detail: !r || !r.key ? 'no trusted End was seen on the tab' : `focus on a tab ${r.focusTab}, tab ${r.startIndex + 1} of ${r.tabs}, ${r.coldAtKey} unmounted page(s) at the key` },
		{ name: 'End on a focused tab selects and focuses the last tab, which stays in view', ok: ok0 && r.lastSelected === true && r.lastFocused === true && r.lastInView === true,
			detail: r ? `last tab selected ${r.lastSelected}, focused ${r.lastFocused}, in view ${r.lastInView}; focus after on ${r.focusAfter}` : 'no reading' },
		{ name: `End on a focused tab leaves the document where it was (within ${TAB_END_TRAVEL} px)`, ok: ok0 && r.maxTravel != null && r.maxTravel <= TAB_END_TRAVEL,
			detail: r ? `the document moved at most ${r.maxTravel} px (${r.scrolls} scroll events), ended ${r.travel} px from where it was` : 'no reading' }
	];
}
export async function tabEndRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
	await f.locator('#pm-settings-root .domain-link[data-domain="ai"]').first().click();
	await f.waitForFunction(()=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain==='ai',null,{timeout:5000}).catch(()=>{});
	await t.page.waitForTimeout(700);
	const pre = await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),v=sc.getBoundingClientRect();
		const tab=[...sc.querySelectorAll('[role="tablist"] [role="tab"]')].find(x=>{const r=x.getBoundingClientRect(),l=[...x.closest('[role="tablist"]').querySelectorAll('[role="tab"]')];return r.height>0&&r.top>=v.top&&r.bottom<=v.bottom&&l.indexOf(x)<l.length-1&&getComputedStyle(x).visibility==='visible';});
		if(!tab)return {tab:null};
		tab.focus({preventScroll:true});
		const list=[...tab.closest('[role="tablist"]').querySelectorAll('[role="tab"]')];
		const R=window.__pscTab={key:false,start:sc.scrollTop,maxTravel:0,scrolls:0,tabs:list.length,startIndex:list.indexOf(tab),manager:tab.dataset.manager||null};
		const key=e=>{if(e.key!=='End'||!e.isTrusted||R.key)return;R.key=true;R.focusTab=document.activeElement===tab;R.coldAtKey=sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;};
		const scroll=e=>{if(e.target.id!=='settings-document')return;R.scrolls++;R.maxTravel=Math.max(R.maxTravel,Math.round(Math.abs(e.target.scrollTop-R.start)));};
		window.addEventListener('keydown',key,{capture:true,passive:true});window.addEventListener('scroll',scroll,true);
		R.stop=()=>{window.removeEventListener('keydown',key,{capture:true,passive:true});window.removeEventListener('scroll',scroll,true);};
		return {tab:tab.id||tab.textContent.trim(),focused:document.activeElement===tab};
	});
	if (!pre.tab) { await t.check(`${surface}: AI & Providers shows a tab list in its first view`, false, 'no tab, other than a last one, in the first view'); return; }
	await t.page.keyboard.press('End');
	await f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document');let top=sc&&sc.scrollTop,t0=performance.now();const step=()=>{if(!sc)return res(true);if(sc.scrollTop!==top){top=sc.scrollTop;t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:15000}).catch(()=>{});
	const r = await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),R=window.__pscTab;R.stop();
		const a=document.activeElement,list=a&&a.closest?a.closest('[role="tablist"]'):null,tabs=list?[...list.querySelectorAll('[role="tab"]')]:[];
		const mgr=R.manager?sc.querySelector(`[data-pm51-manager="${CSS.escape(R.manager)}"]`):null;
		const all=mgr?[...mgr.querySelectorAll('[role="tablist"] [role="tab"]')]:tabs,last=all[all.length-1];
		const v=sc.getBoundingClientRect(),b=last?last.getBoundingClientRect():null;
		const {stop,...out}=R;
		return {...out,travel:Math.round(sc.scrollTop-R.start),lastSelected:!!last&&last.getAttribute('aria-selected')==='true',lastFocused:!!last&&a===last,
			lastInView:!!b&&b.height>0&&b.top>=v.top&&b.bottom<=v.bottom,focusAfter:a?a.tagName.toLowerCase()+(a.id?'#'+a.id:''):'none'};
	});
	t.log(`${surface} End on a focused tab (${pre.tab}): ${JSON.stringify(r)}`);
	for (const row of tabEndVerdict(r)) await t.check(`${surface}: ${row.name}`,row.ok,row.detail);
}
/* FO-245 round 5 (R144, exported for tools/settings-chapter.selftest.mjs): two more widgets whose own End/Home round
   4's listener overrode. Main is the reference for both; the precondition is the chapter still having unmounted pages at
   the key, which is when that listener acted.
   - The AI & Providers roster (.roster-list) is its own scroller. End after a click on a provider row scrolls the roster
     to its end (main: 487 px) and leaves the document where it was; r4 jumped the document 5,169-5,235 px to the
     chapter's end and left the roster where it was.
   - The General wallpaper picker's tiles (.wpk-row .wpk-tile, radios) take Home in a delegated keydown listener on
     document, which ran after r4's. After a real wheel down to the picker and a click on its first tile, Home keeps the
     focus on that tile and the document where it was (main: still at about 480 px); r4 jumped it to the chapter's top. */
export const GUARD_TRAVEL = 2;
export const ROSTER_MIN_ROOM = 40;
export const WPK_MIN_TOP = 100;
export function rosterEndVerdict(r) {
	const ok0 = !!r && !!r.key && r.focusRoster === true && r.coldAtKey > 0 && r.rosterRoom > ROSTER_MIN_ROOM;
	return [
		{ name: 'End reached a focused provider row of the roster, with room to scroll the roster and unmounted pages in the chapter', ok: ok0,
			detail: !r || !r.key ? 'no trusted End was seen on the roster' : `focus in the roster ${r.focusRoster} (${r.focusAtKey}), the roster could scroll ${r.rosterRoom} px more, ${r.coldAtKey} unmounted page(s) at the key` },
		{ name: `End on a provider row scrolls the roster to its end (within ${GUARD_TRAVEL} px)`, ok: ok0 && r.rosterEnd != null && r.rosterMax != null && r.rosterEnd > r.rosterStart && r.rosterMax - r.rosterEnd <= GUARD_TRAVEL,
			detail: r ? `the roster went from ${r.rosterStart} to ${r.rosterEnd} px of ${r.rosterMax}` : 'no reading' },
		{ name: `End on a provider row leaves the document where it was (within ${GUARD_TRAVEL} px)`, ok: ok0 && r.maxTravel != null && r.maxTravel <= GUARD_TRAVEL,
			detail: r ? `the document moved at most ${r.maxTravel} px (${r.scrolls} scroll events), ended ${r.travel} px from where it was` : 'no reading' }
	];
}
export function wpkHomeVerdict(r) {
	const ok0 = !!r && !!r.key && r.focusFirst === true && r.coldAtKey > 0 && r.startTop >= WPK_MIN_TOP && r.wheels > 0;
	return [
		{ name: 'Home reached the wallpaper picker\'s focused first tile after a real wheel, with the document scrolled and unmounted pages in the chapter', ok: ok0,
			detail: !r || !r.key ? 'no trusted Home was seen on the picker' : `focus on the first tile ${r.focusFirst}, the document at ${r.startTop} px after ${r.wheels} wheel step(s), ${r.coldAtKey} unmounted page(s) at the key` },
		{ name: 'Home on the first tile keeps the focus on it, chosen', ok: ok0 && r.firstFocused === true && r.firstChecked === true,
			detail: r ? `the first tile focused ${r.firstFocused}, checked ${r.firstChecked}; focus after on ${r.focusAfter}` : 'no reading' },
		{ name: `Home on the wallpaper picker leaves the document where it was (within ${GUARD_TRAVEL} px)`, ok: ok0 && r.maxTravel != null && r.maxTravel <= GUARD_TRAVEL,
			detail: r ? `the document moved at most ${r.maxTravel} px (${r.scrolls} scroll events), ended ${r.travel} px from where it was` : 'no reading' }
	];
}
/* one guard's page: the chapter fresh (entered from another one), at 1920x1080, with the run's motion */
async function guardPage(t, surface, from, to) {
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	await f.locator(`#pm-settings-root .domain-link[data-domain="${from}"]`).first().click(); await t.page.waitForTimeout(700);
	await f.locator(`#pm-settings-root .domain-link[data-domain="${to}"]`).first().click();
	await f.waitForFunction((to)=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain===to,to,{timeout:5000}).catch(()=>{});
	await t.page.waitForTimeout(700);
	return f;
}
/* the document and the roster have both held still for a second of animation frames (a smooth End animates either) */
const guardSettle = (f) => f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document'),rl=sc&&sc.querySelector('.roster-list');const at=()=>`${sc&&sc.scrollTop}/${rl&&rl.scrollTop}`;let top=at(),t0=performance.now();const step=()=>{if(!sc)return res(true);if(at()!==top){top=at();t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:15000}).catch(()=>{});
export async function rosterEndRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await guardPage(t, surface, 'general', 'ai');
	/* a provider row of the roster in view (in the roster's and the document's view), but not its last */
	const found = await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),rl=sc&&sc.querySelector('.roster-list');
		if(!rl)return null;
		const v=sc.getBoundingClientRect(),w=rl.getBoundingClientRect(),rows=[...rl.querySelectorAll('.resource-row')];
		const row=rows.slice(0,-1).find(x=>{const r=x.getBoundingClientRect();return r.height>8&&r.top>=Math.max(v.top,w.top)&&r.bottom<=Math.min(v.bottom,w.bottom)&&getComputedStyle(x).visibility==='visible';});
		if(!row)return {rows:rows.length};
		row.setAttribute('data-psc-guard','');return {rows:rows.length};
	});
	if (!found || !(await f.locator('[data-psc-guard]').count())) { await t.check(`${surface}: AI & Providers shows a roster with a provider row in view`, false, found ? `${found.rows} provider rows, none but the last wholly in view` : 'no roster'); return; }
	await pressWhereItStands(t, f, f.locator('[data-psc-guard]'), `${surface}: the press reaches the provider row`, {x:12,y:8});
	await f.evaluate(()=>document.querySelector('[data-psc-guard]')?.removeAttribute('data-psc-guard'));
	await t.page.waitForTimeout(500);
	await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),rl=sc.querySelector('.roster-list');
		const R=window.__pscGuard={key:false,start:sc.scrollTop,maxTravel:0,scrolls:0};
		const key=e=>{if(e.key!=='End'||!e.isTrusted||R.key)return;R.key=true;const a=document.activeElement;R.focusRoster=!!a&&rl.contains(a);R.focusAtKey=a?a.tagName.toLowerCase()+'.'+String(a.className).split(' ')[0]:'none';R.coldAtKey=sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;R.rosterStart=Math.round(rl.scrollTop);R.rosterRoom=Math.round(rl.scrollHeight-rl.clientHeight-rl.scrollTop);R.start=sc.scrollTop;};
		const scroll=e=>{if(e.target.id!=='settings-document')return;R.scrolls++;R.maxTravel=Math.max(R.maxTravel,Math.round(Math.abs(e.target.scrollTop-R.start)));};
		window.addEventListener('keydown',key,{capture:true,passive:true});window.addEventListener('scroll',scroll,true);
		R.stop=()=>{window.removeEventListener('keydown',key,{capture:true,passive:true});window.removeEventListener('scroll',scroll,true);};
	});
	await t.page.keyboard.press('End');
	await guardSettle(f);
	const r = await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),rl=sc.querySelector('.roster-list'),R=window.__pscGuard;R.stop();
		const {stop,...out}=R;
		return {...out,travel:Math.round(sc.scrollTop-R.start),rosterEnd:rl?Math.round(rl.scrollTop):null,rosterMax:rl?Math.round(rl.scrollHeight-rl.clientHeight):null};
	});
	t.log(`${surface} End on the roster: ${JSON.stringify(r)}`);
	for (const row of rosterEndVerdict(r)) await t.check(`${surface}: ${row.name}`,row.ok,row.detail);
}
export async function wpkHomeRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await guardPage(t, surface, 'code', 'general');
	if (!(await f.locator('#pm-settings-root #settings-document .wpk-row .wpk-tile').count())) { await t.check(`${surface}: General shows the wallpaper picker`, false, 'no .wpk-row .wpk-tile in the document'); return; }
	/* a real wheel over the document, a notch at a time, until the picker's first tile is in view away from the edges */
	const box = await f.locator('#settings-document').boundingBox();
	await t.page.mouse.move(box.x+box.width*.6,box.y+box.height*.5);
	const inView = () => f.evaluate(() => {const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect(),e=d.querySelector('.wpk-row .wpk-tile'),r=e&&e.getBoundingClientRect();return !!r&&r.height>4&&r.top>=v.top+80&&r.bottom<=v.bottom-80;});
	let wheels = 0;
	for (; wheels < 40 && !(await inView()); wheels++) { await t.page.mouse.wheel(0,120); await guardSettle(f); }
	if (!(await inView())) { await t.check(`${surface}: a real wheel brought the wallpaper picker's first tile into view`, false, `${wheels} wheel steps`); return; }
	await pressWhereItStands(t, f, f.locator('#pm-settings-root #settings-document .wpk-row .wpk-tile').first(), `${surface}: the press reaches the wallpaper picker's first tile`, {x:12,y:12});
	await t.page.waitForTimeout(500);
	await f.evaluate((wheels) => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),first=sc.querySelector('.wpk-row .wpk-tile');
		const R=window.__pscGuard={key:false,wheels,start:sc.scrollTop,maxTravel:0,scrolls:0};
		const key=e=>{if(e.key!=='Home'||!e.isTrusted||R.key)return;R.key=true;R.focusFirst=document.activeElement===first;R.coldAtKey=sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;R.start=sc.scrollTop;R.startTop=Math.round(sc.scrollTop);};
		const scroll=e=>{if(e.target.id!=='settings-document')return;R.scrolls++;R.maxTravel=Math.max(R.maxTravel,Math.round(Math.abs(e.target.scrollTop-R.start)));};
		window.addEventListener('keydown',key,{capture:true,passive:true});window.addEventListener('scroll',scroll,true);
		R.stop=()=>{window.removeEventListener('keydown',key,{capture:true,passive:true});window.removeEventListener('scroll',scroll,true);};
	}, wheels);
	await t.page.keyboard.press('Home');
	await guardSettle(f);
	const r = await f.evaluate(() => {
		const sc=document.querySelector('#pm-settings-root #settings-document'),first=sc.querySelector('.wpk-row .wpk-tile'),R=window.__pscGuard;R.stop();
		const a=document.activeElement,{stop,...out}=R;
		return {...out,travel:Math.round(sc.scrollTop-R.start),firstFocused:!!first&&a===first,firstChecked:!!first&&first.getAttribute('aria-checked')==='true',focusAfter:a?a.tagName.toLowerCase()+'.'+String(a.className).split(' ')[0]:'none'};
	});
	t.log(`${surface} Home on the wallpaper picker: ${JSON.stringify(r)}`);
	for (const row of wpkHomeVerdict(r)) await t.check(`${surface}: ${row.name}`,row.ok,row.detail);
}
/* FO-245 round 6 (R145 medium, exported for tools/settings-chapter.selftest.mjs): End from a fresh Code & Tools lands at
   the end, as on main. Chrome animates a keyboard End (5-17 scroll events, even with scroll-behavior auto under Reduced
   Motion) toward the end it measured at the key. Round 3's cold-page mount ran in every scroll event, so on the round 5
   revert it mounted 2-5 pages during that animation; the document grew 1,100-1,700 px and the animation still stopped at
   the old end, 630-1,270 px short, in 26 of 112 presses. Main mounts only through its IntersectionObserver and always
   lands 45-46 px from the end (0 of 107 short). Round 6 mounts in the scroll event only while a wheel scroll is under way.
   Each press: Code & Tools entered fresh from General, then a trusted End (and Ctrl+End off Mac), alternately from a visible
   button of the first view (focused without scrolling) and after a trusted click on plain text (focus on the body). The press is
   judged once the document has held still for END_SETTLE ms (capped at END_CAP ms), and only when the chapter still had
   unmounted pages at the key and the key had more than END_MIN_TRAVEL px to go. END_GAP: main lands 45-46 px from the end in
   every press (R145, 107 presses, three hosts) and R145's shortest short landing was 634 px; 150 px is three times main's
   landing and under a quarter of the shortest short one. The revert is short in about one press in four, so END_REPS
   presses of each start (2 x END_REPS per surface) leave it green by chance about once in a hundred runs (0.77^16). */
export const END_GAP = 150;
export const END_REPS = 8;
export const END_MIN_TRAVEL = 5000;
export const END_SETTLE = 1500;
export const END_CAP = 6000;
export function endLandKey(platform, index) {
	return /^Mac/.test(platform) || index % 4 < 2 ? 'End' : 'Control+End';
}

export function endLandVerdict(list, want = 2 * END_REPS) {
	const presses = Array.isArray(list) ? list : [];
	const judgeable = (p) => !!p && p.key === true && p.coldAtKey > 0 && p.focusOk === true && p.travelWant > END_MIN_TRAVEL && p.settled === true && p.gap != null;
	const bad = presses.filter((p) => !judgeable(p));
	const ok0 = presses.length >= want && !bad.length;
	const short = presses.filter((p) => judgeable(p) && !(p.gap >= -2 && p.gap <= END_GAP));
	const line = (p) => p ? `${p.key === true ? p.keyName : 'no key'} from ${p.from}: gap ${p.gap} px${p.settled === true ? '' : ' (still scrolling at the cap)'}, ${p.coldAtKey} cold, ${p.travelWant} px to go, focus ${p.focusAtKey}` : 'no reading';
	return [
		{ name: `every End reached a fresh Code & Tools (unmounted pages at the key, more than ${END_MIN_TRAVEL} px to go, focus where the route put it) and its scroll settled`, ok: ok0,
			detail: presses.length < want ? `${presses.length} of ${want} presses read` : bad.length ? `not judgeable: ${bad.slice(0, 4).map(line).join('; ')}` : `${presses.length} presses, each with ${Math.min(...presses.map((p) => p.coldAtKey))}+ unmounted pages at the key` },
		{ name: `End from a fresh Code & Tools lands at the end: every press within ${END_GAP} px of it (main: 45-46 px)`, ok: ok0 && !short.length,
			detail: short.length ? `${short.length} of ${presses.length} short: ${short.slice(0, 6).map(line).join('; ')}` : `gaps ${presses.map((p) => p.gap).join(', ')} px` }
	];
}
export async function endLandRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await guardPage(t, surface, 'general', 'code');
	const platform = await f.evaluate(() => navigator.platform);
	t.log(`${surface} End landing browser platform: ${platform}`);
	const reps = Number(t.args.endReps || END_REPS), presses = [];
	for (let i = 0; i < 2 * reps; i++) {
		const from = i % 2 ? 'text' : 'button', keyName = endLandKey(platform, i);
		if (i) {
			await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
			await f.waitForFunction(()=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain==='code',null,{timeout:5000}).catch(()=>{});
			await t.page.waitForTimeout(700);
		}
		if (from === 'button') {
			await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const b=[...d.querySelectorAll('button')].find(x=>{const r=x.getBoundingClientRect();return r.height&&r.top>=v.top&&r.bottom<v.bottom&&getComputedStyle(x).visibility==='visible';});b?.focus({preventScroll:true});});
		} else {
			/* a trusted click on a plain paragraph of the first view (inside no control), which leaves focus on the body */
			const at=await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;p.setAttribute('data-psc-end-text','');const r=p.getBoundingClientRect();return {x:Math.min(20,r.width/3),y:r.height/2};});
			if (at) { await pressWhereItStands(t, f, f.locator('[data-psc-end-text]'), `${look} ${surface}: the press reaches the plain text`, at); await f.evaluate(()=>document.querySelector('[data-psc-end-text]')?.removeAttribute('data-psc-end-text')); await t.page.waitForTimeout(300); }
		}
		await f.evaluate((from) => {
			const sc=document.querySelector('#pm-settings-root #settings-document');
			const R=window.__pscEnd={key:false,from};
			const key=e=>{if(e.key!=='End'||!e.isTrusted||R.key)return;R.key=true;R.keyName=e.ctrlKey?'Control+End':'End';const a=document.activeElement;
				R.focusAtKey=a===document.body?'body':a?a.tagName.toLowerCase()+(sc.contains(a)?' in the document':' outside the document'):'none';
				R.focusOk=from==='button'?!!a&&a.tagName==='BUTTON'&&sc.contains(a):a===document.body;
				R.coldAtKey=sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;R.travelWant=Math.round(sc.scrollHeight-sc.clientHeight-sc.scrollTop);};
			window.addEventListener('keydown',key,{capture:true,passive:true});
			R.stop=()=>window.removeEventListener('keydown',key,{capture:true,passive:true});
		}, from);
		await t.page.keyboard.press(keyName);
		/* settled: the document has held still for END_SETTLE ms of animation frames, or END_CAP ms have passed */
		const settled = await f.evaluate(([quiet,cap])=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document'),t00=performance.now();let top=sc.scrollTop,h=sc.scrollHeight,t0=t00;const step=()=>{if(sc.scrollTop!==top||sc.scrollHeight!==h){top=sc.scrollTop;h=sc.scrollHeight;t0=performance.now();}if(performance.now()-t0>=quiet)return res(true);if(performance.now()-t00>=cap)return res(false);requestAnimationFrame(step);};requestAnimationFrame(step);}),[END_SETTLE,END_CAP]).catch(()=>false);
		const r = await f.evaluate((settled) => {
			const sc=document.querySelector('#pm-settings-root #settings-document'),R=window.__pscEnd;R.stop();
			const {stop,...out}=R;
			return {...out,settled,gap:Math.round(sc.scrollHeight-sc.clientHeight-sc.scrollTop),top:Math.round(sc.scrollTop)};
		}, settled);
		t.log(`${surface} End landing ${i + 1}/${2 * reps}: ${JSON.stringify(r)}`);
		presses.push(r);
	}
	for (const row of endLandVerdict(presses, 2 * reps)) await t.check(`${surface}: ${row.name}`,row.ok,row.detail);
}
/* the fling recorder, run in the page (exported for the selftest's route pins) */
export function armFling(route) {
	const root=document.getElementById('pm-settings-root'),deep=route!=='terminal',home=route==='home';
	const R=window.__pscFling={route,committed:false,sampled:false,pending:0,empty:[]};
	/* the route's target: Terminal look, or the chapter's last page (Containers) for the deep routes */
	const lastBody=()=>{const b=root.querySelectorAll('#settings-document [data-continuous-workspace-body]');return b[b.length-1]||null;};
	const firstBody=()=>root.querySelector('#settings-document [data-continuous-workspace-body]');
	const target=()=>home?firstBody()?.closest('[data-workspace-block]'):deep?lastBody()?.closest('[data-workspace-block]'):root.querySelector('#section-editor-terminal-look');
	const pendingNow=()=>deep?root.querySelectorAll('#settings-document [data-continuous-workspace-body][data-workspace-mounted="false"]').length:root.querySelectorAll('[data-o55-fill="pending"]').length;
	/* Home: its target, the first page, is mounted; what it must cross is the pages between, still unmounted */
	const targetPendingNow=()=>home?pendingNow()>0:deep?lastBody()?.dataset.workspaceMounted==='false':!!root.querySelector('#section-editor-terminal-look')?.querySelector('[data-o55-fill="pending"]');
	const entrance=(e)=>{if(!R.committed||e.animationName!=='pageIn')return;root.removeEventListener('animationstart',entrance,true);const a=e.target.getAnimations().find((x)=>x.animationName==='pageIn');R.enterEpoch=performance.timeOrigin+(a&&a.startTime!=null?a.startTime:performance.now());};
	root.addEventListener('animationstart',entrance,true);
	const mo=new MutationObserver(() => {
		if(root.querySelector('.domain-link.active')?.dataset.domain!=='code')return;
		mo.disconnect(); R.commitEpoch=performance.timeOrigin+performance.now(); const sc=root.querySelector('#settings-document'),sec=target();
		R.pending=pendingNow();
		R.targetPending=targetPendingNow();
		if(!sc||!sec){R.committed=true;return;}
		const b=sec.getBoundingClientRect(),v=sc.getBoundingClientRect();
		/* a deep wheel overshoots the bottom by a view, so it lands on the page's end whatever its estimate */
		R.start=sc.scrollTop;R.delta=deep?sc.scrollHeight-sc.scrollTop+sc.clientHeight:b.top-v.top+b.height*.55;R.height=sc.clientHeight;R.committed=true;
	});
	const scroll=e=>{
		const sc=e.target;
		if(sc.id==='settings-document'&&R.wheel&&(R.tops||(R.tops=[])).length<400)R.tops.push(sc.scrollTop);
		if(sc.id==='settings-document'&&R.wheel&&!R.timed){R.timed=true;const a=performance.now();sc.addEventListener('scroll',()=>{R.handler=Math.round((performance.now()-a)*10)/10;},{once:true});}
		/* R132-FOLLOWUPS 3: only a scroll after the delivered wheel arms (flingScrollGate mirrors this in node) */
		if(sc.id!=='settings-document'||!R.committed||!R.wheel||R.sampled||R.armed||Math.abs(sc.scrollTop-R.start)<R.height)return;
		R.armed=true;
		requestAnimationFrame(()=>{
			const v=sc.getBoundingClientRect();
			/* R97 #3: the sample is the first scroll frame, past one viewport, with the target in view (an
			   animated wheel scroll may cross the first viewport before it gets there) */
			const tb=target()?.getBoundingClientRect();
			R.targetInView=!!tb&&tb.height>0&&tb.bottom>v.top&&tb.top<v.bottom;
			if(!R.targetInView){R.armed=false;R.framesBefore=(R.framesBefore||0)+1;return;}
			R.top=sc.scrollTop;R.moved=R.wheelTop==null?null:R.top-R.wheelTop;
			R.empty=[...sc.querySelectorAll('[data-o55-fill="pending"]')].filter(l=>{
				if(l.closest('details:not([open])'))return false;
				const b=l.closest('[data-section-id]').getBoundingClientRect();
				if(!b.height||b.bottom<=v.top||b.top>=v.bottom)return false;
				const r=l.getBoundingClientRect();return r.height>0&&r.bottom>v.top&&r.top<v.bottom;
			}).map(l=>l.closest('[data-section-id]').dataset.sectionId);
			/* FO-245 r3: a page still unmounted in the view is empty too */
			for(const p of sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]')){const r=p.getBoundingClientRect();if(r.height>0&&r.bottom>v.top&&r.top<v.bottom)R.empty.push('page:'+p.dataset.continuousWorkspaceBody);}
			R.sampled=true;
		});
	};
	/* R97 #3: the precondition is judged when the input is delivered, not at the commit: three driver steps lie
	   between them, and an idle fill that finishes in that gap leaves nothing for the input to test. Passive, so
	   the scroll keeps its own path. The End route's key is its input (trusted, End only). */
	const wheel=e=>{
		if(!e.isTrusted||(e.type==='keydown'&&e.key!==(home?'Home':'End')))return;
		if(!R.committed||R.wheel)return;
		/* Home starts where End left the page: the travel is measured from there */
		if(home)R.start=root.querySelector('#settings-document')?.scrollTop??R.start;
		// The event clock can lead the listener when the renderer is busy. Keep delivery time for the DOM probe.
		R.wheel=performance.now();R.wheelEpoch=performance.timeOrigin+e.timeStamp;R.wheelPending=pendingNow();
		R.wheelTargetPending=targetPendingNow();
		R.wheelTop=root.querySelector('#settings-document')?.scrollTop??null;
		const doc=root.querySelector('#settings-document')?.getBoundingClientRect();R.wheelBox=doc?{x:doc.left,y:doc.top,width:doc.width,height:doc.height}:null;
		const ae=document.activeElement;R.wheelFocus=ae===document.body?'body':ae?ae.tagName.toLowerCase()+(ae.id?'#'+ae.id:''):'none';
	};
	const kind=route==='end'||route==='end-text'||route==='home'?'keydown':'wheel';
	mo.observe(root,{childList:true,subtree:true,attributes:true,attributeFilter:['class']});
	window.addEventListener('scroll',scroll,true);
	window.addEventListener(kind,wheel,{capture:true,passive:true});
	R.stop=()=>{mo.disconnect();root.removeEventListener('animationstart',entrance,true);window.removeEventListener('scroll',scroll,true);window.removeEventListener(kind,wheel,{capture:true,passive:true});};
}

export function keepFilm(dir, name, frames, reading) {
	mkdirSync(`${dir}/${name}`, { recursive: true });
	frames.forEach((f, i) => writeFileSync(`${dir}/${name}/${i}.png`, f.png));
	writeFileSync(`${dir}/${name}/film.json`, JSON.stringify({ walls: frames.map((f) => f.wall), ...reading }));
}
export async function inputDocBox(f, surface, at, fallback) {
	if (!at) return fallback;
	const off = surface === 'sandbox' ? await f.frameElement().then((h) => h.boundingBox()).catch(() => null) : null;
	return { x: (off ? off.x : 0) + at.x, y: (off ? off.y : 0) + at.y, width: at.width, height: at.height };
}
export async function runFlingLook(t, f, look, surface, route, hooks = {}) {
	/* FO-245 round 2: one attempt drives the whole route (General, then Code, then the wheel or End) with a fresh page
	   recorder and film; retryFling can repeat a clean attempt within the same budget */
	const attempt=async(k)=>{
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
		if (hooks.afterGeneral) await hooks.afterGeneral();
		const box = await f.locator('#settings-document').boundingBox();
		await f.evaluate(armFling, route);
		/* FO-245: the compositor's frames from before the press to after the fling settles (flingFilm) */
		const client=await t.page.context().newCDPSession(t.page);let film,frames=[];
		try {
			/* the capture-fidelity marker (flingFilm): top right of the top page, outside the settings document. A Web
			   Animations opacity animation, which the page's reduced-motion rules (animation: none) cannot stop. */
			await t.page.evaluate(()=>{const d=document.createElement('div');d.id='psc-vsync-marker';d.setAttribute('aria-hidden','true');Object.assign(d.style,{position:'fixed',right:'0',top:'0',width:'2px',height:'2px',background:'currentColor',willChange:'opacity',pointerEvents:'none',zIndex:'2147483647'});document.documentElement.appendChild(d);d.animate([{opacity:.5},{opacity:1}],{duration:1000,iterations:Infinity,direction:'alternate'});});
			film=await filmFling(client);
			await t.page.waitForFunction(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))));
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
			await f.waitForFunction(()=>window.__pscFling.committed,null,{timeout:5000});
			if(route==='end'){
				/* End scrolls the document from a control inside it: a visible button of the first view, focused without
				   scrolling (A245's route); the key is a trusted press */
				const focused=await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const b=[...d.querySelectorAll('button')].find(x=>{const r=x.getBoundingClientRect();return r.height&&r.top>=v.top&&r.bottom<v.bottom&&getComputedStyle(x).visibility==='visible';});b?.focus({preventScroll:true});return !!b&&document.activeElement===b;});
				if(!focused)t.log(`${look} ${surface} end attempt ${k}: no visible button in the document to focus`);
				await t.page.keyboard.press('End');
			}else if(route==='end-text'){
				/* FO-245 r4 (R143 high): a trusted click on plain text of the first view (a paragraph inside no control),
				   which leaves focus on the page's body, then a trusted End */
				const at=await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;p.setAttribute('data-psc-text-click','');const r=p.getBoundingClientRect();return {x:Math.min(20,r.width/3),y:r.height/2};});
				if(at){await pressWhereItStands(t, f, f.locator('[data-psc-text-click]'), `${look} ${surface}: the press reaches the plain text`, at);await f.evaluate(()=>document.querySelector('[data-psc-text-click]')?.removeAttribute('data-psc-text-click'));}
				else t.log(`${look} ${surface} end-text attempt ${k}: no plain text in the document's first view to click`);
				await t.page.keyboard.press('End');
			}else if(route==='home'){
				/* FO-248P: a trusted click on plain text of the first view (focus on the body: the chapter's own link, which
				   has the focus after its click, would keep End away from the document) and a trusted End; then, once the
				   document has held still for a second, a trusted click on plain text of that view at its position on the
				   screen (a locator click there can wait on actionability for good), then a trusted Home */
				const off=surface==='sandbox'?await f.frameElement().then((h)=>h.boundingBox()).catch(()=>null):null;
				const text=()=>f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;const r=p.getBoundingClientRect();return {x:r.left+Math.min(20,r.width/3),y:r.top+r.height/2};});
				const first=await text();
				if(first){await t.page.mouse.click((off?off.x:0)+first.x,(off?off.y:0)+first.y);await t.page.waitForTimeout(200);}
				await t.page.keyboard.press('End');
				await f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document');let top=sc.scrollTop,t0=performance.now();const step=()=>{if(sc.scrollTop!==top){top=sc.scrollTop;t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:15000}).catch(()=>{});
				const at=await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;const r=p.getBoundingClientRect();return {x:r.left+Math.min(20,r.width/3),y:r.top+r.height/2};});
				if(at){await t.page.mouse.click((off?off.x:0)+at.x,(off?off.y:0)+at.y);await t.page.waitForTimeout(300);}
				else t.log(`${look} ${surface} home attempt ${k}: no plain text in the end view to click`);
				/* INTEG4 (FO-248K + FO-248P): FO-248K compares the frames from the chapter commit to the input with the source view.
				   For Home the source view is the end view End left, so its window opens here, once End has settled and the
				   text is clicked: the End before it is judged by the End routes. */
				await f.evaluate(()=>{window.__pscFling.sourceTop=document.querySelector('#pm-settings-root #settings-document').scrollTop;});
				await f.evaluate(()=>{window.__pscFling.commitEpoch=performance.timeOrigin+performance.now();});
				await t.page.keyboard.press('Home');
			}else{
				const [delta] = await Promise.all([
					f.evaluate(()=>window.__pscFling.delta),
					t.page.mouse.move(box.x+box.width*.65,box.y+box.height*.55)
				]);
				await t.page.mouse.wheel(0,Math.ceil(delta));
			}
			await f.waitForFunction(()=>window.__pscFling.sampled,null,{timeout:5000}).catch(()=>{});
			/* the fling has settled when the scroller has held still for a second of animation frames */
			await f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document');let top=sc&&sc.scrollTop,t0=performance.now();const step=()=>{if(!sc)return res(true);if(sc.scrollTop!==top){top=sc.scrollTop;t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:15000}).catch(()=>{});
			frames=await film.stop();
			const r=await f.evaluate(()=>{const {stop,...r}=window.__pscFling;return r;});
			const docBox=await inputDocBox(f,surface,r.wheelBox,box);
			const view=t.page.viewportSize()||await t.page.evaluate(()=>({width:innerWidth,height:innerHeight}));
			const dom=await f.evaluate(domBands,{bands:FLING_FILM.bands,inset:FLING_FILM.inset,line:FLING_FILM.entrance.line,sourceTop:r.sourceTop??r.start??0}).catch(()=>null);
			const reading={box:docBox,view,wheel:r.wheelEpoch,commit:r.commitEpoch,enter:r.enterEpoch,dom,jump:flingJump(r)};
			const px=flingFilm(frames,reading);
			if(t.args?.frames)keepFilm(t.args.frames,`fling-${look}-${surface}-${route}-${k}-${Math.round(r.wheelEpoch)}`,frames,reading);
			t.log(`${look} ${surface} ${route} fling attempt ${k}: ${r.pending} pending at commit, target pending ${r.targetPending}; at input delivery ${r.wheel?`${r.wheelPending} pending, target pending ${r.wheelTargetPending}`:'no input seen'}; moved ${r.moved} px (${r.height} px view), target in view ${!!r.targetInView}; empty at scroll-frame rAF: ${r.empty.join(',')||'none'}; screencast: ${px.frames} frames, first destination ${px.dest?`frame ${px.dest.i} at ${px.dest.dt} ms${px.dest.bad?' BLANK':''}`:'none'}, first landed frame ${px.shown?`${px.shown.i} at ${px.shown.dt} ms`:'none'}, ${px.bad?px.bad.length:'?'} blank or unfilled from the commit, ${px.entering??'?'} held as the chapter entrance; visible content per band (DOM) at the source view ${dom&&dom.source?dom.source.join(''):'unread'} (scrollTop ${dom?`${dom.readAt} for ${dom.sourceTop}`:'?'}), settled ${dom&&dom.settled?dom.settled.join(''):'unread'} (scrollTop ${dom?`${dom.settledAt} of ${dom.max}`:'?'}); first visible content in band 0 at the source view: ${dom&&dom.sourceWho?dom.sourceWho[0]||'none':'unread'}, settled: ${dom&&dom.settledWho?dom.settledWho[0]||'none':'unread'}`);
			t.log(`${look} ${surface} ${route} attempt ${k} card rims, ms from the landed frame: ${JSON.stringify(px.cards)}`);
			t.log(`${look} ${surface} ${route} attempt ${k} screencast timeline (document box ${[docBox.x,docBox.y,docBox.width,docBox.height].map(Math.round).join(',')}; ms from the input: band detail per mille, ! blank or unfilled, ~ held as the chapter entrance): ${px.timeline||'none'}`);
			return {r,px};
		} finally {await t.page.evaluate(()=>document.getElementById('psc-vsync-marker')?.remove()).catch(()=>{});if(film&&!frames.length)await film.stop().catch(()=>{});await client.detach().catch(()=>{});await f.evaluate(()=>window.__pscFling.stop());}
	};
	const attempts=await retryFling(attempt,FLING_RETRY.attempts,route);
	for (const a of attempts) t.log(`${look} ${surface} ${route} fling attempt ${a.k}/${FLING_RETRY.attempts}: ${flingAttemptLine(a)}`);
	if (hooks.measureOnly) return lateCards(attempts);
	for (const row of flingRetryVerdict(attempts,route)) {
		const cpu = row.kind === CAPTURE_GAPS ? await captureCpuDetail(t.run?.chromeHost) : '';
		await t.check(`${look} ${surface}: ${row.name}`, row.ok, [row.detail, cpu].filter(Boolean).join('; '));
	}
	return lateCards(attempts);
}

/* FO-248P (R143 medium, exported for tools/settings-chapter.selftest.mjs): a held PageDown down a fresh Code & Tools. Each
   page edge the hold crosses showed its unmounted placeholder for a frame or more before main's observer mounted it (GTX
   1070 Ti films, 4 holds each: main 10, 7, 0 and 0 placeholder frames, FO-245 r6 35, 7, 6 and 0). PGDN: a hold is PGDN.keys
   trusted PageDowns PGDN.gap ms apart after a trusted click on plain text of the first view (focus on the body), filmed
   with the fling recorder's screencast and marker from before the first key until the document has held still for a
   second. Mid-scroll frames all show different rows, so a frame is not compared with the settled one: a placeholder
   frame is one where at least PGDN.empty of the four bands read under FLING_FILM.floor of edge detail (an unmounted page
   or an unfilled list covering half the view; rows, headings and section cards read 40-180 per mille, an empty band 0-9).
   Capture gaps are logged, not judged (unlike the fling routes): every page the hold reaches costs a mount frame of
   100-330 ms on the GTX 1070 Ti, on main as on the fix, and the screencast delivers nothing across it (21 of 26 fix
   attempts had a gap over three medians, with 0 placeholder frames in all 26), so a resolved capture would almost never
   come. A hold is judged on every frame captured from its first key on, and needs PGDN.minFrames of them; main shows
   11-72 placeholder frames in every hold (16 of 16), so the bound costs no power there. The gap stays on the tool-issues
   list (FO248P-PGDN-GAP). */
export const PGDN = { keys: 15, gap: 50, quarters: 4, empty: 2, holds: 2, minCold: 3, minViews: 5, minFrames: 60 };
export function pgdnFilm(frames, { box, view, key }) {
	if (!frames || !frames.length || !box || !view || !(key > 0)) return { frames: frames ? frames.length : 0 };
	const imgs = frames.map((f) => decodePng(f.png)), sx = imgs[0].width / view.width, sy = imgs[0].height / view.height, i = FLING_FILM.inset;
	const rect = { x0: Math.max(0, Math.round((box.x + i) * sx)), y0: Math.max(0, Math.round((box.y + i) * sy)), x1: Math.min(imgs[0].width, Math.round((box.x + box.width - i) * sx)), y1: Math.min(imgs[0].height, Math.round((box.y + box.height - i) * sy)) };
	const after = frames.map((f, k) => ({ i: k, dt: +(f.wall - key).toFixed(1) })).filter((r) => r.dt >= 0);
	/* INTEG4: the four quarters FO-248P measured (FO-248K's FLING_FILM.bands is 16, for the fling judge's narrow bands) */
	for (const r of after) { r.bands = filmBands(imgs[r.i], rect, PGDN.quarters); r.bad = r.bands.filter((v) => v < FLING_FILM.floor).length >= PGDN.empty; }
	const gaps = after.slice(1).map((r, k) => +(r.dt - after[k].dt).toFixed(1)), sorted = gaps.slice().sort((x, y) => x - y);
	const median = sorted.length ? sorted[sorted.length >> 1] : null, maxGap = gaps.length ? Math.max(...gaps) : null;
	return { frames: frames.length, after: after.length, median, maxGap, resolved: after.length >= PGDN.minFrames, bad: after.filter((r) => r.bad).map(({ i, dt, bands }) => ({ i, dt, bands })) };
}
export function pgdnAttempt(r, px) {
	const route = !!r && r.keys >= PGDN.keys && r.focus === 'body' && r.coldAtKey >= PGDN.minCold && r.mounted >= 1 && r.views >= PGDN.minViews && r.settled === true && Number.isInteger(r.coldFrames);
	const bad = px && Array.isArray(px.bad) ? px.bad.length : 0, resolved = !!px && px.resolved === true;
	return { route, bad, resolved, dom: route ? r.coldFrames : null, retry: route && bad === 0 && r.coldFrames === 0 && !resolved };
}
/* The pixel row is judged on the normal surface only. In T3's sandboxed preview (an opaque, out-of-process frame) the fix
   still shows short blank bands during a hold (0-17 frames per hold, 14 of 16 holds on the GTX 1070 Ti and Alexis) at
   frames where no unmounted page is in the view (the DOM row: 0 in 32 of 32 fix holds, main 2-15 in 30 of 32): the
   frame's compositor scrolls ahead of what its page has painted, which page code does not reach. Main shows the same
   bands there (0-60 per hold). They are logged in the detail and listed on the tool-issues list (FO248P-SANDBOX-PGDN). */
export function pgdnVerdict(list, { pixels = true } = {}) {
	const holds = Array.isArray(list) ? list : [];
	const line = (h) => `hold ${h.n}: ${h.r ? `${h.r.keys} PageDown, focus ${h.r.focus}, ${h.r.coldAtKey} cold at the first key, ${h.r.mounted} mounted, ${h.r.views} views, settled ${h.r.settled}` : 'no reading'}; ${h.attempts.map((a, k) => `attempt ${k + 1}: ${a.dom == null ? '' : `${a.dom} animation frame(s) with an unmounted page in view${a.dom ? ' [' + (a.r && a.r.coldAt || []).map(([t, p]) => `${t} ms ${p} %`).join('; ') + ']' : ''}, `}${a.px ? `${a.px.frames} frames, largest gap ${a.px.maxGap} ms / median ${a.px.median} ms, ${a.bad} placeholder frame(s)${a.bad ? ' [' + a.px.bad.slice(0, 4).map((b) => `${b.dt} ms ${b.bands.join('/')}`).join('; ') + ']' : ''}` : 'no film'}${a.resolved ? '' : `, under ${PGDN.minFrames} frames after the first key: not judged`}`).join('; ')}`;
	const judge = holds.length > 0 && holds.every((h) => h.attempts.length && h.attempts.every((a) => a.route));
	const clean = judge && holds.every((h) => h.attempts.every((a) => a.bad === 0) && h.attempts.at(-1).resolved);
	const dom = judge && holds.every((h) => h.attempts.every((a) => a.dom === 0));
	return [
		{ name: `every hold was ${PGDN.keys} trusted PageDowns from body focus over a fresh Code & Tools with ${PGDN.minCold}+ unmounted pages ahead, mounted a page and settled`, ok: judge, detail: holds.length ? holds.filter((h) => !h.attempts.every((a) => a.route)).slice(0, 3).map(line).join(' | ') || `${holds.length} holds` : 'no hold ran' },
		{ name: 'a held PageDown never draws an unmounted page: at no animation frame of the hold does one cover a tenth of the view (DOM, after the frame\'s scroll events)', ok: dom, detail: holds.map(line).join(' | ') || 'no hold ran' },
		...(pixels ? [{ name: 'a held PageDown never shows a page placeholder: no frame from the first key to the settled view has half its bands empty (screencast pixels)', ok: clean, detail: holds.map(line).join(' | ') || 'no hold ran' }] : [])
	];
}
export async function pgdnRoute(t, surface, opts = {}) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const looks = flingLooks(t.args);
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	if (opts.composite) await f.addStyleTag({content:FLING_COMPOSITE});
	const holds = [], per = Number(t.args.pgdnHolds || PGDN.holds);
	for (const look of looks) {
		await setLookBySetting(t,f,look);
		if (!(await guardPaintedLook(t,f,look,`${look} ${surface}`))) return;
		for (let n = 1; n <= per; n++) {
			const hold = { n: `${look} ${n}`, attempts: [], r: null };
			for (let k = 1; k <= FLING_RETRY.attempts; k++) {
				await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
				let box = await f.locator('#settings-document').boundingBox();
				const client = await t.page.context().newCDPSession(t.page); let film, frames = [], r = null;
				try {
					await t.page.evaluate(()=>{const d=document.createElement('div');d.id='psc-vsync-marker';d.setAttribute('aria-hidden','true');Object.assign(d.style,{position:'fixed',right:'0',top:'0',width:'2px',height:'2px',background:'currentColor',willChange:'opacity',pointerEvents:'none',zIndex:'2147483647'});document.documentElement.appendChild(d);d.animate([{opacity:.5},{opacity:1}],{duration:1000,iterations:Infinity,direction:'alternate'});});
					await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
					await f.waitForFunction(()=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain==='code',null,{timeout:5000}).catch(()=>{});
					const off=surface==='sandbox'?await f.frameElement().then((h)=>h.boundingBox()).catch(()=>null):null;
					const at=await f.evaluate(()=>{const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;const r=p.getBoundingClientRect();return {x:r.left+Math.min(20,r.width/3),y:r.top+r.height/2};});
					if(at){await t.page.mouse.click((off?off.x:0)+at.x,(off?off.y:0)+at.y);await t.page.waitForTimeout(200);}
					box = (await f.locator('#settings-document').boundingBox()) || box;
					await f.evaluate(()=>{const sc=document.querySelector('#pm-settings-root #settings-document');const R=window.__pscPgdn={keys:0,top0:sc.scrollTop};
						R.key=e=>{if(e.key!=='PageDown'||!e.isTrusted)return;if(!R.keys){R.at=performance.timeOrigin+performance.now();R.focus=document.activeElement===document.body?'body':(document.activeElement?.tagName||'none').toLowerCase();R.coldAtKey=sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;}R.keys++;};
						window.addEventListener('keydown',R.key,{capture:true,passive:true});
						/* DOM: at each animation frame of the hold (after its scroll events), an unmounted page covering a tenth of the view or more */
						R.cold=[];const tick=()=>{if(R.done)return;if(R.keys){const v=sc.getBoundingClientRect();let c=0;for(const b of sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]')){const r=b.getBoundingClientRect();c+=Math.max(0,Math.min(r.bottom,v.bottom)-Math.max(r.top,v.top));}const p=Math.round(100*c/v.height);if(p>=10)R.cold.push([Math.round(performance.timeOrigin+performance.now()-R.at),p]);}requestAnimationFrame(tick);};requestAnimationFrame(tick);});
					film = await filmFling(client);
					await t.page.waitForFunction(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))));
					for (let q = 0; q < PGDN.keys; q++) { await t.page.keyboard.press('PageDown'); await t.page.waitForTimeout(PGDN.gap); }
					const settled = await f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document');let top=sc.scrollTop,t0=performance.now();const step=()=>{if(sc.scrollTop!==top){top=sc.scrollTop;t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:15000}).then(()=>true).catch(()=>false);
					frames = await film.stop();
					r = await f.evaluate((settled)=>{const sc=document.querySelector('#pm-settings-root #settings-document'),R=window.__pscPgdn;R.done=true;window.removeEventListener('keydown',R.key,{capture:true,passive:true});
						return {keys:R.keys,at:R.at,focus:R.focus,coldAtKey:R.coldAtKey,mounted:R.coldAtKey-sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length,views:+((sc.scrollTop-R.top0)/sc.clientHeight).toFixed(1),top:Math.round(sc.scrollTop),settled,coldFrames:R.cold.length,coldAt:R.cold.slice(0,6)};},settled);
				} finally { await t.page.evaluate(()=>document.getElementById('psc-vsync-marker')?.remove()).catch(()=>{}); if (film && !frames.length) await film.stop().catch(()=>{}); await client.detach().catch(()=>{}); }
				const px = pgdnFilm(frames, { box, view: t.page.viewportSize(), key: r && r.at });
				const a = { px, r, ...pgdnAttempt(r, px) };
				hold.attempts.push(a); hold.r = r;
				t.log(`${look} ${surface} PageDown hold ${n} attempt ${k}: ${JSON.stringify(r)}; ${a.dom} animation frame(s) with an unmounted page in view; ${px.frames} frames, largest gap ${px.maxGap} ms / median ${px.median} ms, ${a.bad} placeholder frame(s)${a.bad ? ': ' + px.bad.slice(0, 6).map((b) => `${b.dt} ms ${b.bands.join('/')}`).join('; ') : ''}${a.retry ? ' -> retry' : ''}`);
				if (!a.retry) break;
			}
			holds.push(hold);
		}
	}
	const pixels = surface === 'normal';
	if (!pixels) t.log(`${surface} PageDown screencast, logged and not judged on this surface (pgdnVerdict): ${holds.map((h) => `${h.n} ${h.attempts.map((a) => a.bad).join('/')}`).join(', ')} placeholder frame(s) per attempt`);
	for (const row of pgdnVerdict(holds, { pixels })) await t.check(`${surface}: ${row.name}`,row.ok,row.detail);
}
export const STEP_OWNER = { settle: 350 };
export const STEP_OWNER_KINDS = {
	switch: { domain: 'code', keys: ['Space', 'Shift+Space'], label: 'a focused switch', effect: 'click' },
	button: { domain: 'code', keys: ['Space', 'Shift+Space'], label: 'a focused button', effect: 'click' },
	checkbox: { domain: 'code', keys: ['Space', 'Shift+Space'], label: 'a focused checkbox (placed in the chapter)', effect: 'click', fixture: 'checkbox' },
	tabs: { domain: 'ai', keys: ['ArrowDown', 'ArrowUp'], label: 'a focused tab strip', effect: 'focus' },
	radio: { domain: 'general', keys: ['ArrowDown', 'ArrowUp'], label: 'the focused radio swatches', effect: 'focus' },
	roster: { domain: 'ai', keys: ['ArrowDown', 'ArrowUp'], label: 'a focused roster row', effect: 'focus' },
	menu: { domain: 'code', keys: ['ArrowDown', 'ArrowUp'], label: 'an open dropdown menu', effect: 'menu' },
	slider: { domain: 'code', keys: ['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown'], label: 'a focused slider (placed in the chapter)', effect: 'value', fixture: 'range' },
	text: { domain: 'ai', keys: ['Space', 'PageDown', 'PageUp'], label: 'a focused text field', effect: 'text' },
	textarea: { domain: 'code', keys: ['Space', 'PageDown', 'PageUp'], label: 'a focused textarea (placed in the chapter)', effect: 'text', fixture: 'textarea' }
};
export function stepOwnerVerdict(kind, r) {
	const spec = STEP_OWNER_KINDS[kind], keys = r && Array.isArray(r.keys) ? r.keys : [];
	const ready = !!r && !!r.control && keys.length === spec.keys.length && keys.every((k) => k.cold > 0 && k.focusIn);
	const line = (k) => `${k.key}: ${k.cold} unmounted, focus on the control ${k.focusIn}, document ${k.top0} -> ${k.top1} in the dispatch${k.stopped ? ', propagation stopped by the control' : `, cancelled by the control ${k.dpCtl}, after it ${k.dpEnd}`}; ${JSON.stringify(k.effect)}`;
	const reached = (k) => {
		if (!k.effect || !k.effect.focusKept) return false;
		if (spec.effect === 'click') return k.effect.clicks === 1;
		if (spec.effect === 'value') return k.effect.before !== k.effect.after;
		if (spec.effect === 'text') return k.key !== 'Space' || (typeof k.effect.after === 'string' && typeof k.effect.before === 'string' && k.effect.after.length === k.effect.before.length + 1);
		if (spec.effect === 'menu') return k.effect.open === true;
		return true;
	};
	const want = { click: 'the control was clicked once and kept focus', value: 'the value changed and the control kept focus', text: 'Space typed a space; every key left focus in the field', menu: 'the menu stayed open with focus inside', focus: 'focus stayed in the control' }[spec.effect];
	return [
		{ name: `${spec.label}: the chapter had unmounted pages and the control held focus at every key (${spec.keys.join(', ')})`, ok: ready, detail: r && r.control ? `${r.control}; ${keys.map(line).join(' | ')}` : (r && r.missing) || 'no reading' },
		...spec.keys.map((key) => {
			const k = keys.find((x) => x.key === key);
			const kept = !!k && (k.stopped || (!(k.dpEnd && !k.dpCtl) && k.top1 === k.top0));
			return { name: `${spec.label}: ${key} stays with the control while pages are unmounted (the page neither cancels it after the control nor steps the document)`, ok: ready && kept, detail: k ? line(k) : 'no key seen' };
		}),
		...spec.keys.map((key) => {
			const k = keys.find((x) => x.key === key);
			return { name: `${spec.label}: ${key} reaches the control (${want})`, ok: ready && !!k && reached(k), detail: k ? line(k) : 'no key seen' };
		})
	];
}
function stepOwnerPick(kind) {
	const sc = document.querySelector('#pm-settings-root #settings-document'), v = sc.getBoundingClientRect();
	const shown = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top >= v.top + 8 && r.bottom <= v.bottom - 8 && getComputedStyle(e).visibility === 'visible'; };
	document.querySelectorAll('[data-psc-own]').forEach((e) => e.removeAttribute('data-psc-own'));
	document.getElementById('psc-step-fixture')?.remove();
	const fixtures = {
		checkbox: '<label style="display:inline-flex;gap:8px;align-items:center"><input type="checkbox" data-psc-own> step-key fixture</label>',
		range: '<input type="range" min="0" max="100" value="50" step="1" data-psc-own style="width:320px">',
		textarea: `<textarea rows="4" cols="48" data-psc-own>${Array.from({ length: 40 }, (_, i) => 'line ' + (i + 1)).join('\n')}</textarea>`
	};
	const fx = { checkbox: 'checkbox', slider: 'range', textarea: 'textarea' }[kind];
	let ctl = null;
	if (fx) {
		const host = sc.querySelector('[data-continuous-workspace-body][data-workspace-mounted="true"]');
		if (!host) return { missing: 'no mounted page to hold the fixture' };
		const d = document.createElement('div');
		d.id = 'psc-step-fixture'; d.style.cssText = 'margin:160px 24px 24px;padding:12px';
		d.innerHTML = fixtures[fx];
		host.prepend(d);
		ctl = d.querySelector('[data-psc-own]');
	} else {
		const pick = {
			switch: () => [...sc.querySelectorAll('[role="switch"]')].find(shown),
			button: () => [...sc.querySelectorAll('button:not([role]):not(.toggle):not([aria-haspopup])')].find((e) => shown(e) && !e.closest('[role="tablist"], [role="toolbar"], .roster-list')),
			tabs: () => [...sc.querySelectorAll('[role="tablist"] [role="tab"]')].find((e) => shown(e) && e !== [...e.closest('[role="tablist"]').querySelectorAll('[role="tab"]')].at(-1)),
			radio: () => [...sc.querySelectorAll('[role="radio"], input[type="radio"]')].find((e) => shown(e) && (e.getAttribute('aria-checked') === 'true' || e.checked)) || [...sc.querySelectorAll('[role="radio"], input[type="radio"]')].find(shown),
			roster: () => { const rl = sc.querySelector('.roster-list'); return rl ? [...rl.querySelectorAll('button, [tabindex]:not([tabindex="-1"]), a[href], [role="option"]')].find((e) => e.getClientRects().length) : null; },
			menu: () => [...sc.querySelectorAll('.pm51-dd-trigger, [aria-haspopup="listbox"], [aria-haspopup="menu"]')].find(shown),
			text: () => [...sc.querySelectorAll('input[type="text"], input[type="search"], input:not([type])')].find(shown)
		}[kind];
		ctl = pick ? pick() : null;
		if (!ctl && kind === 'roster') { const rl = sc.querySelector('.roster-list'); if (rl) { rl.scrollIntoView({ block: 'center', behavior: 'instant' }); ctl = [...rl.querySelectorAll('button, [tabindex]:not([tabindex="-1"]), a[href], [role="option"]')].find((e) => e.getClientRects().length); } }
		if (!ctl) return { missing: `no ${kind} in the chapter's view` };
	}
	ctl.setAttribute('data-psc-own', '');
	const r0 = ctl.getBoundingClientRect(), y = sc.scrollTop + r0.top - v.top;
	const want = y - v.height * 0.6 > 0 ? y - v.height * 0.6 : Math.max(0, y - 24);
	if (kind !== 'menu' && want > 0) sc.scrollTop = Math.round(want);
	const desc = (e) => `${e.tagName.toLowerCase()}${e.id ? '#' + e.id : ''}${e.getAttribute('role') ? '[' + e.getAttribute('role') + ']' : ''} "${(e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 32)}"`;
	return { control: desc(ctl), top: Math.round(sc.scrollTop) };
}
function stepOwnerArm() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), ctl = document.querySelector('[data-psc-own]');
	const menu = () => [...document.querySelectorAll('[role="listbox"], [role="menu"]')].find((m) => m.getClientRects().length && getComputedStyle(m).visibility === 'visible' && !sc.contains(m)) || [...document.querySelectorAll('[role="listbox"], [role="menu"]')].find((m) => m.getClientRects().length && getComputedStyle(m).visibility === 'visible');
	const owner = () => { const m = ctl && ctl.getAttribute('aria-expanded') === 'true' ? menu() : null; return m ? { contains: (n) => !!n && (n === ctl || ctl.contains(n) || m.contains(n)), menu: m } : ctl; };
	if (ctl && document.activeElement !== ctl && !ctl.contains(document.activeElement) && !(menu() && menu().contains(document.activeElement))) ctl.focus({ preventScroll: true });
	const R = window.__pscOwn = window.__pscOwn || { keys: [], clicks: 0 };
	R.cur = null; R.owner = owner;
	if (!R.armed) {
		R.armed = true;
		const cold = () => sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;
		window.addEventListener('keydown', (e) => { if (!e.isTrusted || e.key === 'Escape' || e.key === 'Shift') return; const o = R.owner(), a = document.activeElement; R.cur = { key: e.shiftKey && e.key === ' ' ? 'Shift+Space' : e.key === ' ' ? 'Space' : e.key, cold: cold(), top0: Math.round(sc.scrollTop), focusIn: !!o && (a === o || o.contains(a)), menuFocus: !!(o && o.menu), stopped: true }; }, true);
		document.addEventListener('keydown', (e) => { if (R.cur) R.cur.dpCtl = e.defaultPrevented; });
		window.addEventListener('keydown', (e) => { if (!R.cur) return; R.cur.stopped = false; R.cur.dpEnd = e.defaultPrevented; R.cur.top1 = Math.round(sc.scrollTop); });
		window.addEventListener('click', (e) => { const c = document.querySelector('[data-psc-own]'); if (c && e.target instanceof Node && (e.target === c || c.contains(e.target)) && R.blockClicks) { R.clicks++; e.stopPropagation(); e.preventDefault(); } }, true);
	}
	return { focused: !!ctl && (document.activeElement === ctl || ctl.contains(document.activeElement) || !!(menu() && menu().contains(document.activeElement))) };
}
function stepOwnerRead(effect) {
	const R = window.__pscOwn, ctl = document.querySelector('[data-psc-own]'), a = document.activeElement, o = R.owner();
	const k = R.cur || {};
	if (k.stopped) k.top1 = k.top0;
	const val = ctl ? ('value' in ctl ? String(ctl.value) : ctl.getAttribute('aria-valuenow')) : null;
	const out = { ...k, effect: { focusKept: !!o && (a === o || o.contains(a)), clicks: R.clicks, after: val, before: R.before, open: effect === 'menu' ? !!(o && o.menu && o.menu.getClientRects().length > 0) : undefined } };
	R.keys.push(out); R.cur = null; R.clicks = 0; R.before = val;
	return out;
}
export async function stepOwnerRoute(t, surface, kind) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const spec = STEP_OWNER_KINDS[kind];
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	await f.locator(`#pm-settings-root .domain-link[data-domain="${spec.domain === 'general' ? 'code' : 'general'}"]`).first().click(); await t.page.waitForTimeout(700);
	await f.locator(`#pm-settings-root .domain-link[data-domain="${spec.domain}"]`).first().click();
	await f.waitForFunction((d)=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain===d,spec.domain,{timeout:5000}).catch(()=>{});
	await t.page.waitForTimeout(700);
	const pick = await f.evaluate(stepOwnerPick, kind);
	let r = { ...pick, keys: [] };
	if (pick.control) {
		await t.page.waitForTimeout(250);
		if (kind === 'menu') { await pressWhereItStands(t, f, f.locator('[data-psc-own]'), `${surface}: the press reaches the ${kind} control`); await t.page.waitForTimeout(400); }
		await f.evaluate(stepOwnerArm);
		await f.evaluate((block) => { const R = window.__pscOwn, c = document.querySelector('[data-psc-own]'); R.blockClicks = block; R.clicks = 0; R.before = c ? ('value' in c ? String(c.value) : c.getAttribute('aria-valuenow')) : null; }, spec.effect === 'click');
		for (const key of spec.keys) {
			await f.evaluate(stepOwnerArm);
			await t.page.keyboard.press(key);
			await t.page.waitForTimeout(STEP_OWNER.settle);
			r.keys.push(await f.evaluate(stepOwnerRead, spec.effect));
		}
		if (kind === 'menu') await t.page.keyboard.press('Escape').catch(() => {});
		if (kind === 'text') await f.evaluate(() => { const c = document.querySelector('[data-psc-own]'); if (c) { c.value = ''; c.dispatchEvent(new Event('input', { bubbles: true })); } });
	}
	t.log(`${surface} ${spec.label} step keys: ${JSON.stringify(r)}`);
	for (const row of stepOwnerVerdict(kind, r)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
export const HELD = { repeats: 45, every: 33, minRepeats: 20, minCold: 3, inFlight: 1 };
export function heldVerdict(r) {
	const route = !!r && r.keys.length >= HELD.minRepeats && r.focus === 'body' && r.coldAtKey >= HELD.minCold && r.release != null;
	const keys = route ? r.keys : [], cold = keys.filter((k) => k.cold > 0);
	const stepped = cold.filter((k) => k.moved !== 0), odd = stepped.filter((k) => Math.abs(Math.abs(k.moved) - r.step) > 2 && !k.atEnd), native = cold.filter((k) => !k.dp);
	const after = keys.filter((k) => k.at > r.release && (k.moved !== 0 || !k.dp));
	const sum = r ? `${r.keys.length} keydowns (${r.keys.filter((k) => k.repeat).length} repeats), focus ${r.focus}, ${r.coldAtKey} unmounted at the first key, ${r.coldAtEnd} at the end, page step ${r.step} px, release at ${r.release == null ? 'unseen' : Math.round(r.release)}; ${cold.length} keys while pages were unmounted: ${stepped.length} stepped, ${cold.length - stepped.length - native.length} held back, ${native.length} left to the browser; ${odd.length} steps off one page step${odd.length ? ' [' + odd.slice(0, 4).map((k) => k.moved).join(', ') + ']' : ''}; acted on after the release: ${after.length}${after.length ? ' [' + after.slice(0, 4).map((k) => `${Math.round(k.at - r.release)} ms late, sent ${Math.round(r.release - k.t)} ms before the release, ${k.dp ? 'stepped ' + k.moved : 'left to the browser'}`).join('; ') + ']' : ''}` : 'no reading';
	return [
		{ name: `a held PageDown over a fresh Code & Tools: ${HELD.minRepeats}+ auto-repeats from body focus with ${HELD.minCold}+ unmounted pages, and its release seen`, ok: route, detail: sum },
		{ name: 'while pages are unmounted, each auto-repeat the page acts on moves the document exactly one page step, and none is left to the browser', ok: route && stepped.length > 0 && odd.length === 0 && native.length === 0, detail: sum },
		{ name: `no backlog: after the release at most ${HELD.inFlight} key event (the one in flight) moves the document or is left to the browser`, ok: route && after.length <= HELD.inFlight, detail: sum }
	];
}
function plainTextAt() { const d=document.querySelector('#pm-settings-root #settings-document'),v=d.getBoundingClientRect();const own='button, a, input, select, textarea, label, summary, [tabindex], [contenteditable], [data-action], .is-clickable, [role="button"], [role="link"], [role="tab"], [role="option"], [role="menuitem"], [role="switch"], [role="checkbox"]';let p=null;for(const q of ['.pm51-section-title','.setting-label','p']){p=[...d.querySelectorAll(q)].find(x=>{const r=x.getBoundingClientRect(),o=x.closest(own);return r.height>8&&r.width>40&&r.top>=v.top+40&&r.bottom<v.bottom-40&&!(o&&d.contains(o))&&x.textContent.trim().length>8&&getComputedStyle(x).visibility==='visible'&&getComputedStyle(x).display!=='none';});if(p)break;}if(!p)return null;const r=p.getBoundingClientRect(),x=r.left+Math.min(20,r.width/3),y=r.top+r.height/2,h=document.elementFromPoint(x,y);return h&&(h===p||p.contains(h))?{x,y}:null; }
async function freshCodeText(t, f, surface) {
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
	await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
	await f.waitForFunction(()=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain==='code',null,{timeout:5000}).catch(()=>{});
	await t.page.waitForTimeout(700);
	const off=surface==='sandbox'?await f.frameElement().then((h)=>h.boundingBox()).catch(()=>null):null;
	const at=await f.evaluate(plainTextAt);
	if(at){await t.page.mouse.click((off?off.x:0)+at.x,(off?off.y:0)+at.y);await t.page.waitForTimeout(200);}
	return !!at;
}
export async function heldRepeatRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	await freshCodeText(t, f, surface);
	await f.evaluate(() => {
		const sc = document.querySelector('#pm-settings-root #settings-document'), cold = () => sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length;
		const cs = getComputedStyle(sc), R = window.__pscHeld = { keys: [], step: Math.max(1, Math.floor(((l) => Math.max(l * 0.875, l - (/^Mac/.test(navigator.platform || '') ? 40 : Infinity)))(sc.clientHeight - (parseFloat(cs.scrollPaddingTop) || 0) - (parseFloat(cs.scrollPaddingBottom) || 0)))), release: null, focus: null, coldAtKey: null, cur: null };
		window.addEventListener('keydown', (e) => { if (e.key !== 'PageDown' || !e.isTrusted) return; if (R.focus == null) { R.focus = document.activeElement === document.body ? 'body' : (document.activeElement?.tagName || 'none').toLowerCase(); R.coldAtKey = cold(); } R.cur = { t: e.timeStamp, at: performance.now(), repeat: e.repeat, top0: sc.scrollTop, cold: cold() }; }, true);
		window.addEventListener('keydown', (e) => { if (e.key !== 'PageDown' || !R.cur) return; const k = R.cur; R.cur = null; k.dp = e.defaultPrevented; k.moved = Math.round(sc.scrollTop - k.top0); k.atEnd = sc.scrollTop >= sc.scrollHeight - sc.clientHeight - 1; R.keys.push(k); });
		window.addEventListener('keyup', (e) => { if (e.key === 'PageDown' && e.isTrusted) R.release = e.timeStamp; }, true);
	});
	const client = await t.page.context().newCDPSession(t.page);
	try {
		const key = (type, autoRepeat) => client.send('Input.dispatchKeyEvent', { type, key: 'PageDown', code: 'PageDown', windowsVirtualKeyCode: 34, nativeVirtualKeyCode: 34, autoRepeat }).catch(() => {});
		const sent = [key('rawKeyDown', false)];
		for (let i = 0; i < HELD.repeats; i++) { await new Promise((res) => setTimeout(res, HELD.every)); sent.push(key('rawKeyDown', true)); }
		await new Promise((res) => setTimeout(res, HELD.every));
		sent.push(key('keyUp', false));
		await Promise.all(sent);
	} finally { await client.detach().catch(() => {}); }
	await f.waitForFunction(()=>new Promise(res=>{const sc=document.querySelector('#pm-settings-root #settings-document');let top=sc.scrollTop,t0=performance.now();const step=()=>{if(sc.scrollTop!==top){top=sc.scrollTop;t0=performance.now();}if(performance.now()-t0>=1000)return res(true);requestAnimationFrame(step);};requestAnimationFrame(step);}),null,{timeout:20000}).catch(()=>{});
	const r = await f.evaluate(() => { const sc = document.querySelector('#pm-settings-root #settings-document'), R = window.__pscHeld; return { keys: R.keys, step: R.step, release: R.release, focus: R.focus, coldAtKey: R.coldAtKey, coldAtEnd: sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length, top: Math.round(sc.scrollTop) }; });
	t.log(`${surface} held PageDown auto-repeat: ${JSON.stringify({ ...r, keys: r.keys.map((k) => [Math.round(k.t), Math.round(k.at - k.t), k.repeat ? 1 : 0, k.cold, k.dp ? 1 : 0, k.moved]) })}`);
	for (const row of heldVerdict(r)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
export const SMOOTH = { minMid: 3, minMs: 30, tol: 8, mountSteps: 80 };
export function smoothBackVerdict(r) {
	const route = !!r && r.coldAtKey === 0 && r.focus === 'body' && r.key === true;
	const mid = route ? r.tops.filter(([, top]) => top > r.start + 2 && top < r.end - 2) : [];
	const span = mid.length ? mid.at(-1)[0] - mid[0][0] : 0;
	const sum = r ? `${r.coldAtKey} unmounted at the key (${r.mountedBy} steps to mount them), focus ${r.focus}; the key ${r.key ? `left ${r.dpEnd ? 'cancelled' : 'uncancelled'} after the control, ${r.sync} px moved in its dispatch` : 'unseen'}; document ${r.start} -> ${r.end} (page step ${r.step}), ${mid.length} intermediate frames over ${Math.round(span)} ms: ${r.tops.slice(0, 14).map(([dt, top]) => `${Math.round(dt)}:${top}`).join(' ')}` : 'no reading';
	return [
		{ name: 'every page of Code & Tools was mounted before PageDown, and the key came from body focus', ok: route, detail: sum },
		{ name: 'once every page is mounted the page leaves PageDown to the browser (nothing after the control cancels it, and the document does not move in its dispatch)', ok: route && r.dpEnd === false && r.sync === 0, detail: sum },
		{ name: `the browser's own PageDown is smooth again: ${SMOOTH.minMid}+ intermediate positions over ${SMOOTH.minMs}+ ms, ending one page step down (within ${SMOOTH.tol} px)`, ok: route && mid.length >= SMOOTH.minMid && span >= SMOOTH.minMs && Math.abs(r.end - r.start - r.step) <= SMOOTH.tol, detail: sum }
	];
}
export async function smoothBackRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
	await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
	await f.waitForFunction(()=>document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain==='code',null,{timeout:5000}).catch(()=>{});
	await t.page.waitForTimeout(700);
	let mountedBy = 0;
	for (; mountedBy < SMOOTH.mountSteps; mountedBy++) {
		const left = await f.evaluate(() => new Promise((res) => { const sc = document.querySelector('#pm-settings-root #settings-document'); const cold = () => sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length; if (!cold()) return res(0); sc.scrollTo({ top: sc.scrollTop >= sc.scrollHeight - sc.clientHeight - 1 ? 0 : sc.scrollTop + Math.round(sc.clientHeight * 0.8), behavior: 'instant' }); requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() => res(cold()), 120))); }));
		if (!left) break;
	}
	await f.evaluate(() => { const sc = document.querySelector('#pm-settings-root #settings-document'); sc.scrollTo({ top: 0, behavior: 'instant' }); });
	await t.page.waitForTimeout(600);
	const off=surface==='sandbox'?await f.frameElement().then((h)=>h.boundingBox()).catch(()=>null):null;
	const at=await f.evaluate(plainTextAt);
	if(at){await t.page.mouse.click((off?off.x:0)+at.x,(off?off.y:0)+at.y);await t.page.waitForTimeout(300);}
	await f.evaluate(() => {
		const sc = document.querySelector('#pm-settings-root #settings-document');
		const cs = getComputedStyle(sc), R = window.__pscSmooth = { key: false, tops: [], step: Math.max(1, Math.floor(((l) => Math.max(l * 0.875, l - (/^Mac/.test(navigator.platform || '') ? 40 : Infinity)))(sc.clientHeight - (parseFloat(cs.scrollPaddingTop) || 0) - (parseFloat(cs.scrollPaddingBottom) || 0)))), start: Math.round(sc.scrollTop) };
		window.addEventListener('keydown', (e) => { if (e.key !== 'PageDown' || !e.isTrusted || R.key) return; R.key = true; R.focus = document.activeElement === document.body ? 'body' : (document.activeElement?.tagName || 'none').toLowerCase(); R.coldAtKey = sc.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length; R.top0 = sc.scrollTop; R.t0 = performance.now(); const tick = () => { const dt = performance.now() - R.t0; R.tops.push([dt, Math.round(sc.scrollTop)]); if (dt < 900) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }, true);
		window.addEventListener('keydown', (e) => { if (e.key !== 'PageDown' || R.dpEnd != null) return; R.dpEnd = e.defaultPrevented; R.sync = Math.round(sc.scrollTop - R.top0); });
	});
	await t.page.keyboard.press('PageDown');
	await t.page.waitForTimeout(1200);
	const r = await f.evaluate(() => { const sc = document.querySelector('#pm-settings-root #settings-document'), R = window.__pscSmooth; return { key: R.key, focus: R.focus, coldAtKey: R.coldAtKey, dpEnd: R.dpEnd ?? null, sync: R.sync ?? null, start: R.start, end: Math.round(sc.scrollTop), step: R.step, tops: R.tops }; });
	r.mountedBy = mountedBy; r.textClick = !!at;
	t.log(`${surface} PageDown once every page is mounted: ${JSON.stringify(r)}`);
	for (const row of smoothBackVerdict(r)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
/* One fling route (FLING_ROUTES) on one surface, in every fling look (exported for the selftest's live pins). */
/* FO-250: on macOS the settings document is a composited scroller, so the compositor draws a long wheel's destination
   from the last committed paint before the main thread's frame reaches it; on Windows and Linux at device scale 1 it
   scrolls by repainting, and the compositor shows nothing new until that frame. FLING_COMPOSITE forces the Mac's mode
   on any host (will-change: scroll-position on the document, nothing else), so the fling routes judge that path on the
   GTX 1070 Ti and the VM too: the FO-245 page blanks 9 to 16 frames there; on the Mac the style changes nothing. */
export const FLING_COMPOSITE = '#pm-settings-root #settings-document { will-change: scroll-position; }';
export async function flingRoute(t, surface, route, opts = {}) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const looks = flingLooks(t.args);
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({reducedMotion:t.args.motion === 'reduce' ? 'reduce' : 'no-preference'});
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	if (opts.composite) await f.addStyleTag({content:FLING_COMPOSITE});
	let composited = !opts.composite;
	/* FO-250: the first attempt checks, once the document exists, that the composite style took (INTEG4: the check runs
	   from runFlingLook's attempt, which FO-248K split out of this loop, right after its General click) */
	const hooks = {afterGeneral: async () => {
		if (composited) return;
		const wc = await f.evaluate(() => { const d = document.querySelector('#pm-settings-root #settings-document'); return d ? getComputedStyle(d).willChange : 'no document'; });
		composited = true;
		await t.check(`${surface}: the settings document is asked to scroll on the compositor (will-change ${wc})`, /scroll-position/.test(wc), wc);
	}};
	const ours = [];
	for (const look of looks) {
		await setLookBySetting(t,f,look);
		if (!(await guardPaintedLook(t,f,look,`${look} ${surface}`))) return;
		ours.push([look, await runFlingLook(t, f, look, surface, route, hooks)]);
	}
	for (const [look, first] of ours) {
		const film = async (path, name) => {
			const other = await openOtherPage(t, surface, path, look);
			if (opts.composite) await other.addStyleTag({content:FLING_COMPOSITE});
			await setLookBySetting(t,other,look);
			return (await guardPaintedLook(t,other,look,`${name} ${surface}`)) ? runFlingLook(t, other, name, surface, route, {measureOnly:true}) : null;
		};
		const mine = [first], mains = [];
		for (let k = 0; Object.values(first.cards).some((ms) => ms > 0) && t.args.main && k < LATE_FILMS; k++) {
			mains.push(await film(t.args.main, `main ${look}`));
			if (k < LATE_FILMS - 1) mine.push(await film(t.args.page, `again ${look}`));
		}
		const row = lateCardReading(mine, mains, `${look} ${surface}`);
		t.log(`${row.name}: ${row.detail}; main's own runs: ${row.spread || 'not filmed'}`);
	}
}
export const JUMP_STILL = { cases: [['code', 'ai', 3], ['general', 'code', 3.5], ['general', 'code', 4], ['code', 'general', 2.5]], tol: 2, soon: 150, settle: 1200, wait: 200, frames: 30, least: 6, span: 600 };
export function jumpStillShifts(a, b, tol = JUMP_STILL.tol) {
	if (!a || !b) return null;
	const out = [];
	for (const [id, top] of Object.entries(a.rows)) {
		const now = b.rows[id];
		if (now == null) continue;
		const d = Math.round((now - top) * 10) / 10;
		if (Math.abs(d) > tol) out.push({ id, was: Math.round(top), now: Math.round(now), d });
	}
	return out;
}
export function jumpStillWorst(s0, frames) {
	let worst = null, at = -1, size = 0;
	(frames || []).forEach((f, i) => { const s = jumpStillShifts(s0, f) || []; const m = s.reduce((a, x) => Math.max(a, Math.abs(x.d)), 0); if (m > size) { worst = s; at = i; size = m; } });
	return { worst, at, sampled: (frames || []).length };
}
export function jumpStillVerdict(list, surface) {
	const rows = list.map((c) => {
		const soon = jumpStillShifts(c.s0, c.s1), settled = jumpStillShifts(c.s0, c.s2), painted = jumpStillWorst(c.s0, c.frames);
		const name = `FO-265 a ${c.mult}x view wheel into a fresh ${c.ch} leaves every row in view where the jump put it (${surface})`;
		if (!c.s0) return { name, ok: false, detail: `no jump frame sampled (${c.note || 'no scroll of half a view after the wheel'})` };
		const show = (s) => s.length ? s.slice(0, 4).map((x) => `${x.id} ${x.was}->${x.now} (${x.d})`).join(', ') : 'none';
		return { name, ok: !!soon && !!settled && !soon.length && !settled.length && painted.sampled > 0 && !painted.worst,
			detail: `${Object.keys(c.s0.rows).length} rows in view at the jump frame (scrollTop ${c.s0.top}, ${c.s0.above} pending above, ${c.s0.inView} pending in view); after ${JUMP_STILL.soon} ms scrollTop ${c.s1 ? c.s1.top : '-'}, moved ${soon ? show(soon) : 'not sampled'}; settled scrollTop ${c.s2 ? c.s2.top : '-'}, moved ${settled ? show(settled) : 'not sampled'}; ${painted.sampled} painted frames sampled after the jump frame, ${painted.worst ? `frame ${painted.at + 1} moved ${show(painted.worst)}` : 'none moved'}` };
	});
	rows.push({ name: `FO-265 at least one jump was delivered with lists of the chapter still pending (${surface})`, ok: list.some((c) => c.pending > 0),
		detail: list.map((c) => `${c.ch} ${c.mult}x: ${c.pending ?? 'no wheel'} pending at the wheel, ${c.s0 ? c.s0.above : '-'} above the view at the jump frame`).join('; ') });
	return rows;
}
export function jumpStillRecorder({ soon, frames, least, span }) {
	const root = document.getElementById('pm-settings-root');
	const docY = (n) => { let y = 0; for (; n; n = n.offsetParent) y += n.offsetTop; return y; };
	const sample = (sc) => {
		const base = docY(sc) + sc.scrollTop, h = sc.clientHeight, rows = {};
		for (const r of sc.querySelectorAll('.setting-row[id]')) { if (!r.offsetParent) continue; const y = docY(r) - base; if (y + r.offsetHeight > 0 && y < h) rows[r.id] = y; }
		let above = 0, inView = 0;
		for (const l of sc.querySelectorAll('[data-o55-fill="pending"]')) { const s = l.closest('[data-section-id]'); if (!s || !s.offsetParent) continue; const y = docY(s) - base; if (y + s.offsetHeight <= 0) above++; else if (y < h) inView++; }
		return { top: Math.round(sc.scrollTop), rows, above, inView };
	};
	const R = window.__pscJump = { wheel: 0, from: 0, armed: false, s0: null, s1: null, frames: [], sample: () => { const sc = root.querySelector('#settings-document'); return sc ? sample(sc) : null; } };
	const wheel = (e) => { if (!e.isTrusted || R.wheel) return; const sc = root.querySelector('#settings-document'); R.wheel = performance.now(); R.from = sc ? sc.scrollTop : 0; R.pending = sc ? sc.querySelectorAll('[data-o55-fill="pending"]').length : 0; };
	const scroll = (e) => {
		const sc = e.target;
		if (sc.id !== 'settings-document' || !R.wheel || R.armed || Math.abs(sc.scrollTop - R.from) < sc.clientHeight * 0.5) return;
		R.armed = true;
		const ro = new ResizeObserver(() => {
			ro.disconnect();
			R.s0 = sample(sc);
			const t0 = performance.now(), mc = new MessageChannel();
			setTimeout(() => { R.s1 = sample(sc); }, soon);
			mc.port1.onmessage = () => { if (R.frames.length < frames) R.frames.push(sample(sc)); };
			const tick = () => { if (R.frames.length >= frames || (R.frames.length >= least && performance.now() - t0 > span)) return; mc.port2.postMessage(0); requestAnimationFrame(tick); };
			requestAnimationFrame(tick);
		});
		ro.observe(sc);
	};
	window.addEventListener('wheel', wheel, { capture: true, passive: true });
	window.addEventListener('scroll', scroll, true);
	R.stop = () => { window.removeEventListener('wheel', wheel, { capture: true, passive: true }); window.removeEventListener('scroll', scroll, true); };
	return true;
}
export async function jumpStillRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-dark', 'retro-light'], legacy: ['jumpLooks'], all: ALL });
	const link = (ch) => f.locator(`#pm-settings-root .domain-link[data-domain="${ch}"]`).first();
	const still = () => new Promise((res) => { const sc = document.querySelector('#pm-settings-root #settings-document'); let top = sc && sc.scrollTop, t0 = performance.now(); const step = () => { if (!sc) return res(true); if (sc.scrollTop !== top) { top = sc.scrollTop; t0 = performance.now(); } if (performance.now() - t0 >= 800) return res(true); requestAnimationFrame(step); }; requestAnimationFrame(step); });
	for (const look of looks) {
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		const list = [];
		for (const [ch, from, mult] of JUMP_STILL.cases) {
			await link(from).click(); await t.page.waitForTimeout(700);
			await link(ch).click();
			await f.waitForFunction((c) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === c, ch, { timeout: 5000 }).catch(() => {});
			await t.page.waitForTimeout(JUMP_STILL.wait);
			const box = await f.locator('#settings-document').boundingBox();
			await f.evaluate(jumpStillRecorder, { soon: JUMP_STILL.soon, frames: JUMP_STILL.frames, least: JUMP_STILL.least, span: JUMP_STILL.span });
			await t.page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5);
			await t.page.mouse.wheel(0, Math.round(box.height * mult));
			await f.waitForFunction(() => !!window.__pscJump.s1 || (window.__pscJump.wheel && performance.now() - window.__pscJump.wheel > 3000), null, { timeout: 6000 }).catch(() => {});
			await f.waitForFunction(still, null, { timeout: 8000 }).catch(() => {});
			await t.page.waitForTimeout(JUMP_STILL.settle);
			const c = await f.evaluate(() => { const R = window.__pscJump; R.stop(); return { s0: R.s0, s1: R.s1, frames: R.frames, s2: R.s0 ? R.sample() : null, pending: R.wheel ? R.pending : null, note: R.wheel ? '' : 'no wheel seen' }; });
			list.push({ ch, mult, ...c });
			t.log(`${look} ${surface} jump ${ch} ${mult}x: ${JSON.stringify({ s0: c.s0 && { top: c.s0.top, above: c.s0.above, inView: c.s0.inView, rows: Object.keys(c.s0.rows).length }, soon: jumpStillShifts(c.s0, c.s1), settled: jumpStillShifts(c.s0, c.s2), painted: jumpStillWorst(c.s0, c.frames) })}`);
		}
		for (const row of jumpStillVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}
export const JUMP_RECALC = { forced: 1, frame: 3, above: 2, wait: 900, quiet: 60000, cats: ['devtools.timeline'], scripts: ['FunctionCall', 'EventDispatch', 'FireAnimationFrame', 'TimerFire', 'v8.callFunction'], paint: ['PrePaint', 'Paint', 'Layerize', 'Commit'] };
export function jumpRecalcs(events) {
	const key = (e) => `${e.pid}:${e.tid}`, ms = (us) => Math.round(us / 100) / 10;
	const xs = (events || []).filter((e) => e && e.ph === 'X' && typeof e.ts === 'number');
	const wheel = xs.filter((e) => e.name === 'EventDispatch' && e.args?.data?.type === 'wheel').sort((a, b) => a.ts - b.ts)[0];
	if (!wheel) return null;
	const on = xs.filter((e) => key(e) === key(wheel)).sort((a, b) => a.ts - b.ts);
	const scroll = on.find((e) => e.name === 'EventDispatch' && e.args?.data?.type === 'scroll' && e.ts > wheel.ts);
	if (!scroll) return { scroll: null, painted: false, recalcs: [], forced: 0, elements: 0 };
	const end = scroll.ts + (scroll.dur || 0), paint = on.find((e) => JUMP_RECALC.paint.includes(e.name) && e.ts >= end);
	const until = paint ? paint.ts : end;
	const scripts = on.filter((e) => JUMP_RECALC.scripts.includes(e.name) && e.ts < until && e.ts + (e.dur || 0) > scroll.ts);
	const recalcs = on.filter((e) => e.name === 'UpdateLayoutTree' && e.ts >= scroll.ts && e.ts < until).map((u) => {
		const outer = scripts.filter((s) => s.ts <= u.ts && u.ts + (u.dur || 0) <= s.ts + (s.dur || 0)).sort((a, b) => (a.dur || 0) - (b.dur || 0))[0];
		const d = outer?.args?.data || {};
		return { at: ms(u.ts - scroll.ts), ms: ms(u.dur || 0), elements: u.args?.elementCount ?? null, forced: !!outer, inScroll: u.ts + (u.dur || 0) <= end, by: outer ? `${d.functionName || d.type || outer.name}${d.lineNumber != null ? '@' + d.lineNumber : ''}` : null };
	});
	const inScroll = (u) => u.ts + (u.dur || 0) <= end;
	const mine = on.filter((e) => e.name === 'UpdateLayoutTree' && e.ts >= scroll.ts && inScroll(e)).length;
	return { scroll: { ms: ms(scroll.dur || 0), recalcs: mine }, painted: !!paint, frameMs: ms(until - scroll.ts), recalcs, forced: recalcs.filter((r) => r.forced).length, elements: recalcs.reduce((a, r) => a + (r.elements || 0), 0) };
}
export function jumpRecalcVerdict(c, dom, label) {
	const pre = !!dom && dom.wheel && dom.pendingAtWheel === true;
	const list = c ? c.recalcs.map((r) => `${r.forced ? 'forced by ' + r.by + (r.inScroll ? ' in the scroll event' : '') : 'frame step'} at ${r.at} ms, ${r.ms} ms, ${r.elements ?? '?'} elements`).join('; ') : '';
	const why = !dom || !dom.wheel ? 'no wheel was seen' : dom.pendingAtWheel !== true ? 'Terminal look had no pending rows at the wheel, so the jump filled nothing' : !c ? 'no wheel in the trace' : !c.scroll ? 'no scroll event after the wheel in the trace' : !c.painted ? 'the jump frame\'s paint is not in the trace' : '';
	return [
		{ name: `${label}: FO-265 C2 the jump's scroll event recalculates style at most ${JUMP_RECALC.forced} time(s), and its frame at most ${JUMP_RECALC.frame} times up to the paint`,
			ok: pre && !!c && !!c.scroll && c.painted && c.scroll.recalcs <= JUMP_RECALC.forced && c.recalcs.length <= JUMP_RECALC.frame,
			detail: why || `${c.scroll.recalcs} in the scroll event, ${c.recalcs.length} from it to the paint, ${c.forced} of them asked for by script (${c.elements} elements; scroll event ${c.scroll.ms} ms traced, paint ${c.frameMs} ms after it): ${list}` },
		{ name: `${label}: FO-265 C2 the jump builds at most ${JUMP_RECALC.above} rows above the view`,
			ok: pre && dom.built > 0 && dom.above <= JUMP_RECALC.above,
			detail: why || `${dom.built} rows built by the jump: ${dom.above} above the view${dom.above ? ` (${Object.entries(dom.aboveIds).map(([k, v]) => `${k} ${v}`).join(', ')})` : ''}, ${dom.inView} in it, ${dom.below} below; ${dom.background ?? 0} rows the background fill built in its own idle step taken out; scroll handling ${dom.handler} ms (traced)` }
	];
}
export function jumpRecalcBackground() {
	const own = window.__pscBackground = { rows: new WeakSet(), running: false };
	window.__pscRecalc = null;
	const busy = window.PM_BUSY;
	if (!busy || typeof busy.idle !== 'function' || busy.idle.__psc) return;
	const idle = busy.idle, rows = () => document.querySelectorAll('#pm-settings-root #settings-document .setting-list > .setting-row');
	busy.idle = function (step, ...rest) {
		const now = window.__pscBackground;
		if (step?.name !== 'slice' || (window.__pscRecalc?.wheel && !now.running)) return idle.call(this, step, ...rest);
		return idle.call(this, function (...given) {
			const on = window.__pscBackground, before = new Set(rows());
			on.running = true;
			try { return step.apply(this, given); } finally { on.running = false; for (const row of rows()) if (!before.has(row)) on.rows.add(row); }
		}, ...rest);
	};
	busy.idle.__psc = true;
}
export function homeTerminalsQuiet() {
	const tabs = window.PMW?.state?.layout?.tabs;
	return !!tabs && !Object.values(tabs).some((tab) => tab.kind === 'terminal' && tab.busy);
}
export function jumpRecalcRecorder() {
	const root = document.getElementById('pm-settings-root'), sc = root.querySelector('#settings-document');
	const target = root.querySelector('#section-editor-terminal-look');
	const R = window.__pscRecalc = { wheel: 0, built: null, background: 0, handler: null, pendingAtWheel: null }, own = window.__pscBackground;
	const before = new Set(sc.querySelectorAll('.setting-list > .setting-row'));
	const onWheel = (e) => { if (!e.isTrusted || R.wheel) return; R.wheel = performance.now(); R.pendingAtWheel = !!target && !!target.querySelector('[data-o55-fill="pending"]'); };
	const onScroll = (e) => {
		const d = e.target;
		if (!R.wheel || R.built || !d || d.id !== 'settings-document') return;
		const a = performance.now();
		d.addEventListener('scroll', () => { R.handler = Math.round((performance.now() - a) * 10) / 10; const fresh = [...d.querySelectorAll('.setting-list > .setting-row')].filter((x) => !before.has(x)); R.built = fresh.filter((x) => !own?.rows.has(x)); R.background = fresh.length - R.built.length; }, { once: true });
	};
	window.addEventListener('wheel', onWheel, { capture: true, passive: true });
	window.addEventListener('scroll', onScroll, true);
	R.stop = () => { window.removeEventListener('wheel', onWheel, { capture: true }); window.removeEventListener('scroll', onScroll, true); };
	if (!target) return 0;
	const b = target.getBoundingClientRect(), v = sc.getBoundingClientRect();
	return Math.ceil(b.top - v.top + b.height * 0.55);
}
export function jumpRecalcBuilt() {
	const R = window.__pscRecalc;
	if (!R) return null;
	R.stop();
	const sc = document.querySelector('#pm-settings-root #settings-document'), v = sc.getBoundingClientRect();
	const c = { wheel: !!R.wheel, pendingAtWheel: R.pendingAtWheel, handler: R.handler, built: (R.built || []).length, background: R.background, above: 0, inView: 0, below: 0, aboveIds: {} };
	for (const x of R.built || []) {
		if (!x.isConnected) continue;
		const b = x.getBoundingClientRect(), k = b.bottom <= v.top ? 'above' : b.top >= v.bottom ? 'below' : 'inView';
		c[k]++;
		if (k === 'above') { const s = x.closest('[data-section-id]')?.dataset.sectionId || '?'; c.aboveIds[s] = (c.aboveIds[s] || 0) + 1; }
	}
	return c;
}
export async function jumpRecalcRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const link = (ch) => f.locator(`#pm-settings-root .domain-link[data-domain="${ch}"]`).first();
	for (const look of looks) {
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		const quiet = await f.waitForFunction(homeTerminalsQuiet, null, { timeout: JUMP_RECALC.quiet }).then(() => true, () => false);
		await t.check(`${look} ${surface}: no Home terminal runs a command while the jump is measured`, quiet, `a Home terminal still ran a command after ${JUMP_RECALC.quiet / 1000} s`);
		if (!quiet) return;
		await link('general').click(); await t.page.waitForTimeout(700);
		await f.evaluate(jumpRecalcBackground);
		const client = await t.page.context().newCDPSession(t.page), events = [];
		const done = new Promise((res) => client.on('Tracing.tracingComplete', res));
		client.on('Tracing.dataCollected', (e) => { for (const x of e.value) events.push(x); });
		let dom = null;
		try {
			await client.send('Tracing.start', { traceConfig: { includedCategories: JUMP_RECALC.cats, recordMode: 'recordContinuously' }, transferMode: 'ReportEvents' });
			await link('code').click();
			await f.waitForFunction(() => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === 'code' && !!document.querySelector('#pm-settings-root #section-editor-terminal-look'), null, { timeout: 5000 }).catch(() => {});
			const box = await f.locator('#settings-document').boundingBox();
			const delta = await f.evaluate(jumpRecalcRecorder);
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			await t.page.mouse.wheel(0, delta);
			await t.page.waitForTimeout(JUMP_RECALC.wait);
		} finally {
			await client.send('Tracing.end').catch(() => {});
			let timer = 0;
			await Promise.race([done, new Promise((r) => { timer = setTimeout(r, 15000); })]);
			clearTimeout(timer);
			await client.detach().catch(() => {});
		}
		dom = await f.evaluate(jumpRecalcBuilt).catch(() => null);
		const c = jumpRecalcs(events);
		t.log(`${look} ${surface} jump recalcs: ${JSON.stringify({ trace: events.length, ...c, dom })}`);
		for (const row of jumpRecalcVerdict(c, dom, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const SHORT_WHEEL = { cases: [[4, 100], [4, -100], [5.5, -300], [3, 100]], land: 300, settle: 500, tol: 3 };
export function shortWheelMove(a, b) {
	if (!a || !b) return null;
	const d = Object.keys(a.rows).filter((id) => id in b.rows).map((id) => b.rows[id] - a.rows[id]).sort((x, y) => x - y);
	return d.length ? { rows: Math.round(d[d.length >> 1] * 10) / 10, spread: Math.round((d[d.length - 1] - d[0]) * 10) / 10 } : null;
}
export function shortWheelVerdict(list, label) {
	return list.map((c) => {
		const m = shortWheelMove(c.before, c.after), off = m && Math.round((m.rows + c.by) * 10) / 10;
		const why = !(c.pending > 0) ? 'no list was pending at the long wheel, so it filled nothing' : !c.held ? 'nothing was waiting to fill after the long wheel\'s frame' : !m ? 'no row stayed in view through the short wheel' : '';
		return { name: `${label}: FO-265 C2 a ${c.by} px wheel right after a ${c.views}x view one moves the rows its own distance and no more`,
			ok: !why && Math.abs(off) <= SHORT_WHEEL.tol && m.spread <= SHORT_WHEEL.tol,
			detail: why || `the rows moved ${m.rows} px for a ${c.by} px wheel, ${off} px off, ${m.spread} px apart; scrollTop ${c.before.top} -> ${c.after.top}` };
	});
}
export function shortWheelHold() {
	const root = document.getElementById('pm-settings-root'), timer = window.setTimeout, busy = window.PM_BUSY, idle = busy && busy.idle, held = [];
	window.setTimeout = (fn, ms, ...a) => { if (ms) return timer(fn, ms, ...a); held.push(() => fn(...a)); return 0; };
	if (idle) busy.idle = (fn, ms) => { let live = true; held.push(() => { if (live) idle.call(busy, fn, ms); }); return { cancel: () => { live = false; } }; };
	window.__pscShort = {
		held: () => held.length,
		pending: () => root.querySelectorAll('#settings-document [data-o55-fill="pending"]').length,
		spacers: () => root.querySelectorAll('#settings-document [data-o55-fill-head]').length,
		rows: () => {
			const sc = root.querySelector('#settings-document'), v = sc.getBoundingClientRect(), rows = {};
			for (const x of sc.querySelectorAll('.setting-list > .setting-row[id]')) { const b = x.getBoundingClientRect(); if (b.height && b.bottom > v.top && b.top < v.bottom) rows[x.id] = b.top - v.top; }
			return { top: Math.round(sc.scrollTop), rows };
		},
		free: (now) => { window.setTimeout = timer; if (idle) busy.idle = idle; for (const run of held.splice(0)) if (now) run(); else timer(run, 0); }
	};
	return window.__pscShort.pending();
}
export async function shortWheelRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const link = (ch) => f.locator(`#pm-settings-root .domain-link[data-domain="${ch}"]`).first();
	for (const look of looks) {
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		const list = [];
		for (const [views, by] of SHORT_WHEEL.cases) {
			await link('general').click(); await t.page.waitForTimeout(700);
			await link('code').click();
			await f.waitForFunction(() => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === 'code' && !!document.querySelector('#pm-settings-root #section-editor-terminal-look'), null, { timeout: 5000 }).catch(() => {});
			const box = await f.locator('#settings-document').boundingBox();
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			const pending = await f.evaluate(shortWheelHold);
			let c;
			try {
				await t.page.mouse.wheel(0, Math.round(box.height * views)); await t.page.waitForTimeout(SHORT_WHEEL.land);
				const before = await f.evaluate(() => ({ held: window.__pscShort.held(), spacers: window.__pscShort.spacers(), at: window.__pscShort.rows() }));
				await t.page.mouse.wheel(0, by); await t.page.waitForTimeout(SHORT_WHEEL.settle);
				c = { views, by, pending, held: before.held, spacers: before.spacers, before: before.at, after: await f.evaluate(() => window.__pscShort.rows()) };
			} finally { await f.evaluate(() => window.__pscShort.free()); }
			list.push(c);
			t.log(`${look} ${surface} short wheel ${views}x then ${by}: ${JSON.stringify({ pending: c.pending, held: c.held, spacers: c.spacers, first: Object.keys(c.before.rows)[0], top: [c.before.top, c.after.top], moved: shortWheelMove(c.before, c.after) })}`);
		}
		for (const row of shortWheelVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const TWO_WHEELS = { under: [900, 1400], land: 300, settle: 700, hole: 0.5, share: 0.5 };
export function twoWheelRecorder() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), R = window.__pscTwo = { wheels: [], frames: [] };
	const now = () => performance.timeOrigin + performance.now();
	const hole = () => {
		const v = sc.getBoundingClientRect(), spans = [];
		for (const x of sc.querySelectorAll('.setting-row, h2, h3, h4, h5, p, button, input, select, tr')) { const b = x.getBoundingClientRect(); if (b.height && b.bottom > v.top && b.top < v.bottom) spans.push([b.top, b.bottom]); }
		let edge = v.top, worst = 0;
		for (const [a, b] of [...spans.sort((p, q) => p[0] - q[0]), [v.bottom, v.bottom]]) { worst = Math.max(worst, a - edge); edge = Math.max(edge, b); }
		return Math.round(worst);
	};
	const wheel = () => { R.wheels.push(now()); if (R.wheels.length === 2) window.__pscShort.free(true); };
	let on = true;
	const frame = () => {
		const seen = new ResizeObserver(() => { seen.disconnect(); R.frames.push({ at: now(), top: Math.round(sc.scrollTop), hole: hole() }); });
		seen.observe(sc);
		if (on) requestAnimationFrame(frame);
	};
	window.addEventListener('wheel', wheel, { capture: true, passive: true });
	requestAnimationFrame(frame);
	R.stop = () => { on = false; window.removeEventListener('wheel', wheel, { capture: true }); return { wheels: R.wheels, frames: R.frames }; };
	return Math.round(sc.querySelector('#section-editor-terminal-look > .setting-list').getBoundingClientRect().bottom - sc.getBoundingClientRect().top);
}
export function twoWheelFilm(frames, { box, view, from }) {
	const seen = (frames || []).filter((f) => f.wall >= from).map((f) => {
		const img = decodePng(f.png), sx = img.width / view.width, sy = img.height / view.height, i = FLING_FILM.inset;
		const rect = { x0: Math.max(0, Math.round((box.x + i) * sx)), y0: Math.max(0, Math.round((box.y + i) * sy)), x1: Math.min(img.width, Math.round((box.x + box.width - i) * sx)), y1: Math.min(img.height, Math.round((box.y + box.height - i) * sy)) };
		return { dt: Math.round(f.wall - from), bands: filmBands(img, rect).filter((v) => v >= FLING_FILM.floor).length };
	});
	return { seen, settled: seen.length ? seen[seen.length - 1].bands : 0 };
}
export function twoWheelVerdict(c, label) {
	const second = c.wheels[1], after = second ? c.frames.filter((f) => f.at >= second) : [], start = c.frames.filter((f) => !second || f.at < second).pop();
	const jumped = after.findIndex((f) => start && Math.abs(f.top - start.top) >= c.view * FLING_JUMP), drawn = jumped < 0 ? [] : after.slice(jumped);
	const worst = drawn.reduce((a, f) => f.hole > a.hole ? f : a, { hole: 0, at: second || 0 });
	const least = c.film.seen.reduce((a, f) => f.bands < a.bands ? f : a, { bands: Infinity, dt: 0 });
	const need = Math.ceil(c.film.settled * TWO_WHEELS.share), lastBare = c.film.seen.filter((f) => f.bands < need).pop(), good = lastBare && c.film.seen.find((f) => f.dt > lastBare.dt);
	const why = !(c.pending > 0) ? 'no list was pending at the first wheel' : !c.held ? 'nothing was waiting to fill after the first wheel\'s frame' : c.wheels.length !== 2 ? `${c.wheels.length} wheels were seen` : !drawn.length ? 'no frame after the second wheel showed its move' : '';
	const name = `${label}: FO-265 C2 a second long wheel past a list whose foot is ${c.under} px under the view`;
	return [
		{ name: `${name} never draws a frame with half the view empty`, ok: !why && worst.hole < c.view * TWO_WHEELS.hole,
			detail: why || `${drawn.length} frames laid out from the second jump on; the tallest stretch without a row, heading or control is ${worst.hole} of ${c.view} px, ${Math.round(worst.at - second)} ms after the wheel` },
		{ name: `${name} keeps content on screen in every filmed frame`, ok: !why && c.film.seen.length >= 3 && c.film.settled > 0 && least.bands >= need,
			detail: why || `${c.film.seen.length} filmed frames; the emptiest shows content in ${least.bands} of ${FLING_FILM.bands} bands at ${least.dt} ms, the settled view in ${c.film.settled}${lastBare ? `; the first good frame after it is at ${good ? `${good.dt} ms` : 'no time filmed'}` : ''}` }
	];
}
export async function twoWheelRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		for (const under of TWO_WHEELS.under) {
			await freshChapter(t, f, 'code');
			const box = await f.locator('#settings-document').boundingBox(), client = await t.page.context().newCDPSession(t.page);
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			const pending = await f.evaluate(shortWheelHold);
			let c;
			try {
				const foot = await f.evaluate(twoWheelRecorder), film = await filmFling(client);
				await t.page.mouse.wheel(0, Math.round(foot - box.height - under)); await t.page.waitForTimeout(TWO_WHEELS.land);
				const before = await f.evaluate(() => ({ held: window.__pscShort.held(), spacers: window.__pscShort.spacers() }));
				await t.page.mouse.wheel(0, Math.round(under + box.height * 0.5)); await t.page.waitForTimeout(TWO_WHEELS.settle);
				const seen = await f.evaluate(() => window.__pscTwo.stop()), frames = await film.stop();
				c = { under, pending, ...before, ...seen, view: box.height, film: twoWheelFilm(frames, { box, view: { width: 1920, height: 1080 }, from: seen.wheels[1] || Infinity }) };
			} finally { await f.evaluate(() => { window.__pscTwo?.stop(); window.__pscShort.free(); }); await client.detach().catch(() => {}); }
			t.log(`${look} ${surface} two long wheels, foot ${under} under: ${JSON.stringify({ pending: c.pending, held: c.held, spacers: c.spacers, frames: c.frames.filter((x) => x.at >= (c.wheels[1] || 0)).slice(0, 12).map((x) => [Math.round(x.at - c.wheels[1]), x.top, x.hole]), film: c.film.seen.map((x) => [x.dt, x.bands]) })}`);
			for (const row of twoWheelVerdict(c, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
		}
	}
}

export const WHEEL_DISTANCE = { cases: { code: [1, 2, 3, 4, 5.5, 7, 'end', 'top'], general: [1, 2, 3, 4, 5.5, 'end', 'top'] }, late: 4, tol: 3, settle: 700, built: 400 };
export function wheelTravel(map, rows, where = null, rest = 0) {
	if (where === 'end') return Math.round(map.max - rest);
	const d = Object.keys(rows).filter((id) => id in map.y).map((id) => map.y[id] - rows[id]).sort((a, b) => a - b);
	return d.length ? Math.round(d[d.length >> 1]) : null;
}
export function wheelDistanceVerdict(list, label) {
	return list.map((c) => {
		const want = Math.max(0, Math.min(c.wheel, c.max)), size = c.where === 'end' ? 'past the end' : c.where === 'top' ? 'up at the top' : `of ${c.where} views`;
		const why = c.full == null || c.went == null ? 'no row in view to measure from' : c.late ? (c.pending ? `${c.pending} lists still waited in the page that should be complete` : '') : !(c.pending > 0) ? 'no list was pending at the wheel' : '';
		return { name: `${label}: FO-265 a wheel ${size} into ${c.late ? 'a complete' : 'a fresh'} ${c.ch} goes as far as on the finished page`,
			ok: !why && Math.abs(c.went - c.full) <= WHEEL_DISTANCE.tol,
			detail: why || `went ${c.went} px, the finished page ${c.full} px (${c.full - c.went} px short) for a ${c.wheel} px wheel that can go ${want} px; ${c.pending} lists pending at the wheel` };
	});
}
export function wheelDistanceMap() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), open = (n) => !n.closest('details:not([open])');
	const frame = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
	const waiting = () => [...sc.querySelectorAll('[data-o55-fill], [data-o55-fill-head], [data-workspace-mounted="false"]')].filter(open);
	return (async () => {
		const t0 = performance.now();
		while (waiting().length && performance.now() - t0 < 12000) { const body = waiting().find((n) => n.dataset.workspaceMounted === 'false'); if (body) body.scrollIntoView({ block: 'start', behavior: 'instant' }); await frame(); }
		const style = document.createElement('style');
		style.textContent = '#pm-settings-root #settings-document * { content-visibility: visible !important }';
		document.head.append(style); sc.scrollTo({ top: 0, behavior: 'instant' }); await frame();
		const y = {}, top = sc.getBoundingClientRect().top - sc.scrollTop;
		for (const r of sc.querySelectorAll('.setting-list > .setting-row[id]')) { const b = r.getBoundingClientRect(); if (b.height && open(r)) y[r.id] = b.top - top; }
		const max = sc.scrollHeight - sc.clientHeight;
		await frame(); style.remove(); await frame();
		return { y, max, left: waiting().length };
	})();
}
export function wheelDistanceWhere() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), v = sc.getBoundingClientRect(), rows = {};
	for (const r of sc.querySelectorAll('.setting-list > .setting-row[id]')) { const b = r.getBoundingClientRect(); if (b.height && b.bottom > v.top && b.top < v.bottom) rows[r.id] = b.top - v.top; }
	return { rows, top: sc.scrollTop, rest: sc.scrollHeight - sc.clientHeight - sc.scrollTop, pending: [...sc.querySelectorAll('[data-o55-fill="pending"]')].filter((n) => !n.closest('details:not([open])')).length };
}
async function freshChapter(t, f, ch) {
	const link = (c) => f.locator(`#pm-settings-root .domain-link[data-domain="${c}"]`).first();
	await link(ch === 'code' ? 'general' : 'code').click(); await t.page.waitForTimeout(700);
	await link(ch).click();
	await f.waitForFunction((c) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === c && (c !== 'code' || !!document.querySelector('#pm-settings-root #section-editor-terminal-look')), ch, { timeout: 5000 }).catch(() => {});
}
export async function wheelDistanceRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		const list = [];
		for (const [ch, cases] of Object.entries(WHEEL_DISTANCE.cases)) {
			await freshChapter(t, f, ch);
			const map = await f.evaluate(wheelDistanceMap), box = await f.locator('#settings-document').boundingBox(), full = {};
			const wheelFor = (where) => Math.round(box.height * (where === 'end' ? 200 : where === 'top' ? -3 : where));
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			for (const where of cases) {
				await f.evaluate(() => document.querySelector('#pm-settings-root #settings-document').scrollTo({ top: 0, behavior: 'instant' })); await t.page.waitForTimeout(200);
				await t.page.mouse.wheel(0, wheelFor(where)); await t.page.waitForTimeout(WHEEL_DISTANCE.built);
				const at = await f.evaluate(wheelDistanceWhere); full[where] = wheelTravel(map, at.rows, where, at.rest);
				if (where === WHEEL_DISTANCE.late) list.push({ ch, where, late: true, wheel: wheelFor(where), max: map.max, full: Math.min(wheelFor(where), map.max), went: Math.round(at.top), pending: map.left + at.pending });
			}
			for (const where of cases) {
				await freshChapter(t, f, ch); await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
				const { pending } = await f.evaluate(wheelDistanceWhere);
				await t.page.mouse.wheel(0, wheelFor(where)); await t.page.waitForTimeout(WHEEL_DISTANCE.settle);
				const at = await f.evaluate(wheelDistanceWhere);
				list.push({ ch, where, wheel: wheelFor(where), max: map.max, full: full[where], went: wheelTravel(map, at.rows, where, at.rest), pending });
			}
		}
		t.log(`${look} ${surface} wheel distance: ${JSON.stringify(list.map((c) => [c.ch, c.where, c.late ? 'complete' : 'fresh', c.wheel, c.full, c.went, c.pending]))}`);
		for (const row of wheelDistanceVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

async function restAtTop(t, f) { await f.evaluate(() => document.querySelector('#pm-settings-root #settings-document').scrollTo({ top: 0, behavior: 'instant' })); await t.page.waitForTimeout(200); }
async function finishedDistances(t, f, cases) {
	const map = await f.evaluate(wheelDistanceMap), box = await f.locator('#settings-document').boundingBox(), full = {};
	const wheelFor = (where) => Math.round(box.height * (where === 'end' ? 200 : where));
	await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
	for (const where of cases) {
		await restAtTop(t, f);
		await t.page.mouse.wheel(0, wheelFor(where)); await t.page.waitForTimeout(WHEEL_DISTANCE.built);
		const at = await f.evaluate(wheelDistanceWhere); full[where] = wheelTravel(map, at.rows, where, at.rest);
	}
	return { map, box, full, wheelFor };
}
export const NEVER_OPENED = { cases: { code: [2, 5.5, 'end'], general: [4] } };
export function neverOpenedVerdict(list, label) {
	return list.map((c) => {
		const size = c.where === 'end' ? 'past the end' : `of ${c.where} views`, visits = c.opened.join(', ');
		const why = c.opened[c.opened.length - 1] !== c.ch ? `${c.ch} was not on screen at the wheel (opened in this load: ${visits})` : c.opened.indexOf(c.ch) !== c.opened.length - 1 ? `${c.ch} had been opened before in this load (${visits})`
			: c.theme !== c.fullTheme ? `measured in ${c.theme}, the finished page in ${c.fullTheme}` : c.from > WHEEL_DISTANCE.tol ? `the page stood at ${c.from} px when the wheel came, not at its top` : c.full == null || c.went == null ? 'no row in view to measure from'
				: c.late && c.waiting ? `${c.waiting} lists or pages still waited in the page that should be complete` : !c.late && !c.waiting ? 'nothing was left to draw when the wheel came, so this load proves nothing' : '';
		return { name: `${label}: FO-265 a wheel ${size} into a ${c.ch} never opened in this load${c.late ? ', once it is complete,' : ''} goes as far as on another load's finished page`,
			ok: !why && Math.abs(c.went - c.full) <= WHEEL_DISTANCE.tol,
			detail: why || `went ${c.went} px, the finished page of another load ${c.full} px (${c.full - c.went} px short) for a ${c.wheel} px wheel, ${c.after} ms after the chapter was drawn, with ${c.waiting} lists or pages still to draw; chapters opened in this load: ${visits}` };
	});
}
export function neverOpenedRecorder() {
	const root = document.getElementById('pm-settings-root'), opened = [], R = window.__pscNever = { opened, at: null };
	let shown = null, drawn = 0;
	const seen = new MutationObserver(() => {
		const now = root.querySelector('#settings-document') ? root.querySelector('.domain-link.active')?.dataset.domain : null;
		if (!now || now === shown) return;
		shown = now; opened.push(now); drawn = performance.now();
	});
	seen.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
	window.addEventListener('wheel', (e) => {
		if (!e.isTrusted || R.at) return;
		const waiting = [...root.querySelectorAll('#settings-document :is([data-o55-fill], [data-o55-fill-head], [data-workspace-mounted="false"])')].filter((n) => !n.closest('details:not([open])')).length;
		R.at = { opened: [...opened], after: Math.round(performance.now() - drawn), from: Math.round(root.querySelector('#settings-document')?.scrollTop ?? 0), waiting, theme: document.documentElement.getAttribute('data-theme') };
	}, { capture: true, passive: true });
	return true;
}
const chapterLink = (f, ch) => f.locator(`#pm-settings-root .domain-link[data-domain="${ch}"]`).first();
async function openSettingsLoad(t, surface, look) {
	let f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.look(look, { save: true });
	if (t.args.reload && surface !== 'sandbox') {
		f = await t.app.open({ sandbox: false });
		const theme = await f.evaluate(() => document.documentElement.getAttribute('data-theme'));
		if (theme !== look) throw new Error(`the saved look did not come back with the second load: ${theme}, not ${look}`);
	}
	await f.evaluate(neverOpenedRecorder);
	await f.locator('#tab-settings').click();
	await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
	await t.settle();
	return f;
}
async function pressChapter(f, ch) {
	const link = chapterLink(f, ch);
	const reachable = await link.evaluate((n) => { const b = n.getBoundingClientRect(), at = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return !!at && n.contains(at); });
	if (!reachable) await f.locator('#pm-settings-root [data-action="toggle-rail"]').first().click();
	await link.click();
}
async function openChapter(f, ch) {
	await pressChapter(f, ch);
	await f.waitForFunction((c) => { const o = window.__pscNever.opened; return o[o.length - 1] === c; }, ch, { timeout: 10000 });
}
export async function neverOpenedRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		for (const [ch, cases] of Object.entries(NEVER_OPENED.cases)) {
			const other = ch === 'code' ? 'general' : 'code';
			const ref = await openSettingsLoad(t, surface, look);
			await setLookBySetting(t, ref, look);
			if (!(await guardPaintedLook(t, ref, look, `${look} ${surface}`))) return;
			await openChapter(ref, other); await openChapter(ref, ch);
			const { map, box, full, wheelFor } = await finishedDistances(t, ref, cases), fullTheme = await ref.evaluate(() => document.documentElement.getAttribute('data-theme'));
			for (const [where, late] of [...cases.map((w) => [w, false]), [cases[0], true]]) {
				const f = await openSettingsLoad(t, surface, look);
				await openChapter(f, other);
				if (late) { await openChapter(f, ch); await f.evaluate(wheelDistanceMap); await restAtTop(t, f); } else await chapterLink(f, ch).click();
				await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
				await t.page.mouse.wheel(0, wheelFor(where)); await t.page.waitForTimeout(WHEEL_DISTANCE.settle);
				const at = await f.evaluate(wheelDistanceWhere), wheel = await f.evaluate(() => window.__pscNever.at);
				list.push({ ch, where, late, wheel: wheelFor(where), full: full[where], fullTheme, went: wheelTravel(map, at.rows, where, at.rest), ...wheel });
			}
		}
		t.log(`${look} ${surface} never opened: ${JSON.stringify(list.map((c) => [c.ch, c.where, c.late ? 'complete' : 'at once', c.wheel, c.full, c.went, c.waiting, c.after, c.from, c.opened.join('>')]))}`);
		for (const row of neverOpenedVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}
export const LIST_FINISH = { tol: 1, wait: 15000, visits: [['general', null], ['code', 2.5], ['general', null], ['code', 'end'], ['code', 2.5, true]] };
export function layoutTop(node, scroller) {
	let slide = 0;
	for (let n = node; n && n !== scroller; n = n.parentElement) { const { transform } = getComputedStyle(n); if (transform !== 'none') slide += new DOMMatrixReadOnly(transform).m42; }
	return node.getBoundingClientRect().top - slide;
}
export function rosterPlace({ top, view, max, rosterTop, rosterHeight, show = 40 }) {
	const place = Math.min(top, max - view), seen = Math.min(place + view, rosterTop + rosterHeight) - Math.max(place, rosterTop);
	return place >= 0 && seen >= Math.min(show, rosterHeight) ? place : null;
}
export function listFinishVerdict(list, label) {
	return list.map((c) => {
		const first = c.samples[0], last = c.samples[c.samples.length - 1], size = c.where === 'end' ? 'past the end' : `of ${c.where} views`;
		let worst = { px: 0, what: 'nothing' };
		const see = (px, what) => { if (Math.abs(px) > Math.abs(worst.px)) worst = { px, what }; };
		c.samples.slice(1).forEach((now, n) => {
			const was = c.samples[n];
			if (c.where === 'end' || c.late) see(now.height - was.height, `the page's scroll height at fill ${n + 1}`);
			for (const [id, y] of now.places) if (was.places.has(id)) see(y - was.places.get(id), `${id} at fill ${n + 1}`);
			if (was.landed !== false && now.landed !== false) for (const [id, y] of now.inView || []) if (was.inView?.has(id)) see(y - was.inView.get(id), `${id}, as drawn in the view, at fill ${n + 1}`);
		});
		const why = !first ? 'no sample was taken after the wheel' : last.landed === false ? 'the wheel never landed' : last.waiting ? `${last.waiting} lists still waited at the end` : c.late ? (first.waiting ? 'the page that should be complete still had lists to draw' : '') : !first.waiting ? 'nothing was left to draw after the wheel, so nothing was finished' : c.samples.length < 2 ? 'no list was finished' : '';
		return { name: `${label}: FO-265 after a wheel ${size} into ${c.late ? 'a complete' : 'a fresh'} ${c.ch}, finishing its lists moves nothing`,
			ok: !why && Math.abs(worst.px) <= LIST_FINISH.tol, detail: why || `${c.samples.length - 1} fills, ${last.places.size} sections and rows compared; furthest moved: ${worst.what}, ${Math.round(worst.px * 10) / 10} px` };
	});
}
function listFinishRecorder(layoutTopSource) {
	const layoutTop = new Function(`return ${layoutTopSource}`)();
	const root = document.getElementById('pm-settings-root'), sc = root.querySelector('#settings-document'), R = window.__pscFinish = { samples: [], waiting: -1, stop: false };
	const task = new MessageChannel(), start = sc.scrollTop; let key = '', armed = false;
	window.addEventListener('wheel', (e) => { if (e.isTrusted) requestAnimationFrame(() => { armed = true; }); }, { capture: true, passive: true, once: true });
	const marks = () => [...sc.querySelectorAll(':is([data-o55-fill], [data-o55-fill-head])')].filter((n) => !n.closest('details:not([open])')).length;
	task.port1.onmessage = () => {
		if (R.stop || !sc.isConnected) return;
		if (armed) {
			R.waiting = marks();
			R.landed = R.landed || sc.scrollTop - start > sc.clientHeight / 2;
			const now = `${R.waiting}/${sc.querySelectorAll('.setting-row').length}/${R.landed}`;
			if (now !== key) { key = now; R.take(); }
		}
		requestAnimationFrame(() => task.port2.postMessage(0));
	};
	R.take = () => {
		const view = sc.getBoundingClientRect(), from = view.top - sc.scrollTop, places = [], inView = [];
		const entering = (n) => { for (let m = n; m && m !== sc; m = m.parentElement) if (m.classList.contains('will-reveal') || (m.classList.contains('is-revealed') && m.getAnimations().some((a) => a.playState === 'running'))) return true; return false; };
		for (const n of sc.querySelectorAll('[data-section-id], .setting-row[id]')) { if (!n.checkVisibility({ contentVisibilityAuto: true })) continue; const b = n.getBoundingClientRect(), id = n.id || n.dataset.sectionId; if (!b.height) continue; places.push([id, Math.round((layoutTop(n, sc) - from) * 10) / 10]); if (b.bottom > view.top && b.top < view.bottom && !entering(n)) inView.push([id, Math.round((b.top - from) * 10) / 10]); }
		R.samples.push({ height: sc.scrollHeight, waiting: R.waiting, landed: R.landed, places, inView });
	};
	requestAnimationFrame(() => task.port2.postMessage(0));
	return true;
}
export async function listFinishRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const f = await openSettingsLoad(t, surface, look), list = [];
		await setLookBySetting(t, f, look);
		if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
		for (const [ch, where, late = false] of LIST_FINISH.visits) {
			if (late) { await f.evaluate(wheelDistanceMap); await restAtTop(t, f); } else await openChapter(f, ch);
			if (where === null) continue;
			await f.evaluate(listFinishRecorder, String(layoutTop));
			const box = await f.locator('#settings-document').boundingBox();
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			await t.page.mouse.wheel(0, Math.round(box.height * (where === 'end' ? 200 : where)));
			await f.waitForFunction(() => window.__pscFinish.waiting === 0 && window.__pscFinish.landed, null, { timeout: LIST_FINISH.wait }).catch(() => {});
			await t.page.waitForTimeout(400);
			const samples = await f.evaluate(() => { const R = window.__pscFinish; R.take(); R.stop = true; return R.samples; });
			list.push({ ch, where, late, samples: samples.map((s) => ({ ...s, places: new Map(s.places), inView: new Map(s.inView) })) });
		}
		t.log(`${look} ${surface} lists finished: ${JSON.stringify(list.map((c) => [c.ch, c.where, c.late ? 'complete' : 'fresh', c.samples.map((s) => [s.waiting, s.height])]))}`);
		for (const row of listFinishVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export function scrollTraceRecorder() {
	const root = document.getElementById('pm-settings-root'), R = window.__pscTrace = { events: [], inputs: [] };
	const at = () => Math.round(performance.now() * 10) / 10, scroller = () => root.querySelector('#settings-document');
	const top = () => Math.round((scroller()?.scrollTop ?? -1) * 10) / 10;
	const say = (...x) => { R.events.push([at(), ...x]); if (R.events.length > 4000) R.events.splice(0, 1000); };
	const waiting = () => [...root.querySelectorAll('#settings-document :is([data-o55-fill], [data-o55-fill-head], [data-workspace-mounted="false"])')].filter((n) => !n.closest('details:not([open])')).length;
	for (const name of ['scrollTo', 'scroll', 'scrollBy']) {
		const real = Element.prototype[name];
		Element.prototype[name] = function (...a) {
			if (this.id !== 'settings-document') return real.apply(this, a);
			const from = this.scrollTop, out = real.apply(this, a);
			say(name, from, typeof a[0] === 'object' ? a[0].top : a[1], this.scrollTop);
			return out;
		};
	}
	const property = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTop');
	Object.defineProperty(Element.prototype, 'scrollTop', { configurable: true, get: property.get, set(v) { if (this.id === 'settings-document') say('scrollTop=', property.get.call(this), v); property.set.call(this, v); } });
	const into = Element.prototype.scrollIntoView;
	Element.prototype.scrollIntoView = function (...a) { if (scroller()?.contains(this)) say('scrollIntoView', this.id, top()); return into.apply(this, a); };
	const input = (kind, what) => {
		const seen = { kind, what, wall: performance.timeOrigin + performance.now(), top: Math.round(top()), waiting: waiting(), theme: document.documentElement.getAttribute('data-theme') };
		R.inputs.push(seen);
		say(kind, what, seen.top, seen.waiting);
	};
	const options = { capture: true, passive: true };
	window.addEventListener('wheel', (e) => { if (e.isTrusted) input('wheel', Math.round(e.deltaY)); }, options);
	window.addEventListener('keydown', (e) => { if (e.isTrusted) input('key', e.key); }, options);
	window.addEventListener('pointerdown', (e) => { if (e.isTrusted) input(e.target.closest?.('[data-search-result]') ? 'result' : 'press', e.target.id || String(e.target.className).slice(0, 40)); }, options);
	root.addEventListener('scroll', (e) => { if (e.target.id === 'settings-document') say('scroll', top(), e.target.scrollHeight); }, options);
	return true;
}
async function openTracedLoad(t, surface, look) {
	const f = await openSettingsLoad(t, surface, look);
	await f.evaluate(scrollTraceRecorder);
	return f;
}
async function logTrace(t, f, name) {
	const events = await f.evaluate(() => window.__pscTrace.events.splice(0));
	t.log(`trace ${name}: ${JSON.stringify(events)}`);
}
const lastInput = (f, kind) => f.evaluate((k) => window.__pscTrace.inputs.filter((i) => i.kind === k).pop() || null, kind);
async function overDocument(t, f) {
	const box = await f.locator('#settings-document').boundingBox();
	await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
	return box;
}

export const NEVER_BLANK = { cases: [['code', 4], ['general', 3]], far: 200, share: 0.5, rest: 1000 };
export function neverBlankVerdict(list, label) {
	return list.map((c) => {
		const finished = list.find((o) => o.late && o.ch === c.ch && o.way === c.way), settled = finished?.seen[finished.seen.length - 1]?.bands ?? 0;
		const need = Math.ceil(settled * NEVER_BLANK.share), moved = c.seen.filter((f) => !(c.way === 'up' && f.still)), least = moved.reduce((a, f) => f.bands < a.bands ? f : a, { bands: Infinity, dt: 0 });
		const why = !c.wheel ? 'no wheel was seen' : !c.late && !c.wheel.waiting ? 'nothing was left to draw at the wheel, so this load proves nothing' : c.late && c.wheel.waiting ? `${c.wheel.waiting} lists or pages still waited in the page that should be complete`
			: c.way === 'up' && c.wheel.top < c.by ? `the wheel up started at ${c.wheel.top} px, not far enough down` : !(settled > 0) ? 'the finished page showed no content to compare with'
				: c.way === 'up' && !(c.start >= finished.start) ? `the view far down showed content in ${c.start} bands before the wheel, the finished page in ${finished.start}` : !moved.length ? 'no frame of the moved view was filmed after the wheel' : '';
		return { name: `${label}: FO-265 a long wheel ${c.way} in ${c.late ? 'a complete' : 'a just-pressed'} ${c.ch} never films an empty chapter area`,
			ok: !why && least.bands >= need,
			detail: why || `${moved.length} filmed frames of the moved view after a ${c.by} px wheel; the emptiest shows content in ${least.bands} of ${FLING_FILM.bands} bands at ${least.dt} ms, at least ${need} wanted, the finished page rests with ${settled}; ${moved.filter((f) => f.bands < need).length} frames below that, the last at ${moved.filter((f) => f.bands < need).pop()?.dt ?? 'none'} ms; ${c.wheel.waiting} lists or pages still to draw at the wheel` };
	});
}
export function filmedDetail(png, box, view) {
	const img = decodePng(png), sx = img.width / view.width, sy = img.height / view.height, i = FLING_FILM.inset;
	return filmBands(img, { x0: Math.max(0, Math.round((box.x + i) * sx)), y0: Math.max(0, Math.round((box.y + i) * sy)), x1: Math.min(img.width, Math.round((box.x + box.width - i) * sx)), y1: Math.min(img.height, Math.round((box.y + box.height - i) * sy)) });
}
async function filmedWheel(t, f, client, box, by, before) {
	const first = new Promise((done) => client.once('Page.screencastFrame', done));
	const film = await filmFling(client);
	await first;
	if (before) await before();
	await t.page.mouse.wheel(0, by); await t.page.waitForTimeout(NEVER_BLANK.rest);
	const frames = await film.stop(), wheel = await lastInput(f, 'wheel'), from = wheel?.wall ?? Infinity;
	const read = (x) => filmedDetail(x.png, box, { width: 1920, height: 1080 }), count = (detail) => detail.filter((v) => v >= FLING_FILM.floor).length;
	const start = frames.filter((x) => x.wall < from).pop(), was = start && read(start), after = frames.filter((x) => x.wall >= from);
	const seen = after.map((x) => {
		const detail = read(x);
		return { dt: Math.round(x.wall - from), bands: count(detail), still: !!was && detail.every((v, i) => (v >= FLING_FILM.floor) === (was[i] >= FLING_FILM.floor) && Math.abs(v - was[i]) <= FLING_FILM.floor) };
	});
	return { by: Math.abs(by), wheel, start: was ? count(was) : 0, seen, frames: after };
}
async function farDrawn(t, f) {
	await f.waitForFunction(() => window.__pscTrace.inputs.some((i) => i.kind === 'wheel') && document.querySelector('#pm-settings-root #settings-document').scrollTop > 0, null, { timeout: 5000 });
	await f.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
}
function keepFrames(t, run, name) {
	const { frames, ...rest } = run;
	if (t.args.frames && frames.length) {
		const emptiest = rest.seen.reduce((a, f, i) => !f.still && f.bands < rest.seen[a].bands ? i : a, rest.seen.length - 1);
		writeFileSync(`${t.args.frames}/${name}-emptiest-${rest.seen[emptiest].dt}ms.png`, frames[emptiest].png);
		writeFileSync(`${t.args.frames}/${name}-rest.png`, frames[frames.length - 1].png);
	}
	return rest;
}
export async function neverBlankRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		for (const [ch, views] of NEVER_BLANK.cases) {
			const other = ch === 'code' ? 'general' : 'code';
			for (const [late, way] of [[true, 'both'], [false, 'down'], [false, 'up']]) {
				const f = await openTracedLoad(t, surface, look);
				await setLookBySetting(t, f, look);
				if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
				await openChapter(f, other);
				if (late) { await openChapter(f, ch); await f.evaluate(wheelDistanceMap); await restAtTop(t, f); }
				const box = await overDocument(t, f), client = await t.page.context().newCDPSession(t.page);
				const press = late ? null : async () => { await chapterLink(f, ch).click(); await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55); };
				const down = Math.round(box.height * views), far = Math.round(box.height * NEVER_BLANK.far), named = `${look}-${surface}-${ch}-${late ? 'complete' : 'fresh'}`;
				try {
					if (way !== 'up') list.push({ ch, late, way: 'down', ...keepFrames(t, await filmedWheel(t, f, client, box, down, press), `${named}-down`) });
					if (way !== 'down') {
						if (press) await press();
						await t.page.mouse.wheel(0, far); await farDrawn(t, f);
						list.push({ ch, late, way: 'up', ...keepFrames(t, await filmedWheel(t, f, client, box, -down, null), `${named}-up`) });
					}
				} finally { await client.detach().catch(() => {}); }
				await logTrace(t, f, `${look} ${surface} never blank ${ch} ${late ? 'complete' : way}`);
			}
		}
		t.log(`${look} ${surface} never blank: ${JSON.stringify(list.map((c) => [c.ch, c.way, c.late ? 'complete' : 'fresh', c.by, c.wheel?.top, c.wheel?.waiting, c.start, c.seen.map((x) => [x.dt, x.bands, x.still ? 1 : 0])]))}`);
		for (const row of neverBlankVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

function quietFrames(frames) {
	return new Promise((done) => {
		const root = document.getElementById('pm-settings-root');
		let left = frames, was = '', spent = 0;
		const seen = new MutationObserver(() => { left = frames; });
		seen.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-o55-fill', 'data-o55-fill-head', 'data-workspace-mounted'] });
		const step = () => {
			const sc = root.querySelector('#settings-document'), now = sc ? `${sc.scrollTop}/${sc.scrollHeight}` : '';
			left = now === was ? left - 1 : frames; was = now; spent += 1;
			if (left > 0 && spent < 1800) return requestAnimationFrame(step);
			seen.disconnect(); done(left <= 0);
		};
		requestAnimationFrame(step);
	});
}
async function atRest(t, f) {
	if (!(await f.evaluate(quietFrames, 30))) t.log('the Settings page never came to rest');
}
export const WHEEL_PAIR = { cases: { code: [[2, 4], [2, 'end']], general: [[2, 3]] }, later: 1000 };
export function wheelPairVerdict(list, label) {
	return list.map((c) => {
		const second = c.second === 'end' ? 'one past the end' : `one of ${c.second} views`;
		const why = c.wheels.length !== 2 ? `${c.wheels.length} wheels were seen` : c.full == null || c.went == null ? 'no row in view to measure from' : !c.wheels[0].waiting ? 'nothing was left to draw at the first wheel, so this load proves nothing'
			: !c.later && !c.wheels[1].waiting ? 'nothing was left to draw at the second wheel, so this load proves nothing' : '';
		return { name: `${label}: FO-265 two long wheels ${c.later ? '1 s apart' : 'in a row'} (${c.first} views, then ${second}) in a just-pressed ${c.ch} go as far as on another load's finished page`,
			ok: !why && Math.abs(c.went - c.full) <= WHEEL_DISTANCE.tol,
			detail: why || `went ${c.went} px, the finished page of another load ${c.full} px (${c.full - c.went} px short) for wheels of ${c.sizes.join(' and ')} px in a page that can go ${c.max} px; ${c.wheels.map((w) => w.waiting).join(' and ')} lists or pages still to draw at the two wheels` };
	});
}
async function wheelPair(t, f, sizes, later) {
	await t.page.mouse.wheel(0, sizes[0]);
	if (later) await t.page.waitForTimeout(later);
	await t.page.mouse.wheel(0, sizes[1]); await atRest(t, f);
}
export async function wheelPairRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		for (const [ch, pairs] of Object.entries(WHEEL_PAIR.cases)) {
			const other = ch === 'code' ? 'general' : 'code';
			const ref = await openTracedLoad(t, surface, look);
			await setLookBySetting(t, ref, look);
			if (!(await guardPaintedLook(t, ref, look, `${look} ${surface}`))) return;
			await openChapter(ref, other); await openChapter(ref, ch);
			const map = await ref.evaluate(wheelDistanceMap), box = await overDocument(t, ref), wants = [];
			const sized = ([first, second]) => [Math.round(box.height * first), Math.round(box.height * (second === 'end' ? 200 : second))];
			const travel = async (f, second) => { const at = await f.evaluate(wheelDistanceWhere); return wheelTravel(map, at.rows, second === 'end' ? 'end' : null, at.rest); };
			for (const pair of pairs) { await restAtTop(t, ref); await wheelPair(t, ref, sized(pair), 0); wants.push(await travel(ref, pair[1])); }
			await logTrace(t, ref, `${look} ${surface} wheel pair ${ch} finished`);
			for (const [n, pair] of pairs.entries()) for (const later of [0, WHEEL_PAIR.later]) {
				const f = await openTracedLoad(t, surface, look);
				await openChapter(f, other);
				await chapterLink(f, ch).click();
				await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
				await wheelPair(t, f, sized(pair), later);
				const wheels = await f.evaluate(() => window.__pscTrace.inputs.filter((i) => i.kind === 'wheel'));
				list.push({ ch, first: pair[0], second: pair[1], later, sizes: sized(pair), max: map.max, full: wants[n], went: await travel(f, pair[1]), wheels });
				await logTrace(t, f, `${look} ${surface} wheel pair ${ch} ${pair.join('+')} ${later ? 'apart' : 'in a row'}`);
			}
		}
		t.log(`${look} ${surface} wheel pairs: ${JSON.stringify(list.map((c) => [c.ch, c.first, c.second, c.later, c.full, c.went, c.wheels.map((w) => w.waiting)]))}`);
		for (const row of wheelPairVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const KEY_JUMP = { inputs: ['End', 'PageDown', 'a press in the scroll bar\'s track', 'a search jump', 'three PageDowns'], chapters: ['code', 'general'], bar: 16, track: 0.85, repeat: { presses: 3, apart: 80, after: 300 } };
export function keyJumpVerdict(list, label) {
	return list.map((c) => {
		const search = c.input === KEY_JUMP.inputs[3], track = c.input === KEY_JUMP.inputs[2];
		const why = track && !(c.bar > 0) ? 'no scroll bar is drawn to press' : !c.seen ? 'the input was not seen' : c.seen.top > 0 ? `the page stood at ${c.seen.top} px when the input came, not at its top` : track && c.seen.what !== 'settings-document' ? `the press landed on ${c.seen.what}, not on the scroll bar`
			: c.late && c.seen.waiting ? `${c.seen.waiting} lists or pages still waited in the chapter that should be complete` : !c.late && !c.seen.waiting ? 'nothing was left to draw at the input, so this load proves nothing'
				: c.got.went == null || c.want.went == null ? 'no row in view to measure from' : c.want.went <= WHEEL_DISTANCE.tol ? 'the input did not move the finished page' : search && c.want.target == null ? 'the searched setting is not in view on the finished page' : '';
		const at = (x) => search ? `${x.went} px, the setting ${x.target == null ? 'out of view' : `${Math.round(x.target)} px from the top`}` : `${x.went} px`;
		return { name: `${label}: FO-265 ${c.input} right after ${c.late ? 'a complete' : 'a just-pressed'} ${c.ch} lands where it does on another load's finished page`,
			ok: !why && Math.abs(c.got.went - c.want.went) <= WHEEL_DISTANCE.tol && (!search || (c.got.target != null && Math.abs(c.got.target - c.want.target) <= WHEEL_DISTANCE.tol)),
			detail: why || `landed at ${at(c.got)}; the finished page at ${at(c.want)}; ${c.seen.waiting} lists or pages still to draw at the input` };
	});
}
function drawScrollBar(width) {
	const style = document.createElement('style');
	style.textContent = `#pm-settings-root #settings-document { scrollbar-width: auto !important; } #pm-settings-root #settings-document::-webkit-scrollbar { width: ${width}px !important; }`;
	document.head.append(style);
}
function sectionHeights() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), tall = (n) => n ? Math.round(n.getBoundingClientRect().height * 10) / 10 : null;
	return { top: Math.round(sc.scrollTop * 10) / 10, view: sc.clientHeight, height: sc.scrollHeight, sections: [...sc.querySelectorAll('.settings-section[data-section-id]')].map((n) => ({ id: n.dataset.sectionId, at: Math.round((n.getBoundingClientRect().top - sc.getBoundingClientRect().top + sc.scrollTop) * 10) / 10, section: tall(n), list: tall(n.querySelector(':scope > .setting-list')), head: tall(n.querySelector('[data-o55-fill-head]')), rows: n.querySelectorAll('.setting-row').length, waits: !!n.querySelector(':scope > .setting-list:is([data-o55-fill]), [data-o55-fill-head]') })) };
}
const titleSpot = async (f) => { const box = await f.locator('#settings-document .o55-group-title').first().boundingBox(); return { x: box.x + 6, y: box.y + 8 }; };
const atMs = (t, from, ms) => t.page.waitForTimeout(Math.max(0, ms - (Date.now() - from)));
async function keyJumpInput(t, f, input, target, beforeKey = async () => {}, pressed = null, spot = null) {
	const [end, pageDown, track, , thrice] = KEY_JUMP.inputs;
	if (input === end || input === pageDown || input === thrice) {
		const at = spot || await titleSpot(f);
		await t.page.mouse.click(at.x, at.y);
		await beforeKey();
		if (input !== thrice) await t.page.keyboard.press(input);
		else if (pressed === null) for (let n = 0; n < KEY_JUMP.repeat.presses; n++) { await t.page.keyboard.press(pageDown); await atRest(t, f); }
		else {
			await atMs(t, pressed, KEY_JUMP.repeat.after);
			const first = Date.now();
			for (let n = 0; n < KEY_JUMP.repeat.presses; n++) { await atMs(t, first, n * KEY_JUMP.repeat.apart); await t.page.keyboard.press(pageDown); }
		}
	} else if (input === track) {
		const box = await f.locator('#settings-document').boundingBox();
		await t.page.mouse.click(box.x + box.width - KEY_JUMP.bar / 2, box.y + box.height * KEY_JUMP.track);
	} else {
		const field = f.locator('#pm-settings-root input[placeholder^="Search settings"]').first();
		await field.click(); await field.fill(target.label);
		await f.locator(`[data-search-result][data-search-payload*='"id":"${target.id}"']`).first().click();
	}
	await atRest(t, f);
}
async function keyJumpRead(f, map, input, target) {
	const at = await f.evaluate(wheelDistanceWhere);
	const seen = await f.evaluate(([search, back]) => window.__pscTrace.inputs.filter((i) => search ? i.kind === 'result' : i.kind === 'key' || i.kind === 'press').at(-back) || null, [input === KEY_JUMP.inputs[3], input === KEY_JUMP.inputs[4] ? KEY_JUMP.repeat.presses : 1]);
	return { seen, at: { went: wheelTravel(map, at.rows, input === KEY_JUMP.inputs[0] ? 'end' : null, at.rest), target: target ? at.rows[target.row] ?? null : null } };
}
function holdFramesAskedByTheNextClick(untilAnotherChapterIsDrawn) {
	const real = window.requestAnimationFrame, held = [], scrollTo = Element.prototype.scrollTo;
	let asking = false, writes = 0;
	Element.prototype.scrollTo = function (...args) { if (this.id === 'settings-document') writes += 1; return scrollTo.apply(this, args); };
	window.__pscScrollWrites = () => writes;
	const drawn = () => document.querySelector('#pm-settings-root #settings-document [data-workspace-block]')?.dataset.workspaceBlock;
	const before = drawn(), swapped = new MutationObserver(() => { if (drawn() && drawn() !== before) { asking = false; swapped.disconnect(); } });
	window.addEventListener('click', () => {
		asking = true;
		if (untilAnotherChapterIsDrawn) swapped.observe(document.querySelector('#pm-settings-root'), { childList: true, subtree: true });
		else setTimeout(() => { asking = false; }, 0);
	}, { capture: true, once: true });
	window.requestAnimationFrame = (frame) => asking ? held.push(frame) : real.call(window, frame);
	window.__pscAnotherChapterDrawn = () => !!drawn() && drawn() !== before;
	window.__pscHeldFrames = () => held.length;
	window.__pscRunHeldFramesHoldingTheirs = () => new Promise((done) => real.call(window, (at) => {
		const due = held.splice(0);
		asking = true;
		for (const frame of due) frame(at);
		asking = false;
		done(held.length);
	}));
	window.__pscReleaseFrames = () => { window.requestAnimationFrame = real; for (const frame of held.splice(0)) real.call(window, frame); };
}
async function followsWithNoKey(t, f, ch, label) {
	await openChapter(f, ch); await atRest(t, f);
	const link = f.locator('#pm-settings-root [data-action="jump-workspace"]:visible').nth(1);
	const workspace = await link.getAttribute('data-workspace');
	await f.evaluate(holdFramesAskedByTheNextClick, false);
	await pressWhereItStands(t, f, link, `${label}: the press reaches the index link`);
	const held = await f.evaluate(() => window.__pscHeldFrames());
	await f.evaluate((ws) => {
		const grown = document.createElement('div');
		grown.style.height = '300px';
		document.querySelector(`#pm-settings-root [data-workspace-block="${ws}"]`).before(grown);
	}, workspace);
	await f.evaluate(() => window.__pscReleaseFrames()); await atRest(t, f); await t.page.waitForTimeout(WHEEL_DISTANCE.settle);
	const from = await f.evaluate((ws) => {
		const scroller = document.querySelector('#pm-settings-root #settings-document');
		return Math.round(scroller.querySelector(`[data-workspace-block="${ws}"]`).getBoundingClientRect().top - scroller.getBoundingClientRect().top);
	}, workspace);
	await t.check(`${label}: FO-265 a jump in ${ch} with no input still ends on its target when 300 px grow above it`,
		held > 0 && from >= 0 && from <= 26 + WHEEL_DISTANCE.tol,
		held ? `${workspace} stands ${from} px under the top of the view; ${held} frames held by the press` : 'the press asked for no frame, so nothing was late and this load proves nothing');
}
export const LATE_FRAME_MOMENTS = ['before the first frame', 'while the landing is still followed'];
export async function lateFirstFrameRoute(t, surface, ch) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const [, pageDown] = KEY_JUMP.inputs;
	for (const look of lookFilter(t.args, { fallback: ['glass-light'], legacy: [], all: ALL })) {
		const other = ch === 'code' ? 'general' : 'code';
		let guarded = false;
		const open = async () => {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { guarded = true; await setLookBySetting(t, f, look); await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			await openChapter(f, other);
			return f;
		};
		const ref = await open();
		await openChapter(ref, ch);
		const map = await ref.evaluate(wheelDistanceMap);
		await restAtTop(t, ref); await keyJumpInput(t, ref, pageDown, null);
		const want = (await keyJumpRead(ref, map, pageDown, null)).at.went;
		for (const moment of LATE_FRAME_MOMENTS) {
			const f = await open();
			await f.evaluate(holdFramesAskedByTheNextClick, true);
			await chapterLink(f, ch).click();
			await f.waitForFunction(() => window.__pscAnotherChapterDrawn(), null, { timeout: 30000 });
			const spot = await titleSpot(f);
			await t.page.mouse.click(spot.x, spot.y);
			const held = await f.evaluate(() => window.__pscHeldFrames());
			const followed = moment === LATE_FRAME_MOMENTS[1] ? await f.evaluate(() => window.__pscRunHeldFramesHoldingTheirs()) : null;
			const jumped = await f.evaluate(() => window.__pscScrollWrites());
			await t.page.keyboard.press(pageDown); await atRest(t, f);
			const before = (await keyJumpRead(f, map, pageDown, null)).at.went;
			await f.evaluate(() => window.__pscReleaseFrames()); await atRest(t, f);
			const got = (await keyJumpRead(f, map, pageDown, null)).at.went;
			const why = !held ? 'the press asked for no frame, so nothing was late and this load proves nothing'
				: followed === 0 ? 'the first frame asked for no other frame, so nothing was following and this load proves nothing'
				: followed != null && !jumped ? 'the landing had not written the scroll before the key, so this load proves nothing'
					: want == null || before == null || got == null ? 'no row in view to measure from'
						: before <= WHEEL_DISTANCE.tol ? 'the key did not move the page while the frame was held, so this load proves nothing' : '';
			await t.check(`${look} ${surface}: FO-265 ${pageDown} pressed ${moment} of ${ch} still stands after the frames that were late`,
				!why && Math.abs(got - want) <= WHEEL_DISTANCE.tol,
				why || `with the frames held the key moved ${before} px, after them ${got} px; the finished page ${want} px; ${held} frames held by the press${followed == null ? '' : `, ${followed} by its first frame, the scroll written ${jumped} times before the key`}`);
		}
		await followsWithNoKey(t, await open(), ch, `${look} ${surface}`);
	}
}
export const GALLERY = { row: 'setting-general.visual.wallpaper', chapter: 'general', other: 'code' };
export function galleryPlaceVerdict({ unforced, held }, label) {
	const tol = WHEEL_DISTANCE.tol;
	const unproven = !unforced.frames ? 'no painted frame showed the Wallpaper row, so this load proves nothing' : !unforced.came ? 'the gallery never came' : '';
	const lateUnproven = !held.frames ? 'the press asked for no frame, so nothing was late and this load proves nothing'
		: held.early ? 'the gallery was already there at the key, so this load proves nothing'
			: !(held.top > tol) || !held.row ? 'the key did not move the page while the frame was held, so this load proves nothing'
				: !held.came ? 'the gallery never came' : held.after == null ? 'the row that was on top is gone' : '';
	return [
		{ name: `${label}: FO-265 with no frame held, the top row keeps its place while the gallery fills in`,
			ok: !unproven && unforced.moved <= tol,
			detail: unproven || `${unforced.without} of ${unforced.frames} painted frames showed Wallpaper without its gallery; ${unforced.row} moved ${unforced.moved} px` },
		{ name: `${label}: FO-265 after a PageDown that comes before the gallery, the top row keeps its place when it fills in`,
			ok: !lateUnproven && Math.abs(held.after - held.row.y) <= tol,
			detail: lateUnproven || `${held.row.id} stood ${held.row.y} px under the top of the view before the gallery came and ${held.after} px after it` }
	];
}
function placeOfRow(id) {
	const sc = document.querySelector('#pm-settings-root #settings-document'), row = id && sc.querySelector(`#${CSS.escape(id)}`);
	return row ? Math.round(row.getBoundingClientRect().top - sc.getBoundingClientRect().top) : null;
}
function topRowInView() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), top = sc.getBoundingClientRect().top;
	const row = [...sc.querySelectorAll('.setting-list > .setting-row[id]')].find((r) => r.getBoundingClientRect().height && r.getBoundingClientRect().top >= top);
	return row ? { id: row.id, y: Math.round(row.getBoundingClientRect().top - top) } : null;
}
function watchGalleryArrive(id) {
	const seen = window.__pscGallery = { frames: 0, without: 0, came: false, row: null, at: null, moved: 0 };
	window.addEventListener('click', () => {
		const painted = new MessageChannel();
		let waited = 0, after = 0;
		painted.port1.onmessage = () => {
			const sc = document.querySelector('#pm-settings-root #settings-document'), row = sc?.querySelector(`#${CSS.escape(id)}`);
			if (row) {
				seen.frames += 1;
				seen.came = row.classList.contains('wpk-row');
				if (!seen.came) seen.without += 1;
				const top = sc.getBoundingClientRect().top;
				const first = seen.row ? sc.querySelector(`#${CSS.escape(seen.row)}`) : [...sc.querySelectorAll('.setting-list > .setting-row[id]')].find((r) => r.getBoundingClientRect().top >= top);
				if (first) {
					const y = first.getBoundingClientRect().top - top;
					if (!seen.row) { seen.row = first.id; seen.at = y; }
					seen.moved = Math.max(seen.moved, Math.round(Math.abs(y - seen.at)));
				}
			}
			if (seen.came ? after++ < 10 : waited++ < 600) requestAnimationFrame(frame);
			else seen.done = true;
		};
		const frame = () => painted.port2.postMessage(0);
		requestAnimationFrame(frame);
	}, { capture: true, once: true });
}
export async function galleryPlaceRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const [, pageDown] = KEY_JUMP.inputs;
	for (const look of lookFilter(t.args, { fallback: ['glass-light'], legacy: [], all: ALL })) {
		let guarded = false;
		const open = async () => {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { guarded = true; await setLookBySetting(t, f, look); await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			await openChapter(f, GALLERY.other);
			return f;
		};
		const free = await open();
		await free.evaluate(watchGalleryArrive, GALLERY.row);
		await openChapter(free, GALLERY.chapter);
		await free.waitForFunction(() => window.__pscGallery.done, null, { timeout: 60000 }).catch(() => {});
		const unforced = await free.evaluate(() => window.__pscGallery);
		const f = await open();
		await f.evaluate(holdFramesAskedByTheNextClick, true);
		await chapterLink(f, GALLERY.chapter).click();
		await f.waitForFunction(() => window.__pscAnotherChapterDrawn(), null, { timeout: 30000 });
		const spot = await titleSpot(f);
		await t.page.mouse.click(spot.x, spot.y);
		const frames = await f.evaluate(() => window.__pscHeldFrames());
		const early = await f.evaluate((id) => !!document.querySelector(`#pm-settings-root #${CSS.escape(id)}.wpk-row`), GALLERY.row);
		await t.page.keyboard.press(pageDown); await atRest(t, f);
		const top = await f.evaluate(() => Math.round(document.querySelector('#pm-settings-root #settings-document').scrollTop));
		const row = await f.evaluate(topRowInView);
		await f.evaluate(() => window.__pscReleaseFrames());
		const came = await f.waitForFunction((id) => !!document.querySelector(`#pm-settings-root #${CSS.escape(id)}.wpk-row`), GALLERY.row, { timeout: 30000 }).then(() => true, () => false);
		await atRest(t, f);
		const after = await f.evaluate(placeOfRow, row?.id);
		const held = { frames, early, top, row, came, after };
		t.log(`${look} ${surface} gallery ${JSON.stringify({ unforced, held })}`);
		for (const c of galleryPlaceVerdict({ unforced, held }, `${look} ${surface}`)) await t.check(c.name, c.ok, c.detail);
	}
}
function holdWaitsAskedByTheNextClick(wait) {
	const frame = window.requestAnimationFrame, later = window.setTimeout, Observer = window.ResizeObserver, held = [];
	let asking = false, holding = true, timers = 0;
	window.addEventListener('click', () => { asking = true; later(() => { asking = false; }, 0); }, { capture: true, once: true });
	window.requestAnimationFrame = (run) => asking ? held.push(run) : frame.call(window, run);
	window.setTimeout = (run, ms, ...rest) => {
		if (asking && ms === wait) { timers += 1; held.push(() => run(...rest)); return 0; }
		return later.call(window, run, ms, ...rest);
	};
	window.ResizeObserver = class extends Observer {
		constructor(run) {
			const asked = asking;
			super((...seen) => asked && holding ? held.push(() => run(...seen)) : run(...seen));
		}
	};
	window.__pscHeldWaits = () => timers;
	window.__pscReleaseWaits = () => {
		holding = false;
		Object.assign(window, { requestAnimationFrame: frame, setTimeout: later, ResizeObserver: Observer });
		for (const run of held.splice(0)) frame.call(window, run);
	};
}
export const CHAPTER_WAIT = { ms: 120, keys: ['PageDown', 'Space'] };
export async function chapterWaitRoute(t, surface, ch) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const [, pageDown] = KEY_JUMP.inputs;
	for (const look of lookFilter(t.args, { fallback: ['glass-light'], legacy: [], all: ALL })) {
		const other = ch === 'code' ? 'general' : 'code';
		let guarded = false;
		const open = async () => {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { guarded = true; await setLookBySetting(t, f, look); await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			await openChapter(f, other);
			return f;
		};
		const ref = await open();
		await openChapter(ref, ch);
		const map = await ref.evaluate(wheelDistanceMap);
		await restAtTop(t, ref); await keyJumpInput(t, ref, pageDown, null);
		const want = (await keyJumpRead(ref, map, pageDown, null)).at.went;
		for (const key of CHAPTER_WAIT.keys) {
			const f = await open();
			await atRest(t, f);
			const shown = () => f.evaluate(() => document.querySelector('#pm-settings-root #settings-document [data-workspace-block]')?.dataset.workspaceBlock);
			const old = await shown();
			await f.evaluate(holdWaitsAskedByTheNextClick, CHAPTER_WAIT.ms);
			await chapterLink(f, ch).click();
			const held = await f.evaluate(() => window.__pscHeldWaits()), still = await shown(), focus = await f.evaluate(() => document.activeElement?.tagName);
			await t.page.keyboard.press(key);
			await f.evaluate(() => window.__pscReleaseWaits()); await atRest(t, f); await t.page.waitForTimeout(WHEEL_DISTANCE.settle);
			const now = await shown(), got = (await keyJumpRead(f, map, pageDown, null)).at.went;
			const paging = key === pageDown;
			const why = !held || still !== old ? 'the chapter did not wait before changing, so this load proves nothing'
				: !paging && focus !== 'BUTTON' ? `the focus was on ${focus}, not on the pressed button, so this load proves nothing`
					: now === old ? 'the chapter never changed' : paging && (want == null || got == null) ? 'no row in view to measure from' : '';
			const top = paging ? null : await f.evaluate(() => Math.round(document.querySelector('#pm-settings-root #settings-document').scrollTop));
			await t.check(`${look} ${surface}: FO-265 ${paging ? `${key} inside the wait before ${ch} is shown moves it one step` : `${key} on the focused button inside the wait before ${ch} is shown does not page it`}`,
				!why && (paging ? Math.abs(got - want) <= WHEEL_DISTANCE.tol : top <= WHEEL_DISTANCE.tol),
				why || (paging ? `the view moved ${got} px; one step on the finished page ${want} px` : `the view stands at ${top} px`));
		}
	}
}
export const DETAILS_WAIT = { ms: 60, setting: 'personas.library.persona-id', inputs: ['no input', 'a wheel', 'a press beside the panel, then a wheel'] };
export async function detailsWaitRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const [none, wheel, dismissed] = DETAILS_WAIT.inputs;
	for (const look of lookFilter(t.args, { fallback: ['glass-light'], legacy: [], all: ALL })) {
		let guarded = false;
		for (const input of DETAILS_WAIT.inputs) {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { guarded = true; await setLookBySetting(t, f, look); await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			await f.evaluate((id) => window.PM51.revealSetting(id, { detail: true }), DETAILS_WAIT.setting);
			const link = f.locator('#pm-settings-root .detail-inspector [data-action="o55-reveal"]').first();
			await link.waitFor({ state: 'visible', timeout: 10000 });
			await atRest(t, f);
			await restAtTop(t, f);
			const read = () => f.evaluate((id) => {
				const scroller = document.querySelector('#pm-settings-root #settings-document'), view = scroller.getBoundingClientRect();
				const rows = [...scroller.querySelectorAll(`[data-setting-id="${id}"]`)].map((n) => n.getBoundingClientRect()).filter((r) => r.height);
				return { top: Math.round(scroller.scrollTop), shown: rows.some((r) => r.bottom > view.top && r.top < view.bottom) };
			}, DETAILS_WAIT.setting);
			const before = await read();
			await f.evaluate(holdWaitsAskedByTheNextClick, DETAILS_WAIT.ms);
			await pressWhereItStands(t, f, link, `${surface}: the press reaches the Details link`);
			const held = await f.evaluate(() => window.__pscHeldWaits());
			const box = await f.locator('#settings-document').boundingBox(), point = { x: box.x + 8, y: box.y + box.height * 0.6 };
			if (input === dismissed) { await t.page.mouse.click(point.x, point.y); await f.waitForFunction(() => !document.querySelector('.detail-scrim.is-open'), null, { timeout: 10000 }); }
			if (input !== none) { await t.page.mouse.move(point.x, point.y); await t.page.mouse.wheel(0, 1200); await atRest(t, f); }
			const moved = await read();
			await f.evaluate(() => window.__pscReleaseWaits()); await atRest(t, f); await t.page.waitForTimeout(WHEEL_DISTANCE.settle);
			const final = await read();
			const why = !held ? 'the link asked for no wait, so this load proves nothing' : before.shown ? 'the setting was already in view, so this load proves nothing'
				: input === dismissed && Math.abs(moved.top - before.top) <= 200 ? 'the wheel did not move the view, so this load proves nothing' : '';
			await t.check(`${look} ${surface}: FO-265 a Details link with ${input} inside its wait ${input === none ? 'shows the setting' : 'leaves the view where the input left it'}`,
				!why && (input === none ? final.shown : Math.abs(final.top - moved.top) <= WHEEL_DISTANCE.tol),
				why || `view at ${before.top} px before, ${moved.top} px after the input, ${final.top} px at rest; setting ${final.shown ? 'in view' : 'not in view'}`);
		}
	}
}
async function searchTarget(t, f, map) {
	const rows = await f.evaluate((y) => Object.entries(y).sort((a, b) => b[1] - a[1]).map(([row]) => ({ row, label: document.getElementById(row)?.querySelector('.setting-label')?.textContent.trim() })).filter((r) => r.label), map.y);
	const field = f.locator('#pm-settings-root input[placeholder^="Search settings"]').first();
	for (const r of rows.slice(2, 40)) {
		await field.click(); await field.fill(r.label); await atRest(t, f);
		const id = await f.evaluate((row) => {
			for (const n of document.querySelectorAll('[data-search-result="setting"]')) { const { id } = JSON.parse(n.dataset.searchPayload); if (row === id || row.endsWith(`-${id}`) || row.endsWith(id)) return id; }
			return null;
		}, r.row);
		if (id) { await field.fill(''); await t.page.keyboard.press('Escape'); return { ...r, id }; }
	}
	return null;
}
export const END_THEN = { inputs: ['End then PageUp', 'End then the wheel up', 'End and stay'], after: 240, apart: 150, views: 2, still: 300, tail: 1000, tol: 1 };
const rowsApart = (a, b) => { const both = Object.keys(a).filter((id) => id in b); return both.length ? Math.round(Math.max(...both.map((id) => Math.abs(a[id] - b[id]))) * 10) / 10 : null; };
export function landedThenStill(frames, second, standsAtEnd = false) {
	const first = frames.findIndex(([at]) => at >= second), before = frames[Math.max(0, first - 1)]?.[1];
	const differs = (a, b) => { const apart = rowsApart(a, b); return apart === null || apart > END_THEN.tol; };
	const start = first < 0 ? -1 : frames.findIndex(([, rows], n) => n >= first && differs(rows, before));
	if (start < 0) return { shown: false, landed: false, after: null, moved: null };
	const end = frames.at(-1)[0];
	const stoodStill = ([at, rows], n) => end - at >= END_THEN.still && frames.slice(n + 1).filter(([later]) => later <= at + END_THEN.still).every(([, next]) => !differs(next, rows));
	const land = frames.findIndex((frame, n) => n >= start && (standsAtEnd ? frame[2] : stoodStill(frame, n)));
	if (land < 0) return { shown: true, landed: false, after: standsAtEnd ? Math.round(end - second) : null, moved: null };
	const moved = frames.slice(land + 1).reduce((worst, [, rows]) => Math.max(worst, rowsApart(rows, frames[land][1]) ?? Infinity), 0);
	return { shown: true, landed: true, after: Math.round(frames[land][0] - second), moved };
}
export function endThenVerdict(list, label) {
	return list.flatMap((c) => {
		const why = !c.sent ? 'the inputs were not all seen' : !c.waiting ? 'nothing was left to draw at the first key, so this load proves nothing' : c.heard ? 'every height was already known at the first key, so this load proves nothing'
			: !c.known ? 'the heights were not all known in time' : !c.moves ? 'the inputs did not move the finished page' : '';
		const name = `${label}: FO-265 ${c.input} right after a just-pressed ${c.ch}`, stays = c.input === END_THEN.inputs[2];
		const never = stays ? `the page never reached its end in the ${c.after} ms watched after the last input` : 'the rows never came to stand';
		const stood = stays ? `the page reached its end ${c.after} ms after the last input` : `the rows stood ${c.after} ms after the last input`;
		return [
			{ name: `${name}: the last input shows and no row moves again`, ok: !why && c.shown && c.landed && c.moved <= END_THEN.tol,
				detail: why || (!c.shown ? 'the last input never showed' : !c.landed ? never : `${stood} and then moved ${c.moved} px at most until ${END_THEN.tail} ms after every height was known`) },
			{ name: `${name}: at rest the rows stand where they stand on the finished page`, ok: !why && c.off !== null && c.off <= END_THEN.tol,
				detail: why || (c.off === null ? 'no row of the finished page is in view' : `${c.off} px from the finished page, ${c.waiting} lists or pages still to draw at the first key`) },
			...(c.input !== END_THEN.inputs[2] ? [] : [{ name: `${name}: the end is where End lands once every page is mounted`, ok: !why && c.end <= END_THEN.tol,
				detail: why || `${c.end} px apart, scroll position and height: ${c.ends}` }])
		];
	});
}
function watchRows() {
	const view = () => document.querySelector('#pm-settings-root #settings-document');
	const read = () => {
		const sc = view(), box = sc.getBoundingClientRect(), rows = {};
		for (const node of sc.querySelectorAll('.setting-list > .setting-row[id], .settings-section[data-section-id], .workspace-block[id]')) {
			const own = node.getBoundingClientRect();
			if (!own.height || own.bottom <= box.top || own.top >= box.bottom || node.closest('details:not([open])')) continue;
			let slide = 0;
			for (let n = node; n && n !== sc; n = n.parentElement) { const { transform } = getComputedStyle(n); if (transform !== 'none') slide += new DOMMatrixReadOnly(transform).m42; }
			rows[node.id || node.dataset.sectionId] = Math.round((own.top - slide - box.top) * 10) / 10;
		}
		return rows;
	};
	const atEnd = () => { const sc = view(), screen = (sc.scrollHeight - sc.clientHeight - sc.scrollTop) * (Number(getComputedStyle(document.body).zoom) || 1); return Math.round(screen * 100) / 100 < 1; };
	const seen = window.__pscRows = { frames: [], inputs: [], on: true, read };
	const note = () => { if (seen.on) seen.inputs.push({ at: performance.now(), heard: window.__pscPasses || 0, waiting: view().querySelectorAll('[data-o55-fill], [data-o55-fill-head], [data-workspace-mounted="false"]').length }); };
	window.addEventListener('keydown', note, true);
	window.addEventListener('wheel', note, { capture: true, passive: true });
	window.addEventListener('click', (e) => { if (e.target.closest?.('.domain-link')) seen.pressed = performance.now(); }, true);
	const beforePaint = document.createElement('div');
	beforePaint.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;visibility:hidden;pointer-events:none';
	document.body.append(beforePaint);
	let nudges = 0;
	new ResizeObserver(() => {
		if (!seen.on) return;
		seen.frames.push([performance.now(), read(), atEnd()]);
		requestAnimationFrame(() => { beforePaint.style.width = `${(nudges++ % 2) ? 1 : 2}px`; });
	}).observe(beforePaint);
	seen.frames.push([performance.now(), read(), atEnd()]);
}
const endOfView = () => { const s = document.querySelector('#pm-settings-root #settings-document'); return [s.scrollTop, s.scrollHeight]; };
async function endAgain(t, f, input, spot) {
	const landed = await f.evaluate(endOfView);
	await f.evaluate(wheelDistanceMap); await restAtTop(t, f);
	await endThen(t, f, input, null, spot); await atRest(t, f);
	const again = await f.evaluate(endOfView);
	return { end: Math.round(Math.max(...landed.map((v, n) => Math.abs(v - again[n])))), ends: `${landed.join(' / ')} landed, ${again.join(' / ')} with every page mounted` };
}
async function endThen(t, f, input, pressed, spot) {
	const [end, pageUp] = [KEY_JUMP.inputs[0], END_THEN.inputs[0]];
	await t.page.mouse.click(spot.x, spot.y);
	if (pressed !== null) await atMs(t, pressed, END_THEN.after);
	const first = Date.now();
	await t.page.keyboard.press(end);
	if (input === END_THEN.inputs[2]) return;
	if (pressed === null) await atRest(t, f); else await atMs(t, first, END_THEN.apart);
	if (input === pageUp) await t.page.keyboard.press('PageUp'); else await t.page.mouse.wheel(0, -Math.round(spot.view * END_THEN.views));
}
function endGeometry() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), view = sc.getBoundingClientRect();
	const last = [...sc.querySelectorAll('[data-workspace-block]')].at(-1), space = sc.querySelector('.settings-end-space');
	const round = (value) => Math.round(value * 1000) / 1000;
	return { top: round(sc.scrollTop), height: sc.scrollHeight, client: sc.clientHeight, painted: round(view.height), zoom: Number(getComputedStyle(document.body).zoom) || 1,
		gap: last ? round(view.bottom - last.getBoundingClientRect().bottom) : null, space: space ? round(space.getBoundingClientRect().height) : null };
}
export async function endThenCase(t, surface, look, ch, input, open) {
	const ref = await open(false, true);
	await ref.evaluate(wheelDistanceMap); await restAtTop(t, ref);
	const spot = { ...(await titleSpot(ref)), view: (await ref.locator('#settings-document').boundingBox()).height };
	await ref.evaluate(watchRows);
	await endThen(t, ref, input, null, spot); await atRest(t, ref);
	const want = await ref.evaluate(() => { const s = window.__pscRows; s.on = false; return { rows: s.read(), frames: s.frames }; });
	const f = await open(false, false);
	await f.evaluate(watchRows);
	if (t.args.endTrace) await f.evaluate(endTraceRecorder);
	await chapterLink(f, ch).click();
	const pressed = Date.now();
	await endThen(t, f, input, pressed, spot);
	const known = await passAfter(f, 0) && await everyListDrawn(f);
	await t.page.waitForTimeout(END_THEN.tail);
	await atRest(t, f);
	const got = await f.evaluate(() => { const s = window.__pscRows; s.on = false; return { rows: s.read(), frames: s.frames, inputs: s.inputs, pressed: s.pressed }; });
	const first = got.inputs[0], second = input === END_THEN.inputs[2] ? first : got.inputs[1], still = second ? landedThenStill(got.frames, second.at, input === END_THEN.inputs[2]) : { shown: false, landed: false, after: null, moved: null };
	if (t.args.endTrace) for (const line of await f.evaluate(endTraceReport)) t.log(`end trace ${look} ${surface} ${input}: ${line}`);
	await logTrace(t, f, `${look} ${surface} keys ${ch} just pressed, ${input}`);
	const rest = input === END_THEN.inputs[2] ? await f.evaluate(endGeometry) : null;
	const more = rest ? await t.page.keyboard.press('End').then(() => atRest(t, f)).then(() => f.evaluate(endGeometry)) : null;
	const stayed = rest ? { ...await endAgain(t, f, input, spot), rest, more, again: await f.evaluate(endGeometry) } : {};
	return { ...stayed, ch, input, sent: !!second, waiting: first?.waiting ?? 0, heard: first?.heard ?? 0, known, moves: want.frames.length > 0 && (rowsApart(want.frames[0][1], want.rows) ?? Infinity) > END_THEN.tol, off: rowsApart(got.rows, want.rows), ...still, pressToEnd: first && got.pressed ? Math.round(first.at - got.pressed) : null, apart: second ? Math.round(second.at - first.at) : null };
}
const everyListDrawn = (f) => f.waitForFunction(() => !document.querySelector('#pm-settings-root #settings-document [data-o55-fill]:not(details:not([open]) *), #pm-settings-root #settings-document [data-o55-fill-head]:not(details:not([open]) *)'), null, { timeout: HEIGHTS_PASS.wait }).then(() => true, () => false);
export const SCALED = { scales: [100, 125, 150], heights: [40, 40.65, 41.3, 41.95, 41.3, 40.65, 40, 160, 40], views: 2, tol: 1, drawn: 0.1 };
export function scaledRowVerdict(list, label) {
	return list.map((c) => {
		const why = c.zoom !== c.scale / 100 ? `the page is at zoom ${c.zoom}, not ${c.scale}%, so this load proves nothing` : !c.complete ? 'the chapter was not wholly drawn in time' : c.at == null ? 'no row stood wholly in view'
			: c.seen.some((step) => Math.abs(step.drawn - step.height * c.zoom) > SCALED.drawn) ? `the content above did not take the height set (${c.seen.map((step) => `${step.drawn} for ${step.height}`).join(', ')}), so this load proves nothing`
				: c.seen.some((step) => step.top == null) ? 'the row was taken out of the page' : '';
		const moved = why ? null : c.seen.map((step) => Math.round((step.top - c.at) * 10) / 10);
		return { name: `${label}: FO-265 interface scale ${c.scale}%: a row in view stays where it is while content above it grows and shrinks`,
			ok: !why && moved.every((px) => Math.abs(px) <= SCALED.tol),
			detail: why || `the row read ${moved.join(', ')} screen px from where it stood, after content put above it was set to ${c.seen.map((step) => step.height).join(', ')} px` };
	});
}
async function openScaledLoad(t, surface, look, scale) {
	await t.app.resetLayout().catch(() => {});
	const f = await openTracedLoad(t, surface, look);
	await setLookBySetting(t, f, look);
	await openChapter(f, 'general');
	const field = f.locator('#pm-settings-root input[data-setting="general.visual.ui-scale"]').first();
	await field.click();
	await field.selectText();
	await t.page.keyboard.type(String(scale));
	await t.page.keyboard.press('Enter');
	await f.waitForFunction(([value, zoom]) => String(window.PM51.value('general.visual.ui-scale')) === value && Number(getComputedStyle(document.body).zoom) === zoom, [`${scale}%`, scale / 100], { timeout: 10000 }).catch(() => {});
	await guardPaintedLook(t, f, look, `${look} ${surface} interface scale ${scale}%`);
	return f;
}
function rowInView() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), view = sc.getBoundingClientRect();
	const onScreen = (node, box, y) => node.contains(document.elementFromPoint(box.left + 24, y));
	const row = [...sc.querySelectorAll('.setting-row')].find((node) => { const box = node.getBoundingClientRect(); return box.height && box.top >= view.top && box.bottom <= view.bottom && onScreen(node, box, box.top + 2) && onScreen(node, box, box.bottom - 2); });
	if (!row) return null;
	row.dataset.pscHeld = '';
	return row.getBoundingClientRect().top;
}
async function changeAboveRow(height) {
	const row = document.querySelector('#pm-settings-root [data-psc-held]');
	if (!row) return { height, drawn: 0, top: null };
	let above = document.querySelector('#pm-settings-root [data-psc-above]');
	if (!above) {
		above = document.createElement('div');
		above.dataset.pscAbove = '';
		above.style.cssText = 'display:block;flex:none;grid-column:1 / -1';
		row.before(above);
	}
	above.style.height = `${height}px`;
	await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
	return { height, drawn: above.getBoundingClientRect().height, top: row.isConnected ? row.getBoundingClientRect().top : null };
}
const scaledLooks = (args) => lookFilter(args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
export async function scaledRowRoute(t, surface, scale) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	for (const look of scaledLooks(t.args)) {
		const f = await openScaledLoad(t, surface, look, scale);
		await openChapter(f, 'code');
		const complete = await everyListDrawn(f);
		await atRest(t, f);
		const box = await overDocument(t, f);
		await t.page.mouse.wheel(0, Math.round(box.height * SCALED.views));
		await atRest(t, f);
		const zoom = await f.evaluate(() => Number(getComputedStyle(document.body).zoom));
		const at = await f.evaluate(rowInView), seen = [];
		if (at != null) for (const height of SCALED.heights) {
			seen.push(await f.evaluate(changeAboveRow, height));
			await atRest(t, f);
			seen.push(await f.evaluate(changeAboveRow, height));
		}
		const list = [{ scale, zoom, complete, at, seen }];
		t.log(`${look} ${surface} interface scale ${scale}% row in view: ${JSON.stringify(list)}`);
		await logTrace(t, f, `${look} ${surface} interface scale ${scale}% row in view`);
		for (const row of scaledRowVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}
export async function scaledEndRoute(t, surface, scale) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	for (const look of scaledLooks(t.args)) {
		const open = async (bar, ready) => {
			const f = await openScaledLoad(t, surface, look, scale);
			if (ready) await openChapter(f, 'code');
			return f;
		};
		const pair = await endThenCase(t, surface, look, 'code', END_THEN.inputs[2], open);
		t.log(`${look} ${surface} interface scale ${scale}% End: ${JSON.stringify(pair)}`);
		for (const row of endThenVerdict([pair], `${look} ${surface} interface scale ${scale}%`)) await t.check(row.name, row.ok, row.detail);
	}
}
async function pressWhereItStands(t, f, target, name, at) {
	const pressed = await pointerPress(f, target, { at, scroll: false });
	if (!pressed.ok) await t.check(name, false, JSON.stringify(pressed));
}
export const LATE_HEIGHTS = { view: [860, 900], tol: 1, least: 100, wheel: 220, drag: 20, rowFrom: 0.05, cap: 30000, shownBar: '#pm-settings-root #settings-document { scrollbar-width: auto !important; scrollbar-gutter: stable !important } #pm-settings-root #settings-document::-webkit-scrollbar { display: block !important; width: 15px !important }', home: { domain: 'general', page: 'notifications' }, moments: { wheel: ['moving', 'stopped', 'settled'], 'page up': ['moving', 'stopped', 'settled'], 'scroll bar': ['stopped', 'settled'], script: ['stopped', 'settled'] }, turns: { domain: 'code', page: 'testing', kinds: ['wheel', 'page up'], groups: 3, lower: { 'page up': 1 } }, end: { domain: 'ai', rooms: [120, 500], real: 40, standIn: { 120: 500 }, wheel: 100, moves: { 'standing still': 'still', 'wheel down': 'stopped', 'page down': 'stopped' } } };
const lateApart = (a, b, key) => Math.round(Math.abs(a[key] - b[key]) * 10) / 10;
export function scrollStep(frames) {
	const pairs = frames.slice(1).map((b, i) => [frames[i], b]).filter(([a, b]) => a.px != null && b.px != null);
	const step = Math.max(0, ...pairs.map(([a, b]) => Math.abs(b.px - a.px)));
	const gaps = pairs.map(([a, b]) => b.t - a.t).sort((x, y) => x - y);
	return step ? { step, every: gaps[Math.floor(gaps.length / 2)] || 16 } : null;
}
function lateMovingReading(c) {
	const run = c.frames.slice(Math.max(0, c.releasedAt - 1)).filter((frame) => frame.px != null);
	const steps = run.slice(1).map((b, i) => ({ by: b.px - run[i].px, allowed: c.bound.step * Math.max(1, Math.round((b.t - run[i].t) / c.bound.every)) + LATE_HEIGHTS.tol }));
	const rest = run.findIndex((frame) => frame.ended);
	const against = Math.max(0, ...steps.map((s) => -s.by)), jump = Math.max(0, ...steps.map((s) => s.by - s.allowed));
	const late = rest < 0 ? 0 : Math.max(0, ...run.slice(rest).map((frame) => Math.abs(frame.px - run[rest].px)));
	return { ok: against <= LATE_HEIGHTS.tol && jump === 0 && late <= LATE_HEIGHTS.tol,
		detail: `against the key ${against} px, past the scroll's own step of ${c.bound.step} px by ${jump} px, ${late} px after the view came to rest; the row travelled ${run.at(-1).px - c.before.px} painted px while ${c.shrink} px went from above it (held as ${c.mode})` };
}
function lateUnmeasured(c) {
	const nearEnd = c.room != null, moving = c.moment === 'moving', turning = c.moment === 'in turn';
	if (c.gap) return c.gap;
	if (c.kind !== 'standing still' && !c.moved) return `the ${c.kind} did not move the view`;
	if (!c.released) return 'the heights were never released';
	if (!c.before) return 'nothing stood in view to follow';
	if (nearEnd && c.lastDrawn) return 'the last page was already drawn when its height arrived';
	if (nearEnd && !(c.lastShrink > c.room)) return `the last page lost ${c.lastShrink} px only with ${c.room} px below the view`;
	if (turning && !(c.groups?.length >= LATE_HEIGHTS.turns.groups && c.groups.every((by) => by !== 0) && c.groups.reduce((sum, by) => sum + Math.abs(by), 0) >= LATE_HEIGHTS.least)) return `three pages above did not each take a new height (they changed by ${(c.groups || []).join(', ')} px)`;
	if (!nearEnd && !turning && !(Math.abs(c.shrink) >= LATE_HEIGHTS.least)) return `the pages above changed by ${c.shrink} px only`;
	if (moving && !c.bound) return 'the run without the release showed no movement to compare with';
	return '';
}
export function lateHeightsVerdict(list, label) {
	return list.map((c) => {
		const nearEnd = c.room != null, moving = c.moment === 'moving';
		const when = { moving: 'while the view is still moving', stopped: 'just after the view stops', settled: 'once the view has settled', still: 'with the view at rest', 'in turn': 'one page after another once the view stops' }[c.moment];
		const name = nearEnd ? `${label}: FO-265 a reader ${c.room} px from a chapter's end keeps the row when the last page takes a height shorter than its stand-in, ${c.kind}` : `${label}: FO-265 pages above take their height ${when} after a ${c.kind}: the reader's row stays`;
		const why = lateUnmeasured(c);
		if (why) return { name, reading: c.kind === 'scroll bar', ok: false, detail: `not measured: ${why}` };
		if (c.after.some((at) => at == null)) return { name, ok: false, detail: 'the row was taken out of the page' };
		const followed = c.followed && !c.atEnd ? `; followed ${c.followed}` : '';
		if (moving) { const read = lateMovingReading(c); return { name, ok: read.ok, detail: read.detail + followed }; }
		const inCall = nearEnd && c.sameCall?.px != null ? lateApart(c.sameCall, c.before, 'px') : 0;
		if (inCall > LATE_HEIGHTS.tol) return { name, ok: false, detail: `inside the heights call, before any repaint, ${c.atEnd ? 'the reader' : 'the row'} stood ${inCall} px from where it was, while the last page lost ${c.lastShrink} px (held as ${c.mode}); painted afterwards it was ${c.after.length ? lateApart(c.after.at(-1), c.before, 'px') : 'not seen'}${c.after.length ? ' px off' : ''}${followed}` };
		const further = (at, far) => lateApart(at, c.before, 'px') - lateApart(far, c.before, 'px') || lateApart(at, c.before, 'y') - lateApart(far, c.before, 'y');
		const worst = c.after.reduce((far, at) => (further(at, far) > 0 ? at : far), c.after[0]);
		return { name, reading: c.kind === 'scroll bar', ok: !!worst && lateApart(worst, c.before, 'px') <= LATE_HEIGHTS.tol,
			detail: worst && c.atEnd ? `no row stood in view; the reader was ${c.before.px} px from the chapter's end and was left ${worst.px} px from it, while the last page lost ${c.lastShrink} px (held as ${c.mode})` : worst ? `the row was painted ${lateApart(worst, c.before, 'px')} px at most from where it stood before the height arrived (layout ${worst.y} against ${c.before.y}), while ${nearEnd ? `the last page lost ${c.lastShrink} px` : `${c.shrink} px went from above it`} (held as ${c.mode})${followed}` : 'no frame was seen after the release' };
	});
}
function holdHeights() {
	const heights = window.PM51.heights, place = heights.place, step = heights.step, held = window.__pscHeld = { pages: new Map(), measure: false, place: false };
	heights.step = () => { if (!held.measure) { heights.job = null; return; } step(); };
	heights.place = (learned, crossing) => {
		if (!held.place) return place(learned, crossing);
		for (const [workspace, page] of learned) { held.pages.set(workspace.id, [workspace, page]); heights.standing.set(workspace.id, page); }
		return 0;
	};
	window.__pscSeen = (page, from) => {
		const sc = document.querySelector('#pm-settings-root #settings-document'), view = sc.getBoundingClientRect();
		const stuck = (node) => { for (let n = node; n && n !== sc; n = n.parentElement) if (/sticky|fixed/.test(getComputedStyle(n).position)) return true; return false; };
		const first = (selector, top, bottom) => [...sc.querySelectorAll(selector)].find((node) => { const r = node.getBoundingClientRect(); return r.width > 0 && r.height >= 8 && r.height < 200 && r.top > view.top + view.height * top && r.bottom < view.top + view.height * bottom && !node.closest('.settings-end-space') && !stuck(node); });
		const rows = page ? `[data-continuous-workspace-body="${page}"] [id]` : '[data-continuous-workspace-body][data-workspace-mounted="true"] [id]';
		return { row: first(rows, from, 0.65) || null, other: first('h1, h2, h3, h4, .workspace-separator, button, input, select, a, label, p, li', 0, 0.5) || null };
	};
}
const measureHeld = () => { const heights = window.PM51.heights; window.__pscHeld.place = true; window.__pscHeld.measure = true; heights.go(); };
function armLateHeights([moment, short, LATE_QUIET, page, from]) {
	const sc = document.querySelector('#pm-settings-root #settings-document'), held = window.__pscHeld, place = window.PM51.heights;
	const named = (node) => node ? `${node.tagName.toLowerCase()}${node.id ? `#${node.id}` : `.${node.classList[0] || ''}`} "${(node.textContent || node.value || '').trim().replace(/\s+/g, ' ').slice(0, 40)}"` : null;
	const seenNow = (scope) => { const seen = window.__pscSeen(scope, from); return seen.row || seen.other; };
	let node = seenNow(page);
	const room = () => sc.scrollHeight - sc.clientHeight - sc.scrollTop;
	const top = () => { if (R.atEnd) return { y: Math.round(room() * 10) / 10, px: Math.round(room()) }; if (!node || !node.isConnected) return null; const row = node; const y = row.getBoundingClientRect().top, from = sc.getBoundingClientRect().top; return { y: Math.round((y - from) * 10) / 10, px: Math.round(y) - Math.round(from) }; };
	const R = window.__pscLate = { start: sc.scrollTop, released: false, applied: false, inputDone: false, complete: false, shrink: 0, mode: '', before: null, after: [], moved: false, turns: 0, groups: [], frames: [], releasedAt: null, sameCall: null, observed: null };
	const where = () => ({ scroll: Math.round(sc.scrollTop * 10) / 10, y: top()?.y ?? null, px: top()?.px ?? null });
	const last = () => [...sc.querySelectorAll('[data-workspace-block]')].at(-1);
	const release = () => {
		if (R.released || moment === 'never') return;
		R.released = true;
		R.mode = `${window.PM51.place.mode}${window.PM51.place.anchor ? ' with an anchor' : ' with no anchor'}`;
		if (moment !== 'moving') {
			const seen = window.__pscSeen(null, from), own = page ? window.__pscSeen(page, from).row : null;
			R.atEnd = !!short && !seen.row && room() <= 2;
			node = R.atEnd ? null : own || seen.row || seen.other;
		}
		R.followed = named(node);
		R.atRelease = { end: sc.querySelector('.settings-end-space')?.offsetHeight ?? null, scroll: Math.round(sc.scrollTop), height: sc.scrollHeight, going: !!window.PM51.heights.going };
		R.before = node || R.atEnd ? top() : null;
		const end = last().querySelector('[data-continuous-workspace-body]');
		R.lastDrawn = !['false', 'held'].includes(end?.dataset.workspaceMounted);
		if (end?.dataset.workspaceMounted === 'held') end.dataset.workspaceMounted = 'false';
		const measured = short && held.pages.get(end?.dataset.continuousWorkspaceBody);
		if (measured) held.pages.set(end.dataset.continuousWorkspaceBody, [measured[0], { ...measured[1], height: short.real, last: short.real }]);
		const tall = last().offsetHeight, height = sc.scrollHeight, row = node;
		let turns = [[...held.pages.values()]];
		if (moment === 'in turn') {
			const chosen = (held.above || []).filter((id) => held.pages.has(id));
			const groups = chosen.map((id) => [held.pages.get(id)]);
			R.turns = groups.length;
			turns = [...groups, turns[0].filter(([workspace]) => !chosen.includes(workspace.id))];
		}
		const apply = (i) => {
			held.place = false;
			for (const [workspace] of turns[i]) { const body = sc.querySelector(`[data-continuous-workspace-body="${workspace.id}"]`); if (body?.dataset.workspaceMounted === 'held') body.dataset.workspaceMounted = 'false'; }
			const blocks = turns[i].map(([workspace]) => sc.querySelector(`[data-workspace-block="${workspace.id}"]`));
			const tallness = () => blocks.reduce((sum, block) => sum + (block ? block.offsetHeight : 0), 0), were = tallness();
			place.place(turns[i]);
			if (moment === 'in turn' && i < R.turns) R.groups.push(were - tallness());
			R.applied = i + 1 === turns.length;
			R.shrink = height - sc.scrollHeight;
			R.lastShrink = tall - last().offsetHeight;
			if (i + 1 < turns.length) requestAnimationFrame(() => requestAnimationFrame(() => apply(i + 1)));
		};
		R.releasedAt = R.frames.length;
		apply(0);
		R.sameCall = where();
		new ResizeObserver((_, observer) => { observer.disconnect(); R.observed = where(); }).observe(sc.firstElementChild || sc);
	};
	if (moment === 'moving') sc.addEventListener('scroll', () => requestAnimationFrame(release), { once: true });
	let ended = false, early = false, stoppedAt = null, rested = 0, frames = 0, since = 0, seen = sc.scrollTop;
	sc.addEventListener('scrollend', () => { if (R.inputDone) ended = true; else early = true; });
	const tick = () => {
		if (R.complete) return;
		const space = short && !R.released ? sc.querySelector('.settings-end-space') : null;
		if (space && sc.scrollTop <= sc.scrollHeight - space.offsetHeight - sc.clientHeight) space.style.height = '0px';
		if (sc.scrollTop !== R.start) R.moved = true;
		if (R.released) R.after.push(top());
		if (R.frames.length < 1200) R.frames.push({ ...where(), t: Math.round(performance.now()), ended: stoppedAt !== null });
		rested = sc.scrollTop === seen ? rested + 1 : 0;
		seen = sc.scrollTop;
		if (stoppedAt === null && R.inputDone && (((ended || early) && rested >= LATE_QUIET.afterEnd) || rested >= LATE_QUIET.without)) stoppedAt = frames;
		frames++;
		const stopped = R.inputDone && (((ended || early) && rested >= LATE_QUIET.afterEnd) || rested >= LATE_QUIET.without);
		if ((stopped && (moment === 'stopped' || moment === 'in turn')) || (stopped && moment === 'settled' && rested >= 90) || (moment === 'still' && R.inputDone && frames >= 30)) release();
		since = R.applied ? since + 1 : 0;
		R.complete = R.inputDone && rested >= 90 && (since >= 90 || moment === 'never' || !R.released && rested >= 200);
		requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
}
async function pointOverPage(t, sc) {
	const box = await sc.boundingBox();
	const [x, y] = await sc.evaluate((node) => {
		const view = node.getBoundingClientRect(), spots = [[0.65, 0.55], [0.65, 0.3], [0.65, 0.8], [0.92, 0.55], [0.08, 0.55]];
		return spots.find(([across, down]) => { const hit = document.elementFromPoint(view.left + view.width * across, view.top + view.height * down); return hit && node.contains(hit) && !hit.closest('.roster-list'); }) || spots[0];
	});
	await t.page.mouse.move(box.x + box.width * x, box.y + box.height * y);
}
async function moveView(t, f, kind) {
	const sc = f.locator('#pm-settings-root #settings-document');
	if (kind === 'standing still') return;
	await pointOverPage(t, sc);
	if (kind === 'wheel' || kind === 'wheel down') await t.page.mouse.wheel(0, kind === 'wheel' ? -LATE_HEIGHTS.wheel : LATE_HEIGHTS.end.wheel);
	else if (kind === 'page up' || kind === 'page down') {
		await sc.evaluate((node) => { node.tabIndex = -1; node.focus({ preventScroll: true }); });
		await t.page.keyboard.press(kind === 'page up' ? 'PageUp' : 'PageDown');
	} else if (kind === 'scroll bar') {
		const bar = await sc.evaluate((node) => ({ x: node.getBoundingClientRect().right - (node.offsetWidth - node.clientWidth) / 2, wide: node.offsetWidth - node.clientWidth, y: node.getBoundingClientRect().top + (node.scrollTop + node.clientHeight / 2) / node.scrollHeight * node.clientHeight }));
		await t.page.mouse.move(bar.x, bar.y); await t.page.mouse.down(); await t.page.mouse.move(bar.x, bar.y - LATE_HEIGHTS.drag, { steps: 4 }); await t.page.mouse.up();
		return bar;
	} else await f.evaluate((from) => { const seen = window.__pscSeen(null, from); (seen.row || seen.other)?.scrollIntoView({ block: 'center', behavior: 'instant' }); }, LATE_HEIGHTS.rowFrom);
}
async function lateHeightsOpen(t, surface, look, kind) {
	await t.app.resetLayout().catch(() => {});
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.look(look, { save: true });
	await f.evaluate(holdHeights);
	if (kind === 'scroll bar') await f.addStyleTag({ content: LATE_HEIGHTS.shownBar });
	await f.locator('#tab-settings').click();
	await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
	await t.settle();
	return f;
}
async function lateHeightsMeasure(t, f) {
	const count = await passes(f);
	await f.evaluate(measureHeld);
	return passAfter(f, count);
}
async function lateHeightsWatch(t, f, kind, moment, page, from, short) {
	await f.evaluate(armLateHeights, [moment, short, FIRST_MOVE.quiet, page, from]);
	const bar = await moveView(t, f, kind);
	await f.evaluate(() => { window.__pscLate.inputDone = true; });
	await f.waitForFunction(() => window.__pscLate.complete, null, { timeout: LATE_HEIGHTS.cap }).catch(() => {});
	const seen = await f.evaluate(() => { const R = window.__pscLate; R.complete = true; return R; });
	return { kind, moment, bar, ...seen };
}
function holdPagesAbove([page, count]) {
	const bodies = [...document.querySelectorAll('#pm-settings-root #settings-document [data-continuous-workspace-body]')];
	const at = bodies.findIndex((body) => body.dataset.continuousWorkspaceBody === page);
	const free = bodies.slice(0, Math.max(0, at)).filter((body) => body.dataset.workspaceMounted === 'false').slice(-count);
	window.__pscHeld.above = free.map((body) => { body.dataset.workspaceMounted = 'held'; return body.dataset.continuousWorkspaceBody; });
}
async function lateHeightsLoad(t, surface, look, kind, moment, where = LATE_HEIGHTS.home) {
	const f = await lateHeightsOpen(t, surface, look, kind);
	if (where.groups) {
		await f.evaluate((domain) => window.PM51.go(domain), where.domain);
		await f.waitForSelector(`[data-continuous-workspace-body="${where.page}"]`, { state: 'attached', timeout: 15000 });
		await f.evaluate(holdPagesAbove, [where.page, where.groups]);
		await atRest(t, f);
	}
	await f.evaluate(([domain, page]) => window.PM51.go(domain, page), [where.domain, where.page]);
	await f.waitForSelector(`[data-continuous-workspace-body="${where.page}"][data-workspace-mounted="true"]`, { timeout: 15000 });
	await atRest(t, f);
	if (where.lower?.[kind]) {
		await f.evaluate((views) => { const sc = document.querySelector('#pm-settings-root #settings-document'); sc.scrollTop += views * sc.clientHeight; }, where.lower[kind]);
		await atRest(t, f);
	}
	if (!(await lateHeightsMeasure(t, f))) return { kind, moment, gap: 'no heights pass came' };
	await atRest(t, f);
	return lateHeightsWatch(t, f, kind, moment, where.page, LATE_HEIGHTS.rowFrom);
}
const lateStandNearEnd = ([room, unsized]) => new Promise((resolve) => {
	const sc = document.querySelector('#pm-settings-root #settings-document');
	let still = 0, seen = '', tries = 0;
	const tick = () => {
		if (unsized) sc.querySelector('.settings-end-space').style.height = '0px';
		const want = sc.scrollHeight - sc.clientHeight - room;
		if (Math.abs(sc.scrollTop - want) > 1) sc.scrollTop = want;
		const now = `${sc.scrollHeight} ${sc.scrollTop}`;
		still = now === seen ? still + 1 : 0;
		seen = now;
		if (still >= 20 || ++tries > 400) resolve(still >= 20 && Math.abs(sc.scrollTop - (sc.scrollHeight - sc.clientHeight - room)) <= 1);
		else requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
});
function lateEndState() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), from = sc.getBoundingClientRect().top;
	return { scroll: Math.round(sc.scrollTop), height: sc.scrollHeight, view: sc.clientHeight, pages: [...sc.querySelectorAll('[data-continuous-workspace-body]')].map((body) => [body.dataset.continuousWorkspaceBody, body.dataset.workspaceMounted, Math.round(body.getBoundingClientRect().top - from), Math.round(body.offsetHeight)]) };
}
function holdLastPage(standIn) {
	const end = [...document.querySelectorAll('#pm-settings-root #settings-document [data-continuous-workspace-body]')].at(-1);
	if (end?.dataset.workspaceMounted !== 'false') return;
	end.dataset.workspaceMounted = 'held';
	if (standIn) end.style.minHeight = `${standIn}px`;
}
function forgetLastPageHeight() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), end = [...sc.querySelectorAll('[data-continuous-workspace-body]')].at(-1);
	window.__pscHeld.measure = false;
	window.PM51.heights.standing.delete(end.dataset.continuousWorkspaceBody);
	return window.__pscHeld.pages.has(end.dataset.continuousWorkspaceBody);
}
async function lateEndLoad(t, surface, look, kind, room) {
	const moment = LATE_HEIGHTS.end.moves[kind], f = await lateHeightsOpen(t, surface, look, kind);
	await f.evaluate((domain) => window.PM51.go(domain), LATE_HEIGHTS.end.domain);
	await atRest(t, f);
	await f.evaluate(holdLastPage, LATE_HEIGHTS.end.standIn[room] || 0);
	const near = (unsized) => f.evaluate(lateStandNearEnd, [room, unsized]);
	const gap = !(await near()) ? 'the view never stood still that near the end' : !(await lateHeightsMeasure(t, f)) ? 'no heights pass came' : !(await f.evaluate(forgetLastPageHeight)) ? 'the pass did not measure the last page' : !(await near(true)) ? 'the view never stood still that near the end once the pages were measured' : '';
	const stands = !gap && await f.evaluate(() => !!window.__pscSeen(null, 0).row);
	if (!stands) return { kind, moment, room, gap: gap || 'no row of a drawn page stood in view to follow', state: await f.evaluate(lateEndState) };
	return { ...await lateHeightsWatch(t, f, kind, moment, null, 0, { real: LATE_HEIGHTS.end.real }), room };
}
async function lateHeightsReport(t, list, label, what) {
	t.log(`${label} ${what}: ${JSON.stringify(list.map(({ after, frames, ...c }) => ({ ...c, after: after && [...new Set(after.map((at) => at && at.y))].slice(0, 8) })))}`);
	for (const [i, row] of lateHeightsVerdict(list, label).entries()) {
		if (!row.ok && list[i].frames) t.log(`${row.name}: released before frame ${list[i].releasedAt}; frames ${JSON.stringify(list[i].frames)}`);
		if (row.reading) t.log(`READING, not judged, the page hides its scroll bars: ${row.name}: ${row.ok ? 'the row stayed' : 'the row did not stay'}; ${row.detail}`);
		else await t.check(row.name, row.ok, row.detail);
	}
}
export async function lateHeightsRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await muteSound(t.page);
	await t.viewport(...LATE_HEIGHTS.view);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	for (const look of lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL })) {
		const list = [];
		const compare = async (kind, moments, where) => {
			const still = moments.includes('moving') ? await lateHeightsLoad(t, surface, look, kind, 'never', where) : null;
			const bound = still?.frames ? scrollStep(still.frames) : null;
			for (const moment of moments) list.push({ ...await lateHeightsLoad(t, surface, look, kind, moment, where), bound });
		};
		for (const [kind, moments] of Object.entries(LATE_HEIGHTS.moments)) await compare(kind, moments, LATE_HEIGHTS.home);
		for (const kind of LATE_HEIGHTS.turns.kinds) await compare(kind, ['in turn'], LATE_HEIGHTS.turns);
		await lateHeightsReport(t, list, `${look} ${surface}`, 'late heights');
	}
}
export async function lateEndRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await muteSound(t.page);
	await t.viewport(...LATE_HEIGHTS.view);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	for (const look of lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL })) {
		const list = [];
		for (const room of LATE_HEIGHTS.end.rooms) for (const kind of Object.keys(LATE_HEIGHTS.end.moves)) list.push(await lateEndLoad(t, surface, look, kind, room));
		await lateHeightsReport(t, list, `${look} ${surface}`, 'near the end');
	}
}
export const FIRST_MOVE = { start: { domain: 'general', page: 'notifications' }, inputs: { 'page up': 1, 'page down': -1, space: -1, 'wheel up': 1, 'wheel down': -1, 'burst up': 1, 'burst down': -1, 'long wheel up': 1, 'long wheel down': -1 }, long: 0.75, notch: 120, burst: 6, tol: 1, quiet: { afterEnd: 5, without: 30 }, rows: { 1: [0, 0.3], [-1]: [0.6, 0.9] }, wider: { 1: [0, 0.6], [-1]: [0.35, 0.95] } };
const stillFor = (run, from, frames) => from + frames <= run.length && run.slice(from, from + frames).every((frame) => frame.scroll === run[from].scroll);
export function restFrame(run) {
	const ended = run.findIndex((frame, i) => frame.over && stillFor(run, i, FIRST_MOVE.quiet.afterEnd));
	return ended >= 0 ? ended : run.findIndex((frame, i) => frame.all && stillFor(run, i, FIRST_MOVE.quiet.without));
}
export function firstMoveVerdict(list, label) {
	return list.map((c) => {
		const name = `${label}: FO-265 the first ${c.input} after opening a chapter never moves the row against it, and nothing moves after rest`;
		const run = (c.frames || []).filter((frame) => frame.px != null);
		const rest = restFrame(run), why = c.gap || (!c.moved ? 'the input did not move the view' : rest < 0 ? 'the view was never seen at rest' : '');
		if (why) return { name, ok: false, detail: `not measured: ${why}` };
		const toward = FIRST_MOVE.inputs[c.input];
		const against = Math.max(0, ...run.slice(1).map((b, i) => (run[i].px - b.px) * toward));
		const after = Math.max(0, ...run.slice(rest).map((frame) => Math.abs(frame.px - run[rest].px)));
		const travel = (run.at(-1).px - run[0].px) * toward, short = c.asked == null ? 0 : Math.abs(travel - c.asked);
		return { name, ok: against <= FIRST_MOVE.tol && after <= FIRST_MOVE.tol && short <= FIRST_MOVE.tol,
			detail: `the row went ${against} painted px against the ${c.input} in one frame and ${after} px after the view came to rest; it travelled ${travel} px${c.asked == null ? '' : ` of the ${c.asked} the wheel asked for`}` };
	});
}
function firstMoveRow([page, from, to]) {
	const sc = document.querySelector('#pm-settings-root #settings-document'), view = sc.getBoundingClientRect();
	const heldToTheEdge = (node, sc) => { for (let n = node; n && n !== sc; n = n.parentElement) if (/sticky|fixed/.test(getComputedStyle(n).position)) return true; return false; };
	const rows = [...sc.querySelectorAll(`[data-continuous-workspace-body="${page}"] [id]`)].map((node) => [node, node.getBoundingClientRect()])
		.filter(([node, r]) => r.height > 20 && r.height < 200 && r.top > view.top + view.height * from && r.top < view.top + view.height * to && !heldToTheEdge(node, sc));
	return rows.length ? rows[0][0].id : null;
}
function armFirstMove([id, expected]) {
	const sc = document.querySelector('#pm-settings-root #settings-document');
	const R = window.__pscFirst = { start: sc.scrollTop, sent: false, complete: false, moved: false, heard: 0, frames: [] };
	let over = false, rested = 0, seen = sc.scrollTop;
	const hear = () => { R.heard++; };
	window.addEventListener('wheel', hear, { capture: true, passive: true });
	window.addEventListener('keydown', hear, { capture: true });
	sc.addEventListener('scrollend', () => { if (R.heard >= expected) over = true; });
	const tick = () => {
		if (R.complete) return;
		const row = document.getElementById(id);
		if (sc.scrollTop !== R.start) R.moved = true;
		if (R.frames.length < 1200) R.frames.push({ px: row ? Math.round(row.getBoundingClientRect().top) - Math.round(sc.getBoundingClientRect().top) : null, scroll: Math.round(sc.scrollTop * 10) / 10, over, all: R.heard >= expected });
		rested = sc.scrollTop === seen ? rested + 1 : 0;
		seen = sc.scrollTop;
		R.complete = R.sent && rested >= 90;
		requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
}
const twoFramesStill = () => new Promise((resolve) => {
	const sc = document.querySelector('#pm-settings-root #settings-document');
	let seen = sc.scrollTop, still = 0;
	const tick = () => {
		still = sc.scrollTop === seen ? still + 1 : 0;
		seen = sc.scrollTop;
		if (still >= 2) resolve(); else requestAnimationFrame(tick);
	};
	requestAnimationFrame(tick);
});
async function sendFirstMove(t, f, input) {
	const sc = f.locator('#pm-settings-root #settings-document'), toward = FIRST_MOVE.inputs[input];
	await pointOverPage(t, sc);
	if (input.includes('wheel') || input.startsWith('burst')) {
		const notches = input.startsWith('burst') ? FIRST_MOVE.burst : 1;
		const by = input.startsWith('long') ? Math.round(FIRST_MOVE.long * await sc.evaluate((node) => node.clientHeight)) : FIRST_MOVE.notch;
		for (let notch = 0; notch < notches; notch++) await t.page.mouse.wheel(0, -toward * by);
		return notches * by;
	}
	await sc.evaluate((node) => { node.tabIndex = -1; node.focus({ preventScroll: true }); });
	await t.page.keyboard.press({ 'page up': 'PageUp', 'page down': 'PageDown', space: 'Space' }[input]);
}
async function firstMoveFrom(t, f, input) {
	await f.evaluate(([domain, page]) => window.PM51.go(domain, page), [FIRST_MOVE.start.domain, FIRST_MOVE.start.page]);
	await f.waitForSelector(`[data-continuous-workspace-body="${FIRST_MOVE.start.page}"][data-workspace-mounted="true"]`, { timeout: 15000 });
	await f.waitForFunction(() => document.querySelector('#pm-settings-root #settings-document').scrollTop > 0, null, { timeout: 15000 });
	await f.evaluate(twoFramesStill);
	const toward = FIRST_MOVE.inputs[input];
	const id = await f.evaluate(firstMoveRow, [FIRST_MOVE.start.page, ...FIRST_MOVE.rows[toward]]) || await f.evaluate(firstMoveRow, [FIRST_MOVE.start.page, ...FIRST_MOVE.wider[toward]]);
	if (!id) return { input, gap: 'no row stood in view to follow' };
	await f.evaluate(armFirstMove, [id, input.startsWith('burst') ? FIRST_MOVE.burst : 1]);
	const asked = await sendFirstMove(t, f, input);
	await f.evaluate(() => { window.__pscFirst.sent = true; });
	await f.waitForFunction(() => window.__pscFirst.complete, null, { timeout: LATE_HEIGHTS.cap }).catch(() => {});
	return { input, id, asked, ...await f.evaluate(() => { const R = window.__pscFirst; R.complete = true; return R; }) };
}
async function firstMoveLoad(t, surface, look, input) {
	await t.app.resetLayout().catch(() => {});
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.look(look, { save: true });
	await f.locator('#tab-settings').click();
	await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
	return firstMoveFrom(t, f, input);
}
async function reportFirstMoves(t, list, label) {
	for (const [i, row] of firstMoveVerdict(list, label).entries()) {
		if (!row.ok && list[i].frames) t.log(`${row.name}: following ${list[i].id}; frames ${JSON.stringify(list[i].frames.map((frame) => [frame.px, frame.scroll]))}`);
		await t.check(row.name, row.ok, row.detail);
	}
}
export async function scaledWheelRoute(t, surface, scale) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	for (const look of scaledLooks(t.args)) {
		const list = [];
		for (const input of ['long wheel up', 'long wheel down']) list.push(await firstMoveFrom(t, await openScaledLoad(t, surface, look, scale), input));
		await reportFirstMoves(t, list, `${look} ${surface} interface scale ${scale}%`);
	}
}
export async function firstMoveRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await muteSound(t.page);
	await t.viewport(...LATE_HEIGHTS.view);
	await t.emulate({ reducedMotion: 'no-preference' });
	for (const look of lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL })) {
		const label = `${look} ${surface}`, list = [];
		for (const input of Object.keys(FIRST_MOVE.inputs)) list.push(await firstMoveLoad(t, surface, look, input));
		await reportFirstMoves(t, list, label);
	}
}
export const SLIDING = { heights: [40, 160, 40], least: 3, tol: 1 };
export function slidingRowVerdict(list, label) {
	return list.map((c) => {
		const why = c.pressed == null ? 'no switch stood in view, so this load proves nothing' : c.pressed < SLIDING.least ? `the row was ${c.pressed} px from its resting place at the press, so this load proves nothing`
			: !c.flipped ? 'the press did not switch the setting, so nothing was redrawn' : c.seen.some((step) => step.top == null) ? 'the row was taken out of the page' : '';
		const moved = why ? null : c.seen.map((step) => Math.round((step.top - c.resting) * 10) / 10);
		return { name: `${label}: FO-265 a row pressed while its section slides in ends where it stands at rest`,
			ok: !why && moved.every((px) => Math.abs(px) <= SLIDING.tol),
			detail: why || `${c.pressed} px of slide left at the press; the row then read ${moved.join(', ')} px from its resting place (first with the slide over, then after content put above it was set to ${SLIDING.heights.join(', ')} px)` };
	});
}
function holdSectionBeforeItsSlide() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), view = sc.getBoundingClientRect();
	const slideOf = (node) => { let slide = 0; for (let n = node; n && n !== sc; n = n.parentElement) { const { transform } = getComputedStyle(n); if (transform !== 'none') slide += new DOMMatrixReadOnly(transform).m42; } return Math.round(slide * 10) / 10; };
	for (const button of sc.querySelectorAll('.setting-row[id] button.toggle[role="switch"]')) {
		const row = button.closest('.setting-row'), box = row.getBoundingClientRect(), section = row.closest('.section-block');
		if (!section || !box.height || box.top < view.top + 40 || box.bottom > Math.min(view.bottom, innerHeight) - 40) continue;
		const resting = box.top - slideOf(row);
		section.classList.remove('is-revealed', 'pm51-instant');
		section.classList.add('will-reveal');
		const caught = window.__pscSliding = { id: row.id, resting, checked: button.getAttribute('aria-checked'), pressed: null };
		window.addEventListener('pointerdown', () => { caught.pressed = slideOf(row); }, { capture: true, once: true });
		return caught;
	}
	return null;
}
async function slideOver() {
	const { id, checked } = window.__pscSliding, row = document.getElementById(id);
	if (!row) return false;
	row.dataset.pscHeld = '';
	const section = row.closest('.section-block'), sliding = [];
	section.classList.add('is-revealed');
	section.classList.remove('will-reveal');
	for (let n = row; n && n.id !== 'settings-document'; n = n.parentElement) sliding.push(...n.getAnimations());
	await Promise.all(sliding.map((animation) => animation.finished.catch(() => {})));
	return row.querySelector('button.toggle')?.getAttribute('aria-checked') !== checked;
}
export async function slidingRowRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	for (const look of scaledLooks(t.args)) {
		const f = await openScaledLoad(t, surface, look, 100);
		await openChapter(f, 'code');
		await everyListDrawn(f);
		await atRest(t, f);
		const box = await overDocument(t, f);
		await t.page.mouse.wheel(0, Math.round(box.height));
		await atRest(t, f);
		const caught = await f.evaluate(holdSectionBeforeItsSlide);
		if (caught) await f.locator(`[id="${caught.id}"] button.toggle`).click();
		let flipped = false;
		const seen = [];
		let pressed = null;
		if (caught) {
			flipped = await f.evaluate(slideOver);
			await everyListDrawn(f);
			await atRest(t, f);
			pressed = await f.evaluate(() => window.__pscSliding.pressed);
			seen.push({ top: await f.evaluate(() => document.querySelector('#pm-settings-root [data-psc-held]')?.getBoundingClientRect().top ?? null) });
			for (const height of SLIDING.heights) {
				await f.evaluate(changeAboveRow, height);
				await atRest(t, f);
				seen.push(await f.evaluate(changeAboveRow, height));
			}
		}
		const list = [{ row: caught?.id, resting: caught?.resting, pressed, flipped, seen }];
		t.log(`${look} ${surface} row pressed while sliding: ${JSON.stringify(list)}`);
		await logTrace(t, f, `${look} ${surface} row pressed while sliding`);
		for (const row of slidingRowVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}
export async function keyJumpRoute(t, surface, ch) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const [end, pageDown, track, search, thrice] = KEY_JUMP.inputs;
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const every = [...KEY_JUMP.inputs, ...END_THEN.inputs], asked = t.args.inputs ? String(t.args.inputs).split(',') : every, unknown = asked.filter((input) => !every.includes(input));
	if (unknown.length) throw new Error(`--set inputs names no input: ${unknown.join(', ')}`);
	for (const look of looks) {
		const list = [];
		let guarded = false;
		{
			const other = ch === 'code' ? 'general' : 'code';
			const open = async (bar, ready) => {
				const f = await openTracedLoad(t, surface, look);
				if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
				if (bar) await f.evaluate(drawScrollBar, KEY_JUMP.bar);
				await openChapter(f, other);
				if (ready) await openChapter(f, ch);
				return f;
			};
			for (const [bar, inputs] of [[false, [end, pageDown, search, thrice]], [true, [track]]].map(([drawnBar, group]) => [drawnBar, group.filter((input) => asked.includes(input))]).filter(([, group]) => group.length)) {
				const ref = await open(bar, true), map = await ref.evaluate(wheelDistanceMap), want = {};
				await restAtTop(t, ref);
				const target = inputs.includes(search) ? await searchTarget(t, ref, map) : null;
				if (inputs.includes(search) && !target) { await t.check(`${look} ${surface}: a setting far down ${ch} can be searched for`, false, 'no search result for any of its lower rows'); return; }
				const drawn = bar ? await ref.evaluate(() => { const s = document.querySelector('#pm-settings-root #settings-document'); return s.offsetWidth - s.clientWidth; }) : 0;
				await restAtTop(t, ref);
				const spot = inputs.includes(thrice) ? await titleSpot(ref) : null;
				for (const input of inputs) { await restAtTop(t, ref); await keyJumpInput(t, ref, input, target); want[input] = (await keyJumpRead(ref, map, input, target)).at; }
				await logTrace(t, ref, `${look} ${surface} keys ${ch} finished`);
				const finished = await ref.evaluate(sectionHeights);
				const done = await open(bar, true);
				await done.evaluate(wheelDistanceMap);
				for (const input of inputs) {
					await restAtTop(t, done); await keyJumpInput(t, done, input, target);
					const r = await keyJumpRead(done, map, input, target);
					list.push({ ch, input, late: true, bar: drawn, seen: r.seen, got: r.at, want: want[input] });
				}
				await logTrace(t, done, `${look} ${surface} keys ${ch} complete`);
				for (const input of inputs) {
					const f = await open(bar, false);
					await chapterLink(f, ch).click();
					const pressed = Date.now();
					let before = null;
					await keyJumpInput(t, f, input, target, input === thrice ? undefined : async () => { before = await f.evaluate(sectionHeights); }, pressed, input === thrice ? spot : null);
					const r = await keyJumpRead(f, map, input, target);
					if (before) {
						const landed = await f.evaluate(sectionHeights);
						await f.evaluate(wheelDistanceMap); await restAtTop(t, f); await atRest(t, f);
						t.log(`${look} ${surface} keys ${ch} heights, ${input}: ${JSON.stringify({ before, landed, drawn: await f.evaluate(sectionHeights), finished })}`);
					}
					list.push({ ch, input, late: false, bar: drawn, seen: r.seen, got: r.at, want: want[input] });
					await logTrace(t, f, `${look} ${surface} keys ${ch} just pressed, ${input}`);
				}
			}
		}
		t.log(`${look} ${surface} keys and jumps: ${JSON.stringify(list.map((c) => [c.ch, c.input, c.late ? 'complete' : 'fresh', c.want, c.got, c.seen?.waiting, c.seen?.what]))}`);
		for (const row of keyJumpVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
		const pairs = [];
		for (const input of END_THEN.inputs.filter((name) => asked.includes(name))) {
			const open = async (bar, ready) => {
				const f = await openTracedLoad(t, surface, look);
				if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
				await openChapter(f, ch === 'code' ? 'general' : 'code');
				if (ready) await openChapter(f, ch);
				return f;
			};
			pairs.push(await endThenCase(t, surface, look, ch, input, open));
		}
		t.log(`${look} ${surface} End then: ${JSON.stringify(pairs)}`);
		for (const row of endThenVerdict(pairs, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const END_SPACE = { cases: [['code', 'measured'], ['code', 'at once'], ['general', 'measured'], ['general', 'at once'], ['code', 'drawn']], tol: 1, ready: 'pm-settings-heights-ready', wait: 45000 };
export function endSpaceVerdict(list, label) {
	return list.map((c) => {
		const measured = c.kind === 'measured', atOnce = c.kind === 'at once', heights = measured ? [...c.seen, c.landing] : [c.landing];
		const why = c.landing == null || c.finished == null ? 'the page has no end space' : !(c.finished > 0) ? 'the finished page\'s end space has no height' : c.waitingAfter ? `${c.waitingAfter} lists or pages still waited in the page that should be finished`
			: measured && !c.heard ? `the page never said its heights are ready (${c.landing} px at landing, ${c.finished} px on the finished page)` : measured && !c.waiting ? 'nothing was left to draw at landing, so this load proves nothing'
				: atOnce && c.heard ? 'every height was already measured at the wheel, so this was not a chapter never measured' : atOnce && !c.wheelWaiting ? 'nothing was left to draw at the wheel, so this load proves nothing'
					: c.kind === 'drawn' && !c.lastDrawn ? 'the last page was not drawn at landing' : '';
		const what = measured ? `of a measured ${c.ch} is as high as on the finished page from its first frame on` : atOnce ? `after a long wheel past the end straight after ${c.ch} is pressed is as high as on the finished page` : `of a ${c.ch} whose last page is drawn is as high as on the finished page`;
		return { name: `${label}: FO-265 the end space ${what}`,
			ok: !why && heights.every((h) => h != null && Math.abs(h - c.finished) <= END_SPACE.tol),
			detail: why || `${c.landing} px ${atOnce ? 'at rest after the wheel' : 'at landing'}, ${c.finished} px on the finished page (${Math.round((c.finished - c.landing) * 10) / 10} px difference); heights seen from the chapter's first frame: ${c.seen.join(', ')}; the last page ${c.lastDrawn ? 'drawn' : 'not drawn'}` };
	});
}
function hearHeightsReady(name) {
	window.addEventListener(name, () => { window.__pscPasses = (window.__pscPasses || 0) + 1; window.__pscReady = window.__pscReady || performance.timeOrigin + performance.now(); });
}
function endSpaceRecorder() {
	const root = document.getElementById('pm-settings-root'), R = window.__pscEnd = { seen: [], stop: false, old: root.querySelector('#settings-document') };
	const task = new MessageChannel();
	const height = (sc) => { const end = sc?.querySelector('.settings-end-space'); return end ? Math.round(end.getBoundingClientRect().height * 10) / 10 : null; };
	task.port1.onmessage = () => {
		if (R.stop) return;
		const sc = root.querySelector('#settings-document');
		if (sc && sc !== R.old) { const h = height(sc); if (R.seen[R.seen.length - 1] !== h) R.seen.push(h); }
		requestAnimationFrame(() => task.port2.postMessage(0));
	};
	requestAnimationFrame(() => task.port2.postMessage(0));
}
function endSpaceRead() {
	const sc = document.querySelector('#pm-settings-root #settings-document'), end = sc.querySelector('.settings-end-space'), bodies = sc.querySelectorAll('[data-continuous-workspace-body]');
	return { height: end ? Math.round(end.getBoundingClientRect().height * 10) / 10 : null, lastDrawn: bodies[bodies.length - 1]?.dataset.workspaceMounted !== 'false',
		waiting: [...sc.querySelectorAll('[data-o55-fill], [data-o55-fill-head], [data-workspace-mounted="false"]')].filter((n) => !n.closest('details:not([open])')).length };
}
export async function endSpaceRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, END_SPACE.ready);
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		let guarded = false;
		for (const [ch, kind] of END_SPACE.cases) {
			const other = ch === 'code' ? 'general' : 'code';
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); if (!guarded) return; }
			await openChapter(f, other);
			if (kind === 'measured') await f.waitForFunction(() => !!window.__pscReady, null, { timeout: END_SPACE.wait }).catch(() => {});
			await f.evaluate(endSpaceRecorder);
			let wheel = null, heard = false;
			if (kind === 'at once') {
				const box = await f.locator('#settings-document').boundingBox();
				await chapterLink(f, ch).click();
				await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
				await t.page.mouse.wheel(0, Math.round(box.height * 200)); await atRest(t, f);
				wheel = await lastInput(f, 'wheel');
				heard = await f.evaluate((at) => !!window.__pscReady && window.__pscReady <= at, wheel?.wall ?? 0);
			} else {
				heard = await f.evaluate(() => !!window.__pscReady);
				await openChapter(f, ch); await atRest(t, f);
				if (kind === 'drawn') {
					const box = await overDocument(t, f);
					await t.page.mouse.wheel(0, Math.round(box.height * 200)); await atRest(t, f);
					await restAtTop(t, f); await atRest(t, f);
				}
			}
			const landing = await f.evaluate(endSpaceRead), seen = await f.evaluate(() => { window.__pscEnd.stop = true; return window.__pscEnd.seen; });
			await f.evaluate(wheelDistanceMap); await restAtTop(t, f); await atRest(t, f);
			const finished = await f.evaluate(endSpaceRead);
			list.push({ ch, kind, heard, wheelWaiting: wheel?.waiting ?? 0, landing: landing.height, finished: finished.height, waiting: landing.waiting, waitingAfter: finished.waiting, lastDrawn: landing.lastDrawn, seen });
			await logTrace(t, f, `${look} ${surface} end space ${ch} ${kind}`);
		}
		t.log(`${look} ${surface} end space: ${JSON.stringify(list)}`);
		for (const row of endSpaceVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

function askedChapters(t, cases) {
	const asked = t.args.chapters ? String(t.args.chapters).split(',') : Object.keys(cases);
	const unknown = asked.filter((ch) => !Object.hasOwn(cases, ch));
	if (unknown.length) throw new Error(`--set chapters names no case: ${unknown.join(', ')}`);
	return asked.map((ch) => [ch, cases[ch]]);
}

async function neverOpenedAgainstFinished(t, surface, look, load, wanted, seen) {
	const list = [];
	for (const [ch, cases] of askedChapters(t, wanted)) {
		const other = ch === 'code' ? 'general' : 'code';
		const ref = await load();
		await openChapter(ref, other); await openChapter(ref, ch);
		const { map, box, full, wheelFor } = await finishedDistances(t, ref, cases), fullTheme = await ref.evaluate(() => document.documentElement.getAttribute('data-theme'));
		await logTrace(t, ref, `${look} ${surface} ${ch} finished`);
		for (const where of cases) {
			const f = await load();
			await openChapter(f, other);
			await pressChapter(f, ch);
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			await t.page.mouse.wheel(0, wheelFor(where)); await atRest(t, f);
			const at = await f.evaluate(wheelDistanceWhere), wheel = await f.evaluate(() => window.__pscNever.at);
			list.push({ ch, where, late: false, wheel: wheelFor(where), full: full[where], fullTheme, went: wheelTravel(map, at.rows, where, at.rest), ...wheel, ...(await f.evaluate(seen)) });
			await logTrace(t, f, `${look} ${surface} ${ch} ${where}`);
		}
	}
	return list;
}
export const NARROW = { widths: [720, 721, 1920], cases: { code: [2, 5.5, 'end'], general: [4] } };
export function narrowVerdict(list, label) {
	return list.map((c) => {
		const [row] = neverOpenedVerdict([c], label), wide = c.asked === NARROW.widths[2];
		const off = !wide && Math.abs(c.panel - c.asked) > 0.5 ? `the Settings page is ${c.panel} px wide, not ${c.asked}` : wide && !(c.panel > 900) ? `the Settings page is only ${c.panel} px wide` : '';
		return { name: row.name.replace(': FO-265 ', `: FO-265 with a ${wide ? '1920 px window' : `${c.asked} px Settings page`}, `), ok: !off && row.ok, detail: off || `${row.detail}; Settings page ${c.panel} px wide` };
	});
}
const settingsWidth = () => Math.round(document.getElementById('panel-settings').getBoundingClientRect().width * 100) / 100;
export async function narrowRoute(t, surface, asked) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const probe = 800;
	for (const look of looks) {
		const list = [];
		await t.viewport(probe, 1080);
		const first = await openSettingsLoad(t, surface, look);
		await setLookBySetting(t, first, look);
		const measured = await first.evaluate(settingsWidth);
		{
			await t.viewport(asked === NARROW.widths[2] ? asked : Math.round(probe + asked - measured), 1080);
			let guarded = false;
			const load = async () => {
				const f = await openTracedLoad(t, surface, look);
				if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
				return f;
			};
			const ran = await neverOpenedAgainstFinished(t, surface, look, load, NARROW.cases, () => ({ panel: Math.round(document.getElementById('panel-settings').getBoundingClientRect().width * 100) / 100 }));
			list.push(...ran.map((c) => ({ ...c, asked })));
		}
		t.log(`${look} ${surface} narrow: ${JSON.stringify(list.map((c) => [c.asked, c.panel, c.ch, c.where, c.wheel, c.full, c.went, c.waiting]))}`);
		for (const row of narrowVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const ROW_TEXT = {
	kinds: { 'unchanged English': '', '40% longer': ' and also everything else that belongs to it here', 'unbroken long word': ' Donaudampfschifffahrtsgesellschaftskapitänsmützenabzeichenverordnungsentwurf', Japanese: '。端末の表示と設定をここでまとめて変更できます。長い説明文が続きます。', 'right to left': ' هذا نص طويل من اليمين إلى اليسار لقياس ارتفاع الصف بدقة' },
	cases: { code: [5.5, 'end'], general: [4] }
};
export function rowTextVerdict(list, label) {
	return list.map((c) => {
		const [row] = neverOpenedVerdict([c], label);
		const off = !c.applied ? 'the changed text is not on the rows' : '';
		return { name: row.name.replace(': FO-265 ', `: FO-265 with ${c.kind} row text, `), ok: !off && row.ok, detail: off || row.detail };
	});
}
function changeRowText({ more, times, rtl }) {
	const was = { label: window.PM51.rowLabel, help: window.PM51.rowHelp };
	if (more) {
		window.PM51.rowLabel = (s) => was.label(s) + more;
		window.PM51.rowHelp = (s) => (was.help(s) || '') + more.repeat(times);
	}
	if (rtl) document.getElementById('pm-settings-root').dir = 'rtl';
}
export async function rowTextRoute(t, surface, kind) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		{
			const more = ROW_TEXT.kinds[kind], change = { more, times: kind === 'unbroken long word' ? 2 : 3, rtl: kind === 'right to left' };
			let guarded = false;
			const load = async () => {
				const f = await t.app.open({ sandbox: surface === 'sandbox' });
				await f.evaluate(changeRowText, change);
				await t.app.look(look, { save: true });
				await f.evaluate(neverOpenedRecorder);
				await f.locator('#tab-settings').click();
				await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
				await t.settle();
				await f.evaluate(scrollTraceRecorder);
				if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
				return f;
			};
			const ran = await neverOpenedAgainstFinished(t, surface, look, load, ROW_TEXT.cases, `(() => { const k = ${JSON.stringify(change)}, labels = [...document.querySelectorAll('#settings-document .setting-row .setting-label')]; return { applied: k.more ? labels.some((n) => n.textContent.includes(k.more.trim())) : labels.length > 0 && (!k.rtl || document.getElementById('pm-settings-root').dir === 'rtl') }; })()`);
			list.push(...ran.map((c) => ({ ...c, kind })));
		}
		t.log(`${look} ${surface} row text: ${JSON.stringify(list.map((c) => [c.kind, c.ch, c.where, c.wheel, c.full, c.went, c.waiting, c.applied]))}`);
		for (const row of rowTextVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const HELD_REPORTS = { ch: 'general', from: 'code', views: 3, frames: 4, tries: 3, inset: 40, moved: 100 };
export function heldReportsVerdict(list, label) {
	return list.map((c) => {
		const skipped = c.seen.filter((f) => f.skipped.length), whole = skipped.filter((f) => f.skipped.length === f.shown);
		const why = !c.wheel ? 'no wheel was seen' : !c.told ? 'no report of a skipped section was held back, so this load proves nothing' : c.seen.length < HELD_REPORTS.frames ? `only ${c.seen.length} frames after the wheel were read`
			: c.seen.some((f) => !f.shown) ? 'a frame had no section in the view' : !(c.seen[c.seen.length - 1].top > HELD_REPORTS.moved) ? 'the wheel did not move the view' : '';
		return { name: `${label}: FO-265 reports held back, no section in view is skipped after a long wheel into a ${c.visited ? 'visited' : 'just-pressed'} ${c.ch}, load ${c.load}`,
			ok: !why && !skipped.length,
			detail: why || `${skipped.length} of ${c.seen.length} frames had a skipped section in the view, ${whole.length} of them every section in the view (${[...new Set(skipped.flatMap((f) => f.skipped))].join(', ') || 'none'}); view at ${c.seen.map((f) => f.top).join(', ')} px; ${c.told} reports held back; ${c.wheel.waiting} lists or pages still to draw at the wheel` };
	});
}
function holdSkippedReports() {
	window.__pscHeld = 0;
	window.addEventListener('contentvisibilityautostatechange', (e) => { window.__pscHeld += 1; e.stopImmediatePropagation(); }, true);
}
function readAfterWheel({ frames, inset }) {
	const root = document.getElementById('pm-settings-root'), seen = window.__pscSkipped = [];
	window.addEventListener('wheel', () => {
		const task = new MessageChannel();
		task.port1.onmessage = () => {
			const sc = root.querySelector('#settings-document'), view = sc.getBoundingClientRect();
			const inView = [...sc.querySelectorAll('.settings-section[data-section-id]')].filter((n) => { const box = n.getBoundingClientRect(); return box.height && box.bottom > view.top + inset && box.top < view.bottom - inset; });
			seen.push({ top: Math.round(sc.scrollTop), shown: inView.length, skipped: inView.filter((n) => !n.firstElementChild.checkVisibility({ contentVisibilityAuto: true })).map((n) => n.dataset.sectionId) });
			if (seen.length < frames) requestAnimationFrame(() => task.port2.postMessage(0));
		};
		requestAnimationFrame(() => task.port2.postMessage(0));
	}, { passive: true, once: true });
}
const twoFrames = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
export async function heldReportsRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const { ch, from, views, tries } = HELD_REPORTS;
	for (const look of looks) {
		const list = [];
		let guarded = false;
		for (const [visited, load] of [[true, 1], ...Array.from({ length: tries }, (_, n) => [false, n + 1])]) {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); if (!guarded) return; }
			await openChapter(f, from);
			if (visited) { await openChapter(f, ch); await f.evaluate(wheelDistanceMap); await restAtTop(t, f); await openChapter(f, from); }
			await atRest(t, f);
			const box = await overDocument(t, f), by = Math.round(box.height * views);
			await f.evaluate(holdSkippedReports);
			await f.evaluate(readAfterWheel, HELD_REPORTS);
			await chapterLink(f, ch).click();
			await t.page.mouse.move(box.x + box.width * 0.65, box.y + box.height * 0.55);
			await f.evaluate(twoFrames);
			await t.page.mouse.wheel(0, by);
			await f.waitForFunction((n) => window.__pscSkipped.length >= n, HELD_REPORTS.frames, { timeout: 30000 }).catch(() => {});
			list.push({ ch, visited, load, by, wheel: await lastInput(f, 'wheel'), told: await f.evaluate(() => window.__pscHeld), seen: await f.evaluate(() => window.__pscSkipped) });
			await logTrace(t, f, `${look} ${surface} reports held ${visited ? 'visited' : 'just pressed'} ${load}`);
		}
		t.log(`${look} ${surface} reports held: ${JSON.stringify(list.map((c) => [c.visited, c.load, c.by, c.told, c.wheel?.waiting, c.seen.map((x) => [x.top, x.shown, x.skipped])]))}`);
		for (const row of heldReportsVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const HEIGHTS_PASS = { event: 'pm-settings-heights-ready', wait: 150000 };
const passes = (f) => f.evaluate(() => window.__pscPasses || 0);
const passAfter = (f, count) => f.waitForFunction((n) => (window.__pscPasses || 0) > n, count, { timeout: HEIGHTS_PASS.wait }).then(() => true, () => false);
const passedNow = (f) => f.evaluate(() => window.PM51.heights?.passed);
const measuredSince = (f, was) => f.waitForFunction((state) => { const held = window.PM51.heights; return !held || held.passed !== state && held.passed === `${held.version}|${held.look}`; }, was, { timeout: HEIGHTS_PASS.wait }).then(() => true, () => false);
export const AFTER_CHANGE = {
	appearance: {
		'UI scale 125%': ['general.visual.ui-scale', '125%'], 'density Compact': ['general.visual.interface-density', 'Compact'], 'padding 1.25x': ['general.visual.padding-scale', '1.25x'],
		'text size 16': ['general.visual.font-size', '16'], 'another font': ['general.visual.app-font', 'System Fonts'], 'another look': ['general.visual.theme', 'Retro Dark'],
		'a setting that alters no height': ['safety.approvals.gate-seam', 'on']
	},
	widths: { 'from a 1920 px window to a 720 px Settings page': [1920, 720], 'from a 720 px Settings page to a 1920 px window': [720, 1920], 'staying at 1920 px': [1920, 1920] },
	quiet: ['a setting that alters no height', 'padding 1.25x', 'staying at 1920 px'],
	moments: ['while lists wait', 'between two visits'],
	cases: { code: [5.5], general: [4] }, tall: 2
};
export function afterChangeVerdict(list, label) {
	return list.flatMap((c) => {
		const why = c.ready === false ? `no ${HEIGHTS_PASS.event} came before the change, so this load proves nothing` : !c.applied ? 'the change did not take, or the old value was already the new one' : c.width !== c.finishedWidth ? `the changed page is ${c.width} px wide and the finished page ${c.finishedWidth} px, so this load proves nothing` : c.alters && !c.passed ? `no ${HEIGHTS_PASS.event} came after the change` : !c.waiting ? 'nothing was left to draw at the wheel, so this load proves nothing'
			: c.full == null || c.went == null ? 'no row in view to measure from' : '';
		const distance = { name: `${label}: FO-265 ${c.change}, changed ${c.moment}: a long wheel into ${c.ch} goes as far as on the finished page`,
			ok: !why && Math.abs(c.went - c.full) <= WHEEL_DISTANCE.tol,
			detail: why || `went ${c.went} px, the finished page of another load under the new conditions ${c.full} px (${c.full - c.went} px short) for a ${c.wheel} px wheel; ${c.waiting} lists or pages still to draw at the wheel` };
		if (c.tall === undefined) return [distance];
		const early = c.ready === false ? `no ${HEIGHTS_PASS.event} came before the change, so this load proves nothing` : !c.applied ? 'the change did not take, or the old value was already the new one' : c.alters && !c.passed ? `no ${HEIGHTS_PASS.event} came after the change` : !c.waiting ? 'no list was waiting when the height was read, so this load proves nothing' : '';
		return [distance, { name: `${label}: FO-265 ${c.change}, changed ${c.moment}: with lists waiting the scroll height of ${c.ch} is the finished page's`,
			ok: !early && Math.abs(c.height - c.tall) <= AFTER_CHANGE.tall,
			detail: early || `${c.height} px with ${c.waiting} lists or pages still to draw, ${c.tall} px on the finished page of another load under the new conditions (${c.height - c.tall} px difference)` }];
	});
}
const scrollHeightNow = () => document.querySelector('#pm-settings-root #settings-document').scrollHeight;
const setSetting = ([id, value]) => { window.PM12_KIMI.setSettingFromHost(id, value); return String(window.PM51.value(id)) === String(value); };
const changeSetting = ([id, value]) => { const was = String(window.PM51.value(id)); window.PM12_KIMI.setSettingFromHost(id, value); return was !== String(value) && String(window.PM51.value(id)) === String(value); };
const documentWidthNow = () => document.querySelector('#pm-settings-root #settings-document').clientWidth;
async function afterChange(t, surface, look, change) {
	const list = [];
	for (const [ch, cases] of askedChapters(t, AFTER_CHANGE.cases)) {
		const other = ch === 'code' ? 'general' : 'code';
		await change.before();
		const ref = await change.load();
		await change.atFinished(ref);
		await openChapter(ref, other); await openChapter(ref, ch);
		const { map, box, full, wheelFor } = await finishedDistances(t, ref, cases);
		await atRest(t, ref);
		const tall = change.heights ? await ref.evaluate(scrollHeightNow) : undefined;
		const finishedWidth = change.widths ? await ref.evaluate(documentWidthNow) : undefined;
		await logTrace(t, ref, `${look} ${surface} ${change.name} ${ch} finished`);
		for (const moment of AFTER_CHANGE.moments) for (const where of cases) {
			await change.start();
			const f = await change.load();
			const ready = await passAfter(f, 0);
			if (!ready) t.log(`no ${HEIGHTS_PASS.event} before the change`);
			await openChapter(f, other); await openChapter(f, ch);
			if (moment === AFTER_CHANGE.moments[1]) await openChapter(f, other);
			await atRest(t, f);
			const count = await passes(f), was = await passedNow(f), applied = await change.apply(f);
			const passed = change.alters ? await passAfter(f, count) : false;
			if (change.heights && applied) await measuredSince(f, was);
			await atRest(t, f);
			if (moment === AFTER_CHANGE.moments[1]) await pressChapter(f, ch);
			else await restAtTop(t, f);
			const now = await f.locator('#settings-document').boundingBox();
			await t.page.mouse.move(now.x + now.width * 0.65, now.y + now.height * 0.55);
			const height = change.heights ? await f.evaluate(scrollHeightNow) : undefined;
			const width = change.widths ? await f.evaluate(documentWidthNow) : undefined;
			await t.page.mouse.wheel(0, wheelFor(where)); await atRest(t, f);
			const at = await f.evaluate(wheelDistanceWhere), wheel = await lastInput(f, 'wheel');
			list.push({ ready, tall, height, finishedWidth, width, change: change.name, moment, ch, where, alters: change.alters, applied, passed, wheel: wheelFor(where), full: full[where], went: wheelTravel(map, at.rows, where, at.rest), waiting: wheel?.waiting ?? 0 });
			await logTrace(t, f, `${look} ${surface} ${change.name} ${ch} ${moment}`);
		}
	}
	return list;
}
export async function afterChangeRoute(t, surface, kind, name) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	const alters = !AFTER_CHANGE.quiet.includes(name);
	let windows = null;
	if (kind === 'widths') {
		await t.viewport(800, 1080);
		const probe = await openSettingsLoad(t, surface, looks[0]), measured = await probe.evaluate(settingsWidth);
		windows = AFTER_CHANGE.widths[name].map((width) => width === 1920 ? 1920 : Math.round(800 + width - measured));
	}
	for (const look of looks) {
		let guarded = false;
		const load = async () => {
			await t.app.resetLayout().catch(() => {});
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			return f;
		};
		const setting = AFTER_CHANGE.appearance[name];
		const change = kind === 'widths' ? {
			name, alters, load, widths: true,
			before: () => t.viewport(windows[0], 1080), start: () => t.viewport(windows[0], 1080),
			atFinished: async (f) => { await passAfter(f, 0); await t.viewport(windows[1], 1080); await atRest(t, f); },
			apply: async (f) => { await t.viewport(windows[1], 1080); await atRest(t, f); return Math.abs((await t.page.evaluate(() => window.innerWidth)) - windows[1]) < 1; }
		} : {
			name, alters, load, heights: true,
			before: () => t.viewport(1920, 1080), start: () => t.viewport(1920, 1080),
			atFinished: async (f) => { const count = await passes(f), was = await passedNow(f), applied = await f.evaluate(changeSetting, setting); if (alters) await passAfter(f, count); if (applied) await measuredSince(f, was); await atRest(t, f); },
			apply: (f) => f.evaluate(changeSetting, setting)
		};
		const list = await afterChange(t, surface, look, change);
		t.log(`${look} ${surface} ${name}: ${JSON.stringify(list.map((c) => [c.ch, c.moment, c.applied, c.passed, c.wheel, c.full, c.went, c.waiting, c.tall, c.height]))}`);
		for (const row of afterChangeVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const ELSEWHERE = { change: AFTER_CHANGE.appearance['a setting that alters no height'] };
export function elsewhereVerdict(list, label) {
	const rows = list.map((c) => {
		const why = !c.ready ? `no ${HEIGHTS_PASS.event} came before the save, so this load proves nothing` : !c.applied ? 'the save did not take, or the old value was already the new one' : c.height == null || c.finished == null ? 'no height was read' : '';
		return { name: `${label}: FO-265 after a save elsewhere ${c.ch} arrives at its finished height`,
			ok: !why && Math.abs(c.height - c.finished) <= AFTER_CHANGE.tall,
			detail: why || `${c.height} px on arrival with ${c.waiting} lists or pages still to draw, ${c.finished} px on the finished page of another load (${c.height - c.finished} px difference)` };
	});
	return [...rows, { name: `${label}: FO-265 after a save elsewhere, something was still to draw in a chapter that was judged`,
		ok: list.some((c) => c.waiting > 0), detail: `${list.filter((c) => c.waiting > 0).length} of ${list.length} chapters` }];
}
function saveThenPress([id, value, ch]) {
	const was = String(window.PM51.value(id));
	window.PM12_KIMI.setSettingFromHost(id, value);
	document.querySelector(`#pm-settings-root .domain-link[data-domain="${ch}"]`).click();
	return was !== String(value) && String(window.PM51.value(id)) === String(value);
}
function heightOnArrival() {
	return new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => {
		const sc = document.querySelector('#pm-settings-root #settings-document');
		done({ height: sc.scrollHeight, waiting: [...sc.querySelectorAll('[data-o55-fill], [data-workspace-mounted="false"]')].filter((n) => !n.closest('details:not([open])')).length });
	})));
}
const chapterDrawn = (f, ch) => f.waitForFunction((c) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === c && !!document.querySelector('#pm-settings-root #settings-document [data-workspace-block]'), ch, { timeout: 30000 });
export async function elsewhereRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const [id, value] = ELSEWHERE.change;
	for (const look of lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL })) {
		const load = async () => { await t.app.resetLayout().catch(() => {}); return openSettingsLoad(t, surface, look); };
		const ref = await load();
		await passAfter(ref, 0); await ref.evaluate(setSetting, ELSEWHERE.change); await atRest(t, ref);
		const finished = new Map();
		for (const ch of await ref.evaluate(() => [...new Set([...document.querySelectorAll('#pm-settings-root .domain-link[data-domain]')].map((n) => n.dataset.domain))])) {
			await pressChapter(ref, ch); await chapterDrawn(ref, ch);
			await ref.evaluate(wheelDistanceMap); await atRest(t, ref);
			if (!(await ref.evaluate((row) => !!document.getElementById(row), `setting-${id}`))) finished.set(ch, await ref.evaluate(scrollHeightNow));
		}
		const list = [];
		for (const [ch, height] of finished) {
			const f = await load();
			const ready = await passAfter(f, 0);
			const applied = await f.evaluate(saveThenPress, [id, value, ch]);
			await chapterDrawn(f, ch);
			list.push({ ch, ready, applied, finished: height, ...(await f.evaluate(heightOnArrival)) });
		}
		t.log(`${look} ${surface} elsewhere ${JSON.stringify(list)}`);
		for (const c of elsewhereVerdict(list, `${look} ${surface}`)) await t.check(c.name, c.ok, c.detail);
	}
}

export const WHILE_WAITING = { signals: ['a font arrives', 'the language changes'], chapters: ['code', 'general'], waiting: 3, tol: 1, fills: 90000 };
export function whileWaitingVerdict(list, label) {
	return list.map((c) => {
		const s = c.seen, off = (s.heights || []).reduce((worst, h) => Math.abs(h - s.before) > Math.abs(worst) ? h - s.before : worst, 0);
		const why = !s.sent ? `never ${WHILE_WAITING.waiting} lists waiting, so the signal was not sent` : s.left !== 0 ? `${s.left} lists were still waiting at the end` : !s.frames ? 'no frame was seen after the signal' : '';
		return { name: `${label}: FO-265 ${c.signal} while lists wait in ${c.ch}: nothing above the view's foot moves and the scroll height stays until the lists are in`,
			ok: !why && s.moved.length === 0 && Math.abs(off) <= WHILE_WAITING.tol,
			detail: why || `${s.waiting} lists waiting at the signal, ${s.frames} frames seen; ${s.moved.length} moves above the view's foot${s.moved.length ? ` (${s.moved.slice(0, 3).map((m) => `${m.key} by ${m.by} px`).join(', ')})` : ''}; scroll height ${s.before} px, furthest ${off} px from it while lists waited` };
	});
}
function watchWhileWaiting({ signal, ch, need }) {
	const root = document.getElementById('pm-settings-root'), seen = window.__pscSignal = { sent: false, waiting: 0, left: null, before: null, heights: [], moved: [], frames: 0, done: false };
	const waitingLists = (sc) => [...sc.querySelectorAll('[data-o55-fill], [data-o55-fill-head]')].filter((n) => !n.closest('details:not([open])')).length;
	const places = (sc) => {
		const base = sc.getBoundingClientRect().top, at = new Map();
		for (const node of sc.querySelectorAll('[data-section-id], .setting-row[id]')) {
			const box = node.getBoundingClientRect();
			if (!box.height || box.top - base > sc.clientHeight * 1.5) continue;
			let slide = 0;
			for (let n = node; n && n !== sc; n = n.parentElement) { const { transform } = getComputedStyle(n); if (transform !== 'none') slide += new DOMMatrixReadOnly(transform).m42; }
			const top = box.top - slide - base;
			if (top < sc.clientHeight) at.set(node.dataset.sectionId || node.id, top);
		}
		return at;
	};
	const task = new MessageChannel();
	let was = null;
	const next = () => requestAnimationFrame(() => task.port2.postMessage(0));
	task.port1.onmessage = () => {
		if (seen.done) return;
		const sc = root.querySelector('#settings-document');
		if (sc && window.__pscNever.opened.at(-1) === ch) {
			const left = waitingLists(sc);
			if (!seen.sent) {
				if (left >= need) {
					Object.assign(seen, { sent: true, waiting: left, before: sc.scrollHeight });
					was = places(sc);
					if (signal === 'a font arrives') document.fonts.dispatchEvent(new FontFaceSetLoadEvent('loadingdone'));
					else document.documentElement.lang = 'en-GB';
				}
			} else if (seen.left !== 0) {
				const now = places(sc);
				for (const [key, top] of now) if (was.has(key) && Math.abs(top - was.get(key)) > 1) seen.moved.push({ key, by: Math.round((top - was.get(key)) * 10) / 10 });
				was = now;
				if (left) seen.heights.push(sc.scrollHeight);
				seen.left = left;
				seen.frames += 1;
			}
		}
		next();
	};
	next();
}
export async function whileWaitingRoute(t, surface, signal) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const list = [];
		let guarded = false;
		for (const ch of WHILE_WAITING.chapters) {
			const f = await openTracedLoad(t, surface, look);
			if (!guarded) { await setLookBySetting(t, f, look); guarded = await guardPaintedLook(t, f, look, `${look} ${surface}`); }
			await openChapter(f, ch === 'code' ? 'general' : 'code');
			if (!(await passAfter(f, 0))) t.log(`no ${HEIGHTS_PASS.event} before the chapter was opened`);
			await f.evaluate(watchWhileWaiting, { signal, ch, need: WHILE_WAITING.waiting });
			await pressChapter(f, ch);
			await f.waitForFunction(() => window.__pscSignal.left === 0, null, { timeout: WHILE_WAITING.fills }).catch(() => t.log('the lists were not all filled after the signal'));
			const seen = await f.evaluate(() => { window.__pscSignal.done = true; return window.__pscSignal; });
			list.push({ ch, signal, seen });
			await logTrace(t, f, `${look} ${surface} ${signal} ${ch}`);
		}
		t.log(`${look} ${surface} ${signal}: ${JSON.stringify(list.map((c) => ({ ...c, seen: { ...c.seen, heights: [...new Set(c.seen.heights)], moved: c.seen.moved.slice(0, 8) } })))}`);
		for (const row of whileWaitingVerdict(list, `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const LATE_FONT = { ch: 'code', family: 'pm-held-late', donor: 'PM NieR Mono', grow: '300%', url: 'https://pm-held.invalid/late.woff2', tol: 2, steps: 60 };
export function lateFontVerdict(list, label) {
	return list.map((c) => {
		const held = c.pages.filter((p) => p.holds), off = c.pages.filter((p) => Math.abs(p.kept - p.drawn) > LATE_FONT.tol);
		const why = !c.asked ? 'the held font was never asked for while its page was not drawn, so this load proves nothing' : c.loaded === false ? 'the finished page of the other load never loaded the held font, so this load proves nothing' : !c.passed ? `no ${HEIGHTS_PASS.event} came after the font arrived` : !held.length ? 'the page with the held font was drawn before its height could be read' : !c.alters ? 'the held font alters no height, so this load proves nothing' : '';
		return { name: `${label}: FO-265 a font that arrives after a page was read: every page not drawn yet has its drawn height`,
			ok: !why && off.length === 0,
			detail: why || `${c.pages.length} pages not drawn, the font alters the held one by ${c.alters} px; ${c.pages.map((p) => `${p.id} kept ${p.kept}, drawn ${p.drawn}${p.holds ? ' (held font)' : ''}`).join('; ')}` };
	});
}
export function fontBytes(html, family) {
	const found = html.match(new RegExp(`@font-face \\{ font-family: "${family}"; src: url\\("data:font/woff2;base64,([^"]+)"`));
	if (!found) throw new Error(`the page carries no ${family} to hold back`);
	return Buffer.from(found[1], 'base64');
}
const pageHeights = () => [...document.querySelectorAll('#pm-settings-root [data-continuous-workspace-body]')].map((body) => ({
	id: body.dataset.continuousWorkspaceBody, mounted: body.dataset.workspaceMounted !== 'false', kept: parseFloat(body.style.minHeight) || null,
	drawn: body.getBoundingClientRect().height, sections: [...body.querySelectorAll('[data-section-id]')].map((n) => n.dataset.sectionId)
}));
function holdFont({ family, url, grow, sections }) {
	const held = sections.map((id) => `[data-section-id="${id}"], [data-section-id="${id}"] *`).join(', ');
	document.head.insertAdjacentHTML('beforeend', `<style>@font-face { font-family: "${family}"; src: url("${url}"); size-adjust: ${grow}; } ${held} { font-family: "${family}", sans-serif !important; }</style>`);
}
const heldFaceLoaded = (family) => [...document.fonts].some((face) => face.family.includes(family) && face.status === 'loaded');
async function drawEveryPage(t, f) {
	const box = await overDocument(t, f);
	for (let n = 0; n < LATE_FONT.steps; n++) {
		if (!(await f.evaluate(pageHeights)).some((p) => !p.mounted)) break;
		await t.page.mouse.wheel(0, box.height); await atRest(t, f);
	}
	await atRest(t, f);
	return f.evaluate(pageHeights);
}
export async function lateFontRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const bytes = fontBytes((await sourcePage(t.args.page)).text, LATE_FONT.donor);
	let asked = () => {}, release = () => {}, gate = null, wanted = null;
	const hold = () => { gate = new Promise((open) => { release = open; }); wanted = new Promise((seen) => { asked = seen; }); };
	await t.context.route(LATE_FONT.url, async (route) => { asked(true); await gate; await route.fulfill({ body: bytes, contentType: 'font/woff2', headers: { 'access-control-allow-origin': '*' } }); });
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const first = await openSettingsLoad(t, surface, look);
		await setLookBySetting(t, first, look);
		if (!(await guardPaintedLook(t, first, look, `${look} ${surface}`))) return;
		await openChapter(first, LATE_FONT.ch);
		const listed = await drawEveryPage(t, first), target = listed.filter((p) => p.sections.length).at(-1);
		const prepare = async () => {
			const f = await t.app.open({ sandbox: surface === 'sandbox' });
			await t.app.look(look, { save: true });
			await f.evaluate(neverOpenedRecorder);
			hold();
			await f.evaluate(holdFont, { family: LATE_FONT.family, url: LATE_FONT.url, grow: LATE_FONT.grow, sections: target.sections });
			await f.locator('#tab-settings').click();
			await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
			return f;
		};
		const reference = await prepare();
		await openChapter(reference, LATE_FONT.ch);
		const without = (await drawEveryPage(t, reference)).find((p) => p.id === target.id).drawn;
		release();
		await reference.waitForFunction(() => document.fonts.status === 'loaded');
		await atRest(t, reference);
		const withFont = await reference.evaluate(pageHeights);
		const loaded = await reference.evaluate(heldFaceLoaded, LATE_FONT.family);
		const f = await prepare();
		await openChapter(f, LATE_FONT.ch);
		const came = await Promise.race([wanted, f.evaluate(() => new Promise((done) => setTimeout(done, 60000, false)))]);
		await f.evaluate(twoFrames);
		const before = await f.evaluate(() => window.__pscPasses || 0);
		release();
		const passed = await passAfter(f, before);
		await atRest(t, f);
		const pages = (await f.evaluate(pageHeights)).filter((p) => !p.mounted).map((p) => ({ id: p.id, holds: p.id === target.id, kept: Math.round(p.kept * 10) / 10, drawn: Math.round(withFont.find((q) => q.id === p.id).drawn * 10) / 10 }));
		const found = { asked: came === true, loaded, passed, alters: Math.round((withFont.find((p) => p.id === target.id).drawn - without) * 10) / 10, pages };
		t.log(`${look} ${surface} late font in ${target.id}: ${JSON.stringify(found)}`);
		for (const row of lateFontVerdict([found], `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const IDLE = { seconds: 60, warm: 300000, limit: 0, script: '<script id="pm4-settings-js">', handOn: 'Element.prototype.animate = function (frames, opts)', events: { UpdateLayoutTree: 'style', Layout: 'layout', Paint: 'paint' } };
export function idleCost(events) {
	const cost = { style: 0, layout: 0, paint: 0 };
	for (const e of events) {
		const kind = IDLE.events[e.name];
		if (kind && (e.ph === 'X' || e.ph === 'B')) cost[kind] += 1;
	}
	return cost;
}
export function settingsScript(html) {
	const lines = html.split('\n'), from = lines.findIndex((line) => line.includes(IDLE.script)), to = lines.findIndex((line, n) => n > from && line.trimStart().startsWith('</script>'));
	if (from < 0 || to < 0) throw new Error('the page has no Settings script to tell Settings code by');
	const head = lines.findIndex((line, n) => n > from && n < to && line.includes(IDLE.handOn)), margin = head < 0 ? '' : lines[head].slice(0, lines[head].length - lines[head].trimStart().length);
	const tail = lines.findIndex((line, n) => n > head && line === `${margin}};`);
	if (head < 0 || tail < 0 || tail > to) throw new Error('the Settings script has no animate wrapper where its source says one is');
	return { from: from + 1, to: to + 1, handOn: { from: head + 1, to: tail + 1 } };
}
const stackOf = (e) => e.args?.beginData?.stackTrace || e.args?.data?.stackTrace || e.args?.stackTrace || [];
export function settingsCost(events, inside, script) {
	const within = (n, range) => n >= range.from && n <= range.to, ofSettings = (frame) => within(frame.lineNumber, script) && !within(frame.lineNumber, script.handOn);
	const fromSettings = (e) => stackOf(e).some(ofSettings);
	const cost = { recalcs: 0, forced: 0, causes: {} }, pending = new Map();
	const count = (causes) => causes.forEach((cause) => { cost.causes[cause] = (cost.causes[cause] || 0) + 1; });
	const said = (e) => { const d = e.args?.data || {}; return [d.nodeName || e.name, d.reason, d.changedClass, d.changedAttribute, d.changedPseudo].filter(Boolean).join(' | '); };
	const where = (e) => `script line ${[...new Set(stackOf(e).filter(ofSettings).map((frame) => frame.lineNumber))].slice(0, 3).join(' ')}`;
	for (const e of [...events].sort((a, b) => a.ts - b.ts)) {
		const thread = `${e.pid}/${e.tid}`, causes = pending.get(thread) || pending.set(thread, new Set()).get(thread);
		if (/^(StyleRecalc|ScheduleStyle|StyleInvalidator)InvalidationTracking$/.test(e.name) || e.name === 'ScheduleStyleRecalculation') {
			if (inside.has(e.args?.data?.nodeId)) causes.add(`element in Settings: ${said(e)}`);
			if (fromSettings(e)) causes.add(`Settings ${where(e)}`);
		} else if (e.name === 'UpdateLayoutTree' && (e.ph === 'X' || e.ph === 'B')) {
			if (fromSettings(e)) causes.add(`Settings ${where(e)}`);
			if (causes.size) { cost.recalcs += 1; count(causes); causes.clear(); }
		} else if (e.name === 'Layout' && (e.ph === 'X' || e.ph === 'B') && fromSettings(e)) {
			cost.forced += 1; count([`layout forced by Settings ${where(e)}`]);
		}
	}
	return cost;
}
const most = (causes) => Object.entries(causes).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([cause, n]) => `${n} ${cause}`).join('; ') || 'none';
export function idleVerdict(list, label) {
	return list.map((c) => {
		const busy = ['head', 'main'].filter((page) => !c.warm[page].drained);
		const why = busy.length ? `the warm-up queue had not emptied after ${IDLE.warm / 1000} s on ${busy.map((page) => `the ${page === 'head' ? 'page under test' : 'main page'} (${c.warm[page].queued} steps queued, waiting for ${c.warm[page].waiting || 'a running step'})`).join(' and ')}`
			: !c.measured ? `no ${HEIGHTS_PASS.event}, so the measuring had not finished` : !(c.head.total.style + c.head.total.layout + c.head.total.paint > 0) ? 'the trace recorded nothing' : '';
		const own = (x) => `${x.settings.recalcs} style recalcs and ${x.settings.forced} forced layouts`;
		const total = (x) => `${x.total.style} style, ${x.total.layout} layout, ${x.total.paint} paint`;
		return { name: `${label}: FO-265 ${IDLE.seconds} s at rest after the measuring, Settings causes no style recalc and forces no layout`,
			ok: !why && c.head.settings.recalcs <= IDLE.limit && c.head.settings.forced <= IDLE.limit,
			detail: why || `Settings caused ${own(c.head)} (main: ${own(c.main)}); its causes: ${most(c.head.settings.causes)}; all told ${total(c.head)}, main ${total(c.main)}; most frequent on the page: ${most(c.head.all)}; on main: ${most(c.main.all)}` };
	});
}
export function idleStory(events) {
	const from = events.reduce((least, e) => e.ts > 0 && e.ts < least ? e.ts : least, Infinity), second = (e) => Math.floor((e.ts - from) / 1e6);
	const recalcs = Array(IDLE.seconds + 1).fill(0), elements = Array(IDLE.seconds + 1).fill(0), started = {}, animations = {};
	for (const e of events) {
		const data = e.args?.data || {}, at = Math.min(IDLE.seconds, Math.max(0, second(e)));
		if (e.name === 'UpdateLayoutTree' && (e.ph === 'X' || e.ph === 'B')) { recalcs[at] += 1; elements[at] += e.args?.elementCount ?? 0; }
		else if (/Style.*InvalidationTracking$/.test(e.name)) {
			const key = [e.name.replace('InvalidationTracking', ''), data.nodeName, data.reason, data.changedClass, data.changedAttribute, data.changedPseudo, data.changedId].filter(Boolean).join(' | ');
			const row = started[key] || (started[key] = { count: 0, first: at, last: at });
			row.count += 1; row.last = at;
		} else if (e.name === 'Animation' && (data.nodeName || data.compositeFailed !== undefined)) {
			const id = e.id ?? e.id2?.local ?? data.id, row = animations[id] || (animations[id] = { at });
			Object.assign(row, Object.fromEntries(['nodeName', 'name', 'displayName', 'compositeFailed', 'unsupportedProperties', 'state'].filter((k) => data[k] !== undefined).map((k) => [k, data[k]])));
		}
	}
	return { recalcs, elements, started: Object.entries(started).sort((a, b) => b[1].count - a[1].count).slice(0, 30), animations: Object.values(animations).slice(0, 40) };
}
function watchInside() {
	const panel = document.getElementById('panel-settings'), held = window.__pscInside = new Set();
	const keep = (node) => { if (node.nodeType !== 1) return; held.add(node); node.querySelectorAll('*').forEach((child) => held.add(child)); };
	keep(panel);
	new MutationObserver((records) => records.forEach((record) => record.addedNodes.forEach(keep))).observe(panel, { childList: true, subtree: true });
}
async function insideSettings(t, f, events) {
	const client = await t.page.context().newCDPSession(f).catch(() => t.page.context().newCDPSession(t.page)), inside = new Set();
	await client.send('DOM.enable'); await client.send('DOM.getDocument', { depth: 0 });
	for (const nodeId of new Set(events.map((e) => e.args?.data?.nodeId).filter(Boolean))) {
		const found = await client.send('DOM.resolveNode', { backendNodeId: nodeId }).catch(() => null);
		if (!found) continue;
		const answer = await client.send('Runtime.callFunctionOn', { objectId: found.object.objectId, returnByValue: true, functionDeclaration: 'function () { return !!window.__pscInside?.has(this.nodeType === 1 ? this : this.parentElement); }' });
		if (answer.result.value) inside.add(nodeId);
	}
	await client.detach().catch(() => {});
	return inside;
}
const runningAnimations = () => document.getAnimations().filter((a) => a.playState === 'running').map((a) => ({ name: a.animationName || a.transitionProperty || a.id, target: a.effect?.target ? `${a.effect.target.tagName.toLowerCase()}.${String(a.effect.target.className).slice(0, 60)}` : null, endless: a.effect?.getTiming().iterations === Infinity }));
async function tracedRest(t) {
	const client = await t.page.context().newCDPSession(t.page), events = [];
	client.on('Tracing.dataCollected', (e) => events.push(...e.value));
	await client.send('Tracing.start', { transferMode: 'ReportEvents', traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline.stack', 'disabled-by-default-devtools.timeline.invalidationTracking', 'blink.animations'] } });
	await t.page.waitForTimeout(IDLE.seconds * 1000);
	const done = new Promise((end) => client.once('Tracing.tracingComplete', end));
	await client.send('Tracing.end'); await done; await client.detach().catch(() => {});
	return events;
}
const warmEmpty = () => { const s = window.PM_WARM.state(); return s.queued === 0 && s.running === null; };
async function warmedRest(t, f, name, script) {
	const drained = await f.waitForFunction(warmEmpty, null, { timeout: IDLE.warm }).then(() => true).catch(() => false);
	const start = await f.evaluate(() => { window.__pscWarmSeen = new Set(window.PM_WARM.log); return window.PM_WARM.state(); });
	await f.evaluate(watchInside);
	const before = await f.evaluate(runningAnimations), sinceLoad = await f.evaluate(() => Math.round(performance.now() / 1000));
	const events = await tracedRest(t), story = idleStory(events);
	const total = idleCost(events), settings = settingsCost(events, await insideSettings(t, f, events), script);
	if (t.args.frames) writeFileSync(`${t.args.frames}/${name.replaceAll(' ', '-')}-trace.json.gz`, gzipSync(JSON.stringify(events)));
	const after = await f.evaluate(runningAnimations);
	t.log(`${name} at rest story: ${JSON.stringify({ sinceLoad, runningBefore: before, runningAfter: after, ...story })}`);
	const end = await f.evaluate(() => ({ state: window.PM_WARM.state(), gained: window.PM_WARM.log.filter((row) => !window.__pscWarmSeen.has(row)) }));
	t.log(`${name} warm-up: ${JSON.stringify({ drained, start, end: end.state, gained: end.gained })}`);
	const all = Object.fromEntries(story.started.map(([cause, row]) => [cause, row.count]));
	t.log(`${name} all told: ${total.style} style, ${total.layout} layout, ${total.paint} paint; most frequent: ${most(all)}; Settings caused ${settings.recalcs} recalcs and ${settings.forced} forced layouts: ${most(settings.causes)}`);
	return { cost: { total, settings, all }, warm: { drained, queued: start.queued, waiting: start.waiting } };
}
async function openOtherPage(t, surface, path, look) {
	const url = new URL(pageHref(path));
	url.searchParams.set('cb', String(Date.now())); url.searchParams.set('o55', 'off');
	if (surface === 'sandbox') await t.openInSandbox(url.href, { settleMs: 300 }); else await t.goto(url.href, { settleMs: 300 });
	const f = t.root === t.page ? t.page.mainFrame() : t.root;
	await f.waitForFunction(() => document.documentElement.getAttribute('data-pmr-ready') === '1' && !!window.PM_THEME, null, { timeout: 60000 });
	await t.app.look(look, { save: true });
	await f.locator('#tab-settings').click();
	await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
	return f;
}
export async function idleRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	if (!t.args.main) { await t.check(`${surface}: the main page to compare with was given (--set main=)`, false); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const looks = lookFilter(t.args, { fallback: ['basic-dark', 'glass-light'], legacy: [], all: ALL });
	for (const look of looks) {
		const first = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.look(look, { save: true }); await first.locator('#tab-settings').click(); await t.settle();
		await chapterLink(first, 'code').click();
		const measured = await passAfter(first, 0);
		await atRest(t, first);
		const head = await warmedRest(t, first, `${look} ${surface} page under test`, settingsScript((await sourcePage(t.args.page)).text));
		const other = await openOtherPage(t, surface, t.args.main, look);
		await chapterLink(other, 'code').click(); await atRest(t, other);
		const main = await warmedRest(t, other, `${look} ${surface} main page`, settingsScript((await sourcePage(t.args.main)).text));
		const found = { measured, head: head.cost, main: main.cost, warm: { head: head.warm, main: main.warm } };
		t.log(`${look} ${surface} at rest: ${JSON.stringify(found)}`);
		for (const row of idleVerdict([found], `${look} ${surface}`)) await t.check(row.name, row.ok, row.detail);
	}
}

export const MEMORY = { looks: ALL, jumps: 13 };
export function memoryVerdict(list, label) {
	const mb = (bytes) => `${(bytes / 1048576).toFixed(1)} MB`;
	return list.map((c) => {
		const stages = (x) => x.heap.map(([stage, bytes]) => `${stage} ${mb(bytes)}`).join(', ');
		const why = !c.head.measured ? `no ${HEIGHTS_PASS.event}, so nothing was measured` : c.head.changed < MEMORY.looks.length - 1 ? `only ${c.head.changed} look changes were followed by a new pass` : !c.head.made ? 'no hidden copy was seen, so there was nothing to be gone' : '';
		return { name: `${label}: FO-265 the hidden copies are gone after the measuring, ${MEMORY.looks.length} looks and ${MEMORY.jumps} jumps`,
			ok: !why && c.head.alive === 0 && c.main.alive === 0,
			detail: why || `${c.head.alive} of ${c.head.made} copies still held; heap: ${stages(c.head)}; main: ${stages(c.main)}` };
	});
}
function watchCopies() {
	const root = document.getElementById('pm-settings-root'), R = window.__pscCopies = { refs: [] };
	new MutationObserver((records) => {
		for (const record of records) for (const node of record.addedNodes) if (node.nodeType === 1 && node.classList.contains('document-layout') && node.style.visibility === 'hidden') R.refs.push(new WeakRef(node));
	}).observe(root, { childList: true, subtree: true });
}
async function memoryRun(t, f, measures) {
	const client = await t.page.context().newCDPSession(t.page), heap = [];
	const read = async (stage) => { await client.send('HeapProfiler.collectGarbage'); await client.send('HeapProfiler.collectGarbage'); heap.push([stage, (await client.send('Runtime.getHeapUsage')).usedSize]); };
	await f.evaluate(watchCopies);
	await read('before Settings');
	await f.locator('#tab-settings').click();
	await f.locator('#pm-settings-root .home-page').waitFor({ state: 'visible', timeout: 10000 });
	await chapterLink(f, 'code').click();
	const measured = measures ? await passAfter(f, 0) : false;
	await atRest(t, f);
	await read('after the measuring');
	let changed = 0;
	for (const name of MEMORY.looks) {
		const [family, mode] = name.split('-'), count = await passes(f);
		const altered = await f.evaluate(([theme, way]) => { const root = () => document.documentElement.getAttribute('data-theme'), was = root(); window.PM12_KIMI.setSettingFromHost('general.visual.theme', theme); window.PM12_KIMI.setSettingFromHost('general.visual.theme-mode', way); return was; }, [family === 'nier' ? 'NieR' : family[0].toUpperCase() + family.slice(1), mode === 'light' ? 'Light' : 'Dark']);
		await f.waitForFunction(([want, way]) => (document.documentElement.getAttribute('data-theme') || '').endsWith(way) && (document.documentElement.getAttribute('data-theme') || '').startsWith(want === 'nier' ? '' : want), [family, mode], { timeout: 30000 }).catch(() => {});
		if (measures && altered !== name && await passAfter(f, count)) changed += 1;
		await atRest(t, f);
	}
	await read('after ten looks');
	for (let n = 0; n < MEMORY.jumps; n += 1) {
		await f.evaluate((share) => { const sc = document.querySelector('#pm-settings-root #settings-document'); sc.scrollTo({ top: (sc.scrollHeight - sc.clientHeight) * share, behavior: 'instant' }); }, ((n * 5) % MEMORY.jumps) / (MEMORY.jumps - 1));
		await atRest(t, f);
	}
	if (measures) await f.waitForFunction(() => !!window.__pscPasses, null, { timeout: HEIGHTS_PASS.wait }).catch(() => {});
	await read('after 13 jumps');
	const copies = await f.evaluate(() => ({ made: window.__pscCopies.refs.length, alive: window.__pscCopies.refs.filter((r) => r.deref()).length }));
	await client.detach().catch(() => {});
	return { measured, changed, heap, ...copies };
}
export async function memoryRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	if (!t.args.main) { await t.check(`${surface}: the main page to compare with was given (--set main=)`, false); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	await t.context.addInitScript(hearHeightsReady, HEIGHTS_PASS.event);
	const head = await memoryRun(t, await t.app.open({ sandbox: surface === 'sandbox' }), true);
	await t.app.resetLayout().catch(() => {});
	const url = new URL(pageHref(t.args.main));
	url.searchParams.set('cb', String(Date.now())); url.searchParams.set('o55', 'off');
	if (surface === 'sandbox') await t.openInSandbox(url.href, { settleMs: 300 }); else await t.goto(url.href, { settleMs: 300 });
	const frame = t.root === t.page ? t.page.mainFrame() : t.root;
	await frame.waitForFunction(() => document.documentElement.getAttribute('data-pmr-ready') === '1' && !!window.PM_THEME, null, { timeout: 60000 });
	const main = await memoryRun(t, frame, false);
	t.log(`${surface} memory: ${JSON.stringify({ head, main })}`);
	for (const row of memoryVerdict([{ head, main }], surface)) await t.check(row.name, row.ok, row.detail);
}

function wheelOwnershipTrace({ route, stall }) {
	const sc = document.getElementById('settings-document');
	const trace = window.__pscOwnership = { start: sc.scrollTop, view: sc.clientHeight, wheels: [], keys: [], scrolls: [], ends: [], holds: [], writes: [] };
	const at = () => Math.round(performance.now());
	const block = () => { const until = performance.now() + stall; while (performance.now() < until) {} };
	if (route === 'sibling-scroll') {
		const index = document.querySelector('#pm-settings-root .page-index');
		index.style.maxHeight = '120px';
		index.addEventListener('scroll', e => { trace.sibling = { trusted: e.isTrusted, top: index.scrollTop, beforeDocument: trace.scrolls.length === 0 }; }, { once: true });
		sc.addEventListener('wheel', () => index.scrollTo({ top: index.scrollHeight, behavior: 'instant' }), { capture: true, once: true });
	}
	const place = PM51.place, hold = place.hold, scrollTo = sc.scrollTo;
	place.hold = function (kind, from) { if (kind === 'read') trace.holds.push([at(), sc.scrollTop]); return hold.call(this, kind, from); };
	sc.scrollTo = function (...args) { trace.writes.push([at(), sc.scrollTop, args[0]]); return scrollTo.apply(this, args); };
	const top = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollTop');
	Object.defineProperty(sc, 'scrollTop', {
		get() { return top.get.call(this); },
		set(value) { trace.writes.push([at(), top.get.call(this), { top: value }]); top.set.call(this, value); },
		configurable: true
	});
	window.addEventListener('wheel', e => {
		if (!e.isTrusted) return;
		trace.wheels.push({ at: at(), dy: e.deltaY, cancelled: e.defaultPrevented, inDoc: sc.contains(e.target) });
	}, { passive: true });
	window.addEventListener('keydown', e => {
		if (e.isTrusted && e.key === 'PageDown') trace.keys.push({ at: at(), top: sc.scrollTop, cancelled: e.defaultPrevented, cold: sc.querySelectorAll('[data-workspace-mounted="false"]').length });
	}, { passive: true });
	window.addEventListener('scroll', e => {
		if (e.target !== sc) return;
		const pos = sc.scrollTop;
		trace.scrolls.push([at(), pos]);
		if (trace.scrolls.length !== 1 || pos <= trace.start) return;
		requestAnimationFrame(() => {
			block();
			if (route === 'slow-owned' || route === 'sibling-scroll') setTimeout(() => {
				trace.afterFrame = at();
				trace.heldAtLayout = trace.holds.length > 0;
				const top = sc.getBoundingClientRect().top;
				const section = Array.from(sc.querySelectorAll('[data-section-id]')).find(el => {
					const box = el.getBoundingClientRect();
					return box.height > 0 && box.bottom <= top - 48;
				});
				if (!section) return;
				trace.resizedAbove = section.dataset.sectionId;
				section.style.paddingBottom = `${(parseFloat(getComputedStyle(section).paddingBottom) || 0) + 48}px`;
			}, 0);
		});
	}, true);
	sc.addEventListener('scrollend', () => trace.ends.push([at(), sc.scrollTop]));
}

async function wheelOwnershipRoute(t, surface, route) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	const f = await t.app.open({ sandbox: surface === 'sandbox' });
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	const doc = f.locator('#settings-document');
	const link = (ch) => f.locator(`#pm-settings-root .domain-link[data-domain="${ch}"]`).first();
	const sibling = route === 'sibling-scroll', index = route === 'index-landing';
	const slow = route === 'slow-owned' || sibling;
	if (slow) await setLookBySetting(t, f, 'retro-light');
	await link('code').click(); await t.page.waitForTimeout(700);
	await link('general').click();
	await f.waitForFunction(() => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === 'general');
	await t.page.waitForTimeout(JUMP_STILL.wait);
	const box = await doc.boundingBox(), x = box.x + box.width / 2, y = box.y + box.height / 2;
	const key = route === 'wheel-key';
	if (key) {
		await f.evaluate(async () => {
			const sc = document.getElementById('settings-document');
			for (let i = 0; i < 40 && sc.querySelector('[data-workspace-mounted="false"]'); i++) {
				sc.scrollTo({ top: sc.scrollTop + Math.round(sc.clientHeight * 0.8), behavior: 'instant' });
				await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
			}
			sc.scrollTo({ top: 0, behavior: 'instant' });
		});
		await t.page.waitForTimeout(350);
		const at = await f.evaluate(plainTextAt);
		const off = surface === 'sandbox' ? await f.frameElement().then(h => h.boundingBox()) : null;
		if (at) await t.page.mouse.click(at.x + (off?.x ?? 0), at.y + (off?.y ?? 0));
	}
	await t.page.mouse.move(x, y);
	await f.evaluate(wheelOwnershipTrace, { route, stall: slow ? 480 : 115 });
	if (slow) {
		await f.evaluate(jumpStillRecorder, JUMP_STILL);
	}
	if (slow || index) {
		await t.page.mouse.wheel(0, Math.round(box.height * 4));
	} else if (key) {
		await t.page.mouse.move(box.x - 40, y);
		await t.page.mouse.wheel(0, 96);
		await t.page.keyboard.press('PageDown');
	} else {
		const c = await t.page.context().newCDPSession(t.page);
		try {
			await c.send('Input.synthesizeScrollGesture', { x: Math.round(x), y: Math.round(y), yDistance: -Math.round(box.height * 3), speed: 5700, gestureSourceType: 'mouse', preventFling: true });
		} finally { await c.detach(); }
	}
	await t.page.waitForTimeout(1500);
	if (index) {
		const landed = await f.evaluate(() => {
			const root = document.getElementById('pm-settings-root'), sc = root.querySelector('#settings-document');
			const line = sc.getBoundingClientRect().top + 30;
			const expected = [...sc.querySelectorAll('[data-section-id]')].filter(el => {
				const box = el.getBoundingClientRect();
				return box.height > 0 && box.top <= line && !el.closest('details:not([open]), [hidden], [inert], .o55-sec-off, .o55-leaving');
			}).at(-1)?.dataset.sectionId;
			return { expected, active: root.querySelector('.page-index .index-link.is-active')?.dataset.section, top: sc.scrollTop, view: sc.clientHeight, wheels: window.__pscOwnership.wheels };
		});
		const owned = landed.wheels.length === 1 && landed.wheels[0].cancelled && landed.wheels[0].inDoc;
		await t.check(`${surface}: an owned jump marks the landed section in On this page`,
			owned && landed.top > landed.view * 3 && !!landed.expected && landed.expected !== 'app-theme' && landed.active === landed.expected, JSON.stringify(landed));
		return;
	}
	const r = await f.evaluate(() => {
		const sc = document.getElementById('settings-document'), j = window.__pscJump, trace = window.__pscOwnership;
		const style = getComputedStyle(sc);
		return { ...trace, final: sc.scrollTop, pageStep: Math.floor((sc.clientHeight - (parseFloat(style.scrollPaddingTop) || 0) - (parseFloat(style.scrollPaddingBottom) || 0)) * 0.875),
			jump: j && { s0: j.s0, s1: j.s1, s2: j.s0 && j.sample(), frames: j.frames, pending: j.pending } };
	});
	const { scrolls, wheels, writes, ends, holds } = r;
	const largest = Math.max(0, ...scrolls.map(([, top], i) => top - (scrolls[i - 1]?.[1] ?? r.start)));
	const detail = JSON.stringify({ ...r, jump: r.jump && { s0: r.jump.s0, soFar: jumpStillWorst(r.jump.s0, r.jump.frames) }, largest });
	t.log(`${surface} ${route}: ${detail}`);
	if (slow) {
		const j = r.jump, jump = jumpStillVerdict([{ ...j, ch: 'general', mult: 4 }], surface)[0];
		const late = wheels[0]?.cancelled && r.afterFrame - wheels[0].at > 400;
		const corrected = writes.some(([at, from, write], i) => i > 0 && at >= r.afterFrame && Math.abs(write.top - from) > 2);
		const stable = late && r.heldAtLayout && !!r.resizedAbove && corrected && j?.pending > 0 && Object.keys(j.s0?.rows ?? {}).length > 0 && jump.ok;
		const afterSibling = r.sibling?.trusted && r.sibling.top > 0 && r.sibling.beforeDocument;
		await t.check(sibling ? `${surface}: a sibling index scroll leaves the owned hold and correction intact` : `${surface}: a slow owned wheel holds and corrects the landed view`,
			stable && (!sibling || afterSibling), `${jump.detail}; ${detail}`);
		return;
	}
	const event = key ? r.keys[0] : wheels[0], end = ends[0]?.[0];
	const input = key ? wheels[0] && !wheels[0].inDoc && event && !event.cancelled && event.cold === 0 && event.at - wheels[0].at < 400
		: wheels.length > 1 && wheels.every(w => w.inDoc && !w.cancelled);
	const target = key ? (event?.top ?? r.start) + r.pageStep : r.start + wheels.reduce((sum, wheel) => sum + wheel.dy, 0);
	const cutoff = key ? (scrolls.at(-1)?.[0] ?? 0) + 100 : end;
	const inMotion = ([at]) => at >= event?.at && at <= cutoff;
	const hasIntermediate = scrolls.some(([, top]) => top > r.start + 2 && top < target - 2);
	await t.check(`${surface}: ${route} keeps the browser's target through a half-view frame without a page hold or write`,
		input && largest >= r.view / 2 && hasIntermediate && !!end && Math.abs(r.final - target) <= 8 && !holds.some(inMotion) && !writes.some(inMotion), detail);
}
/* FO-250 round 2 (R149 M1): the long-wheel jump must leave a wheel over a scroller inside the document that contains its
   overscroll to the browser, at that scroller's end too. Main: the AI & Providers and Memory rosters
   (overscroll-behavior: contain) keep a wheel at their end and the document stays still; 07f3a9ef1e jumped the document
   by the whole wheel. Per chapter: the first roster that scrolls and contains its overscroll is brought into view and
   scrolled to its end, then one trusted wheel of the document's view height goes over it. */
export async function rosterWheelRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	await t.viewport(1920, 1080); await muteSound(t.page);
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	for (const chapter of ['ai', 'memory']) {
		const link = chapter === 'ai' ? f.locator('#pm-settings-root .domain-link[data-domain="ai"]').first()
			: f.locator('#pm-settings-root .domain-link').filter({hasText:/^\s*Memory/}).first();
		await link.click(); await t.page.waitForTimeout(900);
		/* Memory's roster (Personas) is on a page still unmounted at the arrival: bring each such page into view so the
		   page's own observer mounts it */
		for (let k = 0; k < 4; k++) {
			const cold = await f.evaluate(() => {
				const d = document.querySelector('#pm-settings-root #settings-document');
				if (!d || [...d.querySelectorAll('.roster-list')].some((x) => x.scrollHeight > x.clientHeight + 4)) return false;
				const b = d.querySelector('[data-continuous-workspace-body][data-workspace-mounted="false"]');
				if (!b) return false; b.scrollIntoView({block:'start', behavior:'instant'}); return true;
			});
			if (!cold) break;
			await t.page.waitForTimeout(700);
		}
		const set = await f.evaluate((rosterPlaceSource) => {
			const d = document.querySelector('#pm-settings-root #settings-document');
			const l = d && [...d.querySelectorAll('.roster-list')].find((x) => { const cs = getComputedStyle(x); return x.scrollHeight > x.clientHeight + 4 && x.getBoundingClientRect().height > 80 && /^(auto|scroll|overlay)$/.test(cs.overflowY) && cs.overscrollBehaviorY !== 'auto'; });
			if (!l) return null;
			l.scrollIntoView({block:'center', behavior:'instant'});
			const at = new Function(`return ${rosterPlaceSource}`)()({top:d.scrollTop, view:d.clientHeight, max:d.scrollHeight - d.clientHeight, rosterTop:l.getBoundingClientRect().top - d.getBoundingClientRect().top + d.scrollTop, rosterHeight:l.getBoundingClientRect().height});
			if (at != null) d.scrollTo({top:at, behavior:'instant'});
			l.scrollTop = l.scrollHeight;
			l.setAttribute('data-psc-roster-wheel', '');
			const R = window.__pscRosterWheel = {seen:false};
			window.addEventListener('wheel', (e) => { if (!R.seen && e.isTrusted) { R.seen = true; R.cancelable = e.cancelable; R.inRoster = l.contains(e.target); } }, {capture:true, passive:true, once:true});
			return {view:d.clientHeight, room:d.scrollHeight - d.clientHeight - d.scrollTop, overscroll:getComputedStyle(l).overscrollBehaviorY};
		}, String(rosterPlace));
		if (!set) { await t.check(`${surface} ${chapter}: a roster that scrolls and contains its overscroll is on the page`, false, 'none found'); continue; }
		await t.page.waitForTimeout(500);
		const before = await f.evaluate(() => { const l = document.querySelector('[data-psc-roster-wheel]'), d = document.querySelector('#pm-settings-root #settings-document'); return {doc:d.scrollTop, roster:l.scrollTop, end:l.scrollHeight - l.clientHeight}; });
		const b = await f.locator('[data-psc-roster-wheel]').boundingBox(), v = await f.locator('#settings-document').boundingBox();
		await t.page.mouse.move(b.x + b.width / 2, (Math.max(b.y, v.y) + Math.min(b.y + b.height, v.y + v.height)) / 2);
		await t.page.mouse.wheel(0, set.view);
		await t.page.waitForTimeout(900);
		const after = await f.evaluate(() => { const l = document.querySelector('[data-psc-roster-wheel]'), d = document.querySelector('#pm-settings-root #settings-document'); const r = {doc:d.scrollTop, roster:l.scrollTop, ...window.__pscRosterWheel}; l.removeAttribute('data-psc-roster-wheel'); return r; });
		const detail = `overscroll ${set.overscroll}; document view ${set.view} px, ${Math.round(set.room)} px of room below; roster ${Math.round(before.roster)}/${Math.round(before.end)} before; wheel ${set.view} px seen ${after.seen}, over the roster ${after.inRoster}, cancelable ${after.cancelable}; document ${Math.round(before.doc)} -> ${Math.round(after.doc)}`;
		t.log(`${surface} ${chapter} roster wheel: ${detail}`);
		await t.check(`${surface} ${chapter}: the roster was at its end with room in the document below, and the wheel went over it`, before.roster >= before.end - 1 && set.room >= set.view && after.seen && after.inRoster, detail);
		await t.check(`${surface} ${chapter}: a view-long wheel over a roster at its end leaves the document still (main's behaviour)`, Math.abs(after.doc - before.doc) < 1, detail);
	}
}
/* INTEG4 fix 1 (A152, exported for tools/settings-chapter.selftest.mjs): four rows from A152's real input sequences. */
async function a152Settings(t, surface) {
	await t.viewport(1920, 1080); await muteSound(t.page);
	const f = await t.app.open({sandbox:surface === 'sandbox'});
	await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
	return f;
}
async function a152Chapter(t, f, name, wait = 850) {
	await f.locator(`#pm-settings-root .domain-link[data-domain="${name}"]`).first().click();
	await f.waitForFunction((n) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === n, name);
	await t.page.waitForTimeout(wait);
}
/* A152 M1: AI & Providers' roster filtered to one provider, and to none. The list contains its overscroll and has no
   range left; main keeps the document still under a view-long wheel over it (A152: integration moved it 912 px). */
export function filteredRosterVerdict(r) {
	const ran = !!r && r.css !== 'auto' && r.room >= r.view && r.range <= 1 && r.rows === r.wantRows && !!r.wheel && r.wheel.trusted && r.wheel.inside && r.wheel.dy >= r.view;
	return [
		{ name: `a view-long trusted wheel went over the roster filtered to ${r && r.wantRows} row(s) (contained, no range, a view of room in the document)`, ok: ran, detail: JSON.stringify(r) },
		{ name: `the document stays still under it (main's behaviour; A152 M1)`, ok: ran && Math.abs(r.after - r.before) < 1, detail: r ? `document ${r.before} -> ${r.after} px` : 'no reading' }
	];
}
export async function filteredRosterRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface);
	for (const want of [1, 0]) {
		await a152Chapter(t, f, 'general'); await a152Chapter(t, f, 'ai');
		const field = f.getByPlaceholder('Filter services').first();
		const list = field.locator('xpath=ancestor::*[contains(concat(" ", normalize-space(@class), " "), " resource-roster ")][1]').locator('.roster-list').first();
		await field.click();
		const text = want ? await list.evaluate((el) => {
			const rows = [...el.querySelectorAll('.resource-row')];
			return rows.map((r) => r.querySelector('.resource-row-name')?.textContent.trim()).filter(Boolean)
				.find((n) => rows.filter((r) => (r.textContent + ' ' + (r.dataset.filterText || '')).toLowerCase().includes(n.toLowerCase())).length === 1) || null;
		}) : 'zzqx no such provider';
		if (!text) { await t.check(`${surface}: a provider name that filters the roster to one row`, false, 'none'); continue; }
		await t.page.keyboard.type(text); await t.page.waitForTimeout(600);
		await list.evaluate((el) => el.scrollIntoView({block:'center', behavior:'instant'})); await t.page.waitForTimeout(500);
		const box = want ? await list.locator('.resource-row:visible').first().boundingBox() : await list.boundingBox();
		if (!box || box.height < 4) { await t.check(`${surface}: the roster filtered to ${want} row(s) has a hit area`, false, JSON.stringify(box)); continue; }
		await t.page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
		const before = await list.evaluate((el) => {
			const sc = document.querySelector('#pm-settings-root #settings-document');
			window.__pscRosterHit = null;
			window.addEventListener('wheel', (e) => { const r = window.__pscRosterHit = { trusted: e.isTrusted, inside: el.contains(e.target), cancelable: e.cancelable, dy: e.deltaY }; }, { capture:true, passive:true, once:true });
			return { before: sc.scrollTop, view: sc.clientHeight, room: sc.scrollHeight - sc.clientHeight - sc.scrollTop, range: el.scrollHeight - el.clientHeight, css: getComputedStyle(el).overscrollBehaviorY, rows: [...el.querySelectorAll('.resource-row')].filter((x) => x.offsetHeight > 0).length };
		});
		await t.page.mouse.wheel(0, before.view); await t.page.waitForTimeout(950);
		const after = await f.evaluate(() => ({ after: document.querySelector('#pm-settings-root #settings-document').scrollTop, wheel: window.__pscRosterHit }));
		const r = { filter: text, wantRows: want, ...before, ...after };
		t.log(`${surface} filtered roster (${want}): ${JSON.stringify(r)}`);
		for (const row of filteredRosterVerdict(r)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
		await field.fill('');
	}
}
/* A152 M2: a provider row of AI & Providers keeps focus, the pointer is over the document outside the roster, a 120 px
   wheel, then End within 0-32 ms. Main: the document moves the wheel's 120 px and End scrolls the roster (A152:
   integration landed the document 5,235 px down). */
export const A152_FOCUSED = { delays: [0, 0, 0, 4, 12, 32], notch: 120 };
/* INTEG4 fix 2 (R153 M1): the same sequence after a press on the roster's own background (between rows, on no control),
   which leaves focus on the body: Chrome still gives End to the roster, the last scroller pressed. d8300df4f5 landed the
   document 5,235 px down in 7 of 9 trials on the RTX 3090 (End 0-4 ms after the wheel); main 120 px in 9 of 9. */
export const A152_BACKGROUND = { delays: [0, 0, 0, 0, 0, 0, 4, 4, 4] };
export function focusedEndVerdict(list, mode = 'row') {
	const runs = Array.isArray(list) ? list : [];
	const owner = (r) => mode === 'background' ? r.key.focusBody && r.pressInList === true : r.key.focusInList;
	const ran = (r) => !!r && r.wheel && r.wheel.inDoc && !r.wheel.inList && r.key && owner(r) && r.key.at >= r.wheel.at && r.key.at - r.wheel.at < 1000 && r.cold > 0 && r.range - r.child > 50 && r.room > 600;
	const kept = (r) => ran(r) && r.docEnd - r.parent >= -2 && r.docEnd - r.parent <= A152_FOCUSED.notch + 5 && r.range - r.listEnd <= 16;
	const line = (r) => r ? `${r.delay} ms: document ${r.parent} -> ${r.docEnd} px, roster ${r.child} -> ${r.listEnd} of ${r.range}` : 'no reading';
	return [
		{ name: mode === 'background' ? 'every trial was a press on the roster\'s background (focus on the body), a trusted wheel over the document outside the roster, then End, with unmounted pages and room in both' : `every trial was a trusted wheel over the document outside the roster, then End on a focused roster row with unmounted pages and room in both`, ok: runs.length > 0 && runs.every(ran), detail: runs.filter((r) => !ran(r)).map(line).join('; ') || `${runs.length} trials` },
		{ name: `the document moved only the wheel's distance and End scrolled the roster to its end (main's behaviour; A152 M2)`, ok: runs.length > 0 && runs.every(kept), detail: runs.map(line).join('; ') || 'no trial' }
	];
}
export async function focusedEndRoute(t, surface, mode = 'row') {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface), runs = [];
	for (const delay of mode === 'background' ? A152_BACKGROUND.delays : A152_FOCUSED.delays) {
		await a152Chapter(t, f, 'general', 700); await a152Chapter(t, f, 'ai', 700);
		let pressInList = null;
		if (mode === 'background') {
			/* a point of the roster on no focusable control (R153's procedure), pressed for real */
			const spot = await f.evaluate(() => {
				const l = document.querySelector('#pm-settings-root #settings-document .roster-list'); l.scrollTop = 0; const b = l.getBoundingClientRect();
				const foc = 'button, a[href], input, select, textarea, [tabindex], [contenteditable]';
				for (let y = b.top + 2; y < b.bottom - 2; y += 3) for (let x = b.left + 2; x < b.right - 2; x += 6) { const e = document.elementFromPoint(x, y); if (e && l.contains(e) && !e.closest(foc)) return { x, y }; }
				return null;
			});
			if (!spot) { runs.push(null); continue; }
			const off = surface === 'sandbox' ? await f.frameElement().then((h) => h.boundingBox()).catch(() => null) : null;
			await f.evaluate(() => { window.__pscPress = null; window.addEventListener('pointerdown', (e) => { window.__pscPress = document.querySelector('#pm-settings-root #settings-document .roster-list').contains(e.target); }, { capture: true, passive: true, once: true }); });
			await t.page.mouse.click((off ? off.x : 0) + spot.x, (off ? off.y : 0) + spot.y); await t.page.waitForTimeout(450);
			pressInList = await f.evaluate(() => window.__pscPress);
		} else {
			const row = f.locator('#settings-document .roster-list button.resource-row:visible').first();
			await row.click({position:{x:12, y:8}}); await t.page.waitForTimeout(450);
		}
		const rb = await f.locator('#settings-document .roster-list').first().boundingBox(), db = await f.locator('#settings-document').boundingBox();
		await t.page.mouse.move(Math.min(db.x + db.width - 25, rb.x + rb.width + 80), Math.min(db.y + db.height - 70, Math.max(db.y + 75, rb.y + 75)));
		await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document'), l = d.querySelector('.roster-list');
			const R = window.__pscFocused = { parent: d.scrollTop, room: d.scrollHeight - d.clientHeight - d.scrollTop, child: l.scrollTop, range: l.scrollHeight - l.clientHeight, cold: d.querySelectorAll('[data-workspace-mounted="false"]').length, wheel: null, key: null };
			const watch = (e) => { if (!e.isTrusted || (e.type === 'keydown' && e.key !== 'End')) return; const x = { at: e.timeStamp, inDoc: d.contains(e.target), inList: l.contains(e.target), focusInList: l.contains(document.activeElement), focusBody: document.activeElement === document.body }; if (e.type === 'wheel') R.wheel = R.wheel || x; else R.key = R.key || x; };
			const opt = { capture:true, passive:true };
			window.addEventListener('wheel', watch, opt); window.addEventListener('keydown', watch, opt);
			R.close = () => { window.removeEventListener('wheel', watch, opt); window.removeEventListener('keydown', watch, opt); const { close, ...o } = R; return { ...o, docEnd: d.scrollTop, listEnd: l.scrollTop }; };
		});
		await t.page.mouse.wheel(0, A152_FOCUSED.notch);
		if (delay) await t.page.waitForTimeout(delay);
		await t.page.keyboard.press('End');
		await t.page.waitForTimeout(1400);
		const r = { delay, mode, pressInList, ...(await f.evaluate(() => window.__pscFocused.close())) };
		t.log(`${surface} ${mode === 'background' ? 'roster background' : 'focused roster'} End: ${JSON.stringify(r)}`);
		runs.push(r);
	}
	for (const row of focusedEndVerdict(runs, mode)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
/* A152 M3: End from a fresh Code & Tools after a click on plain text, then a trusted wheel up as soon as the bottom
   first appears: a view-scale wheel (0.8 of the view) and one 120 px notch. Main keeps every reversal (the document
   ends that far above the bottom); A152: integration snapped back to the bottom in 7 of 10 trials. */
export const A152_REVERSE = { trials: [['large', 0], ['large', 0], ['large', 16], ['notch', 0], ['notch', 0], ['notch', 16]], notch: 120, large: 0.8 };
export function reverseVerdict(list) {
	const runs = Array.isArray(list) ? list : [];
	const ran = (r) => !!r && r.key && r.key.focus === 'BODY' && r.key.cold > 0 && r.arrived && r.wheel && r.wheel.doc && r.wheel.dy < 0 && r.wheel.top > 4 * r.view && r.wheel.room < 160;
	const kept = (r) => ran(r) && r.finalRoom > r.dist * 0.55 && r.wheel.top - r.finalTop > r.dist * 0.45;
	const line = (r) => r ? `${r.kind} ${r.delay} ms: wheel ${r.dist} px at ${r.wheel ? r.wheel.top : '?'} (room ${r.wheel ? r.wheel.room : '?'}), final ${r.finalTop} (room ${r.finalRoom})` : 'no reading';
	return [
		{ name: 'every trial was a trusted End from body focus over unmounted pages, then a trusted wheel up over the document as the bottom first appeared', ok: runs.length > 0 && runs.every(ran), detail: runs.filter((r) => !ran(r)).map(line).join('; ') || `${runs.length} trials` },
		{ name: 'the wheel up after End holds: the document ends its distance above the bottom, no snap back (main\'s behaviour; A152 M3)', ok: runs.length > 0 && runs.every(kept), detail: runs.map(line).join('; ') || 'no trial' }
	];
}
export async function reverseAfterEndRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface), runs = [];
	for (const [kind, delay] of A152_REVERSE.trials) {
		await a152Chapter(t, f, 'general', 700); await a152Chapter(t, f, 'code', 300);
		const at = await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document'), v = d.getBoundingClientRect();
			for (const q of ['.pm51-section-title', '.setting-label', 'p']) for (const p of d.querySelectorAll(q)) {
				const r = p.getBoundingClientRect(), a = p.closest('button,a,input,[data-action],[tabindex]');
				if (r.width < 40 || r.height < 8 || r.top < v.top + 35 || r.bottom > v.bottom - 35 || (a && d.contains(a))) continue;
				const x = r.left + 15, y = r.top + r.height / 2; if (p.contains(document.elementFromPoint(x, y))) return { x, y };
			}
			return null;
		});
		const off = surface === 'sandbox' ? await f.frameElement().then((h) => h.boundingBox()).catch(() => null) : null;
		if (!at) { runs.push(null); continue; }
		await t.page.mouse.click((off ? off.x : 0) + at.x, (off ? off.y : 0) + at.y);
		const rect = await f.locator('#settings-document').boundingBox();
		await t.page.mouse.move(rect.x + rect.width * .65, rect.y + rect.height * .55);
		await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document');
			const R = window.__pscReverse = { key: null, wheel: null }, opt = { passive:true, capture:true };
			const rec = (e) => { if (!e.isTrusted || (e.key && e.key !== 'End')) return; const x = { top: d.scrollTop, room: d.scrollHeight - d.clientHeight - d.scrollTop, cold: d.querySelectorAll('[data-workspace-mounted="false"]').length, dy: e.deltaY, doc: d.contains(e.target), focus: document.activeElement.tagName }; if (e.type === 'keydown') R.key = R.key || x; else R.wheel = R.wheel || x; };
			window.addEventListener('keydown', rec, opt); window.addEventListener('wheel', rec, opt);
			R.close = () => { window.removeEventListener('keydown', rec, opt); window.removeEventListener('wheel', rec, opt); const { close, ...o } = R; return { ...o, view: d.clientHeight, finalTop: d.scrollTop, finalRoom: d.scrollHeight - d.clientHeight - d.scrollTop }; };
		});
		await t.page.waitForTimeout(180);
		await t.page.keyboard.press('End');
		const arrived = await f.waitForFunction(() => { const sc = document.querySelector('#pm-settings-root #settings-document'); return sc.scrollTop > 4 * sc.clientHeight && sc.scrollHeight - sc.clientHeight - sc.scrollTop < 150; }, null, { timeout: 2200 }).then(() => true, () => false);
		if (delay) await t.page.waitForTimeout(delay);
		const dist = kind === 'notch' ? A152_REVERSE.notch : Math.round(rect.height * A152_REVERSE.large);
		await t.page.mouse.wheel(0, -dist);
		await t.page.waitForTimeout(1250);
		const r = { kind, delay, dist, arrived, ...(await f.evaluate(() => window.__pscReverse.close())) };
		t.log(`${surface} reverse after End: ${JSON.stringify(r)}`);
		runs.push(r);
	}
	for (const row of reverseVerdict(runs)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
/* INTEG4 fix 3 (R154 M1): a trusted press on plain text of a fresh Code & Tools (focus on the body; Chrome's scroller for
   the key is the paragraph pressed), then a trusted press on a non-interactive point of the app header, outside the
   Settings document, then End. Main leaves the document still at its top; c6c61196ca kept the paragraph, took End and
   landed the document 19,179 px down (19,214 in the sandbox), 3/3 per surface on the Quadro P1000 and the RTX 3090. The
   kit's own stand-in for the pressed node passed an outside node straight to the listener, which is how this went unseen. */
export const R154_HEADER = { trials: 3 };
export function headerEndVerdict(runs) {
	const list = Array.isArray(runs) ? runs : [];
	const ran = (r) => !!r && r.presses.length === 2 && r.presses.every((p) => p.trusted) && r.presses[0].inDoc &&
		!r.presses[0].shell && r.presses[1].shell && r.before.body === true && r.before.top < 2 && r.before.cold > 0 && r.before.room > 600 && r.key && r.key.trusted && r.key.focus === 'BODY';
	const kept = (r) => ran(r) && r.key.prevented === false && r.after.top < 2 && r.after.room > 600;
	const line = (r) => r && r.after ? `document ${Math.round(r.before.top)} -> ${Math.round(r.after.top)} px (room ${Math.round(r.after.room)}), End taken ${!!(r.key && r.key.prevented)}, focus ${r.key ? r.key.focus : '?'}, presses ${r.presses.map((p) => `${p.tag}${p.shell ? ' outside' : ''}`).join(' then ')}` : 'no reading';
	return [
		{ name: 'every trial was a trusted press on plain Settings text, then a trusted press in the app header outside Settings (non-interactive), with focus on the body and unmounted pages ahead',
			ok: list.length > 0 && list.every(ran), detail: list.filter((r) => !ran(r)).map(line).join('; ') || `${list.length} trials` },
		{ name: 'End after the app-header press is not cancelled and leaves the Settings document still (main\'s behaviour; R154 M1)', ok: list.length > 0 && list.every(kept), detail: list.map(line).join('; ') || 'no trial' }
	];
}
export async function headerEndRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface), off = surface === 'sandbox' ? await f.frameElement().then((h) => h.boundingBox()).catch(() => null) : null, runs = [];
	for (let k = 1; k <= R154_HEADER.trials; k++) {
		await a152Chapter(t, f, 'general', 700); await a152Chapter(t, f, 'code', 300);
		/* plain text of the first view (a paragraph inside no control) and a non-interactive point of the app header above
		   the document, under no pointer cursor (R154's own procedure) */
		const at = await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document'), root = document.querySelector('#pm-settings-root'), b = d.getBoundingClientRect();
			const blocked = 'a,button,input,textarea,select,summary,label,[tabindex],[contenteditable],[role="button"],[data-action]';
			let text = null, shell = null;
			for (const q of ['.pm51-section-title', '.setting-label', 'p']) { for (const p of d.querySelectorAll(q)) {
				const a = p.getBoundingClientRect(), x = a.left + 16, y = a.top + a.height / 2, el = document.elementFromPoint(x, y);
				if (a.width > 50 && a.height > 8 && y > b.top + 30 && y < b.bottom - 40 && p.contains(el) && !el.closest(blocked)) { text = { x, y }; break; }
			} if (text) break; }
			for (let y = 10; y < b.top - 2 && !shell; y += 8) for (let x = 24; x < innerWidth - 24; x += 18) {
				const el = document.elementFromPoint(x, y);
				if (!el || root.contains(el) || el.closest(blocked) || getComputedStyle(el).cursor === 'pointer') continue;
				if (el === document.body || el === document.documentElement || el.closest('header,[id],[class]')) { shell = { x, y }; break; }
			}
			return { text, shell };
		});
		if (!at.text || !at.shell) { t.log(`${surface} header End ${k}: no plain text point or no app-header point (${JSON.stringify(at)})`); runs.push(null); continue; }
		await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document'), root = document.querySelector('#pm-settings-root');
			const R = window.__pscHeader = { presses: [], key: null };
			const press = (e) => R.presses.push({ trusted: e.isTrusted, inDoc: d.contains(e.target), shell: !root.contains(e.target) && !d.contains(e.target), tag: e.target.tagName });
			/* bubble, as the page's take-over is: prevented is read after it ran */
			const key = (e) => { if (e.key === 'End') R.key = R.key || { trusted: e.isTrusted, prevented: e.defaultPrevented, focus: document.activeElement.tagName }; };
			window.addEventListener('pointerdown', press, { capture: true, passive: true }); window.addEventListener('keydown', key);
			window.__pscHeaderClose = () => { window.removeEventListener('pointerdown', press, { capture: true }); window.removeEventListener('keydown', key); };
		});
		await t.page.mouse.click((off ? off.x : 0) + at.text.x, (off ? off.y : 0) + at.text.y); await t.page.waitForTimeout(200);
		await t.page.mouse.click((off ? off.x : 0) + at.shell.x, (off ? off.y : 0) + at.shell.y); await t.page.waitForTimeout(200);
		const read = () => f.evaluate(() => { const d = document.querySelector('#pm-settings-root #settings-document'); return { top: d.scrollTop, room: d.scrollHeight - d.clientHeight - d.scrollTop, cold: d.querySelectorAll('[data-workspace-mounted="false"]').length, body: document.activeElement === document.body }; });
		const before = await read();
		await t.page.keyboard.press('End');
		await t.page.waitForTimeout(900);
		const after = await read();
		const r = { before, after, ...(await f.evaluate(() => { window.__pscHeaderClose(); const { presses, key } = window.__pscHeader; return { presses, key }; })) };
		t.log(`${surface} header End ${k}: ${JSON.stringify(r)}`);
		runs.push(r);
	}
	for (const row of headerEndVerdict(runs)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
/* INTEG4 fix 4 (R155 M1): the card or the close button is removed by the click that entered the chapter, so the pressed
   node is disconnected (o55fsPressed null after renderApp) and focus falls to the body: the shared owner rule reads the
   key's owner as 'unknown'. The take-over declined it (!== 'doc'), but FO-248P's note armed on 'other' alone, so a pending
   120 px wheel over #settings-document was landed as End's: the document went to the bottom, 19,179 px (19,214 in the
   sandbox) in Code & Tools and 5,235 px in AI & Providers, 38 of 45 trials on the RTX 3090, the Quadro P1000 and the Mac,
   and 5 of 5 for the Details close, where main moves only the wheel's 120 px. The 1-token control (the note reading the
   same 'doc'-only rule) kept the wheel's distance in 45 of 45 + 5 of 5. */
export const R155_CARD = { card: [['code', 0], ['code', 0], ['code', 4], ['ai', 0], ['ai', 0], ['ai', 4]], details: [['code', 0], ['code', 0], ['code', 4]], notch: 120 };
export function chapterCardEndVerdict(list, mode = 'card') {
	const runs = Array.isArray(list) ? list : [];
	const ran = (r) => !!r && r.pressedGone === true && r.focusBody === true && r.cold > 0 && r.room > 600 &&
		r.wheel && r.wheel.trusted && r.wheel.inDoc && r.key && r.key.trusted && r.key.focus === 'BODY' &&
		r.key.at >= r.wheel.at && r.key.at - r.wheel.at < 1000;
	const kept = (r) => ran(r) && r.afterTop - r.beforeTop >= R155_CARD.notch - 2 && r.afterTop - r.beforeTop <= R155_CARD.notch + 5;
	const line = (r) => r ? `${r.domain}@${r.delay} ms: document ${r.beforeTop} -> ${r.afterTop} px (room ${r.room}), pressed node gone ${!!r.pressedGone}, focus ${r.key ? r.key.focus : '?'}` : 'no reading';
	return [
		{ name: mode === 'details' ? 'every trial closed a setting\'s About/Details side sheet (the close button removed by its own click), then a trusted wheel over the document outside the side sheet, then End, with unmounted pages and room ahead' : 'every trial was a trusted click on a Settings Home chapter card (the card removed by its own click), then a trusted wheel over the document outside any roster, then End, with unmounted pages and room ahead', ok: runs.length > 0 && runs.every(ran), detail: runs.filter((r) => !ran(r)).map(line).join('; ') || `${runs.length} trials` },
		{ name: 'the document moved only the wheel\'s distance (main\'s behaviour; R155 M1)', ok: runs.length > 0 && runs.every(kept), detail: runs.map(line).join('; ') || 'no trial' }
	];
}
export async function chapterCardEndRoute(t, surface, mode = 'card') {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface), runs = [];
	const off = surface === 'sandbox' ? await f.frameElement().then((h) => h.boundingBox()).catch(() => null) : null;
	for (const [domain, delay] of mode === 'details' ? R155_CARD.details : R155_CARD.card) {
		await a152Chapter(t, f, 'general', 700);
		if (mode === 'details') await a152Chapter(t, f, domain, 700);
		let clicked;
		if (mode === 'details') {
			/* a setting's About button of the first view opens the side sheet, whose Close button removes itself on its click */
			const about = await f.evaluate(() => {
				const d = document.querySelector('#pm-settings-root #settings-document'), b = d.getBoundingClientRect();
				const btn = [...d.querySelectorAll('button.o55-about')].find((e) => { const r = e.getBoundingClientRect(); return r.width > 4 && r.top > b.top + 8 && r.bottom < b.bottom - 8; });
				if (!btn) return null;
				const r = btn.getBoundingClientRect();
				return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
			});
			if (!about) { t.log(`${surface} details End ${domain}: no About button in the first view`); runs.push(null); continue; }
			await t.page.mouse.click((off ? off.x : 0) + about.x, (off ? off.y : 0) + about.y); await t.page.waitForTimeout(500);
			clicked = await f.evaluate(() => {
				const btn = [...document.querySelectorAll('#pm-settings-root button[data-action="close-details"]')].find((e) => e.getClientRects().length);
				if (!btn) return null;
				window.__pscCardGone = btn;
				const r = btn.getBoundingClientRect();
				return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
			});
			if (!clicked) { t.log(`${surface} details End ${domain}: no close-details button`); runs.push(null); continue; }
		} else {
			/* back to Settings Home, then the chapter card itself (its click replaces the home page, so the card goes) */
			await f.locator('#pm-settings-root .side-link[data-action="home"]').first().click();
			await f.waitForFunction(() => !!document.querySelector('#pm-settings-root .domain-card[data-domain="code"]'), null, { timeout: 5000 }).catch(() => {});
			await t.page.waitForTimeout(500);
			clicked = await f.evaluate((dom) => {
				const el = document.querySelector(`#pm-settings-root .domain-card[data-domain="${dom}"]`);
				if (!el) return null;
				el.scrollIntoView({ block: 'center', behavior: 'instant' });
				window.__pscCardGone = el;
				const r = el.getBoundingClientRect();
				return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
			}, domain);
			if (!clicked) { t.log(`${surface} card End ${domain}: no chapter card`); runs.push(null); continue; }
		}
		await t.page.mouse.click((off ? off.x : 0) + clicked.x, (off ? off.y : 0) + clicked.y);
		await f.waitForFunction((dom) => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === dom, domain, { timeout: 5000 }).catch(() => {});
		await t.page.waitForTimeout(600);
		const pre = await f.evaluate(() => {
			const d = document.querySelector('#pm-settings-root #settings-document'), b = d.getBoundingClientRect();
			const R = window.__pscCard = { wheel: null, key: null };
			const watch = (e) => { if (!e.isTrusted || (e.type === 'keydown' && e.key !== 'End')) return; const x = { at: e.timeStamp, trusted: e.isTrusted, inDoc: d.contains(e.target), focus: document.activeElement.tagName }; if (e.type === 'wheel') R.wheel = R.wheel || x; else R.key = R.key || x; };
			const opt = { capture: true, passive: true };
			window.addEventListener('wheel', watch, opt); window.addEventListener('keydown', watch, opt);
			R.close = () => { window.removeEventListener('wheel', watch, opt); window.removeEventListener('keydown', watch, opt); const { close, ...o } = R; return { ...o, afterTop: Math.round(d.scrollTop) }; };
			return {
				pressedGone: !window.__pscCardGone?.isConnected,
				focusBody: document.activeElement === document.body,
				beforeTop: Math.round(d.scrollTop),
				room: Math.round(d.scrollHeight - d.clientHeight - d.scrollTop),
				cold: d.querySelectorAll('[data-continuous-workspace-body][data-workspace-mounted="false"]').length,
				pt: { x: b.left + b.width * 0.65, y: b.top + b.height * 0.55 },
			};
		});
		await t.page.mouse.move((off ? off.x : 0) + pre.pt.x, (off ? off.y : 0) + pre.pt.y);
		await t.page.mouse.wheel(0, R155_CARD.notch);
		if (delay) await t.page.waitForTimeout(delay);
		await t.page.keyboard.press('End');
		await t.page.waitForTimeout(1300);
		const r = { domain, delay, mode, ...pre, ...(await f.evaluate(() => window.__pscCard.close())) };
		t.log(`${surface} ${mode} card End: ${JSON.stringify(r)}`);
		runs.push(r);
	}
	for (const row of chapterCardEndVerdict(runs, mode)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
/* A152 M4: alternating General and Code & Tools from the rail must let each replaced chapter document go. Each visit's
   page body is held by a WeakRef; after two collections, a body still alive but disconnected is a retained old root.
   Main retains none; A152: integration kept 47 roots (95,058 elements, +86 MiB) after 48 visits. */
export const A152_LIFETIME = { visits: 24, maxRoots: 2 };
export function lifetimeVerdict(r) {
	const ran = !!r && r.visits === A152_LIFETIME.visits && r.current >= 1 && r.gc === true;
	return [
		{ name: `${A152_LIFETIME.visits} chapter visits from the rail, each body held weakly, two collections after`, ok: ran, detail: JSON.stringify(r) },
		{ name: `replaced chapter documents are released: at most ${A152_LIFETIME.maxRoots} disconnected old chapter roots survive collection (main 0; A152 M4)`, ok: ran && r.oldRoots <= A152_LIFETIME.maxRoots, detail: r ? `${r.oldRoots} old roots, ${r.oldElements} elements, ${r.detached} detached bodies alive` : 'no reading' }
	];
}
export async function chapterLifetimeRoute(t, surface) {
	if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
	const f = await a152Settings(t, surface);
	await a152Chapter(t, f, 'general');
	/* the frame's own session when it runs out of process (the sandbox), so the collection reaches its heap */
	const c = await t.page.context().newCDPSession(f === t.page.mainFrame() ? t.page : f).catch(() => t.page.context().newCDPSession(t.page));
	let r = null;
	try {
		await f.evaluate(() => { window.__pscVisited = []; });
		for (let i = 1; i <= A152_LIFETIME.visits; i++) {
			await a152Chapter(t, f, i % 2 ? 'code' : 'general');
			await f.evaluate(() => { const b = document.querySelector('#pm-settings-root #workspace-stage [data-continuous-workspace-body]'); if (b) window.__pscVisited.push(new WeakRef(b)); });
		}
		await t.page.waitForTimeout(1500);
		const gc = await c.send('HeapProfiler.collectGarbage').then(() => c.send('HeapProfiler.collectGarbage')).then(() => true, () => false);
		r = { gc, ...(await f.evaluate(() => {
			let current = 0, detached = 0; const roots = new Set();
			for (const w of window.__pscVisited) { const el = w.deref(); if (el && el.isConnected) current++; else if (el) { detached++; roots.add(el.getRootNode()); } }
			let elements = 0; for (const x of roots) elements += x.querySelectorAll ? x.querySelectorAll('*').length : 0;
			return { visits: window.__pscVisited.length, current, detached, oldRoots: roots.size, oldElements: elements };
		})) };
	} finally { await c.detach().catch(() => {}); }
	t.log(`${surface} chapter lifetime: ${JSON.stringify(r)}`);
	for (const row of lifetimeVerdict(r)) await t.check(`${surface}: ${row.name}`, row.ok, row.detail);
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R93 #4 a fast wheel into lower Code fills visible lists before the frame (${surface})`] = (t) => flingRoute(t, surface, 'terminal');
	tests[`FO-265 a jump's fill after its frame keeps the landed view still (${surface})`] = (t) => jumpStillRoute(t, surface);
	tests[`FO-265 C2 a jump recalculates style once in its scroll event and builds no rows above the view (${surface})`] = (t) => jumpRecalcRoute(t, surface);
	tests[`FO-265 C2 a short wheel right after a long one moves the rows its own distance (${surface})`] = (t) => shortWheelRoute(t, surface);
	tests[`FO-265 C2 two long wheels in a row keep content in view (${surface})`] = (t) => twoWheelRoute(t, surface);
	tests[`FO-265 a long wheel into a fresh chapter goes as far as on the finished page (${surface})`] = (t) => wheelDistanceRoute(t, surface);
	tests[`FO-265 a long wheel into a chapter never opened in this load goes as far as on another load's finished page (${surface})`] = (t) => neverOpenedRoute(t, surface);
	tests[`FO-265 finishing the lists of a chapter moves nothing (${surface})`] = (t) => listFinishRoute(t, surface);
	tests[`FO-265 a long wheel right after a chapter is pressed never films an empty chapter area (${surface})`] = (t) => neverBlankRoute(t, surface);
	tests[`FO-265 reports of skipped sections held back, no section in view is skipped after a long wheel right after General is pressed (${surface})`] = (t) => heldReportsRoute(t, surface);
	tests[`FO-265 two long wheels straight after a chapter is pressed go as far as on the finished page (${surface})`] = (t) => wheelPairRoute(t, surface);
	for (const ch of KEY_JUMP.chapters) tests[`FO-265 keys and jumps right after ${ch} is pressed land where they do on the finished page (${surface})`] = (t) => keyJumpRoute(t, surface, ch);
	tests[`FO-265 a row pressed while its section slides in stays while content above it changes height (${surface})`] = (t) => slidingRowRoute(t, surface);
	tests[`FO-265 pages above that take their height after the view moved leave the reader's row where it is (${surface})`] = (t) => lateHeightsRoute(t, surface);
	tests[`FO-265 a reader within a screen of a chapter's end keeps the row when the last page takes its height (${surface})`] = (t) => lateEndRoute(t, surface);
	tests[`FO-265 the first move after opening a chapter never goes against the input (${surface})`] = (t) => firstMoveRoute(t, surface);
	for (const scale of SCALED.scales) {
		tests[`FO-265 interface scale ${scale}%: a row in view stays while content above it changes height (${surface})`] = (t) => scaledRowRoute(t, surface, scale);
		if (scale !== 100) tests[`FO-265 interface scale ${scale}%: a long wheel travels what it asked (${surface})`] = (t) => scaledWheelRoute(t, surface, scale);
		tests[`FO-265 interface scale ${scale}%: End right after a just-pressed Code stays (${surface})`] = (t) => scaledEndRoute(t, surface, scale);
	}
	for (const ch of KEY_JUMP.chapters) tests[`FO-265 a key pressed while the frames of a ${ch} press are late is not undone by them (${surface})`] = (t) => lateFirstFrameRoute(t, surface, ch);
	for (const ch of KEY_JUMP.chapters) tests[`FO-265 a key inside the short wait before ${ch} is shown (${surface})`] = (t) => chapterWaitRoute(t, surface, ch);
	tests[`FO-265 a wheel inside the short wait of a Details link (${surface})`] = (t) => detailsWaitRoute(t, surface);
	tests[`FO-265 the top row keeps its place when the Wallpaper gallery fills in (${surface})`] = (t) => galleryPlaceRoute(t, surface);
	tests[`FO-265 no page changes by itself after the signal: after a save elsewhere every chapter arrives at its finished height (${surface})`] = (t) => elsewhereRoute(t, surface);
	tests[`FO-265 the end space is as high at landing as on the finished page (${surface})`] = (t) => endSpaceRoute(t, surface);
	for (const width of NARROW.widths) tests[`FO-265 a ${width} px wide view: a long wheel into a never opened chapter goes as far as on the finished page (${surface})`] = (t) => narrowRoute(t, surface, width);
	for (const kind of Object.keys(ROW_TEXT.kinds)) tests[`FO-265 row text ${kind}: a long wheel into a never opened chapter goes as far as on the finished page (${surface})`] = (t) => rowTextRoute(t, surface, kind);
	for (const name of Object.keys(AFTER_CHANGE.appearance)) tests[`FO-265 appearance, ${name}: a long wheel goes as far as on the finished page (${surface})`] = (t) => afterChangeRoute(t, surface, 'appearance', name);
	for (const name of Object.keys(AFTER_CHANGE.widths)) tests[`FO-265 width, ${name}: a long wheel goes as far as on the finished page (${surface})`] = (t) => afterChangeRoute(t, surface, 'widths', name);
	for (const signal of WHILE_WAITING.signals) tests[`FO-265 ${signal} while lists wait: the scroll height stays (${surface})`] = (t) => whileWaitingRoute(t, surface, signal);
	tests[`FO-265 a font that arrives after a page was read leaves every page not drawn yet at its drawn height (${surface})`] = (t) => lateFontRoute(t, surface);
	tests[`FO-265 at rest after the measuring, Settings causes no style recalc and forces no layout (${surface})`] = (t) => idleRoute(t, surface);
	tests[`FO-265 the hidden copies are gone and the heap is reported beside main (${surface})`] = (t) => memoryRoute(t, surface);
	for (const route of ['smooth-wheel', 'wheel-key', 'slow-owned', 'sibling-scroll', 'index-landing'])
		tests[`FO-265 scroll ownership: ${route} (${surface})`] = (t) => wheelOwnershipRoute(t, surface, route);
	/* FO-245 round 3 (A245 high finding 1): the deep routes onto the chapter's unmounted last page */
	tests[`R93 #4 a single long wheel to the bottom of a fresh Code & Tools paints its last page (${surface})`] = (t) => flingRoute(t, surface, 'wheel-bottom');
	/* FO-250: the same two routes with the document scrolling on the compositor, as it always does on macOS (FLING_COMPOSITE) */
	tests[`R93 #4 a fast wheel into lower Code fills visible lists before the frame, composited scrolling (${surface})`] = (t) => flingRoute(t, surface, 'terminal', {composite:true});
	tests[`R93 #4 a single long wheel to the bottom of a fresh Code & Tools paints its last page, composited scrolling (${surface})`] = (t) => flingRoute(t, surface, 'wheel-bottom', {composite:true});
	/* FO-250 round 2 (R149 M1): the long-wheel jump leaves a contained roster's wheel to the browser */
	tests[`R93 #4 a long wheel over a roster at its end leaves the document still (${surface})`] = (t) => rosterWheelRoute(t, surface);
	/* INTEG4 fix 1 (A152 M1-M4): the four real input sequences A152 found; red on 90286cf58f (page a61bcce0) */
	tests[`R93 #4 a long wheel over a roster filtered to one row or none leaves the document still (${surface})`] = (t) => filteredRosterRoute(t, surface);
	tests[`R93 #4 End on a focused roster row during a document wheel scrolls the roster, not the document (${surface})`] = (t) => focusedEndRoute(t, surface);
	/* INTEG4 fix 2 (R153 M1): the same after a press on the roster's background (focus on the body) */
	tests[`R93 #4 End after a press on the roster background during a document wheel scrolls the roster, not the document (${surface})`] = (t) => focusedEndRoute(t, surface, 'background');
	/* INTEG4 fix 3 (R154 M1): Settings text press, then an app-header press outside Settings, then End */
	tests[`R93 #4 End after a press in the app header outside Settings leaves the document still (${surface})`] = (t) => headerEndRoute(t, surface);
	/* INTEG4 fix 4 (R155 M1): a Settings Home chapter card, then a Details side sheet's Close button: each removes the
	   pressed node on its own click, which leaves the key's owner 'unknown' with focus on the body */
	tests[`R93 #4 End after a Settings Home chapter card during a document wheel leaves the document at the wheel's distance (${surface})`] = (t) => chapterCardEndRoute(t, surface);
	tests[`R93 #4 End after closing a setting's Details sheet during a document wheel leaves the document at the wheel's distance (${surface})`] = (t) => chapterCardEndRoute(t, surface, 'details');
	tests[`R93 #4 a wheel up as End reaches the bottom holds (${surface})`] = (t) => reverseAfterEndRoute(t, surface);
	tests[`R93 #4 chapter switches release the replaced chapter documents (${surface})`] = (t) => chapterLifetimeRoute(t, surface);
	/* FO-245 round 5 (option C) reverted the End/Home key listener, so End smooth-scrolled through unmounted pages again,
	   as on main, and the two End fling routes waited for FO-248. FO-248P (2026-11-28): the document's own End scroll is
	   completed in one step at its first tick (46-first-screen.js, no key intercepted), so both are registered again. Red on
	   main 131f9e02 and on FO-245 r6 a9d3fd43 (13-26 blank frames per cell), green on FO-248P. */
	tests[`R93 #4 End from a fresh Code & Tools paints its last page (${surface})`] = (t) => flingRoute(t, surface, 'end');
	tests[`R93 #4 End after a text click from a fresh Code & Tools paints its last page (${surface})`] = (t) => flingRoute(t, surface, 'end-text');
	/* FO-248P: Home back up across the pages End left unmounted (FLING_ROUTES.home) */
	tests[`R93 #4 Home after End from a fresh Code & Tools paints its first page (${surface})`] = (t) => flingRoute(t, surface, 'home');
	/* FO-251: the same three with the document scrolling on the compositor (FLING_COMPOSITE), as it always does on macOS:
	   there Chrome's keyboard End / Home is a compositor animation an instant scrollTo cannot cancel, so FO-248P's one-step
	   landing alone blanks (GTX 1070 Ti forced to composite: 18 of 18 cells); FO-251's take-over cancels the key first */
	tests[`R93 #4 End from a fresh Code & Tools paints its last page, composited scrolling (${surface})`] = (t) => flingRoute(t, surface, 'end', {composite:true});
	tests[`R93 #4 End after a text click from a fresh Code & Tools paints its last page, composited scrolling (${surface})`] = (t) => flingRoute(t, surface, 'end-text', {composite:true});
	tests[`R93 #4 Home after End from a fresh Code & Tools paints its first page, composited scrolling (${surface})`] = (t) => flingRoute(t, surface, 'home', {composite:true});
	/* FO-248P (R143 medium): a held PageDown mounts the pages it reaches before their frame (pgdnRoute) */
	tests[`R93 #4 a held PageDown down a fresh Code & Tools never shows a page placeholder (${surface})`] = (t) => pgdnRoute(t, surface);
	tests[`R93 #4 a held PageDown down a fresh Code & Tools never shows a page placeholder, composited scrolling (${surface})`] = (t) => pgdnRoute(t, surface, {composite:true});
	tests[`R93 #4 a held PageDown key's auto-repeat steps once per repeat with no backlog after the release (${surface})`] = (t) => heldRepeatRoute(t, surface);
	tests[`R93 #4 PageDown is the browser's own smooth scroll again once every page is mounted (${surface})`] = (t) => smoothBackRoute(t, surface);
	for (const kind of Object.keys(STEP_OWNER_KINDS)) tests[`R93 #4 step keys on ${STEP_OWNER_KINDS[kind].label} stay with the control while pages are unmounted (${surface})`] = (t) => stepOwnerRoute(t, surface, kind);
	/* FO-245 round 4 (R143 medium 2) and round 5 (R144): guards that main's widget End/Home behaviour is back. Main is
	   the reference; the roster and picker guards are red on r4 (0f771f44a3), the tab guard on r3 (2df46917b3), whose
	   listeners overrode the widget; all three are green on main. */
	tests[`R93 #4 End on a focused tab keeps the tab's behaviour (${surface})`] = (t) => tabEndRoute(t, surface);
	tests[`R93 #4 End on the AI & Providers roster scrolls the roster (${surface})`] = (t) => rosterEndRoute(t, surface);
	tests[`R93 #4 Home on the General wallpaper picker keeps the document still (${surface})`] = (t) => wpkHomeRoute(t, surface);
	/* FO-245 round 6 (R145 medium): the document's own End lands at the end, as on main; red on the round 5 revert
	   (010495410f), whose scroll-event mount grew the document under Chrome's End animation */
	tests[`R93 #4 End from a fresh Code & Tools lands at the end (${surface})`] = (t) => endLandRoute(t, surface);
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R93 #3 cross-chapter search does not fill the chapter being discarded (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click(); await t.page.waitForTimeout(700);
		await f.evaluate(() => {
			const root = document.getElementById('pm-settings-root'), replace = Element.prototype.replaceChildren;
			const R = window.__pscCross = { ready:false, on:false, pending:0, fills:[], selected:false };
			Element.prototype.replaceChildren = function () {
				if (R.on && R.lists.includes(this)) R.fills.push(this.closest('[data-section-id]').dataset.sectionId);
				return replace.apply(this, arguments);
			};
			const mo = new MutationObserver(() => {
				if (root.querySelector('.domain-link.active')?.dataset.domain !== 'code') return;
				mo.disconnect(); R.lists = [...root.querySelectorAll('[data-o55-fill="pending"]')]; R.pending = R.lists.length;
				const input = root.querySelector('[data-global-search]');
				input.value = 'general.interaction.spellcheck-words'; input.dispatchEvent(new Event('input', {bubbles:true}));
				const result = document.querySelector('[data-search-result="setting"][data-search-payload*="general.interaction.spellcheck-words"]');
				R.on = true;
				try { if (result) {R.selected = true; result.click();} } finally {R.on = false; R.ready = true;}
			});
			mo.observe(root, {childList:true, subtree:true, attributes:true, attributeFilter:['class']});
			R.stop = () => {mo.disconnect(); Element.prototype.replaceChildren = replace;};
		});
		try {
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
			await f.waitForFunction(() => window.__pscCross.ready, null, {timeout:5000});
			await f.waitForFunction(() => document.querySelector('#pm-settings-root .domain-link.active')?.dataset.domain === 'general', null, {timeout:5000});
			const r = await f.evaluate(() => {const {stop, lists, ...r} = window.__pscCross; return r;});
			t.log(`${surface} cross-chapter: pending ${r.pending}; real search result selected ${r.selected}; outgoing fills ${r.fills.join(',') || 'none'}`);
			await t.check(`${surface}: cross-chapter search was selected while Code held pending sections`, r.selected && r.pending > 0, JSON.stringify(r));
			await t.check(`${surface}: revealing General synchronously fills no outgoing Code list`, r.fills.length === 0, r.fills.join(', '));
		} finally {await f.evaluate(() => window.__pscCross.stop());}
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R103 P1 search with About open fills only its remounted destination (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080); await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {}); await f.locator('#tab-settings').click(); await t.settle();
		await f.evaluate(() => {
			const root = document.getElementById('pm-settings-root'), replace = Element.prototype.replaceChildren;
			const R = window.__pscAbout = { ready: false, on: false, pending: 0, targetPending: false, about: false, selected: false, fills: [] };
			Element.prototype.replaceChildren = function () {
				if (R.on && R.lists.includes(this)) R.fills.push(this.closest('[data-section-id]').dataset.sectionId);
				return replace.apply(this, arguments);
			};
			const mo = new MutationObserver(() => {
				if (root.querySelector('.domain-link.active')?.dataset.domain !== 'code') return;
				mo.disconnect(); R.stage = root.querySelector('[data-workspace-block]');
				root.querySelector('#workspace-stage .details-btn')?.click();
				R.about = !!root.querySelector('.document-layout.inspector-open');
				R.lists = [...root.querySelectorAll('[data-o55-fill="pending"]')]; R.pending = R.lists.length;
				R.targetPending = !!root.querySelector('#section-editor-terminal-look [data-o55-fill="pending"]');
				const input = root.querySelector('[data-global-search]');
				input.value = 'code.terminal.background-image'; input.dispatchEvent(new Event('input', { bubbles: true }));
				const result = document.querySelector('[data-search-result="setting"][data-search-payload*="code.terminal.background-image"]');
				R.on = true;
				try { if (result) { R.selected = true; result.click(); } } finally { R.on = false; R.ready = true; }
				R.remounted = R.stage !== root.querySelector('[data-workspace-block]');
			});
			mo.observe(root, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
			R.stop = () => { mo.disconnect(); Element.prototype.replaceChildren = replace; };
		});
		try {
			await f.locator('#pm-settings-root .domain-link[data-domain="code"]').first().click();
			await f.waitForFunction(() => window.__pscAbout.ready, null, { timeout: 5000 });
			const target = f.locator('[id="setting-code.terminal.background-image"]');
			await target.waitFor({ state: 'visible', timeout: 5000 });
			const r = await f.evaluate(() => { const { stop, lists, stage, ...r } = window.__pscAbout; return r; });
			t.log(`${surface} About search: pending ${r.pending}, target pending ${r.targetPending}, About open ${r.about}, remounted ${r.remounted}, outgoing fills ${r.fills.join(',') || 'none'}`);
			await t.check(`${surface}: search selected Terminal background while About was open and Terminal look pending`, r.about && r.selected && r.pending > 0 && r.targetPending, JSON.stringify(r));
			await t.check(`${surface}: About navigation remounted without filling discarded lists`, r.remounted && r.fills.length === 0, JSON.stringify(r));
			await t.check(`${surface}: the destination closes About and draws the target once`, await f.evaluate(() => !document.querySelector('#pm-settings-root .document-layout.inspector-open') && document.querySelectorAll('[id="setting-code.terminal.background-image"]').length === 1));
		} finally { await f.evaluate(() => window.__pscAbout.stop()); }
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R92 P1 More options measures filled sections before its opening animation (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const looks = moreLooks(t.args);
		await t.viewport(1920, 1080);
		await muteSound(t.page);
		const systemReduced = t.args.motion === 'reduce', appReduced = t.args.appReduce === '1';
		/* App-only explicitly clears system emulation; combined keeps both sources enabled (R106 T1). */
		await t.emulate({ reducedMotion: systemReduced ? 'reduce' : 'no-preference' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await f.evaluate(on => window.PM12_KIMI.setSettingFromHost('general.visual.reduce-animations', on), appReduced);
		const sources = await f.evaluate(() => ({
			app: window.PM12_KIMI.getState().settings['general.visual.reduce-animations'] === true,
			system: matchMedia('(prefers-reduced-motion: reduce)').matches,
			attribute: document.documentElement.dataset.motion === 'reduced'
		}));
		await t.check(`${surface}: motion sources match app=${appReduced}, system=${systemReduced}`,
			sources.app === appReduced && sources.system === systemReduced && (!appReduced || sources.attribute), JSON.stringify(sources));
		for (const look of looks) {
			await setLookBySetting(t, f, look);
			if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
			await moreOptionsRow(t, f, `${look} ${surface}`, systemReduced || appReduced, look.startsWith('glass'));
		}
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R90 P1 Restore all defaults keeps its accepted transaction across a chapter change (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080);
		await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await restoreAllRow(t, f, surface);
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`L1 Tab and Shift+Tab from restored focus enter the section the first screen left unfilled (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080);
		await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await t.page.waitForTimeout(1500);
		await setLookBySetting(t, f, 'basic-dark');
		if (!(await guardPaintedLook(t, f, 'basic-dark', `basic-dark ${surface}`))) return;
		await f.evaluate(PROBE);
		for (const dir of ['forward', 'backward']) await restoredFocusRow(t, f, surface, dir);
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`R89 P1 a chapter chosen just before a Project change stays with its Project (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		await t.viewport(1920, 1080);
		await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await t.page.waitForTimeout(1500);
		await projectRow(t, f, surface);
	};
}
for (const surface of ['normal', 'sandbox']) {
	tests[`FO-196 a Settings chapter switch leaves what can wait until the new chapter is on screen (${surface})`] = async (t) => {
		if (!t.app.surfaces().includes(surface)) { await t.check(`${surface} surface not asked for`, true); return; }
		const looks = lookFilter(t.args, { fallback: LOOKS, all: ALL });
		const seq = String(t.args.seq || SEQ).split(',').map((p) => p.split(':'));
		await t.viewport(1920, 1080);
		await muteSound(t.page);
		if (t.args.motion === 'reduce') await t.emulate({ reducedMotion: 'reduce' });
		const f = await t.app.open({ sandbox: surface === 'sandbox' });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await t.page.waitForTimeout(1500);
		for (const look of looks) {
			await t.step(`${look} (${surface})`, async () => {
				await setLookBySetting(t, f, look);
				if (!(await guardPaintedLook(t, f, look, `${look} ${surface}`))) return;
				await f.evaluate(PROBE);
				await t.page.waitForTimeout(Number(t.args.settle ?? 4000));
				const rows = [];
				for (const [a, b] of seq) {
					if ((await f.evaluate(ACTIVE)) !== a) { await f.locator(`#pm-settings-root .domain-link[data-domain="${a}"]`).first().click(); await t.page.waitForTimeout(2000); }
					await press(t, f, b, { waitForHoverTags: true });
					await t.page.waitForTimeout(2500);
					/* the rest of the page is filled in idle slices: wait for the fill's own completion (R97 #6) */
					const fill = await f.evaluate(FILL_WAIT, FILL_LIMITS);
					const r = await f.evaluate(COLLECT);
					r.fill = fill;
					r.pair = `${a}->${b}`;
					rows.push(r);
					t.log(`${look} ${surface} ${r.pair}: fill ${r.fill.state} ${r.fill.waited} ms after the settle (last progress at ${r.fill.lastProgress} ms, ${r.fill.pending} lists pending${r.fill.dragged ? ', a drag was held' : ''}); release -> painted ${r.clickToPainted} ms (commit ${r.commit}, build task ${r.build ?? '-'} ms, ${r.elements} elements; rows ${r.rowsFirst ?? '-'} in the first frame (${r.rowsRaf} at its first animation-frame callback) of ${r.rowsEnd}); one-frame unlocks ${r.unlocks.length ? r.unlocks.join(',') : 'none'}; saves before paint ${r.savesBeforePaint}, place saved ${r.savedPlace}; tag walks of the old chapter ${r.walks} (before paint ${r.cleanupsBeforePaint}), old tagged nodes ${r.taggedAll} (sampled ${r.tagged}, still tagged ${r.taggedStill})`);
					await t.page.waitForTimeout(500);
				}
				const shown = rows.filter((r) => r.clickToPainted !== null && r.to === r.pair.split('->')[1]);
				await t.check(`${look} ${surface}: every switch showed its chapter (${shown.length}/${rows.length})`, shown.length === rows.length, 'a switch did not reach its chapter: nothing else can be judged for it');
				const unlocked = rows.filter((r) => r.unlocks.length);
				await t.check(`${look} ${surface}: no section of an arrival is laid out for one frame and skipped again`, !unlocked.length,
					unlocked.map((r) => `${r.pair}: ${r.unlocks.join(', ')}`).join('; '));
				const first = firstScreenVerdict(rows.filter((r) => r.to === 'code'));
				if (seq.some(([, to]) => to === 'code')) await t.check(`${look} ${surface}: an arrival at Code & Tools shows its first screen before the rest of its rows`, first.ok, first.detail);
				for (const row of arrivalVerdict(rows)) await t.check(`${look} ${surface}: ${row.name}`, row.ok, row.detail);
				const unsaved = rows.filter((r) => r.savedPlace < 1);
				await t.check(`${look} ${surface}: the new place is saved by collection after the fill's completion wait`, !unsaved.length, unsaved.map((r) => r.pair).join(', '));
				for (const row of hoverVerdict(rows)) await t.check(`${look} ${surface}: ${row.name}`, row.ok, row.detail);
			});
		}
	};
}

const PAST_END_STOPS = [[1300, 2443], [2443], [2000]];
const PAST_END = async (stops) => {
	const sc = document.getElementById('settings-document');
	const frame = () => new Promise((r) => requestAnimationFrame(() => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); }));
	const sections = () => [...sc.querySelectorAll('[data-section-id]')].filter((n) => !n.parentElement.closest('[data-section-id]')).slice(2, 7);
	await new Promise((r) => { sc.addEventListener('scroll', r, { once: true }); setTimeout(r, 300); });
	for (let i = 0; i < 3; i++) await frame();
	const go = (to) => { sc.dispatchEvent(new WheelEvent('wheel', { bubbles: true })); sc.scrollTo({ top: to, behavior: 'instant' }); };
	for (const stop of stops) { go(stop); await frame(); }
	const passed = sections().find((n) => n.style.contentVisibility) || sections()[1];
	const aim = Math.round(passed.getBoundingClientRect().bottom - sc.getBoundingClientRect().top + sc.scrollTop + 70);
	go(aim);
	const reached = Math.round(sc.scrollTop), frames = [];
	for (let i = 0; i < 10; i++) { await frame(); frames.push(Math.round(sc.scrollTop)); }
	return { section: passed.dataset.sectionId, aim, reached, frames };
};
tests['the view just past the end of a section filled before it was measured is not pulled back (sandbox)'] = async (t) => {
	if (!t.app.surfaces().includes('sandbox')) { await t.check('sandbox surface not asked for', true); return; }
	await t.viewport(1920, 1080);
	await muteSound(t.page);
	await t.emulate({ reducedMotion: 'no-preference' });
	for (const stops of PAST_END_STOPS) {
		const f = await t.app.open({ sandbox: true });
		await t.app.resetLayout().catch(() => {});
		await f.locator('#tab-settings').click();
		await t.settle();
		await f.locator('#pm-settings-root .domain-link[data-domain="general"]').first().click();
		await t.page.waitForTimeout(600);
		const box = await f.locator('#settings-document').boundingBox();
		await t.page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
		await t.page.mouse.wheel(0, 40);
		const r = await f.evaluate(PAST_END, stops);
		const what = `after a jump to ${stops.join(' then ')}`;
		await t.check(`${what}: could judge: the view got 70 px past the section's end`, r.reached >= r.aim - 3, JSON.stringify(r));
		await t.check(`${what}: the view stays where the jump put it`, r.frames.every((x) => Math.abs(x - r.reached) <= 3), JSON.stringify(r));
	}
};
